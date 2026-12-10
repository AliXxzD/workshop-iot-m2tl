// Épreuve du charpentier : enfoncer des clous d'un coup sec, curseur dans la zone verte.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "effects.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 28000;
static const uint32_t MISS_PENALTY_MS = 2000;   // temps perdu à chaque coup raté
static const int NAIL_COUNT = 3;
static const int HITS_PER_NAIL = 3;
static const uint32_t CURSOR_PERIOD_MS[NAIL_COUNT] = {1550, 1350, 1150};   // aller-retour du curseur
static const int GREEN_WIDTH_PCT[NAIL_COUNT] = {32, 29, 26};               // part verte de la jauge
// Le dernier clou se tord : le vert change de place à chaque coup (milieu, en % de la jauge).
static const int BENT_GREEN_PCT[HITS_PER_NAIL] = {50, 28, 70};
static const int GREEN_TOLERANCE = 8;       // pixels acceptés de chaque côté du vert
static const uint32_t FREEZE_MS = 250;      // après un coup, le curseur s'arrête là où il est tombé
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
static const int GAUGE_Y = 408;
static const int GAUGE_W = 600;
static const int GAUGE_H = 40;
static const int CURSOR_W = 10;

static Burst sparks = {
  .count = 5, .x = NAIL_X, .y = NAIL_Y, .size = 12, .color = COLOR_YELLOW, .fall = 120,
  .path = {{-90, -60}, {-50, -110}, {0, -130}, {50, -110}, {90, -60}},
};

// ---- État --------------------------------------------------------------------
static uint32_t nailStart;       // départ du curseur pour le clou en cours
static uint32_t freezeEnd;       // le curseur est arrêté jusque-là
static int nailIndex;
static int hits;                 // coups réussis sur le clou en cours
static uint32_t lastHitTime;
static gestures::StrikeDetector detector;

static lv_obj_t *nail;
static lv_obj_t *greenZone;
static lv_obj_t *cursor;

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
  if (!isLastNail()) return GAUGE_W / 2;
  return GAUGE_W * BENT_GREEN_PCT[hits] / 100;
}

static void placeGreenZone() {
  lv_obj_set_width(greenZone, greenWidth());
  lv_obj_set_x(greenZone, greenCenter() - greenWidth() / 2);
}

static bool isFrozen(uint32_t time) { return (int32_t)(freezeEnd - time) > 0; }

// Milieu du curseur à cet instant, de 0 à GAUGE_W.
static int cursorPosition(uint32_t time) {
  if (isFrozen(time)) time = freezeEnd;
  const uint32_t period = CURSOR_PERIOD_MS[nailIndex];
  const uint32_t half = period / 2;
  const uint32_t elapsed = (time + period - nailStart) % period;   // time précède parfois nailStart
  const uint32_t fromLeft = elapsed < half ? elapsed : period - elapsed;
  return GAUGE_W * fromLeft / half;
}

static void placeCursor(uint32_t now) { lv_obj_set_x(cursor, cursorPosition(now) - CURSOR_W / 2); }

// Arrête le curseur à sa position de cet instant, un peu passé ; il repartira de là.
static void freezeCursor(uint32_t time, uint32_t now) {
  freezeEnd = now + FREEZE_MS;
  nailStart += freezeEnd - time;
  placeCursor(now);
}

static bool isInGreen(int position) {
  return abs(position - greenCenter()) <= greenWidth() / 2 + GREEN_TOLERANCE;
}

// ---- Clou et étincelles ------------------------------------------------------

static int nailTop() { return NAIL_Y + hits * NAIL_STEP; }

static void moveNail(void *object, int32_t y) { lv_obj_set_y((lv_obj_t *)object, y); }

// Le coup enfonce le clou et fait jaillir des étincelles de sa tête.
static void driveNail() {
  sparks.y = nailTop() - NAIL_STEP;
  throwBurst(sparks, SPARK_MS);
  animate(nail, moveNail, nailTop() - NAIL_STEP, nailTop(), NAIL_DROP_MS, lv_anim_path_overshoot);
}

// Donne au clou une image, dont le milieu est l'endroit où il entre dans la planche.
static void setNailImage(const char *name) {
  const lv_image_dsc_t *image = sprite(name);
  lv_image_set_src(nail, image);
  lv_obj_set_x(nail, NAIL_X - image->header.w / 2);
}

// ---- Épreuve -----------------------------------------------------------------

static void startNail(int index, uint32_t now) {
  nailIndex = index;
  nailStart = freezeEnd = now;
  hits = 0;
  lv_obj_set_y(nail, NAIL_Y);
  placeGreenZone();
  char status[20];
  snprintf(status, sizeof(status), "Clou %d/%d", index + 1, NAIL_COUNT);
  setTrialStatus(status);
}

static void showNails(lv_obj_t *parent) {
  preloadSprites({"nail_bent"});
  nail = lv_image_create(parent);
  setNailImage("nail");
  createSprite(parent, "plank", 0, PLANK_Y);
  createGuardian(parent, "carpenter", CARPENTER_X, GROUND_Y);
  createKevin(parent, "hammer", KEVIN_X, GROUND_Y);
  createBurst(parent, sparks);
  createStrikeGauge(parent);
  startNail(0, millis());
}

static void startNails(uint32_t now) {
  detector = gestures::StrikeDetector();
  nailStart = freezeEnd = now;
}

static void showHitMessage() {
  if (isNailDone()) {
    showTrialMessage("BIEN PLANTÉ !", COLOR_GREEN);
  } else if (isLastNail() && hits == 1) {
    setNailImage("nail_bent");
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
  const uint32_t strikeTime = now - INPUT_LATENCY_MS;
  const int position = cursorPosition(strikeTime);
  Serial.printf("STRIKE at %d, green center %d\n", position, greenCenter());
  freezeCursor(strikeTime, now);
  if (isInGreen(position)) hitNail(now);
  else missNail(now);
}

static TrialStatus updateNails(uint32_t now) {
  if (!isNailDone()) {
    placeCursor(now);
    if (!isFrozen(now)) placeGreenZone();   // le vert ne change de place qu'une fois le coup montré
    return TrialStatus::Playing;
  }
  if (isLastNail()) return TrialStatus::Won;
  if (now - lastHitTime >= NAIL_DONE_MS) startNail(nailIndex + 1, now);
  return TrialStatus::Playing;
}

const Trial NAILS_TRIAL = {
  .name = "nails",
  .background = "nails",
  .goal = "Enfonce 3 clous en 28 secondes.\nIl faut 3 coups par clou.",
  .gesture = "Un coup sec avec la banane quand le curseur rouge est dans le vert.",
  .hint = Hint::Strike,
  .warning = "Un coup raté coûte 2 secondes.\nTemps écoulé : 1 cœur perdu.",
  .failure = dialogue(CARPENTER, "Trop mou, petit. Reviens quand tu seras dur."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showNails,
  .start = startNails,
  .feed = feedNails,
  .update = updateNails,
};
