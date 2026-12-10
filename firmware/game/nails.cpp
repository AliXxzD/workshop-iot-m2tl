// Épreuve du charpentier : enfoncer des clous d'un coup sec, curseur dans la zone verte.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 28000;
static const uint32_t MISS_PENALTY_MS = 2000;   // temps perdu à chaque coup raté
static const int NAIL_COUNT = 3;
static const int HITS_PER_NAIL = 3;
static const uint32_t CURSOR_PERIOD_MS[NAIL_COUNT] = {1550, 1350, 1150};   // aller-retour du curseur
static const int GREEN_WIDTH_PCT[NAIL_COUNT] = {25, 23, 21};               // part verte de la jauge
// Le dernier clou se tord : le vert change de place à chaque coup (milieu, en % de la jauge).
static const int BENT_GREEN_PCT[HITS_PER_NAIL] = {50, 28, 70};
static const uint32_t NAIL_DONE_MS = 800;   // pause avant le clou suivant
static const uint32_t NAIL_DROP_MS = 120;
static const uint32_t SPARK_MS = 350;

// ---- Placement (pixels) ------------------------------------------------------
static const int PLANK_Y = 300;         // la planche cache la pointe du clou
static const int GROUND_Y = 308;        // sol, sous les pieds
static const int KEVIN_X = 320;
static const int CARPENTER_X = 640;
static const int NAIL_X = 400;          // milieu du clou
static const int NAIL_Y = 240;          // tête du clou avant le premier coup
static const int NAIL_STEP = 18;        // enfoncement par coup
static const int BENT_ANGLE = 140;      // en dixièmes de degré
static const int GAUGE_Y = 408;
static const int GAUGE_W = 600;
static const int GAUGE_H = 40;
static const int CURSOR_W = 10;
static const int SPARK_COUNT = 5;
static const int SPARK_SIZE = 12;
static const int SPARK_DX[SPARK_COUNT] = {-90, -50, 0, 50, 90};     // trajet pendant SPARK_MS
static const int SPARK_DY[SPARK_COUNT] = {-60, -110, -130, -110, -60};
static const int SPARK_FALL = 120;

// ---- État --------------------------------------------------------------------
static uint32_t nailStart;       // départ du curseur pour le clou en cours
static int nailIndex;
static int hits;                 // coups réussis sur le clou en cours
static uint32_t lastHitTime;
static gestures::StrikeDetector detector;

static lv_obj_t *nail;
static lv_obj_t *greenZone;
static lv_obj_t *cursor;
static lv_obj_t *sparks[SPARK_COUNT];

static bool isNailDone() { return hits == HITS_PER_NAIL; }
static bool isLastNail() { return nailIndex + 1 == NAIL_COUNT; }

// ---- Jauge -------------------------------------------------------------------

static void createStrikeGauge(lv_obj_t *parent) {
  lv_obj_t *gauge = createGauge(parent, (800 - GAUGE_W) / 2, GAUGE_Y, GAUGE_W, GAUGE_H);
  greenZone = createBox(gauge, 0, 0, 0, GAUGE_H, COLOR_GREEN, 0);
  cursor = createBox(gauge, 0, 0, CURSOR_W, GAUGE_H, COLOR_RED, 2);
}

static int greenWidth() { return GAUGE_W * GREEN_WIDTH_PCT[nailIndex] / 100; }

// Milieu de la zone verte, de 0 à GAUGE_W.
static int greenCenter() {
  if (!isLastNail() || isNailDone()) return GAUGE_W / 2;
  return GAUGE_W * BENT_GREEN_PCT[hits] / 100;
}

static void placeGreenZone() {
  lv_obj_set_width(greenZone, greenWidth());
  lv_obj_set_x(greenZone, greenCenter() - greenWidth() / 2);
}

// Milieu du curseur, de 0 à GAUGE_W.
static int cursorPosition(uint32_t now) {
  const uint32_t period = CURSOR_PERIOD_MS[nailIndex];
  const uint32_t half = period / 2;
  const uint32_t elapsed = (now - nailStart) % period;
  const uint32_t fromLeft = elapsed < half ? elapsed : period - elapsed;
  return GAUGE_W * fromLeft / half;
}

static bool isCursorInGreen(uint32_t now) {
  return abs(cursorPosition(now) - greenCenter()) <= greenWidth() / 2;
}

// ---- Clou et étincelles ------------------------------------------------------

static int nailTop() { return NAIL_Y + hits * NAIL_STEP; }

static void moveNail(void *object, int32_t y) { lv_obj_set_y((lv_obj_t *)object, y); }

