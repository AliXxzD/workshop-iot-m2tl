#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "blow_calibration.h"
#include "guide.h"
#include "hud.h"
#include "trial_runner.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t NOISE_MAX_MS = 2500;         // mesure du bruit ; sans contrôleur, on n'attend pas plus
static const int COUNTDOWN_FROM = 3;
static const uint32_t COUNTDOWN_STEP_MS = 1000;
static const uint32_t COUNT_GOON_MS = 600;         // « GOON ! » au début du jeu
static const uint32_t WON_PAUSE_MS = 800;          // laisse voir le résultat

// ---- État --------------------------------------------------------------------
enum class Phase { Guide, Calibration, Countdown, Playing, Won, Failed };

static const Trial *trial;
static Phase phase;
static uint32_t phaseStart;
static bool startRequested;   // Start appuyé pendant la fiche
static int shownDigit;        // décompte
static uint32_t shownSeconds;

static lv_obj_t *scene;       // objets de l'épreuve
static lv_obj_t *overlay;     // fiche et réplique d'échec
static lv_obj_t *banner;      // statut, vies et temps : cachés par la fiche et la réplique
static lv_obj_t *statusBox;
static lv_obj_t *statusLabel;
static lv_obj_t *timeFill;
static lv_obj_t *timeLabel;
static lv_obj_t *count;       // 3, 2, 1, GOON !

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

// ---- Services des épreuves ---------------------------------------------------

void setTrialStatus(const char *text) {
  lv_label_set_text(statusLabel, text);
  lv_obj_remove_flag(statusBox, LV_OBJ_FLAG_HIDDEN);
}

void loseTrialTime(uint32_t ms) { phaseStart -= ms; }   // comme si le jeu avait commencé plus tôt

lv_obj_t *createSprite(lv_obj_t *parent, const char *name, int x, int y) {
  lv_obj_t *image = lv_image_create(parent);
  lv_image_set_src(image, sprite(name));
  lv_obj_set_pos(image, x, y);
  return image;
}

// ---- Dessin ------------------------------------------------------------------

// La barre de temps se vide, verte puis orange puis rouge.
static void showTimeLeft(uint32_t leftMs) {
  const int percent = 100 * leftMs / trial->durationMs;
  lv_obj_set_width(timeFill, lv_pct(percent));

  const uint32_t seconds = (leftMs + 999) / 1000;
  if (seconds == shownSeconds) return;
  shownSeconds = seconds;
  lv_label_set_text_fmt(timeLabel, "%u s", (unsigned)seconds);
  const uint32_t color = percent > 50 ? COLOR_GREEN : percent > 25 ? COLOR_ORANGE : COLOR_RED;
  lv_obj_set_style_bg_color(timeFill, lv_color_hex(color), 0);
}

static void createTimeBar(lv_obj_t *parent) {
  lv_obj_t *bar = createPanel(parent, 454, 8, 252, 36);
  timeFill = createGaugeFill(bar, COLOR_GREEN);
  lv_obj_set_style_radius(timeFill, 9, 0);
  timeLabel = createLabel(bar, "", FONT_TEXT, COLOR_BLACK);
  shownSeconds = 0;
  showTimeLeft(trial->durationMs);
}

static void createBanner(lv_obj_t *parent, int lives, const char *guardian, bool isDrunk) {
  banner = createLayer(parent);
  createAvatars(banner, guardian, isDrunk);
  createHearts(banner, 96, 10, lives);
  statusBox = createPanel(banner, 200, 8, 246, 36);
  statusLabel = createLabel(statusBox, "", FONT_TEXT, COLOR_BLACK);
  setVisible(statusBox, false);
  if (trial->durationMs > 0) createTimeBar(banner);
  createReminder(banner, trial->hint);
}

// ---- Décompte ----------------------------------------------------------------

static void createCount(lv_obj_t *parent) {
  preloadSprites({"count_3", "count_2", "count_1", "count_goon"});
  count = createSprite(parent, "count_3", 0, 0);
  lv_obj_center(count);
  setVisible(count, false);
}

// Grand chiffre ou mot au milieu de l'écran, qui tombe avec un rebond.
static void showCount(const char *spriteName) {
  lv_image_set_src(count, sprite(spriteName));
  setVisible(count, true);
  dropIn(count, 160);
}

// ---- Fiche « Comment jouer » -------------------------------------------------

void showTrial(lv_obj_t *parent, const Trial &newTrial, int lives, const char *guardian, bool isDrunk) {
  trial = &newTrial;
  startRequested = false;
  startNoiseMeasure();

  lv_obj_clean(parent);
  scene = createLayer(parent);
  createBanner(parent, lives, guardian, isDrunk);
  createMessage(parent);
  createCount(parent);
  overlay = createLayer(parent);
  trial->show(scene);
  setVisible(banner, false);
  showGuide(overlay, trial->goal, trial->gesture, trial->hint, trial->warning);
  enterPhase(Phase::Guide, millis());
}

