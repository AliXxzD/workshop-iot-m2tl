// Épreuve du fermier, 1re partie : crier pour tenir deux moutons à distance.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 25000;
static const float SPEED_AT_START = 0.045f;   // pixels par ms
static const float SPEED_AT_END = 0.110f;
static const float SLOW_SHEEP_RATIO = 0.6f;   // l'autre mouton est plus lent ; ils échangent à chaque cri
static const float START_GAP = 220;           // pixels entre un mouton et Kevin
static const float MAX_GAP = 250;             // au-delà, le mouton sortirait de l'écran
static const float SHOUT_PUSH = 65;           // recul des moutons par cri
static const uint32_t SCARED_MS = 400;        // durée du recul

// Surprise : un mouton enragé
static const uint32_t RAGE_START_MS = 10000;
static const uint32_t RAGE_MS = 4000;
static const float RAGE_SPEED_RATIO = 1.25f;

static const uint32_t MAX_STEP_MS = 50;       // après une pause, les moutons ne font pas de bond
static const uint32_t STRIDE_MS = 240;        // durée d'un pas sautillé
static const uint32_t RAGE_STRIDE_MS = 120;
static const uint32_t WAVE_STEP_MS = 70;      // délai entre deux ondes du cri
static const uint32_t FARMER_DELAY_MS = 6000; // le fermier passe la tête au-dessus de la clôture

// ---- Placement (pixels) ------------------------------------------------------
static const int GROUND_Y = 384;   // sol, sous les pieds
static const int KEVIN_X = 400;    // milieu de Kevin
static const int KEVIN_HALF_WIDTH = 45;
static const int MOUTH_Y = 244;    // d'où partent les ondes du cri
static const int STRIDE_HEIGHT = 9;
static const int SCARED_HOP_HEIGHT = 28;
static const int FENCE_Y = 206;    // haut de la clôture
static const int FARMER_X = 555;
static const int FARMER_HEAD = 74; // partie du fermier qui dépasse

// ---- État --------------------------------------------------------------------
struct Sheep {
  bool isOnLeft;
  float gap;                     // pixels entre le mouton et Kevin
  float retreatFrom, retreatTo;  // recul en cours
  lv_obj_t *image;
  const lv_image_dsc_t *walkFrames[2];
  const lv_image_dsc_t *scaredFrame;
};

static Sheep leftSheep, rightSheep;
static const Sheep *enragedSheep;   // nullptr = aucun
static bool isLeftFaster;
static uint32_t scaredMsLeft;       // reste du recul en cours ; 0 = les moutons avancent
static uint32_t startMs, lastUpdateMs;
static int shouts;
static gestures::ShoutDetector detector(gestures::SOUND_THRESHOLD_MAX);

static const int WAVE_COUNT = 3;
static lv_obj_t *leftWaves[WAVE_COUNT];
static lv_obj_t *rightWaves[WAVE_COUNT];

static const int TUFT_COUNT = 4;    // touffes de laine : deux par mouton
static lv_obj_t *tufts[TUFT_COUNT];
static lv_obj_t *farmer;

// ---- Création ----------------------------------------------------------------

