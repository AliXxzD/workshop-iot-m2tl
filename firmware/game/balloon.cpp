// Épreuve du clown : souffler pour gonfler le ballon, et le garder dans le vert sans l'éclater.
#include "trial.h"

#include <Arduino.h>
#include <algorithm>
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 30000;
static const float RISE_PER_S = 25;           // pression gagnée en soufflant, en % par seconde
static const float FALL_PER_S = 18;           // pression perdue sinon
static const int GREEN_LOW = 70;              // zone verte, en % de pression
static const int GREEN_HIGH = 85;
static const uint32_t GREEN_GOAL_MS = 2000;   // temps cumulé dans le vert pour gagner
static const uint32_t POP_MS = 700;
static const uint32_t TWIST_MS = 1000;        // le clown tord le ballon
static const uint32_t SWORD_MS = 1200;        // le sabre est montré
static const uint32_t BOUNCE_MS = 600;
static const uint32_t CHRONO_MARGIN_MS = 300; // victoire donnée avant que le chrono coupe la fin
static const uint32_t WOBBLE_MS = 50;

// ---- Placement (pixels) ------------------------------------------------------
static const int BALLOON_CENTER_X = 400;
static const int BALLOON_Y = 165;             // ballon dégonflé
static const int BALLOON_LIFT = 40;           // montée du ballon à 100 %
static const int CLOWN_X = 392;
static const int CLOWN_Y = 240;
static const int POP_Y = 150;
static const int SWORD_Y = 160;
static const int SWORD_DROP = 60;             // hauteur de chute du sabre
static const int TWIST_SHAKE = 6;
static const int GAUGE_X = 640;
static const int GAUGE_Y = 100;
static const int GAUGE_W = 48;
static const int GAUGE_FILL_W = 24;
static const int GAUGE_H = 300;

static const uint32_t BALLOON_COLOR = 0xFF3478;
static const char *const BALLOON_IMAGES[] = {"balloon_1", "balloon_2", "balloon_3"};
static constexpr Speaker CLOWN_SPEAKER = {"Clown", 0xB0402E};

// ---- État --------------------------------------------------------------------
enum class Phase { Blowing, Popped, Twisting, Sword };
enum class Zone { Low, Green, High };

static Phase phase;
static uint32_t phaseStart;
static uint32_t trialStart;
static uint32_t lastUpdate;
static float pressure;         // de 0 à 100
static uint32_t greenMs;       // temps cumulé dans le vert
static Zone zone;
static int shownImage;         // indice dans BALLOON_IMAGES
static int shownProgress;      // avancement affiché, en %
static gestures::BlowDetector detector(0);

static lv_obj_t *balloon;
static lv_obj_t *popped;
static lv_obj_t *sword;
static lv_obj_t *gaugeFill;

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

// ---- Dessin ------------------------------------------------------------------

// Abscisse d'un sprite centré sur le ballon.
static int centeredX(const char *name) { return BALLOON_CENTER_X - sprite(name)->header.w / 2; }

static void createGauge(lv_obj_t *parent) {
  const int border = 4;
  lv_obj_t *gauge = createBox(parent, GAUGE_X, GAUGE_Y, GAUGE_W + 2 * border, GAUGE_H + 2 * border,
                              COLOR_CREAM, border);
  createBox(gauge, 0, GAUGE_H * (100 - GREEN_HIGH) / 100, GAUGE_W,
            GAUGE_H * (GREEN_HIGH - GREEN_LOW) / 100, COLOR_GREEN, 0);
  gaugeFill = createBox(gauge, 0, 0, GAUGE_FILL_W, 0, BALLOON_COLOR, 0);
  lv_obj_align(gaugeFill, LV_ALIGN_BOTTOM_MID, 0, 0);
}

static void showBalloon(lv_obj_t *parent) {
  createSprite(parent, "clown", CLOWN_X, CLOWN_Y);
  shownImage = 0;
  balloon = createSprite(parent, BALLOON_IMAGES[0], centeredX(BALLOON_IMAGES[0]), BALLOON_Y);
  popped = createSprite(parent, "balloon_pop", centeredX("balloon_pop"), POP_Y);
  sword = createSprite(parent, "balloon_sword", centeredX("balloon_sword"), SWORD_Y);
  lv_obj_add_flag(popped, LV_OBJ_FLAG_HIDDEN);
  lv_obj_add_flag(sword, LV_OBJ_FLAG_HIDDEN);
  createGauge(parent);
}

// Lève le ballon selon la pression et le fait trembler de shake pixels.
static void moveBalloon(uint32_t now, int shake) {
  const int offset = (now / WOBBLE_MS) % 2 == 0 ? shake : -shake;
  const int lift = pressure * BALLOON_LIFT / 100;
  lv_obj_set_pos(balloon, centeredX(BALLOON_IMAGES[0]) + offset, BALLOON_Y - lift);
}

// Plus la pression monte, plus le ballon est épais, haut et tremblant.
static void drawPressure(uint32_t now) {
  const int image = pressure < GREEN_LOW / 2 ? 0 : pressure < GREEN_LOW ? 1 : 2;
  if (image != shownImage) {
    shownImage = image;
    lv_image_set_src(balloon, sprite(BALLOON_IMAGES[image]));
  }
  moveBalloon(now, (int)pressure / 30);
  lv_obj_set_height(gaugeFill, (int)(pressure * GAUGE_H / 100));
}

