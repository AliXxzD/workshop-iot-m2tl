// Niveau de l'étage 3 : Kevin traverse le chapiteau en sautant de ballon en ballon.
#include "level.h"

#include <Arduino.h>
#include "level_balloons_supports.h"
#include "trial.h"   // sprite(), createSprite(), preloadSprites(), showTrialMessage()
#include "ui.h"

// ---- Réglages (ballons : level_balloons_supports.cpp) ------------------------
static const float RUN_SPEED = 0.21f;           // pixels par ms
static const float JUMP_SPEED = 0.422f;         // saut de 95 px de haut et 190 px de long
static const float GRAVITY = 0.00094f;          // pixels par ms, par ms
static const uint32_t COYOTE_MS = 120;          // saut encore possible juste après avoir quitté un appui
static const uint32_t JUMP_REQUEST_MS = 150;    // saut demandé juste avant d'atterrir : gardé
static const int JOY_DEADZONE = 800;            // écart au centre ignoré
static const int JOY_FULL = 1600;               // écart donnant la pleine vitesse

static const uint32_t THROW_PERIOD_MS = 3800;   // balles du clown, à l'acte 2
static const uint32_t FLIGHT_MS = 4200;

static const uint32_t INVULNERABLE_MS = 1500;   // après un choc
static const uint32_t BLINK_MS = 100;
static const uint32_t SILENCE_MS = 500;         // sans échantillon : joystick au repos
static const uint32_t MAX_STEP_MS = 50;         // après une pause, rien ne fait de bond

// ---- Placement (pixels) ------------------------------------------------------
static const int LEFT_LIMIT = 16;
static const int RIGHT_LIMIT = 784;
static const int FALLEN_Y = 550;                // Kevin est sorti par le bas
static const int LAND_MARGIN = 8;               // rattrape un atterrissage un peu trop bas
static const int KEVIN_HALF_HEIGHT = 32;
static const float PIXELS_PER_FRAME = 7;
static const int FRAME_COUNT = 8;

static const int BALL_COUNT = 2;
static const int BALL_START_X = 820;
static const int BALL_END_X = 300;
static const int BALL_Y = 440;                  // départ et arrivée
static const int BALL_HEIGHT = 280;
static const int HIT_X = 20;                    // écarts entre les milieux qui font un choc
static const int HIT_Y = 28;

// ---- État --------------------------------------------------------------------
struct Ball {
  lv_obj_t *image;
  bool isFlying;
  uint32_t throwTime;
};
static const int IN_THE_AIR = -1;

static Ball balls[BALL_COUNT];
static lv_obj_t *kevin;

static int act;                  // 0 ou 1
static bool started;             // premier updateBalloons() passé
static uint32_t lastUpdate;
static uint32_t lastThrow;
static bool isInvulnerable;
static uint32_t hitTime;

static float kevinX;             // milieu
static float feetY;
static float fallSpeed;          // positive vers le bas
static float walked;             // distance parcourue, choisit l'image de marche
static bool facingLeft;
static int support;              // appui de Kevin, ou IN_THE_AIR
static int restartSupport;       // point de reprise
static uint32_t landTime;        // arrivée sur l'appui
static uint32_t groundedTime;    // dernier instant sur un appui

static int joyX;                 // écart au centre
static uint32_t lastSample;
static bool buttonHeld;
static bool jumpRequested;
static uint32_t jumpRequestTime;
static gestures::StrikeDetector strikeDetector;

// ---- Commandes ---------------------------------------------------------------

static void feedBalloons(const gestures::ControllerSample &sample, uint32_t now) {
  joyX = gestures::joyOffset(sample.joy_x);
  lastSample = now;
  const bool pressed = sample.button && !buttonHeld;
  buttonHeld = sample.button;
  if (strikeDetector.update(sample, now) || pressed) {
    jumpRequested = true;
    jumpRequestTime = now;
  }
}

// De -1 (à fond à gauche) à 1 (à fond à droite).
static float joystick() {
  const float force = constrain((abs(joyX) - JOY_DEADZONE) / (float)(JOY_FULL - JOY_DEADZONE), 0.0f, 1.0f);
  return joyX < 0 ? -force : force;
}