// Trait en arc de cercle autour de la bouche de Kevin.
static lv_obj_t *createWave(lv_obj_t *parent, int radius, int startAngle, int endAngle) {
  lv_obj_t *wave = lv_arc_create(parent);
  lv_obj_remove_style_all(wave);
  lv_obj_remove_flag(wave, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_set_size(wave, 2 * radius, 2 * radius);
  lv_obj_set_pos(wave, KEVIN_X - radius, MOUTH_Y - radius);
  lv_arc_set_bg_angles(wave, startAngle, endAngle);
  lv_obj_set_style_arc_width(wave, 6, 0);
  lv_obj_set_style_arc_color(wave, lv_color_hex(COLOR_CREAM), 0);
  setVisible(wave, false);
  return wave;
}

static void createEffects(lv_obj_t *parent) {
  for (int i = 0; i < WAVE_COUNT; i++) {
    const int radius = 70 + 22 * i;
    leftWaves[i] = createWave(parent, radius, 150, 210);
    rightWaves[i] = createWave(parent, radius, 330, 30);
  }
  for (lv_obj_t *&tuft : tufts) {
    tuft = createBox(parent, 0, 0, 16, 16, COLOR_CREAM, 2);
    lv_obj_set_style_radius(tuft, 8, 0);
    setVisible(tuft, false);
  }
}

// Fermier caché derrière la clôture : son cadre coupe tout ce qui passe dessous.
static void createFarmer(lv_obj_t *parent) {
  const int width = sprite("farmer_laugh")->header.w;
  lv_obj_t *frame = createBox(parent, FARMER_X, FENCE_Y - FARMER_HEAD, width, FARMER_HEAD, COLOR_BLACK, 0);
  lv_obj_set_style_bg_opa(frame, LV_OPA_TRANSP, 0);
  farmer = createSprite(frame, "farmer_laugh", 0, FARMER_HEAD);
}

static void createScene(lv_obj_t *parent) {
  createFarmer(parent);
  createKevin(parent, "shout", KEVIN_X, GROUND_Y);
  leftSheep = {true, START_GAP, START_GAP, START_GAP, createSprite(parent, "sheep_right_1", 0, 0),
               {sprite("sheep_right_1"), sprite("sheep_right_2")}, sprite("sheep_right_scared")};
  rightSheep = {false, START_GAP, START_GAP, START_GAP, createSprite(parent, "sheep_1", 0, 0),
                {sprite("sheep_1"), sprite("sheep_2")}, sprite("sheep_scared")};
  createEffects(parent);
}

// ---- Dessin ------------------------------------------------------------------

static void showShouts() {
  char text[32];
  snprintf(text, sizeof(text), "Câlins évités : %d", shouts);
  setTrialStatus(text);
}

static float easeOut(float progress) { return 1 - (1 - progress) * (1 - progress); }

// Avancement du recul, de 0 à 1.
static float scaredProgress() { return 1 - scaredMsLeft / (float)SCARED_MS; }

// Hauteur d'un saut : une cloche, nulle au début (0) et à la fin (1).
static int hopHeight(float progress, int top) { return 4 * top * progress * (1 - progress); }

static int sheepX(const Sheep &sheep) {
  const int distance = KEVIN_HALF_WIDTH + (int)sheep.gap;
  return sheep.isOnLeft ? KEVIN_X - distance - sheep.scaredFrame->header.w : KEVIN_X + distance;
}

static void drawSheep(const Sheep &sheep, uint32_t now) {
  const bool isScared = scaredMsLeft > 0;
  const uint32_t strideMs = &sheep == enragedSheep ? RAGE_STRIDE_MS : STRIDE_MS;
  const lv_image_dsc_t *image = isScared ? sheep.scaredFrame : sheep.walkFrames[now / strideMs % 2];
  const int hop = isScared ? hopHeight(scaredProgress(), SCARED_HOP_HEIGHT)
                           : hopHeight(now % strideMs / (float)strideMs, STRIDE_HEIGHT);

  if (lv_image_get_src(sheep.image) != image) lv_image_set_src(sheep.image, image);
  lv_obj_set_pos(sheep.image, sheepX(sheep), GROUND_Y - sheep.scaredFrame->header.h - hop);
}

// Les ondes du cri apparaissent une par une.
static void drawWaves() {
  for (int i = 0; i < WAVE_COUNT; i++) {
    const bool isVisible = scaredMsLeft > 0 && SCARED_MS - scaredMsLeft >= i * WAVE_STEP_MS;
    setVisible(leftWaves[i], isVisible);
    setVisible(rightWaves[i], isVisible);
  }
}

// Les touffes montent en s'écartant.
static void drawTufts() {
  const float progress = easeOut(scaredProgress());
  for (int i = 0; i < TUFT_COUNT; i++) {
    setVisible(tufts[i], scaredMsLeft > 0);
    if (scaredMsLeft == 0) continue;
    const Sheep &sheep = i < TUFT_COUNT / 2 ? leftSheep : rightSheep;
    const int center = sheepX(sheep) + sheep.scaredFrame->header.w / 2;
    const int direction = i % 2 ? 1 : -1;
    lv_obj_set_pos(tufts[i], center + direction * (12 + 28 * progress), GROUND_Y - 95 - 45 * progress);
  }
}

static void drawScene(uint32_t now) {
  drawSheep(leftSheep, now);
  drawSheep(rightSheep, now);
  drawWaves();
  drawTufts();
}

static void setFarmerY(void *object, int32_t y) { lv_obj_set_y((lv_obj_t *)object, y); }

// Le fermier passe la tête, rit, puis redescend, de temps en temps.
static void startFarmer() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, farmer);
  lv_anim_set_exec_cb(&anim, setFarmerY);
  lv_anim_set_values(&anim, FARMER_HEAD, 0);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_out);
  lv_anim_set_duration(&anim, 350);
  lv_anim_set_reverse_duration(&anim, 250);
  lv_anim_set_reverse_delay(&anim, 1200);
  lv_anim_set_delay(&anim, FARMER_DELAY_MS);
  lv_anim_set_repeat_delay(&anim, FARMER_DELAY_MS);
  lv_anim_set_repeat_count(&anim, LV_ANIM_REPEAT_INFINITE);
  lv_anim_start(&anim);
}

// ---- Déroulement -------------------------------------------------------------

