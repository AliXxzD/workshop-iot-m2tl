// Épreuve 2 du génie : agiter le joystick pour arroser sa fleur de saké.
#include <Arduino.h>
#include "trial.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 20000;
static const float WATER_NEEDED = 32;   // allers-retours du joystick pour faire éclore la fleur
static const float MIN_SPEED = 1.5;     // allers-retours par seconde : en dessous, la gourde ne verse pas
static const float MAX_SPEED = 3;       // au-dessus, elle ne verse pas plus vite
static const float DRY_PER_S = 1;       // allers-retours perdus par seconde sans verser

static const uint32_t SLOW_MESSAGE_GAP_MS = 1500;
static const int BLOOM_BOUNCES = 2;     // rebonds de la fleur éclose
static const uint32_t BLOOM_STEP_MS = 200;   // durée d'une montée ou d'une descente
static const uint32_t BLOOM_MS = 2 * BLOOM_BOUNCES * BLOOM_STEP_MS;

// ---- Placement (pixels) ------------------------------------------------------
static const int FLOWER_X = 328;
static const int POT_BOTTOM_Y = 432;
static const int BLOOM_JUMP = 24;
static const int SAKE_X = 424;          // le filet de saké tombe dans le pot
static const int SAKE_Y = 165;
static const int SAKE_SHAKE = 4;        // décalage de la gourde à chaque changement de sens
static const int GAUGE_W = 400;
static const int GAUGE_H = 28;
static const int GAUGE_Y = 440;

static constexpr Speaker FLOWER_GENIE = {"Génie", 0x7A4FB0};

// ---- État --------------------------------------------------------------------
static uint32_t lastUpdate;
static uint32_t lastSlowMessage;
static uint32_t bloomStart;
static bool blooming;
static bool pouring;
static bool budOpened;      // moitié de l'arrosage atteinte : image flower_2
static float water;         // saké versé, de 0 à WATER_NEEDED
static int shakeSide;       // -1 ou 1 : côté du prochain décalage de la gourde
static gestures::AgitationDetector detector;

static lv_obj_t *flower;
static lv_obj_t *sake;
static lv_obj_t *gaugeFill;
static int shownFill;       // largeur affichée de la jauge

// ---- Dessin ------------------------------------------------------------------

static int flowerY() { return POT_BOTTOM_Y - sprite("flower_1")->header.h; }

static void show(lv_obj_t *parent) {
  water = 0;
  shownFill = 0;
  pouring = false;
  budOpened = false;
  blooming = false;
  flower = createSprite(parent, "flower_1", FLOWER_X, flowerY());
  sake = createSprite(parent, "sake_pour", SAKE_X, SAKE_Y);
  lv_obj_add_flag(sake, LV_OBJ_FLAG_HIDDEN);
  const int border = 4;
  lv_obj_t *gauge = createBox(parent, (800 - GAUGE_W) / 2 - border, GAUGE_Y, GAUGE_W + 2 * border,
                              GAUGE_H + 2 * border, COLOR_CREAM, border);
  gaugeFill = createBox(gauge, 0, 0, shownFill, GAUGE_H, COLOR_GREEN, 0);
}

static void setPouring(bool enabled) {
  if (enabled == pouring) return;
  pouring = enabled;
  if (pouring) lv_obj_remove_flag(sake, LV_OBJ_FLAG_HIDDEN);
  else lv_obj_add_flag(sake, LV_OBJ_FLAG_HIDDEN);
}

static void showWater() {
  const int fill = GAUGE_W * water / WATER_NEEDED;
  if (fill == shownFill) return;
  shownFill = fill;
  lv_obj_set_width(gaugeFill, fill);
}

// La fleur monte en bouton à la moitié de l'arrosage, et se recroqueville si elle sèche.
static void updateBud() {
  const bool opened = water >= WATER_NEEDED / 2;
  if (opened == budOpened) return;
  budOpened = opened;
  lv_image_set_src(flower, sprite(opened ? "flower_2" : "flower_1"));
  if (!opened) return;
  Serial.println("TRIAL_FLOWER half");
  showTrialMessage("ELLE SE DRESSE !", COLOR_GREEN);
}

static void moveFlower(void *object, int32_t y) { lv_obj_set_y((lv_obj_t *)object, y); }

static void bounceFlower() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, flower);
  lv_anim_set_exec_cb(&anim, moveFlower);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_out);
  lv_anim_set_values(&anim, flowerY(), flowerY() - BLOOM_JUMP);
  lv_anim_set_duration(&anim, BLOOM_STEP_MS);
  lv_anim_set_reverse_duration(&anim, BLOOM_STEP_MS);
  lv_anim_set_repeat_count(&anim, BLOOM_BOUNCES);
  lv_anim_start(&anim);
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t now) {
  detector = gestures::AgitationDetector();
  lastUpdate = now;
  lastSlowMessage = now;
  shakeSide = 1;
  setTrialStatus("Arrosage au saké");
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  const bool changedSide = detector.update(sample, now);
  if (!changedSide || blooming) return;
  if (pouring) {
    lv_obj_set_x(sake, SAKE_X + shakeSide * SAKE_SHAKE);
    shakeSide = -shakeSide;
  } else if (now - lastSlowMessage >= SLOW_MESSAGE_GAP_MS) {
    lastSlowMessage = now;
    showTrialMessage("PLUS VITE !", COLOR_RED);
  }
}

static void startBlooming(uint32_t now) {
  Serial.println("TRIAL_FLOWER bloom");
  blooming = true;
  bloomStart = now;
  setPouring(false);
  lv_image_set_src(flower, sprite("flower_3"));
  showTrialMessage("ELLE EST ÉPANOUIE !", COLOR_GREEN);
  bounceFlower();
}

static void updateWater(uint32_t elapsedMs, uint32_t now) {
  const float speed = detector.strokesPerSecond(now);
  setPouring(speed >= MIN_SPEED);
  const float change = pouring ? min(speed, MAX_SPEED) : -DRY_PER_S;
  water = constrain(water + change * elapsedMs / 1000, 0.0f, WATER_NEEDED);
  showWater();
  if (water >= WATER_NEEDED) startBlooming(now);
  else updateBud();
}

static TrialStatus update(uint32_t now) {
  const uint32_t elapsedMs = now - lastUpdate;
  lastUpdate = now;
  if (blooming) return now - bloomStart >= BLOOM_MS ? TrialStatus::Won : TrialStatus::Playing;
  updateWater(elapsedMs, now);
  return TrialStatus::Playing;
}

const Trial FLOWER_TRIAL = {
  .name = "FLOWER",
  .background = "flower",
  .instructions = narration("Arrose ma fleur de saké :\nagite le joystick le plus vite possible !"),
  .failure = dialogue(FLOWER_GENIE, "Trois mille ans de sécheresse, et tu t'essouffles avant la fin. Typique."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
