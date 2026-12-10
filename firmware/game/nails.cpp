// Épreuve du charpentier : enfoncer des clous d'un coup sec, curseur dans la zone verte.
#include "trial.h"

#include <Arduino.h>
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 24000;
static const uint32_t MISS_PENALTY_MS = 2000;   // temps perdu à chaque coup raté
static const int NAIL_COUNT = 3;
static const int HITS_PER_NAIL = 3;
static const uint32_t CURSOR_PERIOD_MS[NAIL_COUNT] = {1550, 1350, 1150};   // aller-retour du curseur
static const int GREEN_WIDTH_PCT[NAIL_COUNT] = {25, 23, 21};               // part verte de la jauge
static const uint32_t NAIL_DONE_MS = 800;   // pause avant le clou suivant
static const uint32_t MALLET_DOWN_MS = 80;
static const uint32_t MALLET_UP_MS = 200;

// ---- Placement (pixels) ------------------------------------------------------
static const int PLANK_Y = 300;         // la planche cache la pointe du clou
static const int NAIL_X = 400;          // milieu du clou
static const int NAIL_Y = 130;          // tête du clou avant le premier coup
static const int NAIL_STEP = 53;        // enfoncement par coup
static const int MALLET_HEAD_X = 33;    // milieu de la tête du maillet dans son image
static const int MALLET_REST_Y = 8;
static const int GAUGE_Y = 408;
static const int GAUGE_W = 600;
static const int GAUGE_H = 40;
static const int CURSOR_W = 10;

// ---- État --------------------------------------------------------------------
static uint32_t nailStart;       // départ du curseur pour le clou en cours
static int nailIndex;
static int hits;                 // coups réussis sur le clou en cours
static uint32_t lastHitTime;
static gestures::StrikeDetector detector;

static lv_obj_t *nail;
static lv_obj_t *mallet;
static lv_obj_t *greenZone;
static lv_obj_t *cursor;

static bool isNailDone() { return hits == HITS_PER_NAIL; }

// ---- Jauge -------------------------------------------------------------------

static void createStrikeGauge(lv_obj_t *parent) {
  lv_obj_t *gauge = createGauge(parent, (800 - GAUGE_W) / 2, GAUGE_Y, GAUGE_W, GAUGE_H);
  greenZone = createBox(gauge, 0, 0, 0, GAUGE_H, COLOR_GREEN, 0);
  cursor = createBox(gauge, 0, 0, CURSOR_W, GAUGE_H, COLOR_RED, 2);
}

static int greenWidth() { return GAUGE_W * GREEN_WIDTH_PCT[nailIndex] / 100; }

// Milieu du curseur, de 0 à GAUGE_W.
static int cursorPosition(uint32_t now) {
  const uint32_t period = CURSOR_PERIOD_MS[nailIndex];
  const uint32_t half = period / 2;
  const uint32_t elapsed = (now - nailStart) % period;
  const uint32_t fromLeft = elapsed < half ? elapsed : period - elapsed;
  return GAUGE_W * fromLeft / half;
}

static bool isCursorInGreen(uint32_t now) {
  return abs(cursorPosition(now) - GAUGE_W / 2) <= greenWidth() / 2;
}

// ---- Maillet -----------------------------------------------------------------

// Déplace le maillet, qui pousse le clou devant lui.
static void moveMallet(void *, int32_t y) {
  lv_obj_set_y(mallet, y);
  const int malletBottom = y + sprite("mallet")->header.h;
  if (malletBottom > lv_obj_get_y_aligned(nail)) lv_obj_set_y(nail, malletBottom);
}

static void swingMallet() {
  const int nailTop = NAIL_Y + hits * NAIL_STEP;   // où le coup amène la tête du clou
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, mallet);
  lv_anim_set_exec_cb(&anim, moveMallet);
  lv_anim_set_values(&anim, MALLET_REST_Y, nailTop - sprite("mallet")->header.h);
  lv_anim_set_duration(&anim, MALLET_DOWN_MS);
  lv_anim_set_reverse_duration(&anim, MALLET_UP_MS);
  lv_anim_start(&anim);
}

// ---- Épreuve -----------------------------------------------------------------

static void startNail(int index, uint32_t now) {
  nailIndex = index;
  nailStart = now;
  hits = 0;
  lv_obj_set_y(nail, NAIL_Y);
  lv_obj_set_width(greenZone, greenWidth());
  lv_obj_set_x(greenZone, (GAUGE_W - greenWidth()) / 2);
  char status[20];
  snprintf(status, sizeof(status), "Clou %d/%d", index + 1, NAIL_COUNT);
  setTrialStatus(status);
}

static void showNails(lv_obj_t *parent) {
  nail = createSprite(parent, "nail", NAIL_X - sprite("nail")->header.w / 2, NAIL_Y);
  createSprite(parent, "plank", 0, PLANK_Y);
  mallet = createSprite(parent, "mallet", NAIL_X - MALLET_HEAD_X, MALLET_REST_Y);
  createStrikeGauge(parent);
  startNail(0, millis());
}

static void startNails(uint32_t now) {
  detector = gestures::StrikeDetector();
  nailStart = now;
}

static void hitNail(uint32_t now) {
  Serial.println("STRIKE hit");
  hits++;
  lastHitTime = now;
  swingMallet();
  showTrialMessage(isNailDone() ? "BIEN PLANTÉ !" : "PAN !", COLOR_GREEN);
}

static void feedNails(const gestures::ControllerSample &sample, uint32_t now) {
  if (isNailDone() || !detector.update(sample, now)) return;
  if (isCursorInGreen(now)) {
    hitNail(now);
  } else {
    Serial.println("STRIKE miss");
    loseTrialTime(MISS_PENALTY_MS);
    showTrialMessage("RATÉ ! -2 s", COLOR_RED);
  }
}

static TrialStatus updateNails(uint32_t now) {
  if (!isNailDone()) {
    lv_obj_set_x(cursor, cursorPosition(now) - CURSOR_W / 2);
    return TrialStatus::Playing;
  }
  if (nailIndex + 1 == NAIL_COUNT) return TrialStatus::Won;
  if (now - lastHitTime >= NAIL_DONE_MS) startNail(nailIndex + 1, now);
  return TrialStatus::Playing;
}

const Trial NAILS_TRIAL = {
  .name = "nails",
  .background = "nails",
  .instructions = narration("Coup sec avec la gourde quand le curseur est dans le vert.\n"
                            "3 coups par clou ! (clavier : Espace)"),
  .failure = dialogue(CARPENTER, "Trop mou, petit. Reviens quand tu seras dur."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showNails,
  .start = startNails,
  .feed = feedNails,
  .update = updateNails,
};