static void showSheep(lv_obj_t *parent) {
  enragedSheep = nullptr;
  isLeftFaster = true;
  scaredMsLeft = 0;
  shouts = 0;
  showShouts();
  preloadSprites({"act_shout_2"});
  createScene(parent);
  drawScene(0);
}

static void startSheep(uint32_t now) {
  startMs = now;
  lastUpdateMs = now;
  const int32_t threshold =
      gestures::soundThreshold(roomNoise(), gestures::SHOUT_FACTOR_PCT, gestures::SHOUT_MARGIN).level;
  detector = gestures::ShoutDetector(threshold);
  startFarmer();
  Serial.printf("TRIAL_SHEEP threshold=%d\n", (int)threshold);
}

static void startRetreat(Sheep &sheep) {
  sheep.retreatFrom = sheep.gap;
  sheep.retreatTo = LV_MIN(sheep.gap + SHOUT_PUSH, MAX_GAP);
}

static void feedSheep(const gestures::ControllerSample &sample, uint32_t now) {
  if (!detector.update(sample, now)) return;
  shouts++;
  scaredMsLeft = SCARED_MS;
  startRetreat(leftSheep);
  startRetreat(rightSheep);
  isLeftFaster = !isLeftFaster;
  kevinActs(now);
  showShouts();
  showTrialMessage("BÊÊÊÊH !", COLOR_GREEN);
  Serial.printf("TRIAL_SHEEP shout gaps=%d,%d\n", (int)leftSheep.gap, (int)rightSheep.gap);
}

static void retreat(Sheep &sheep) {
  sheep.gap = sheep.retreatFrom + (sheep.retreatTo - sheep.retreatFrom) * easeOut(scaredProgress());
}

// Vitesse d'un mouton, qui augmente pendant toute l'épreuve.
static float sheepSpeed(const Sheep &sheep, uint32_t now) {
  const float progress = LV_MIN((now - startMs) / (float)TRIAL_MS, 1.0f);
  const float speed = SPEED_AT_START + (SPEED_AT_END - SPEED_AT_START) * progress;
  if (&sheep == enragedSheep) return speed * RAGE_SPEED_RATIO;
  return sheep.isOnLeft == isLeftFaster ? speed : speed * SLOW_SHEEP_RATIO;
}

static void moveSheep(uint32_t now) {
  const uint32_t stepMs = LV_MIN(now - lastUpdateMs, MAX_STEP_MS);
  lastUpdateMs = now;
  if (scaredMsLeft > 0) {
    scaredMsLeft -= LV_MIN(stepMs, scaredMsLeft);
    retreat(leftSheep);
    retreat(rightSheep);
    return;
  }
  leftSheep.gap -= sheepSpeed(leftSheep, now) * stepMs;
  rightSheep.gap -= sheepSpeed(rightSheep, now) * stepMs;
}

static void tint(const Sheep &sheep, lv_opa_t opacity) {
  lv_obj_set_style_image_recolor(sheep.image, lv_color_hex(COLOR_RED), 0);
  lv_obj_set_style_image_recolor_opa(sheep.image, opacity, 0);
}

// Le mouton le plus loin devient rouge et fonce pendant quelques secondes.
static void updateRage(uint32_t now) {
  const uint32_t elapsed = now - startMs;
  const bool isRageTime = elapsed >= RAGE_START_MS && elapsed < RAGE_START_MS + RAGE_MS;
  if (isRageTime && !enragedSheep) {
    enragedSheep = leftSheep.gap > rightSheep.gap ? &leftSheep : &rightSheep;
    tint(*enragedSheep, LV_OPA_50);
    showTrialMessage("MOUTON ENRAGÉ !", COLOR_RED);
  } else if (!isRageTime && enragedSheep) {
    tint(*enragedSheep, LV_OPA_TRANSP);
    enragedSheep = nullptr;
  }
}

static TrialStatus updateSheep(uint32_t now) {
  moveSheep(now);
  updateRage(now);
  drawScene(now);
  updateActors(now);
  if (leftSheep.gap > 0 && rightSheep.gap > 0) return TrialStatus::Playing;
  Serial.printf("TRIAL_SHEEP hug after %u ms\n", (unsigned)(now - startMs));
  return TrialStatus::Lost;
}

const Trial SHEEP_TRIAL = {
  .name = "sheep",
  .background = "sheep",
  .instructions = narration("Les moutons veulent un câlin.\nHURLE dans la banane pour les tenir à distance !"),
  .failure = dialogue(FARMER, "Je pars faire du goon dix minutes, et je te retrouve sous un mouton ?!"),
  .durationMs = TRIAL_MS,
  .timeoutWins = true,
  .show = showSheep,
  .start = startSheep,
  .feed = feedSheep,
  .update = updateSheep,
};
