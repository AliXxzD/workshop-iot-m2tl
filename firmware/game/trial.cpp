#include "trial.h"

#include <Arduino.h>
#include "trial_runner.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t CALIBRATION_MAX_MS = 1500;   // sans contrôleur, on n'attend pas plus
static const int COUNTDOWN_FROM = 3;
static const uint32_t COUNTDOWN_STEP_MS = 1000;
static const uint32_t MESSAGE_MS = 1000;
static const uint32_t WON_PAUSE_MS = 800;          // laisse voir le résultat

// ---- État --------------------------------------------------------------------
enum class Phase { Instructions, Countdown, Playing, Won, Failed };

static const Trial *trial;
static Phase phase;
static uint32_t phaseStart;
static bool startRequested;   // Start appuyé pendant la consigne
static gestures::NoiseCalibration calibration;
static int shownDigit;        // décompte
static uint32_t shownSeconds;
static uint32_t messageStart;

static lv_obj_t *scene;       // objets de l'épreuve
static lv_obj_t *overlay;     // consigne et réplique d'échec
static lv_obj_t *banner;      // statut, vies et temps : cachés par la consigne et la réplique
static lv_obj_t *statusBox;
static lv_obj_t *statusLabel;
static lv_obj_t *timeLabel;
static lv_obj_t *messageBox;
static lv_obj_t *messageLabel;

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

// ---- Services des épreuves ---------------------------------------------------

void setTrialStatus(const char *text) {
  lv_label_set_text(statusLabel, text);
  lv_obj_remove_flag(statusBox, LV_OBJ_FLAG_HIDDEN);
}

void showTrialMessage(const char *text, uint32_t color) {
  lv_label_set_text(messageLabel, text);
  lv_obj_set_style_text_color(messageLabel, lv_color_hex(color), 0);
  lv_obj_remove_flag(messageBox, LV_OBJ_FLAG_HIDDEN);
  messageStart = millis();
}

void loseTrialTime(uint32_t ms) { phaseStart -= ms; }   // comme si le jeu avait commencé plus tôt

int32_t roomNoise() { return calibration.baseline(); }   // 0 si aucun échantillon n'est arrivé

lv_obj_t *createSprite(lv_obj_t *parent, const char *name, int x, int y) {
  lv_obj_t *image = lv_image_create(parent);
  lv_image_set_src(image, sprite(name));
  lv_obj_set_pos(image, x, y);
  return image;
}

// ---- Dessin ------------------------------------------------------------------

// Calque invisible de la taille de l'écran.
static lv_obj_t *createLayer(lv_obj_t *parent) {
  lv_obj_t *layer = createBox(parent, 0, 0, 800, 480, COLOR_BLACK, 0);
  lv_obj_set_style_bg_opa(layer, LV_OPA_TRANSP, 0);
  return layer;
}

static void showSecondsLeft(uint32_t seconds) {
  shownSeconds = seconds;
  lv_label_set_text_fmt(timeLabel, "Temps : %u", (unsigned)seconds);
}

static void createBanner(lv_obj_t *parent, int lives) {
  banner = createLayer(parent);
  statusBox = createBox(banner, 12, 12, 360, 40, COLOR_CREAM, 3);
  statusLabel = createLabel(statusBox, "", FONT_TEXT, COLOR_BLACK);
  lv_obj_add_flag(statusBox, LV_OBJ_FLAG_HIDDEN);

  lv_obj_t *livesLabel =
      createLabel(createBox(banner, 500, 12, 128, 40, COLOR_CREAM, 3), "", FONT_TEXT, COLOR_BLACK);
  lv_label_set_text_fmt(livesLabel, "Vies : %d", lives);

  lv_obj_t *timeBox = createBox(banner, 640, 12, 148, 40, COLOR_CREAM, 3);
  timeLabel = createLabel(timeBox, "", FONT_TEXT, COLOR_BLACK);
  showSecondsLeft(trial->durationMs / 1000);
  if (trial->durationMs == 0) lv_obj_add_flag(timeBox, LV_OBJ_FLAG_HIDDEN);
}

static void createMessage(lv_obj_t *parent) {
  messageBox = createBox(parent, 0, 0, LV_SIZE_CONTENT, 60, COLOR_CREAM, 3);
  lv_obj_set_style_pad_hor(messageBox, 24, 0);
  lv_obj_align(messageBox, LV_ALIGN_TOP_MID, 0, 70);
  messageLabel = createLabel(messageBox, "", FONT_BOLD, COLOR_BLACK);
  lv_obj_add_flag(messageBox, LV_OBJ_FLAG_HIDDEN);
}