static bool usesMicrophone() { return trial == &BALLOON_TRIAL || trial == &BOSS_TRIAL; }

static void startCalibration(uint32_t now) {
  lv_obj_clean(overlay);   // retire la fiche
  showCalibration(overlay, now);
  enterPhase(Phase::Calibration, now);
}

static void startCountdown(uint32_t now) {
  lv_obj_clean(overlay);   // retire la fiche, ou l'étalonnage
  setVisible(banner, true);
  shownDigit = 0;
  enterPhase(Phase::Countdown, now);
}

// Le micro de l'épreuve a besoin du bruit de la salle, mesuré pendant la fiche.
static bool isWaitingForNoise(uint32_t now) {
  return usesMicrophone() && !isNoiseMeasured() && now - phaseStart < NOISE_MAX_MS;
}

static void updateGuide(bool startPressed, uint32_t now) {
  startRequested |= startPressed;
  if (!startRequested) return;
  if (usesMicrophone() && needsCalibration()) startCalibration(now);   // il mesure lui-même le bruit
  else if (!isWaitingForNoise(now)) startCountdown(now);
}

// ---- Jeu ---------------------------------------------------------------------

static void startPlaying(uint32_t now) {
  Serial.printf("TRIAL %s start, souffle %d\n", trial->name, (int)blowThreshold());
  showCount("count_goon");
  trial->start(now);
  noteGesture(now);
  enterPhase(Phase::Playing, now);
}

static void updateCountdown(uint32_t now) {
  const int digit = COUNTDOWN_FROM - (int)((now - phaseStart) / COUNTDOWN_STEP_MS);
  if (digit <= 0) {
    startPlaying(now);
    return;
  }
  if (digit == shownDigit) return;
  shownDigit = digit;
  char spriteName[24];
  snprintf(spriteName, sizeof(spriteName), "count_%d", digit);
  showCount(spriteName);
}

static void win(uint32_t now) {
  Serial.printf("TRIAL %s win\n", trial->name);
  guardianSuffers(now);
  enterPhase(Phase::Won, now);
}

static void lose(uint32_t now) {
  Serial.printf("TRIAL %s lose\n", trial->name);
  guardianLaughs(now);
  hideMessage();
  setVisible(banner, false);
  showLine(overlay, trial->failure);
  enterPhase(Phase::Failed, now);
}

static bool isTimeUp(uint32_t now) {
  return trial->durationMs > 0 && now - phaseStart >= trial->durationMs;
}

static void updateTimer(uint32_t now) {
  if (trial->durationMs == 0) return;
  showTimeLeft(trial->durationMs - LV_MIN(now - phaseStart, trial->durationMs));
  if (!isTimeUp(now)) return;
  if (trial->timeoutWins) win(now);
  else lose(now);
}

static void updatePlaying(uint32_t now) {
  updateMessage(now);
  if (trial != &BOSS_TRIAL) updateReminder(now);   // le boss montre lui-même ses gestes
  if (now - phaseStart >= COUNT_GOON_MS) setVisible(count, false);
  switch (trial->update(now)) {
    case TrialStatus::Playing: updateTimer(now); break;
    case TrialStatus::Winning: break;
    case TrialStatus::Won:     win(now); break;
    case TrialStatus::Lost:    lose(now); break;
  }
}

bool isTrialPlaying() { return phase == Phase::Playing; }

void feedTrial(const gestures::ControllerSample &sample, uint32_t now) {
  if (phase == Phase::Guide) measureNoise(sample);
  if (phase == Phase::Calibration) feedCalibration(sample);
  if (phase == Phase::Playing && !isTimeUp(now)) trial->feed(sample, now);
}

TrialEvent updateTrial(bool startPressed, uint32_t now) {
  updateActors(now);
  switch (phase) {
    case Phase::Guide:
      updateGuide(startPressed, now);
      return TrialEvent::None;
    case Phase::Calibration:
      if (updateCalibration(now)) startCountdown(now);
      return TrialEvent::None;
    case Phase::Countdown:
      updateCountdown(now);
      return TrialEvent::None;
    case Phase::Playing:
      updatePlaying(now);
      return TrialEvent::None;
    case Phase::Won:
      return now - phaseStart >= WON_PAUSE_MS ? TrialEvent::Won : TrialEvent::None;
    case Phase::Failed:
      return startPressed ? TrialEvent::Lost : TrialEvent::None;
  }
  return TrialEvent::None;
}
