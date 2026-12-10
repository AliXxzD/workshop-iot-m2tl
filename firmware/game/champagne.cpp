// Victoire : secouer la bouteille de champagne, puis l'incliner pour faire sauter le bouchon.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t PARTY_MS = 3200;        // confettis, avant la victoire
static const uint32_t TREMBLE_STEP_MS = 100;
static const uint32_t JUMP_MS = 220;
static const uint32_t GAUGE_SLIDE_MS = 250;
static const int JUMP = 22;                   // saut de la bouteille à chaque secousse
static const int TREMBLE = 4;

// ---- Placement (pixels) ------------------------------------------------------
static const int KEVIN_X = 170;
static const int GROUND_Y = 462;
static const int BOTTLE_Y = 85;

// Bouchon : part du goulot, monte puis retombe hors de l'écran.
static const int CORK_X = 388;
static const int CORK_Y = 200;
static const float CORK_SPEED_X = 0.30f;      // pixels par ms
static const float CORK_SPEED_Y = -0.50f;
static const float CORK_GRAVITY = 0.0007f;    // pixels par ms²

static const int BUBBLE_COUNT = 5;
static const uint32_t BUBBLE_MS = 900;        // montée d'une bulle
static const int BUBBLE_Y = 235;
static const int BUBBLE_RISE = 110;

static const int CONFETTI_COUNT = 12;
static const int CONFETTI_TOP = -24;          // au-dessus de l'écran
static const int CONFETTI_FALL = 520;         // puis il repart d'en haut
static const uint32_t CONFETTI_COLORS[] = {COLOR_GREEN, COLOR_CREAM, 0x2F7F9E, 0xE86FC0};

// ---- État --------------------------------------------------------------------
static gestures::ChampagneDetector detector;
static gestures::ChampagneState state;
static uint16_t shakes;
static uint32_t popStart;

static lv_obj_t *bottle;
static lv_obj_t *pressureFill;
static lv_obj_t *orderLabel;
static lv_obj_t *cork;
static lv_obj_t *bubbles[BUBBLE_COUNT];
static lv_obj_t *confetti[CONFETTI_COUNT];

// ---- Création ----------------------------------------------------------------

static lv_obj_t *createDot(lv_obj_t *parent, int diameter, uint32_t color) {
  lv_obj_t *dot = createBox(parent, 0, 0, diameter, diameter, color, 2);
  lv_obj_set_style_radius(dot, LV_RADIUS_CIRCLE, 0);
  setVisible(dot, false);
  return dot;
}

static void createConfetti(lv_obj_t *parent) {
  for (int i = 0; i < CONFETTI_COUNT; i++) {
    confetti[i] = createBox(parent, 0, CONFETTI_TOP, 14, 18, CONFETTI_COLORS[i % 4], 1);
    setVisible(confetti[i], false);
  }
}

static void show(lv_obj_t *parent) {
  preloadSprites({"champagne_2", "champagne_3"});
  bottle = createSprite(parent, "champagne_1", 0, BOTTLE_Y);
  lv_obj_set_align(bottle, LV_ALIGN_TOP_MID);
  createKevin(parent, "shake", KEVIN_X, GROUND_Y);

  pressureFill = createGaugeFill(createGauge(parent, 594, 174, 52, 260), COLOR_RED);
  lv_obj_set_height(pressureFill, 0);

  lv_obj_t *order = createBox(parent, 52, 160, 235, 90, COLOR_CREAM, 4);
  orderLabel = createLabel(order, "SECOUE LA\nBANANE !", FONT_BOLD, COLOR_RED);
  for (int i = 0; i < BUBBLE_COUNT; i++) bubbles[i] = createDot(parent, 10 + 3 * (i % 3), COLOR_CREAM);
  createConfetti(parent);
  cork = createDot(parent, 26, 0xB5713A);
}

// ---- Animations --------------------------------------------------------------

static void setBottleY(void *, int32_t y) { lv_obj_set_y(bottle, y); }

static void setPressure(void *, int32_t percent) { lv_obj_set_height(pressureFill, lv_pct(percent)); }

static void animate(lv_obj_t *obj, lv_anim_exec_xcb_t apply, int from, int to, uint32_t durationMs) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, obj);
  lv_anim_set_exec_cb(&anim, apply);
  lv_anim_set_values(&anim, from, to);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_out);
  lv_anim_set_duration(&anim, durationMs);
  lv_anim_start(&anim);
}