// ---- Balles ------------------------------------------------------------------

static void throwBall(uint32_t now) {
  for (Ball &ball : balls) {
    if (ball.isFlying) continue;
    ball.isFlying = true;
    ball.throwTime = lastThrow = now;
    return;
  }
}

// Balle en cloche, de droite à gauche ; vrai si elle touche Kevin.
static bool updateBall(Ball &ball, uint32_t now) {
  const float progress = (now - ball.throwTime) / (float)FLIGHT_MS;   // de 0 à 1
  ball.isFlying &= progress < 1;
  setVisible(ball.image, ball.isFlying);
  if (!ball.isFlying) return false;
  const int x = BALL_START_X + (BALL_END_X - BALL_START_X) * progress;
  const int y = BALL_Y - BALL_HEIGHT * 4 * progress * (1 - progress);
  const int half = lv_image_get_src_width(ball.image) / 2;
  lv_obj_set_pos(ball.image, x - half, y - half);
  return fabsf(x - kevinX) < HIT_X && fabsf(y - (feetY - KEVIN_HALF_HEIGHT)) < HIT_Y;
}

static bool updateBalls(uint32_t now) {
  if (act > 0 && now - lastThrow >= THROW_PERIOD_MS) throwBall(now);
  bool isTouched = false;
  for (Ball &ball : balls) isTouched |= updateBall(ball, now);
  return isTouched;
}

// ---- Kevin -------------------------------------------------------------------

static void standOn(int index, uint32_t now) {
  support = index;
  landTime = now;
  fallSpeed = 0;
  if (index != CHECKPOINT_SUPPORT || restartSupport == CHECKPOINT_SUPPORT) return;
  restartSupport = CHECKPOINT_SUPPORT;
  showTrialMessage("À mi-chemin !", COLOR_GREEN);
}

// Remet Kevin au point de reprise, avec tous les ballons.
static void restart(uint32_t now) {
  restoreBalloons();
  kevinX = supportX(restartSupport);
  feetY = supportTop(restartSupport, now);
  facingLeft = false;
  jumpRequested = false;
  standOn(restartSupport, now);
}

// Recommence à gauche, avec les ballons de cet acte.
static void startAct(int newAct, uint32_t now) {
  act = newAct;
  showAct(act);
  restartSupport = START_SUPPORT;
  restart(now);
}

static void run(uint32_t elapsed) {
  const float step = joystick() * RUN_SPEED * elapsed;
  if (step == 0) return;
  kevinX = constrain(kevinX + step, (float)LEFT_LIMIT, (float)RIGHT_LIMIT);
  walked += fabsf(step);
  facingLeft = step < 0;
}

static void jumpIfAsked(uint32_t now) {
  if (now - jumpRequestTime >= JUMP_REQUEST_MS) jumpRequested = false;
  const bool canJump = support != IN_THE_AIR || (fallSpeed >= 0 && now - groundedTime < COYOTE_MS);
  if (!jumpRequested || !canJump) return;
  jumpRequested = false;
  support = IN_THE_AIR;
  fallSpeed = -JUMP_SPEED;
}

static void fall(uint32_t elapsed, uint32_t now) {
  const float before = feetY;
  fallSpeed += GRAVITY * elapsed;
  feetY += fallSpeed * elapsed;
  if (fallSpeed <= 0) return;
  for (int i = 0; i < SUPPORT_COUNT; i++) {
    const float top = supportTop(i, now);
    if (!canStandOn(i, kevinX) || before > top + LAND_MARGIN || feetY < top) continue;
    standOn(i, now);
    return;
  }
}

static void moveKevin(uint32_t elapsed, uint32_t now) {
  run(elapsed);
  if (support != IN_THE_AIR && !canStandOn(support, kevinX)) support = IN_THE_AIR;
  jumpIfAsked(now);
  if (support == IN_THE_AIR) fall(elapsed, now);
  if (support == IN_THE_AIR) return;
  feetY = supportTop(support, now);
  groundedTime = now;
}

