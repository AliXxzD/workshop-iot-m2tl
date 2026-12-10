#include "nails.h"

#include <Arduino.h>
#include "dialogue.h"
#include "sprites.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const int NAIL_COUNT = 3;
static const int HITS_PER_NAIL = 3;
static const uint32_t TRIAL_MS = 30000;
static const uint32_t CURSOR_PERIOD_MS[NAIL_COUNT] = {1600, 1400, 1200};   // aller-retour du curseur
static const int GREEN_WIDTH_PCT[NAIL_COUNT] = {25, 21, 17};               // part verte de la jauge

static const int COUNTDOWN_FROM = 3;
static const uint32_t COUNTDOWN_STEP_MS = 1000;
static const uint32_t NAIL_DONE_MS = 800;   // pause après un clou enfoncé
static const uint32_t FEEDBACK_MS = 700;    // durée des petits mots
static const uint32_t MALLET_DOWN_MS = 80;
static const uint32_t MALLET_UP_MS = 200;

// ---- Placement (pixels) ------------------------------------------------------
static const int PLANK_Y = 300;         // la planche cache la pointe du clou
static const int NAIL_X = 400;          // milieu du clou
static const int NAIL_Y = 130;          // tête du clou avant le premier coup
static const int NAIL_STEP = 53;        // enfoncement par coup
static const int MALLET_HEAD_X = 33;    // milieu de la tête du maillet dans son image
static const int MALLET_REST_Y = 8;
static const int GAUGE_W = 600;
static const int GAUGE_H = 40;
static const int CURSOR_W = 10;

static const Line INSTRUCTIONS = narration(
    "Coup sec avec la gourde quand le curseur est dans le vert.\n3 coups par clou ! (clavier : Espace)");
static const Line FAILURE = dialogue(CARPENTER, "Trop mou, petit. Reviens quand tu seras dur.");

// ---- État --------------------------------------------------------------------
enum class Phase { Instructions, Countdown, Playing, NailDone, Failed };

static Phase phase;
static uint32_t phaseStart;
static uint32_t trialStart;
static uint32_t nailStart;       // départ du curseur pour le clou en cours
static int nailIndex;
static int hits;                 // coups réussis sur le clou en cours
static int lives;
static uint32_t messageStart;
static uint32_t shownSeconds;
static gestures::StrikeDetector detector;

static lv_obj_t *root;
static lv_obj_t *nail;
static lv_obj_t *mallet;
static lv_obj_t *greenZone;
static lv_obj_t *cursor;
static lv_obj_t *statusLabel;
static lv_obj_t *timeLabel;
static lv_obj_t *messageBox;
static lv_obj_t *messageLabel;

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

// ---- Dessin ------------------------------------------------------------------

static lv_obj_t *createSprite(const lv_image_dsc_t *image, int x, int y) {
  lv_obj_t *sprite = lv_image_create(root);
  lv_image_set_src(sprite, image);
  lv_obj_set_pos(sprite, x, y);
  return sprite;
}

static void createGauge() {
  const int border = 4;
  lv_obj_t *gauge = createBox(root, (800 - GAUGE_W) / 2 - border, 404, GAUGE_W + 2 * border,
                              GAUGE_H + 2 * border, COLOR_CREAM, border);
  greenZone = createBox(gauge, 0, 0, 0, GAUGE_H, COLOR_GREEN, 0);
  cursor = createBox(gauge, 0, 0, CURSOR_W, GAUGE_H, COLOR_RED, 2);
}

static void createScene() {
  lv_obj_clean(root);
  nail = createSprite(&sprite_nail, NAIL_X - sprite_nail.header.w / 2, NAIL_Y);
  createSprite(&sprite_plank, 0, PLANK_Y);
  mallet = createSprite(&sprite_mallet, NAIL_X - MALLET_HEAD_X, MALLET_REST_Y);
  createGauge();

  statusLabel = createLabel(createBox(root, 12, 12, 250, 40, COLOR_CREAM, 3), "", FONT_TEXT, COLOR_BLACK);
  timeLabel = createLabel(createBox(root, 640, 12, 148, 40, COLOR_CREAM, 3), "", FONT_TEXT, COLOR_BLACK);

  messageBox = createBox(root, 30, 150, 280, 60, COLOR_CREAM, 3);
  messageLabel = createLabel(messageBox, "", FONT_BOLD, COLOR_BLACK);
  lv_obj_add_flag(messageBox, LV_OBJ_FLAG_HIDDEN);
}

static void showMessage(const char *text, uint32_t color) {
  lv_label_set_text(messageLabel, text);
  lv_obj_set_style_text_color(messageLabel, lv_color_hex(color), 0);
  lv_obj_remove_flag(messageBox, LV_OBJ_FLAG_HIDDEN);
}

static void showSecondsLeft(uint32_t seconds) {
  shownSeconds = seconds;
  lv_label_set_text_fmt(timeLabel, "Temps : %u", (unsigned)seconds);
}

// Haut de la tête du clou après un nombre de coups réussis.
static int nailY(int hitCount) { return NAIL_Y + hitCount * NAIL_STEP; }

