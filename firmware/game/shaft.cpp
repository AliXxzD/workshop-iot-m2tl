#include "shaft.h"

#include <Arduino.h>
#include "pause.h"
#include "shaft_ropes.h"
#include "trial.h"   // sprite(), createSprite(), showTrialMessage()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const int TOTAL_HEIGHT = 2640;           // pixels à grimper
static const int CLIMB_SPEED = 110;             // pixels par seconde : 24 s jusqu'au sommet
static const float FAST_FACTOR = 1.3f;          // joystick vers le haut
static const float SLOW_FACTOR = 0.6f;          // joystick vers le bas
static const uint32_t JUMP_MS = 300;
static const int JUMP_ARC = 40;                 // pixels
static const uint32_t JUMP_REQUEST_MS = 200;    // saut demandé pendant un saut : gardé
static const uint32_t INVULNERABLE_MS = 1500;   // après un choc
static const uint32_t BLINK_MS = 100;
static const uint32_t SLIP_MS = 400;            // glissade après un choc
static const int SLIP_SPEED = 300;              // pixels par seconde
static const int JOY_PUSHED = 1300;             // écart au centre : joystick poussé, puis relâché
static const int JOY_RELEASED = 800;
static const uint32_t SILENCE_MS = 500;         // sans échantillon : joystick au repos
static const uint32_t MAX_STEP_MS = 50;         // après une pause, rien ne fait de bond
static const int PIXELS_PER_FRAME = 12;

// ---- Placement (pixels) ------------------------------------------------------
static const int GAUGE_X = 738;
static const int GAUGE_Y = 130;
static const int GAUGE_W = 14;
static const int GAUGE_H = 300;

// Repères qui descendent : x et y du coin haut gauche au départ, taille, et corde qui les porte.
static const int ON_WALL = -1;
struct Mark {
  int x, y, w, h;
  int rope;
};
static const Mark MARKS[] = {
  {ROPE_X[0] - 15,  60, 30, 14, 0},
  {ROPE_X[1] - 15, 400, 30, 14, 1},
  {ROPE_X[2] - 15, 230, 30, 14, 2},
  {70, 150, 48, 22, ON_WALL},
  {655, 320, 48, 22, ON_WALL},
};
static const int MARK_COUNT = sizeof(MARKS) / sizeof(MARKS[0]);
static const int MARK_PERIOD = 520;             // un repère sorti en bas revient en haut
static const int MARK_TOP = -30;

static const char *const CLIMB_FRAMES[] = {
  "small_climb_1", "small_climb_2", "small_climb_3", "small_climb_4",
  "small_climb_5", "small_climb_6", "small_climb_7", "small_climb_8",
};
static const int FRAME_COUNT = 8;

// ---- État --------------------------------------------------------------------
static const ShaftTheme *theme;
static bool started;          // premier updateShaft() passé
static uint32_t lastUpdate;
static float height;          // pixels grimpés
static bool gagShown;

static int rope;              // corde où est Kevin, ou vers laquelle il saute
static float kevinX;          // milieu
static float kevinY;
static bool jumping;
static int jumpDirection;     // -1 à gauche, 1 à droite
static float jumpFromX;
static uint32_t jumpStart;
static uint32_t hitTime;

static int heldSide;          // côté où le joystick est poussé, 0 au repos
static int joyY;
static bool buttonHeld;
static uint32_t lastSample;
static int requestedSide;     // saut demandé, 0 si aucun
static uint32_t requestTime;
static gestures::StrikeDetector strikeDetector;

static lv_obj_t *kevin;
static lv_obj_t *marks[MARK_COUNT];
static lv_obj_t *gaugeFill;
static lv_obj_t *gaugeHead;

// ---- Commandes ---------------------------------------------------------------

static void requestJump(int side, uint32_t now) {
  requestedSide = side;
  requestTime = now;
}

// Pousser le joystick d'un côté fait sauter ; il faut le relâcher avant de recommencer.
static void readSide(int joyX, uint32_t now) {
  if (abs(joyX) < JOY_RELEASED) heldSide = 0;
  if (abs(joyX) < JOY_PUSHED) return;
  const int side = joyX > 0 ? 1 : -1;
  if (side != heldSide) requestJump(side, now);
  heldSide = side;
}

void feedShaft(const gestures::ControllerSample &sample, uint32_t now) {
  lastSample = now;
  joyY = gestures::joyOffset(sample.joy_y);
  readSide(gestures::joyOffset(sample.joy_x), now);

  const bool pressed = sample.button && !buttonHeld;
  buttonHeld = sample.button;
  const bool struck = strikeDetector.update(sample, now);
  if ((pressed || struck) && heldSide != 0) requestJump(heldSide, now);
}

static float climbSpeed() {
  if (joyY > JOY_RELEASED) return CLIMB_SPEED * FAST_FACTOR;
  if (joyY < -JOY_RELEASED) return CLIMB_SPEED * SLOW_FACTOR;
  return CLIMB_SPEED;
}

// ---- Kevin -------------------------------------------------------------------

static bool isInvulnerable(uint32_t now) { return now - hitTime < INVULNERABLE_MS; }

static void jump(int direction, uint32_t now) {
  if (!canHold(rope + direction)) return;
  rope += direction;
  jumpDirection = direction;
  jumpFromX = kevinX;
  jumpStart = now;
  jumping = true;
}

static void takeJumpRequest(uint32_t now) {
  if (jumping || requestedSide == 0) return;
  if (now - requestTime < JUMP_REQUEST_MS) jump(requestedSide, now);
  requestedSide = 0;
}