// Affiche l'avancement par pas de 10 %.
static void showProgress() {
  const int progress = std::min(greenMs, GREEN_GOAL_MS) * 10 / GREEN_GOAL_MS * 10;
  if (progress == shownProgress) return;
  shownProgress = progress;
  char text[24];
  snprintf(text, sizeof(text), "Dans le vert : %d %%", progress);
  setTrialStatus(text);
}

static void moveSword(void *image, int32_t y) { lv_obj_set_y(static_cast<lv_obj_t *>(image), y); }

static void bounceSword() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, sword);
  lv_anim_set_exec_cb(&anim, moveSword);
  lv_anim_set_values(&anim, SWORD_Y - SWORD_DROP, SWORD_Y);
  lv_anim_set_duration(&anim, BOUNCE_MS);
  lv_anim_set_path_cb(&anim, lv_anim_path_bounce);
  lv_anim_start(&anim);
}

// ---- Déroulement -------------------------------------------------------------

// Reprend avec un ballon dégonflé.
static void startBlowing(uint32_t now) {
  pressure = 0;
  greenMs = 0;
  zone = Zone::Low;
  shownProgress = -1;
  lastUpdate = now;
  lv_obj_add_flag(popped, LV_OBJ_FLAG_HIDDEN);
  lv_obj_remove_flag(balloon, LV_OBJ_FLAG_HIDDEN);
  showProgress();
  enterPhase(Phase::Blowing, now);
}

static void startBalloon(uint32_t now) {
  const gestures::SoundThreshold threshold =
      gestures::soundThreshold(roomNoise(), gestures::BLOW_FACTOR_PCT, gestures::BLOW_MARGIN);
  Serial.printf("TRIAL_BALLOON threshold %d%s\n", (int)threshold.level, threshold.tooNoisy ? " too noisy" : "");
  detector = gestures::BlowDetector(threshold.level);
  trialStart = now;
  startBlowing(now);
}

static void feedBalloon(const gestures::ControllerSample &sample, uint32_t now) { detector.update(sample, now); }

static Zone zoneOf(float value) {
  if (value < GREEN_LOW) return Zone::Low;
  return value <= GREEN_HIGH ? Zone::Green : Zone::High;
}

// Petit mot à chaque changement de zone.
static void updateZone() {
  const Zone previous = zone;
  zone = zoneOf(pressure);
  if (zone == previous) return;
  if (zone == Zone::Green) showTrialMessage("TIENS BON !", COLOR_GREEN);
  if (zone == Zone::High) showTrialMessage("DOUCEMENT !", COLOR_RED);
  if (zone == Zone::Low) showTrialMessage("ÇA RAMOLLIT...", COLOR_RED);
}

static void popBalloon(uint32_t now) {
  Serial.println("TRIAL_BALLOON pop");
  showTrialMessage("PAF !", COLOR_RED);
  lv_obj_set_height(gaugeFill, 0);
  lv_obj_add_flag(balloon, LV_OBJ_FLAG_HIDDEN);
  lv_obj_remove_flag(popped, LV_OBJ_FLAG_HIDDEN);
  enterPhase(Phase::Popped, now);
}

static void startTwisting(uint32_t now) {
  Serial.println("TRIAL_BALLOON inflated");
  showTrialMessage("COUIC COUIC", COLOR_BLACK);
  enterPhase(Phase::Twisting, now);
}

static void showSword(uint32_t now) {
  showTrialMessage("EN GARDE !", COLOR_GREEN);
  lv_obj_add_flag(balloon, LV_OBJ_FLAG_HIDDEN);
  lv_obj_remove_flag(sword, LV_OBJ_FLAG_HIDDEN);
  bounceSword();
  enterPhase(Phase::Sword, now);
}

static void updateBlowing(uint32_t now) {
  const uint32_t elapsed = now - lastUpdate;
  lastUpdate = now;
  const float change = (detector.blowing() ? RISE_PER_S : -FALL_PER_S) * elapsed / 1000;
  pressure = std::max(0.0f, pressure + change);
  if (pressure > 100) {
    popBalloon(now);
    return;
  }
  drawPressure(now);
  updateZone();
  if (zone != Zone::Green) return;
  greenMs += elapsed;
  showProgress();
  if (greenMs >= GREEN_GOAL_MS) startTwisting(now);
}

static TrialStatus updateBalloon(uint32_t now) {
  const uint32_t elapsed = now - phaseStart;
  switch (phase) {
    case Phase::Blowing:
      updateBlowing(now);
      break;
    case Phase::Popped:
      if (elapsed >= POP_MS) startBlowing(now);
      break;
    case Phase::Twisting:
      moveBalloon(now, TWIST_SHAKE);
      if (elapsed >= TWIST_MS) showSword(now);
      break;
    case Phase::Sword:
      if (elapsed >= SWORD_MS) return TrialStatus::Won;
      break;
  }
  const bool isSculpting = phase == Phase::Twisting || phase == Phase::Sword;
  const bool timeIsNearlyUp = now - trialStart + CHRONO_MARGIN_MS >= TRIAL_MS;
  return isSculpting && timeIsNearlyUp ? TrialStatus::Won : TrialStatus::Playing;
}

const Trial BALLOON_TRIAL = {
  .name = "BALLOON",
  .background = "clown",
  .instructions = narration("Souffle dans la gourde pour gonfler le ballon.\n"
                            "Reste dans le vert... ne pars pas trop tôt ! (clavier : C)"),
  .failure = dialogue(CLOWN_SPEAKER, "Laisse... Avec moi, ça finit toujours par retomber."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showBalloon,
  .start = startBalloon,
  .feed = feedBalloon,
  .update = updateBalloon,
};