static void hideMessage() { setVisible(messageBox, false); }

// ---- Consigne ----------------------------------------------------------------

// Affiche un texte à la place du bandeau.
static void showOverlayLine(const Line &line) {
  lv_obj_add_flag(banner, LV_OBJ_FLAG_HIDDEN);
  showLine(overlay, line);
}

void showTrial(lv_obj_t *parent, const Trial &newTrial, int lives) {
  trial = &newTrial;
  startRequested = false;
  calibration = gestures::NoiseCalibration();

  lv_obj_clean(parent);
  scene = createLayer(parent);
  createBanner(parent, lives);
  createMessage(parent);
  overlay = createLayer(parent);
  trial->show(scene);
  showOverlayLine(trial->instructions);
  enterPhase(Phase::Instructions, millis());
}

static bool usesMicrophone() { return trial == &SHEEP_TRIAL || trial == &BALLOON_TRIAL; }

// Prévient le joueur si un cri ne peut pas se distinguer du bruit de la salle.
static void warnIfTooNoisy() {
  using namespace gestures;
  if (!usesMicrophone() || !soundThreshold(roomNoise(), SHOUT_FACTOR_PCT, SHOUT_MARGIN).tooNoisy) return;
  lv_obj_t *box = createBox(overlay, 220, 200, 360, 60, COLOR_CREAM, 3);
  createLabel(box, "Salle trop bruyante !", FONT_BOLD, COLOR_RED);
}

static void startCountdown(uint32_t now) {
  lv_obj_clean(overlay);   // retire la consigne
  lv_obj_remove_flag(banner, LV_OBJ_FLAG_HIDDEN);
  shownDigit = 0;
  enterPhase(Phase::Countdown, now);
}

static void updateInstructions(bool startPressed, uint32_t now) {
  startRequested |= startPressed;
  const bool calibrated = calibration.done() || now - phaseStart >= CALIBRATION_MAX_MS;
  if (startRequested && calibrated) startCountdown(now);
}

// ---- Jeu ---------------------------------------------------------------------

static void startPlaying(uint32_t now) {
  Serial.printf("TRIAL %s start, bruit %d\n", trial->name, (int)roomNoise());
  hideMessage();
  trial->start(now);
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
  char text[12];
  snprintf(text, sizeof(text), "%d", digit);
  showTrialMessage(text, COLOR_RED);
}

static void win(uint32_t now) {
  Serial.printf("TRIAL %s win\n", trial->name);
  enterPhase(Phase::Won, now);
}

static void lose(uint32_t now) {
  Serial.printf("TRIAL %s lose\n", trial->name);
  hideMessage();
  showOverlayLine(trial->failure);
  enterPhase(Phase::Failed, now);
}

static bool isTimeUp(uint32_t now) {
  return trial->durationMs > 0 && now - phaseStart >= trial->durationMs;
}

static void updateTimeLabel(uint32_t now) {
  if (trial->durationMs == 0) return;
  const uint32_t elapsed = LV_MIN(now - phaseStart, trial->durationMs);
  const uint32_t seconds = (trial->durationMs - elapsed + 999) / 1000;
  if (seconds != shownSeconds) showSecondsLeft(seconds);
}

static void updateTimer(uint32_t now) {
  updateTimeLabel(now);
  if (!isTimeUp(now)) return;
  if (trial->timeoutWins) win(now);
  else lose(now);
}

static void updatePlaying(uint32_t now) {
  if (now - messageStart >= MESSAGE_MS) hideMessage();
  switch (trial->update(now)) {
    case TrialStatus::Playing: updateTimer(now); break;
    case TrialStatus::Winning: break;
    case TrialStatus::Won:     win(now); break;
    case TrialStatus::Lost:    lose(now); break;
  }
}

void feedTrial(const gestures::ControllerSample &sample, uint32_t now) {
  if (phase == Phase::Instructions && !calibration.done() && calibration.update(sample)) warnIfTooNoisy();
  if (phase == Phase::Playing && !isTimeUp(now)) trial->feed(sample, now);
}

TrialEvent updateTrial(bool startPressed, uint32_t now) {
  switch (phase) {
    case Phase::Instructions:
      updateInstructions(startPressed, now);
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