static void drawKevin(uint32_t now) {
  const char *side = facingLeft ? "left" : "right";
  char name[24];
  if (support == IN_THE_AIR) snprintf(name, sizeof(name), "small_jump_%s", side);
  else if (joystick() == 0) snprintf(name, sizeof(name), "small_idle_%s", side);
  else snprintf(name, sizeof(name), "small_%s_%d", side, (int)(walked / PIXELS_PER_FRAME) % FRAME_COUNT + 1);
  const lv_image_dsc_t *image = sprite(name);
  if (lv_image_get_src(kevin) != image) lv_image_set_src(kevin, image);
  lv_obj_set_pos(kevin, (int)kevinX - image->header.w / 2, (int)feetY - image->header.h);
  setVisible(kevin, !isInvulnerable || (now / BLINK_MS) % 2 == 1);
}

// ---- Déroulement -------------------------------------------------------------

// Charge toutes les images de Kevin : en cours de jeu, chaque chargement ferait une saccade.
static void loadKevin() {
  preloadSprites({"small_idle_left", "small_idle_right", "small_jump_left", "small_jump_right"});
  for (int frame = 1; frame <= FRAME_COUNT; frame++) {
    for (const char *side : {"left", "right"}) {
      char name[24];
      snprintf(name, sizeof(name), "small_%s_%d", side, frame);
      sprite(name);
    }
  }
}

static void showBalloons(lv_obj_t *parent) {
  started = false;
  isInvulnerable = false;
  joyX = 0;
  walked = 0;
  buttonHeld = true;   // l'appui qui a amené ici n'est pas un saut
  strikeDetector = gestures::StrikeDetector();

  loadKevin();
  createSupports(parent, millis());
  kevin = lv_image_create(parent);
  for (Ball &ball : balls) {
    ball = {createSprite(parent, "throw_ball", 0, 0), false, 0};
    setVisible(ball.image, false);
  }
  startAct(0, millis());
  drawKevin(millis());
}

static void start(uint32_t now) {
  Serial.println("LEVEL BALLOONS start");
  started = true;
  lastUpdate = lastThrow = now;
}

// Signale un choc, sauf si Kevin vient d'en subir un.
static LevelEvent hit(const char *message, uint32_t now) {
  if (isInvulnerable) return LevelEvent::None;
  Serial.printf("LEVEL BALLOONS hit : %s\n", message);
  showTrialMessage(message, COLOR_RED);
  isInvulnerable = true;
  hitTime = now;
  return LevelEvent::Hit;
}

static LevelEvent checkKevin(bool isTouched, uint32_t now) {
  if (support == GOAL_SUPPORT) {
    if (act == ACT_COUNT - 1) return LevelEvent::Done;
    startAct(act + 1, now);
    showTrialMessage("ACTE 2 !", COLOR_GREEN);
  }
  if (feetY >= FALLEN_Y) {
    restart(now);
    return hit("Le spectacle est nul !", now);
  }
  return isTouched ? hit("DANS LE NEZ !", now) : LevelEvent::None;
}

static LevelEvent updateBalloons(uint32_t now) {
  if (!started) start(now);
  const uint32_t elapsed = LV_MIN(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;
  if (now - lastSample >= SILENCE_MS) joyX = 0;
  if (now - hitTime >= INVULNERABLE_MS) isInvulnerable = false;

  if (updateSupports(support, landTime, elapsed, now)) support = IN_THE_AIR;
  moveKevin(elapsed, now);
  const bool isTouched = updateBalls(now);
  const LevelEvent event = checkKevin(isTouched, now);
  drawKevin(now);
  return event;
}

const Level BALLOONS_LEVEL = {
  .name = "BALLOONS",
  .background = "balloons",
  .goal = "Saute de ballon en ballon jusqu'à l'estrade de droite, 2 fois. Pas de chrono.",
  .gesture = "Joystick : courir.\nBouton ou coup sec : sauter.",
  .hint = Hint::RunAndJump,
  .warning = "Un ballon éclate vite sous Kevin, sauf le jaune.\nÉvite les chutes et les balles.\n2 chocs = 1 cœur perdu.",
  .show = showBalloons,
  .feed = feedBalloons,
  .update = updateBalloons,
};
