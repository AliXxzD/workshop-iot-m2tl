// Épreuve du fermier, 1re partie : crier pour tenir deux moutons à distance pendant 20 s.
#include "trial.h"

#include <Arduino.h>
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 20000;
static const float SPEED_AT_START = 0.045f;   // pixels par ms
static const float SPEED_AT_END = 0.115f;
static const float SLOW_SHEEP_RATIO = 0.6f;   // l'autre mouton est plus lent ; ils échangent à chaque cri
static const float START_GAP = 220;           // pixels entre un mouton et Kevin
static const float MAX_GAP = 250;             // au-delà, le mouton sortirait de l'écran
static const float SHOUT_PUSH = 95;           // recul des moutons par cri
static const uint32_t SCARED_MS = 400;        // durée du recul
static const int HOP_HEIGHT = 24;             // hauteur du bond en arrière

static const uint32_t MAX_STEP_MS = 50;       // après une pause, les moutons ne font pas de bond
static const uint32_t WALK_FRAME_MS = 200;

// ---- Placement (pixels) ------------------------------------------------------
static const int GROUND_Y = 384;   // sol, sous les pieds
static const int KEVIN_X = 400;    // milieu de Kevin

// ---- État --------------------------------------------------------------------
struct Sheep {
  bool isOnLeft;
  float gap;   // pixels entre le mouton et Kevin
  lv_obj_t *image;
  const lv_image_dsc_t *walkFrames[2];
  const lv_image_dsc_t *scaredFrame;
};

static Sheep leftSheep;
static Sheep rightSheep;
static bool isLeftFaster;
static uint32_t scaredMsLeft;   // reste du recul en cours ; 0 = les moutons avancent
static uint32_t startMs;
static uint32_t lastUpdateMs;
static int shouts;
static gestures::ShoutDetector detector(gestures::SOUND_THRESHOLD_MAX);

static lv_obj_t *kevin;
static const lv_image_dsc_t *kevinLeft;
static const lv_image_dsc_t *kevinRight;

// ---- Dessin ------------------------------------------------------------------

static void setImage(lv_obj_t *object, const lv_image_dsc_t *image) {
  if (lv_image_get_src(object) != image) lv_image_set_src(object, image);
}

static void showShouts() {
  char text[32];
  snprintf(text, sizeof(text), "Câlins évités : %d", shouts);
  setTrialStatus(text);
}

// Hauteur du saut pendant le recul : une cloche, nulle au début et à la fin.
static int hopOffset() {
  return 4 * HOP_HEIGHT * scaredMsLeft * (SCARED_MS - scaredMsLeft) / (SCARED_MS * SCARED_MS);
}

static void drawSheep(const Sheep &sheep, uint32_t now) {
  const bool isScared = scaredMsLeft > 0;
  setImage(sheep.image, isScared ? sheep.scaredFrame : sheep.walkFrames[now / WALK_FRAME_MS % 2]);

  const int kevinHalfWidth = kevinLeft->header.w / 2;
  const int distance = kevinHalfWidth + (int)sheep.gap;
  const int x = sheep.isOnLeft ? KEVIN_X - distance - sheep.scaredFrame->header.w : KEVIN_X + distance;
  lv_obj_set_pos(sheep.image, x, GROUND_Y - sheep.scaredFrame->header.h - hopOffset());
}

// Kevin regarde le mouton le plus proche.
static void drawScene(uint32_t now) {
  drawSheep(leftSheep, now);
  drawSheep(rightSheep, now);
  setImage(kevin, leftSheep.gap < rightSheep.gap ? kevinLeft : kevinRight);
}

static void createScene(lv_obj_t *parent) {
  kevinLeft = sprite("kevin_left_idle");
  kevinRight = sprite("kevin_right_idle");
  kevin = createSprite(parent, "kevin_right_idle", KEVIN_X - kevinRight->header.w / 2,
                       GROUND_Y - kevinRight->header.h);
  leftSheep = {true, START_GAP, createSprite(parent, "sheep_right_1", 0, 0),
               {sprite("sheep_right_1"), sprite("sheep_right_2")}, sprite("sheep_right_scared")};
  rightSheep = {false, START_GAP, createSprite(parent, "sheep_1", 0, 0),
                {sprite("sheep_1"), sprite("sheep_2")}, sprite("sheep_scared")};
}

// ---- Déroulement -------------------------------------------------------------

static void showSheep(lv_obj_t *parent) {
  isLeftFaster = true;
  scaredMsLeft = 0;
  shouts = 0;
  showShouts();
  createScene(parent);
  drawScene(0);
}

static void startSheep(uint32_t now) {
  startMs = now;
  lastUpdateMs = now;
  const int32_t threshold =
      gestures::soundThreshold(roomNoise(), gestures::SHOUT_FACTOR_PCT, gestures::SHOUT_MARGIN).level;
  detector = gestures::ShoutDetector(threshold);
  Serial.printf("TRIAL_SHEEP threshold=%d\n", (int)threshold);
}

static void feedSheep(const gestures::ControllerSample &sample, uint32_t now) {
  if (!detector.update(sample, now)) return;
  shouts++;
  scaredMsLeft = SCARED_MS;
  isLeftFaster = !isLeftFaster;
  showShouts();
  showTrialMessage("BÊÊÊÊH !", COLOR_GREEN);
  Serial.printf("TRIAL_SHEEP shout gaps=%d,%d\n", (int)leftSheep.gap, (int)rightSheep.gap);
}

// Vitesse du mouton le plus rapide, qui augmente pendant toute l'épreuve.
static float currentSpeed(uint32_t now) {
  const float progress = LV_MIN((now - startMs) / (float)TRIAL_MS, 1.0f);
  return SPEED_AT_START + (SPEED_AT_END - SPEED_AT_START) * progress;
}

static void retreat(Sheep &sheep, uint32_t stepMs) {
  sheep.gap = LV_MIN(sheep.gap + SHOUT_PUSH * stepMs / SCARED_MS, MAX_GAP);
}

static void moveSheep(uint32_t now) {
  const uint32_t stepMs = LV_MIN(now - lastUpdateMs, MAX_STEP_MS);
  lastUpdateMs = now;
  if (scaredMsLeft > 0) {
    retreat(leftSheep, stepMs);
    retreat(rightSheep, stepMs);
    scaredMsLeft -= LV_MIN(stepMs, scaredMsLeft);
    return;
  }
  const float fastStep = currentSpeed(now) * stepMs;
  const float slowStep = fastStep * SLOW_SHEEP_RATIO;
  leftSheep.gap -= isLeftFaster ? fastStep : slowStep;
  rightSheep.gap -= isLeftFaster ? slowStep : fastStep;
}

static TrialStatus updateSheep(uint32_t now) {
  moveSheep(now);
  drawScene(now);
  if (leftSheep.gap > 0 && rightSheep.gap > 0) return TrialStatus::Playing;
  Serial.printf("TRIAL_SHEEP hug after %u ms\n", (unsigned)(now - startMs));
  return TrialStatus::Lost;
}

const Trial SHEEP_TRIAL = {
  .name = "sheep",
  .background = "sheep",
  .instructions = narration("Les moutons veulent un câlin.\nHURLE dans la gourde pour les tenir à distance !"),
  .failure = dialogue(FARMER, "Je pars faire du goon dix minutes, et je te retrouve sous un mouton ?!"),
  .durationMs = TRIAL_MS,
  .timeoutWins = true,
  .show = showSheep,
  .start = startSheep,
  .feed = feedSheep,
  .update = updateSheep,
};