static int pressurePct(int shakeCount) { return 100 * shakeCount / gestures::CHAMPAGNE_SHAKES; }

static void showPressureText() {
  char text[24];
  snprintf(text, sizeof(text), "Pression %d/%d", shakes, gestures::CHAMPAGNE_SHAKES);
  setTrialStatus(text);
}

// Les bulles montent du goulot, de plus en plus nombreuses.
static void updateBubbles(uint32_t now) {
  for (int i = 0; i < BUBBLE_COUNT; i++) {
    const bool visible = state != gestures::ChampagneState::Popped && shakes >= 2 * (i + 1);
    setVisible(bubbles[i], visible);
    if (!visible) continue;
    const float progress = (float)((now + i * 190) % BUBBLE_MS) / BUBBLE_MS;
    const int sway = 10 * sinf(TWO_PI * progress + i);
    lv_obj_set_pos(bubbles[i], 355 + 18 * i + sway, BUBBLE_Y - BUBBLE_RISE * progress);
  }
}

static void tremble(uint32_t now) {
  lv_obj_set_x(bottle, now / TREMBLE_STEP_MS % 2 ? TREMBLE : -TREMBLE);
}

static void updateCork(uint32_t elapsed) {
  const int y = CORK_Y + CORK_SPEED_Y * elapsed + CORK_GRAVITY * elapsed * elapsed;
  lv_obj_set_pos(cork, CORK_X + CORK_SPEED_X * elapsed, y);
  setVisible(cork, y < 480);
}

// Les confettis tombent en se balançant, chacun à sa vitesse.
static void updateConfetti(uint32_t elapsed) {
  for (int i = 0; i < CONFETTI_COUNT; i++) {
    const int speed = 200 + 25 * (i * 3 % 5);   // pixels par seconde
    const int fallen = speed * (int)elapsed / 1000 - 40 * (i * 5 % CONFETTI_COUNT);
    const int sway = 16 * sinf(elapsed / 250.0f + i);
    setVisible(confetti[i], fallen > 0);
    if (fallen > 0) lv_obj_set_pos(confetti[i], 30 + 64 * i + sway, CONFETTI_TOP + fallen % CONFETTI_FALL);
  }
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t) {
  detector = gestures::ChampagneDetector();
  state = gestures::ChampagneState::Shaking;
  shakes = 0;
  showPressureText();
}

static void showShake(uint32_t now) {
  const int previous = shakes;
  shakes = detector.shakes();
  kevinActs(now);
  animate(bottle, setBottleY, BOTTLE_Y - JUMP, BOTTLE_Y, JUMP_MS);
  animate(pressureFill, setPressure, pressurePct(previous), pressurePct(shakes), GAUGE_SLIDE_MS);
  showPressureText();
}

static void getReady() {
  Serial.println("TRIAL_CHAMPAGNE ready");
  lv_image_set_src(bottle, sprite("champagne_2"));
  lv_label_set_text(orderLabel, "INCLINE LA\nBANANE !");
}

static void pop(uint32_t now) {
  Serial.println("TRIAL_CHAMPAGNE pop");
  popStart = now;
  kevinActs(now);
  lv_image_set_src(bottle, sprite("champagne_3"));
  lv_obj_set_x(bottle, 0);
  lv_label_set_text(orderLabel, "VIVE LE\nGOON KING !");
  showTrialMessage("POP !", COLOR_RED);
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  const gestures::ChampagneState previous = state;
  state = detector.update(sample, now);
  if (detector.shakes() != shakes) showShake(now);
  if (state == previous) return;
  if (state == gestures::ChampagneState::Ready) getReady();
  else pop(now);
}

static TrialStatus update(uint32_t now) {
  updateActors(now);
  updateBubbles(now);
  if (state == gestures::ChampagneState::Ready) tremble(now);
  if (state != gestures::ChampagneState::Popped) return TrialStatus::Playing;
  updateCork(now - popStart);
  updateConfetti(now - popStart);
  return now - popStart >= PARTY_MS ? TrialStatus::Won : TrialStatus::Winning;
}

// Sans chrono ni échec : la réplique d'échec ne s'affiche jamais.
const Trial CHAMPAGNE_TRIAL = {
  .name = "champagne",
  .background = "champagne",
  .instructions = narration("Secoue la banane de haut en bas...\npuis incline-la pour faire sauter le bouchon !"),
  .failure = narration("Le bouchon est resté coincé."),
  .durationMs = 0,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
