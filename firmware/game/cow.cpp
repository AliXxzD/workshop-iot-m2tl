// Épreuve du fermier, 2e partie : traire la vache au joystick, de haut en bas et en rythme.
#include "trial.h"

#include <Arduino.h>
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
// Le rythme et sa tolérance sont dans gestures.h (MILK_TARGET_PERIOD_MS, MILK_TOLERANCE_PCT).
static const uint32_t TRIAL_MS = 24000;
static const int MILK_GOAL = 18;           // bons coups pour gagner
static const uint32_t ANGRY_MS = 600;      // durée de la ruade
static const uint32_t SQUIRT_MS = 180;     // durée du filet de lait

// ---- Placement (pixels) ------------------------------------------------------
static const int COW_X = 190;
static const int COW_Y = 122;
static const int BUCKET_X = 399;    // seau et lait sous le pis
static const int BUCKET_Y = 315;
static const int SQUIRT_X = 449;
static const int SQUIRT_Y = 344;
static const int BAR_Y = 150;       // jauge de lait à gauche, repère du rythme à droite
static const int BAR_H = 260;
static const int GUIDE_X = 650;     // milieu du rail
static const int RAIL_W = 12;
static const int KNOB_SIZE = 52;    // boule qui imite le joystick

static const int BUCKET_COUNT = 3;
static const char *const BUCKETS[BUCKET_COUNT] = {"bucket_1", "bucket_2", "bucket_3"};

// ---- État --------------------------------------------------------------------
static int milk;            // bons coups
static bool isAngry;
static bool isSquirting;
static uint32_t angryStart;
static uint32_t squirtStart;
static uint32_t rhythmStart;
static gestures::MilkingDetector detector;

static lv_obj_t *cow;
static lv_obj_t *bucket;
static lv_obj_t *squirt;
static lv_obj_t *gaugeFill;
static lv_obj_t *knob;

// ---- Dessin ------------------------------------------------------------------

static void setImage(lv_obj_t *object, const char *name) {
  const lv_image_dsc_t *image = sprite(name);
  if (lv_image_get_src(object) != image) lv_image_set_src(object, image);
}

static void showMilk() {
  char text[16];
  snprintf(text, sizeof(text), "Lait %d/%d", milk, MILK_GOAL);
  setTrialStatus(text);

  lv_obj_set_height(gaugeFill, lv_pct(100 * milk / MILK_GOAL));
  setImage(bucket, BUCKETS[milk * BUCKET_COUNT / (MILK_GOAL + 1)]);
}

static void createMilkGauge(lv_obj_t *parent) {
  lv_obj_t *gauge = createGauge(parent, 134, BAR_Y + 4, 36, BAR_H - 8);
  lv_obj_set_style_bg_color(gauge, lv_color_hex(COLOR_BLACK), 0);   // le lait se voit mieux
  gaugeFill = createGaugeFill(gauge, COLOR_CREAM);
}

static void createGuide(lv_obj_t *parent) {
  createBox(parent, GUIDE_X - RAIL_W / 2, BAR_Y, RAIL_W, BAR_H, COLOR_BLACK, 0);
  knob = createBox(parent, GUIDE_X - KNOB_SIZE / 2, BAR_Y, KNOB_SIZE, KNOB_SIZE, COLOR_RED, 4);
  lv_obj_set_style_radius(knob, KNOB_SIZE / 2, 0);
}

static void showCow(lv_obj_t *parent) {
  isAngry = false;
  isSquirting = false;
  preloadSprites({"cow_angry", "bucket_2", "bucket_3"});
  cow = createSprite(parent, "cow_calm", COW_X, COW_Y);
  bucket = createSprite(parent, BUCKETS[0], BUCKET_X, BUCKET_Y);
  squirt = createBox(parent, SQUIRT_X, SQUIRT_Y, 10, 40, COLOR_WHITE, 2);
  lv_obj_add_flag(squirt, LV_OBJ_FLAG_HIDDEN);
  createMilkGauge(parent);
  createGuide(parent);
  milk = 0;
  showMilk();
}

// La boule descend puis remonte, une fois par période du rythme ; elle part du haut.
static void moveKnob(uint32_t now) {
  const uint32_t half = gestures::MILK_TARGET_PERIOD_MS / 2;
  const uint32_t elapsed = (now - rhythmStart) % gestures::MILK_TARGET_PERIOD_MS;
  const uint32_t fromTop = elapsed < half ? elapsed : gestures::MILK_TARGET_PERIOD_MS - elapsed;
  lv_obj_set_y(knob, BAR_Y + (BAR_H - KNOB_SIZE) * fromTop / half);
}

// ---- Déroulement -------------------------------------------------------------

static void startCow(uint32_t now) {
  detector = gestures::MilkingDetector();
  rhythmStart = now;
}

static void fillBucket(uint32_t now) {
  milk++;
  isSquirting = true;
  squirtStart = now;
  lv_obj_remove_flag(squirt, LV_OBJ_FLAG_HIDDEN);
  showMilk();
}

static void angerCow(uint32_t now) {
  if (milk > 0) milk--;
  isAngry = true;
  angryStart = now;
  setImage(cow, "cow_angry");
  showMilk();
  showTrialMessage("DOUCEMENT !", COLOR_RED);
}

static void feedCow(const gestures::ControllerSample &sample, uint32_t now) {
  switch (detector.update(sample, now)) {
    case gestures::Beat::None:
      return;
    case gestures::Beat::OnBeat:
      fillBucket(now);
      break;
    case gestures::Beat::TooFast:
      angerCow(now);
      break;
    case gestures::Beat::TooSlow:
      showTrialMessage("PLUS VITE !", COLOR_RED);
      break;
  }
  Serial.printf("TRIAL_COW stroke milk=%d\n", milk);
}

static void endEffects(uint32_t now) {
  if (isSquirting && now - squirtStart >= SQUIRT_MS) {
    isSquirting = false;
    lv_obj_add_flag(squirt, LV_OBJ_FLAG_HIDDEN);
  }
  if (isAngry && now - angryStart >= ANGRY_MS) {
    isAngry = false;
    setImage(cow, "cow_calm");
  }
}

static TrialStatus updateCow(uint32_t now) {
  moveKnob(now);
  endEffects(now);
  return milk >= MILK_GOAL ? TrialStatus::Won : TrialStatus::Playing;
}

const Trial COW_TRIAL = {
  .name = "cow",
  .background = "cow",
  .instructions = narration("Trais la vache : joystick en haut, en bas, en suivant le rythme !"),
  .failure = dialogue(FARMER, "Tout ça pour trois gouttes ? C'est le poignet, petit. Tout est dans le poignet."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showCow,
  .start = startCow,
  .feed = feedCow,
  .update = updateCow,
};