static void moveKevin(uint32_t now) {
  if (!jumping) return;
  const float progress = LV_MIN((float)(now - jumpStart) / JUMP_MS, 1.0f);   // de 0 à 1
  kevinX = jumpFromX + (ROPE_X[rope] - jumpFromX) * progress;
  kevinY = KEVIN_Y - JUMP_ARC * 4 * progress * (1 - progress);   // parabole
  jumping = progress < 1;
}

static void climb(uint32_t elapsed, uint32_t now) {
  const bool isSlipping = now - hitTime < SLIP_MS;
  const float speed = isSlipping ? -SLIP_SPEED : climbSpeed();
  height = constrain(height + speed * elapsed / 1000, 0.0f, (float)TOTAL_HEIGHT);
}

// ---- Dessin ------------------------------------------------------------------

static const char *kevinSprite() {
  if (jumping) return jumpDirection < 0 ? "small_jump_left" : "small_jump_right";
  return CLIMB_FRAMES[(int)height / PIXELS_PER_FRAME % FRAME_COUNT];
}

static void drawKevin(uint32_t now) {
  const lv_image_dsc_t *image = sprite(kevinSprite());
  if (lv_image_get_src(kevin) != image) lv_image_set_src(kevin, image);
  lv_obj_set_pos(kevin, (int)kevinX - image->header.w / 2, (int)kevinY - image->header.h / 2);
  setVisible(kevin, !isInvulnerable(now) || (now / BLINK_MS) % 2 == 1);
}

static void drawMarks() {
  for (int i = 0; i < MARK_COUNT; i++) {
    lv_obj_set_y(marks[i], MARK_TOP + (MARKS[i].y + (int)height) % MARK_PERIOD);
    setVisible(marks[i], MARKS[i].rope == ON_WALL || canHold(MARKS[i].rope));
  }
}

static void drawGauge() {
  const float progress = height / TOTAL_HEIGHT;
  lv_obj_set_height(gaugeFill, lv_pct((int)(100 * progress)));
  lv_obj_set_y(gaugeHead, GAUGE_Y + (int)(GAUGE_H * (1 - progress)) - sprite("kevin_face")->header.h / 2);
}

static void drawAll(uint32_t now) {
  drawKevin(now);
  drawMarks();
  drawGauge();
}

// ---- Déroulement -------------------------------------------------------------

static void loadKevin() {
  preloadSprites({"small_jump_left", "small_jump_right"});
  for (const char *frame : CLIMB_FRAMES) sprite(frame);
}

static void createMarks(lv_obj_t *parent) {
  for (int i = 0; i < MARK_COUNT; i++) {
    const Mark &mark = MARKS[i];
    const uint32_t color = mark.rope == ON_WALL ? theme->wallColor : theme->knotColor;
    marks[i] = createBox(parent, mark.x, 0, mark.w, mark.h, color, 3);
    lv_obj_set_style_radius(marks[i], theme->markRadius, 0);
  }
}

static void createHeightGauge(lv_obj_t *parent) {
  gaugeFill = createGaugeFill(createGauge(parent, GAUGE_X, GAUGE_Y, GAUGE_W, GAUGE_H), COLOR_ORANGE);
  gaugeHead = createSprite(parent, "kevin_face", GAUGE_X + GAUGE_W / 2 - sprite("kevin_face")->header.w / 2, 0);
}

static void resetState() {
  started = false;
  height = 0;
  gagShown = false;
  rope = ROPE_COUNT / 2;
  kevinX = ROPE_X[rope];
  kevinY = KEVIN_Y;
  jumping = false;
  heldSide = 0;
  joyY = 0;
  buttonHeld = true;   // l'appui sur Start qui a amené ici n'est pas un saut
  requestedSide = 0;
  strikeDetector = gestures::StrikeDetector();
}

void showShaft(lv_obj_t *parent, const ShaftTheme &newTheme) {
  theme = &newTheme;
  resetState();
  loadKevin();
  createRopes(parent, newTheme);
  createMarks(parent);
  createFallingObjects(parent);
  createHeightGauge(parent);
  kevin = lv_image_create(parent);
  hitTime = gameTime() - INVULNERABLE_MS;
  drawAll(gameTime());
}

static void start(uint32_t now) {
  started = true;
  lastUpdate = now;
  startRopes(now);
}

static LevelEvent hitKevin(uint32_t now) {
  if (isInvulnerable(now)) return LevelEvent::None;
  hitTime = now;
  return LevelEvent::Hit;
}

// Choc si un objet touche Kevin ou si sa corde casse ; il se rattrape alors à la voisine.
static LevelEvent checkKevin(uint32_t now) {
  if (height >= TOTAL_HEIGHT) return LevelEvent::Done;
  if (!jumping && !canHold(rope)) {
    jump(refugeFrom(rope) - rope, now);
    return hitKevin(now);
  }
  if (isHitByObject(kevinX, kevinY)) return hitKevin(now);
  return LevelEvent::None;
}

static void showGag() {
  if (gagShown || height < TOTAL_HEIGHT / 2) return;
  gagShown = true;
  showTrialMessage(theme->gag, COLOR_RED);
}

LevelEvent updateShaft(uint32_t now) {
  if (!started) start(now);
  const uint32_t elapsed = LV_MIN(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;
  if (now - lastSample >= SILENCE_MS) joyY = heldSide = 0;

  climb(elapsed, now);
  takeJumpRequest(now);
  moveKevin(now);
  updateRopes(rope, elapsed, now);
  const LevelEvent event = checkKevin(now);
  showGag();
  drawAll(now);
  return event;
}