static void driveNail() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, nail);
  lv_anim_set_exec_cb(&anim, moveNail);
  lv_anim_set_values(&anim, nailTop() - NAIL_STEP, nailTop());
  lv_anim_set_path_cb(&anim, lv_anim_path_overshoot);
  lv_anim_set_duration(&anim, NAIL_DROP_MS);
  lv_anim_start(&anim);
}

// Penche le clou à partir de la planche.
static void bendNail() {
  lv_image_set_pivot(nail, sprite("nail")->header.w / 2, PLANK_Y - nailTop());
  lv_image_set_rotation(nail, BENT_ANGLE);
}

static void createSparks(lv_obj_t *parent) {
  for (lv_obj_t *&spark : sparks) {
    spark = createBox(parent, 0, 0, SPARK_SIZE, SPARK_SIZE, COLOR_YELLOW, 2);
    lv_obj_set_style_radius(spark, LV_RADIUS_CIRCLE, 0);
    setVisible(spark, false);
  }
}

// Place les étincelles sur leur arc ; percent va de 0 (le coup) à 100, où elles disparaissent.
static void moveSparks(void *, int32_t percent) {
  for (int i = 0; i < SPARK_COUNT; i++) {
    const int fall = SPARK_FALL * percent * percent / 10000;
    lv_obj_set_pos(sparks[i], NAIL_X + SPARK_DX[i] * percent / 100,
                   nailTop() - NAIL_STEP + SPARK_DY[i] * percent / 100 + fall);
    setVisible(sparks[i], percent < 100);
  }
}

static void throwSparks() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, sparks[0]);   // l'animation s'arrête si l'écran est vidé
  lv_anim_set_exec_cb(&anim, moveSparks);
  lv_anim_set_values(&anim, 0, 100);
  lv_anim_set_duration(&anim, SPARK_MS);
  lv_anim_start(&anim);
}

// ---- Épreuve -----------------------------------------------------------------

static void startNail(int index, uint32_t now) {
  nailIndex = index;
  nailStart = now;
  hits = 0;
  lv_obj_set_y(nail, NAIL_Y);
  placeGreenZone();
  char status[20];
  snprintf(status, sizeof(status), "Clou %d/%d", index + 1, NAIL_COUNT);
  setTrialStatus(status);
}

static void showNails(lv_obj_t *parent) {
  nail = createSprite(parent, "nail", NAIL_X - sprite("nail")->header.w / 2, NAIL_Y);
  createSprite(parent, "plank", 0, PLANK_Y);
  createGuardian(parent, "carpenter", CARPENTER_X, GROUND_Y);
  createKevin(parent, "hammer", KEVIN_X, GROUND_Y);
  createSparks(parent);
  createStrikeGauge(parent);
  startNail(0, millis());
}

static void startNails(uint32_t now) {
  detector = gestures::StrikeDetector();
  nailStart = now;
}

static void showHitMessage() {
  if (isNailDone()) {
    showTrialMessage("BIEN PLANTÉ !", COLOR_GREEN);
  } else if (isLastNail() && hits == 1) {
    bendNail();
    showTrialMessage("IL EST TORDU !", COLOR_RED);
  } else {
    showTrialMessage("PAN !", COLOR_GREEN);
  }
}

static void hitNail(uint32_t now) {
  Serial.println("STRIKE hit");
  hits++;
  lastHitTime = now;
  driveNail();
  throwSparks();
  placeGreenZone();
  showHitMessage();
  if (isNailDone()) guardianSuffers(now);
}

static void missNail(uint32_t now) {
  Serial.println("STRIKE miss");
  loseTrialTime(MISS_PENALTY_MS);
  showTrialMessage("RATÉ ! -2 s", COLOR_RED);
  guardianLaughs(now);
}

static void feedNails(const gestures::ControllerSample &sample, uint32_t now) {
  if (isNailDone() || !detector.update(sample, now)) return;
  kevinActs(now);
  if (isCursorInGreen(now)) hitNail(now);
  else missNail(now);
}

static TrialStatus updateNails(uint32_t now) {
  if (!isNailDone()) {
    lv_obj_set_x(cursor, cursorPosition(now) - CURSOR_W / 2);
    return TrialStatus::Playing;
  }
  if (isLastNail()) return TrialStatus::Won;
  if (now - lastHitTime >= NAIL_DONE_MS) startNail(nailIndex + 1, now);
  return TrialStatus::Playing;
}

const Trial NAILS_TRIAL = {
  .name = "nails",
  .background = "nails",
  .instructions = narration("Coup sec avec la banane quand le curseur est dans le vert.\n"
                            "3 coups par clou ! (clavier : Espace)"),
  .failure = dialogue(CARPENTER, "Trop mou, petit. Reviens quand tu seras dur."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showNails,
  .start = startNails,
  .feed = feedNails,
  .update = updateNails,
};
