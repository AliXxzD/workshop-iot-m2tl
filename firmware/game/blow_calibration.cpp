#include "blow_calibration.h"

#include <Arduino.h>
#include "trial.h"   // sprite(), createSprite()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t SILENCE_MS = 2000;
static const uint32_t BLOW_MS = 2500;
static const int MAX_RETRIES = 2;          // ensuite, on joue quand même, avec un seuil bas
static const float LEVEL_DROP = 0.9f;      // le niveau affiché monte d'un coup et redescend doucement

// ---- Placement (pixels) ------------------------------------------------------
static const int GAUGE_X = 420;
static const int GAUGE_Y = 150;
static const int GAUGE_W = 70;
static const int GAUGE_H = 270;
static const int HEAD_X = 510;             // tête de Kevin, à côté de la jauge

// ---- État --------------------------------------------------------------------
enum class Step { Silence, Blow };

static bool isPlayerMeasured;
static int32_t playerGap;   // écart entre le joueur et le bruit, 0 s'il n'est pas assez fort
static gestures::NoiseMeter noise;
static gestures::VoiceMeter voice;

static Step step;
static uint32_t stepStart;
static int retries;
static float shownLevel;    // niveau affiché, de 0 à SOUND_MAX

static lv_obj_t *title;
static lv_obj_t *hint;
static lv_obj_t *gaugeFill;
static lv_obj_t *head;

// ---- Résultat ----------------------------------------------------------------

void forgetPlayer() {
  isPlayerMeasured = false;
  playerGap = 0;
}

bool needsCalibration() { return !isPlayerMeasured; }

int32_t blowThreshold() { return gestures::soundThreshold(noise.level(), playerGap); }

// ---- Bruit de la salle -------------------------------------------------------

void startNoiseMeasure() { noise = gestures::NoiseMeter(); }
void measureNoise(const gestures::ControllerSample &sample) { noise.update(sample); }
bool isNoiseMeasured() { return noise.done(); }

// ---- Dessin ------------------------------------------------------------------

static void drawLevel() {
  const int percent = LV_MIN((int)(100 * shownLevel / gestures::SOUND_MAX), 100);
  lv_obj_set_height(gaugeFill, lv_pct(percent));
  lv_obj_set_y(head, GAUGE_Y + GAUGE_H * (100 - percent) / 100 - sprite("kevin_face")->header.h / 2);
}

static void showOrder(const char *order, const char *advice) {
  lv_label_set_text(title, order);
  lv_label_set_text(hint, advice);
  dropIn(title, 40);
}

static void createPanelContent(lv_obj_t *parent) {
  createPanel(parent, 120, 40, 560, 410);
  title = createLabel(parent, "", FONT_TITLE, COLOR_RED);
  lv_obj_align(title, LV_ALIGN_TOP_MID, 0, 56);
  hint = createLabel(parent, "", FONT_BOLD, COLOR_BLACK);
  lv_obj_align(hint, LV_ALIGN_CENTER, -130, 50);
  gaugeFill = createGaugeFill(createGauge(parent, GAUGE_X, GAUGE_Y, GAUGE_W, GAUGE_H), COLOR_ORANGE);
  head = createSprite(parent, "kevin_face", HEAD_X, 0);
}

// ---- Déroulement -------------------------------------------------------------

static void startBlow(const char *order, const char *advice, uint32_t now) {
  voice = gestures::VoiceMeter();
  showOrder(order, advice);
  step = Step::Blow;
  stepStart = now;
}

void showCalibration(lv_obj_t *parent, uint32_t now) {
  retries = 0;
  shownLevel = 0;
  startNoiseMeasure();
  createPanelContent(parent);
  showOrder("CHUUUT...", "La banane\nécoute la salle.");
  drawLevel();
  step = Step::Silence;
  stepStart = now;
}

void feedCalibration(const gestures::ControllerSample &sample) {
  if (step == Step::Silence) noise.update(sample);
  else voice.update(sample);
  shownLevel = LV_MAX((float)sample.sound, shownLevel * LEVEL_DROP);
}

// Retient la force du joueur ; trop faible, il recommence.
static bool finishBlow(uint32_t now) {
  const int32_t gap = voice.level() - noise.level();
  Serial.printf("CALIBRATION noise=%d voice=%d\n", (int)noise.level(), (int)voice.level());
  const bool isLoudEnough = gap >= gestures::VOICE_MIN_GAP;
  if (!isLoudEnough && retries < MAX_RETRIES) {
    retries++;
    startBlow("PLUS FORT !", "La banane\nn'a rien senti.", now);
    return false;
  }
  isPlayerMeasured = true;
  playerGap = isLoudEnough ? gap : 0;
  return true;
}

bool updateCalibration(uint32_t now) {
  drawLevel();
  const uint32_t elapsed = now - stepStart;
  if (step == Step::Silence && elapsed >= SILENCE_MS) startBlow("SOUFFLE À FOND !", "Dans la banane,\nsans mollir !", now);
  else if (step == Step::Blow && elapsed >= BLOW_MS) return finishBlow(now);
  return false;
}
