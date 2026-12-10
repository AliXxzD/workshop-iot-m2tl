// Victoire : secouer la bouteille de champagne, puis l'incliner pour faire sauter le bouchon.
#include "trial.h"

#include <Arduino.h>
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t PARTY_MS = 2200;        // confettis, avant la victoire
static const uint32_t CORK_MS = 500;          // vol du bouchon
static const uint32_t TREMBLE_STEP_MS = 100;
static const int JUMP = 14;                   // saut de la bouteille à chaque secousse
static const int TREMBLE = 4;

// ---- Placement (pixels) ------------------------------------------------------
static const int BOTTLE_Y = 85;
static const int GAUGE_H = 260;
static const int CORK_X = 388;        // goulot de la bouteille
static const int CORK_Y = 200;
static const int CORK_FLIGHT_X = 280;
static const int CORK_FLIGHT_Y = -130;

static const int CONFETTI_COUNT = 10;
static const int CONFETTI_Y = 64;
static const uint32_t CONFETTI_COLORS[] = {COLOR_GREEN, COLOR_CREAM, 0x2F7F9E};

// ---- État --------------------------------------------------------------------
static gestures::ChampagneDetector detector;
static gestures::ChampagneState state;
static uint16_t shakes;
static uint32_t popStart;

static lv_obj_t *bottle;
static lv_obj_t *pressureFill;
static lv_obj_t *orderLabel;
static lv_obj_t *cork;
static lv_obj_t *confetti[CONFETTI_COUNT];

// ---- Dessin ------------------------------------------------------------------

static void setVisible(lv_obj_t *obj, bool visible) { lv_obj_set_flag(obj, LV_OBJ_FLAG_HIDDEN, !visible); }

static void createParty(lv_obj_t *parent) {
  for (int i = 0; i < CONFETTI_COUNT; i++) {
    confetti[i] = createBox(parent, 40 + 78 * i, CONFETTI_Y, 12, 16, CONFETTI_COLORS[i % 3], 1);
    setVisible(confetti[i], false);
  }
  cork = createBox(parent, CORK_X, CORK_Y, 26, 26, 0xB5713A, 3);
  lv_obj_set_style_radius(cork, LV_RADIUS_CIRCLE, 0);
  setVisible(cork, false);
}

static void show(lv_obj_t *parent) {
  bottle = createSprite(parent, "champagne_1", 0, BOTTLE_Y);
  lv_obj_set_align(bottle, LV_ALIGN_TOP_MID);

  const int border = 4;
  lv_obj_t *gauge = createBox(parent, 590, 170, 60, GAUGE_H + 2 * border, COLOR_CREAM, border);
  pressureFill = createBox(gauge, 0, 0, 60 - 2 * border, 0, COLOR_RED, 0);
  lv_obj_set_align(pressureFill, LV_ALIGN_BOTTOM_LEFT);

  lv_obj_t *order = createBox(parent, 20, 250, 235, 90, COLOR_CREAM, border);
  orderLabel = createLabel(order, "SECOUE LA\nGOURDE !", FONT_BOLD, COLOR_RED);
  createParty(parent);
}

static void showPressure() {
  char text[24];
  snprintf(text, sizeof(text), "Pression %d/%d", shakes, gestures::CHAMPAGNE_SHAKES);
  setTrialStatus(text);
  lv_obj_set_height(pressureFill, GAUGE_H * shakes / gestures::CHAMPAGNE_SHAKES);
}

// Fait trembler la bouteille de gauche à droite.
static void tremble(uint32_t now) {
  lv_obj_set_x(bottle, now / TREMBLE_STEP_MS % 2 ? TREMBLE : -TREMBLE);
}

static void updateParty(uint32_t elapsed) {
  if (elapsed < CORK_MS) {
    lv_obj_set_pos(cork, CORK_X + CORK_FLIGHT_X * (int)elapsed / (int)CORK_MS,
                   CORK_Y + CORK_FLIGHT_Y * (int)elapsed / (int)CORK_MS);
  } else {
    setVisible(cork, false);
  }
  for (int i = 0; i < CONFETTI_COUNT; i++) {
    const int speed = 110 + 20 * (i * 3 % 5);   // pixels par seconde, décalés d'un confetti à l'autre
    lv_obj_set_y(confetti[i], CONFETTI_Y + speed * (int)elapsed / 1000);
  }
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t) {
  detector = gestures::ChampagneDetector();
  state = gestures::ChampagneState::Shaking;
  shakes = 0;
  showPressure();
}

static void showShake() {
  shakes = detector.shakes();
  lv_obj_set_y(bottle, shakes % 2 ? BOTTLE_Y - JUMP : BOTTLE_Y);
  showPressure();
}

static void getReady() {
  Serial.println("TRIAL_CHAMPAGNE ready");
  lv_image_set_src(bottle, sprite("champagne_2"));
  lv_label_set_text(orderLabel, "INCLINE LA\nGOURDE !");
}

static void pop(uint32_t now) {
  Serial.println("TRIAL_CHAMPAGNE pop");
  popStart = now;
  lv_image_set_src(bottle, sprite("champagne_3"));
  lv_obj_set_pos(bottle, 0, BOTTLE_Y);
  lv_label_set_text(orderLabel, "VIVE LE\nGOON KING !");
  showTrialMessage("POP !", COLOR_RED);
  setVisible(cork, true);
  for (lv_obj_t *piece : confetti) setVisible(piece, true);
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  const gestures::ChampagneState previous = state;
  state = detector.update(sample, now);
  if (detector.shakes() != shakes) showShake();
  if (state == previous) return;
  if (state == gestures::ChampagneState::Ready) getReady();
  else pop(now);
}

static TrialStatus update(uint32_t now) {
  if (state == gestures::ChampagneState::Ready) tremble(now);
  if (state != gestures::ChampagneState::Popped) return TrialStatus::Playing;
  updateParty(now - popStart);
  return now - popStart >= PARTY_MS ? TrialStatus::Won : TrialStatus::Winning;
}

// Sans chrono ni échec : la réplique d'échec ne s'affiche jamais.
const Trial CHAMPAGNE_TRIAL = {
  "champagne", "champagne",
  narration("Secoue la gourde de haut en bas...\npuis incline-la pour faire sauter le bouchon !"),
  narration("Le bouchon est resté coincé."),
  0, false, show, start, feed, update,
};