// Déplace le maillet, qui pousse le clou devant lui.
static void moveMallet(void *, int32_t y) {
  lv_obj_set_y(mallet, y);
  const int malletBottom = y + sprite_mallet.header.h;
  if (malletBottom > lv_obj_get_y_aligned(nail)) lv_obj_set_y(nail, malletBottom);
}

static void swingMallet() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, mallet);
  lv_anim_set_exec_cb(&anim, moveMallet);
  lv_anim_set_values(&anim, MALLET_REST_Y, nailY(hits) - sprite_mallet.header.h);
  lv_anim_set_duration(&anim, MALLET_DOWN_MS);
  lv_anim_set_reverse_duration(&anim, MALLET_UP_MS);
  lv_anim_start(&anim);
}

// ---- Jauge -------------------------------------------------------------------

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

// ---- Déroulement -------------------------------------------------------------

static void startNail(int index, uint32_t now) {
  nailIndex = index;
  nailStart = now;
  hits = 0;
  lv_obj_set_y(nail, NAIL_Y);
  lv_obj_set_width(greenZone, greenWidth());
  lv_obj_set_x(greenZone, (GAUGE_W - greenWidth()) / 2);
  lv_label_set_text_fmt(statusLabel, "Clou %d/%d    Vies : %d", index + 1, NAIL_COUNT, lives);
}

void showNails(lv_obj_t *parent, int livesLeft) {
  root = parent;
  lives = livesLeft;
  createScene();
  startNail(0, millis());
  showSecondsLeft(TRIAL_MS / 1000);
  showLine(root, INSTRUCTIONS);
  enterPhase(Phase::Instructions, millis());
}

static void startCountdown(uint32_t now) {
  createScene();   // retire la consigne
  startNail(0, now);
  showSecondsLeft(TRIAL_MS / 1000);
  enterPhase(Phase::Countdown, now);
}

static void startPlaying(uint32_t now) {
  lv_obj_add_flag(messageBox, LV_OBJ_FLAG_HIDDEN);
  detector = gestures::StrikeDetector();
  trialStart = now;
  nailStart = now;
  enterPhase(Phase::Playing, now);
}

static void updateCountdown(uint32_t now) {
  const int remaining = COUNTDOWN_FROM - (int)((now - phaseStart) / COUNTDOWN_STEP_MS);
  if (remaining <= 0) {
    startPlaying(now);
    return;
  }
  char digit[12];
  snprintf(digit, sizeof(digit), "%d", remaining);
  showMessage(digit, COLOR_RED);
}

static void hitNail(uint32_t now) {
  Serial.println("STRIKE hit");
  hits++;
  swingMallet();
  if (hits < HITS_PER_NAIL) {
    showMessage("PAN !", COLOR_GREEN);
    return;
  }
  showMessage("BIEN PLANTÉ !", COLOR_GREEN);
  enterPhase(Phase::NailDone, now);
}

void feedNails(const gestures::ControllerSample &sample, uint32_t now) {
  if (phase != Phase::Playing || now - trialStart >= TRIAL_MS) return;
  if (!detector.update(sample, now)) return;
  messageStart = now;
  if (isCursorInGreen(now)) {
    hitNail(now);
  } else {
    Serial.println("STRIKE miss");
    showMessage("RATÉ !", COLOR_RED);
  }
}

static void updatePlaying(uint32_t now) {
  lv_obj_set_x(cursor, cursorPosition(now) - CURSOR_W / 2);
  if (now - messageStart >= FEEDBACK_MS) lv_obj_add_flag(messageBox, LV_OBJ_FLAG_HIDDEN);

  const uint32_t elapsed = now - trialStart;
  if (elapsed < TRIAL_MS) {
    const uint32_t seconds = (TRIAL_MS - elapsed + 999) / 1000;
    if (seconds != shownSeconds) showSecondsLeft(seconds);
    return;
  }
  Serial.println("TRIAL lose");
  showSecondsLeft(0);
  lv_obj_add_flag(messageBox, LV_OBJ_FLAG_HIDDEN);
  showLine(root, FAILURE);
  enterPhase(Phase::Failed, now);
}

static NailsEvent updateNailDone(uint32_t now) {
  if (now - phaseStart < NAIL_DONE_MS) return NailsEvent::None;
  if (nailIndex + 1 == NAIL_COUNT) {
    Serial.println("TRIAL win");
    return NailsEvent::Won;
  }
  startNail(nailIndex + 1, now);
  enterPhase(Phase::Playing, now);
  return NailsEvent::None;
}

NailsEvent updateNails(bool startPressed, uint32_t now) {
  switch (phase) {
    case Phase::Instructions:
      if (startPressed) startCountdown(now);
      return NailsEvent::None;
    case Phase::Countdown:
      updateCountdown(now);
      return NailsEvent::None;
    case Phase::Playing:
      updatePlaying(now);
      return NailsEvent::None;
    case Phase::NailDone:
      return updateNailDone(now);
    case Phase::Failed:
      return startPressed ? NailsEvent::Lost : NailsEvent::None;
  }
  return NailsEvent::None;
}
