#include "runner.h"

#include <Arduino.h>
#include "effects.h"
#include "trial.h"   // sprite(), createSprite(), showTrialMessage()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const float MOVE_SPEED = 0.18f;          // avancer ou reculer au joystick, en pixels par ms
static const int JOY_DEADZONE = 800;
static const uint32_t JUMP_REQUEST_MS = 150;    // saut demandé juste avant l'atterrissage : gardé
static const uint32_t INVULNERABLE_MS = 1500;   // après un choc
static const uint32_t BLINK_MS = 100;
static const float HIT_RATIO = 0.55f;           // part de l'image d'un obstacle qui compte
static const uint32_t FINISH_MS = 2000;         // à la fin, le héros sort par la droite
static const float FINISH_SPEED = 0.35f;
static const float PIXELS_PER_FRAME = 24;       // distance entre deux images de la course
static const uint32_t OBSTACLE_FRAME_MS = 150;
static const uint32_t MAX_STEP_MS = 50;         // après une pause, rien ne fait de bond

// ---- Placement (pixels) ------------------------------------------------------
static const int SCREEN_W = 800;
static const int START_X = 180;   // milieu du héros
static const int MIN_X = 100;
static const int MAX_X = 320;
static const int SHADOW_H = 10;
static const uint32_t SHADOW_COLOR = 0x33262B;

// ---- État --------------------------------------------------------------------
struct Obstacle {
  const RunnerObstacle *type;   // nullptr = libre
  float x;                      // milieu
  lv_obj_t *image;
};

static const Runner *runner;
static bool started;            // premier updateRunner() passé
static uint32_t lastUpdate;
static uint32_t elapsed;        // temps de jeu
static float distance;          // parcourue, choisit l'image de course
static int nextSpawn;
static bool isFinishing;

static float heroX;
static bool isJumping;
static uint32_t jumpStart;             // en temps de jeu
static uint32_t invulnerableMsLeft;

static int joyX;                // écart au centre
static bool buttonHeld;
static bool jumpRequested;
static uint32_t jumpRequestTime;
static gestures::StrikeDetector strikeDetector;

static const int MAX_OBSTACLES = 4;
static Obstacle obstacles[MAX_OBSTACLES];
static float streakX[MAX_STREAKS];
static lv_obj_t *streaks[MAX_STREAKS];
static lv_obj_t *hero;
static lv_obj_t *shadow;

// ---- Commandes ---------------------------------------------------------------

void feedRunner(const gestures::ControllerSample &sample, uint32_t now) {
  joyX = gestures::joyOffset(sample.joy_x);
  const bool pressed = sample.button && !buttonHeld;
  buttonHeld = sample.button;
  const bool struck = strikeDetector.update(sample, now);
  if (pressed || struck) {
    jumpRequested = true;
    jumpRequestTime = now;
  }
}

// ---- Dessin ------------------------------------------------------------------

static void setImage(lv_obj_t *object, const char *name) {
  const lv_image_dsc_t *image = sprite(name);
  if (lv_image_get_src(object) != image) lv_image_set_src(object, image);
}

static float jumpProgress() { return (elapsed - jumpStart) / (float)runner->jumpMs; }   // de 0 à 1

// Hauteur des pieds au-dessus du sol : une parabole.
static int heroHeight() {
  return isJumping ? runner->jumpHeight * 4 * jumpProgress() * (1 - jumpProgress()) : 0;
}

static void drawHero() {
  const int frame = (int)(distance / PIXELS_PER_FRAME) % runner->frameCount;
  const char *name = isJumping ? runner->jumpFrame : runner->runFrames[frame];
  const lv_image_dsc_t *image = sprite(name);
  setImage(hero, name);
  lv_obj_set_pos(hero, (int)heroX - image->header.w / 2, runner->groundY - image->header.h - heroHeight());
  lv_obj_set_x(shadow, (int)heroX - runner->shadowWidth / 2);
  setVisible(hero, invulnerableMsLeft / BLINK_MS % 2 == 0);
}

static void drawObstacle(const Obstacle &obstacle) {
  const char *name = obstacle.type->frames[elapsed / OBSTACLE_FRAME_MS % 2];
  const lv_image_dsc_t *image = sprite(name);
  setImage(obstacle.image, name);
  lv_obj_set_pos(obstacle.image, (int)obstacle.x - image->header.w / 2, runner->groundY - image->header.h);
}

// Charge toutes les images : en cours de jeu, chaque chargement ferait une saccade.
static void loadSprites() {
  sprite(runner->jumpFrame);
  for (int i = 0; i < runner->frameCount; i++) sprite(runner->runFrames[i]);
  for (int i = 0; i < runner->spawnCount; i++) {
    for (const char *frame : runner->spawns[i].obstacle->frames) sprite(frame);
  }
}

static void createStreaks(lv_obj_t *parent) {
  for (int i = 0; i < runner->streakCount; i++) {
    const RunnerStreak &streak = runner->streaks[i];
    streaks[i] = createBox(parent, streak.startX, streak.y, streak.w, streak.h, streak.color, 0);
    streakX[i] = streak.startX;
  }
}

void showRunner(lv_obj_t *parent, const Runner &newRunner) {
  runner = &newRunner;
  started = false;
  elapsed = 0;
  distance = 0;
  nextSpawn = 0;
  isFinishing = false;
  heroX = START_X;
  isJumping = false;
  invulnerableMsLeft = 0;
  joyX = 0;
  buttonHeld = true;   // l'appui sur Start qui a amené ici n'est pas un saut
  jumpRequested = false;
  strikeDetector = gestures::StrikeDetector();

  loadSprites();
  createStreaks(parent);
  shadow = createCircle(parent, 0, runner->groundY - SHADOW_H / 2, SHADOW_H, SHADOW_COLOR, 0);
  lv_obj_set_width(shadow, runner->shadowWidth);
  for (Obstacle &obstacle : obstacles) {
    obstacle = {nullptr, 0, createSprite(parent, runner->spawns[0].obstacle->frames[0], SCREEN_W, 0)};
  }
  hero = createSprite(parent, runner->runFrames[0], 0, 0);
  drawHero();
}

// ---- Déroulement -------------------------------------------------------------

static bool takeJumpRequest(uint32_t now) {
  const bool jump = jumpRequested && now - jumpRequestTime < JUMP_REQUEST_MS;
  jumpRequested = false;
  return jump;
}

static void moveSideways(uint32_t stepMs) {
  if (isFinishing) {
    heroX += FINISH_SPEED * stepMs;
    return;
  }
  if (abs(joyX) < JOY_DEADZONE) return;
  const int direction = joyX > 0 ? 1 : -1;
  heroX = constrain(heroX + direction * MOVE_SPEED * stepMs, (float)MIN_X, (float)MAX_X);
}

static void updateJump(uint32_t now) {
  if (isJumping && jumpProgress() < 1) return;
  isJumping = takeJumpRequest(now);
  if (isJumping) jumpStart = elapsed;
}

static void moveStreaks(float step) {
  for (int i = 0; i < runner->streakCount; i++) {
    const RunnerStreak &streak = runner->streaks[i];
    streakX[i] -= step * streak.speedRatio;
    if (streakX[i] < -streak.w) streakX[i] += SCREEN_W + streak.w;
    lv_obj_set_x(streaks[i], (int)streakX[i]);
  }
}

static void spawn(const RunnerSpawn &spawn) {
  for (Obstacle &obstacle : obstacles) {
    if (obstacle.type) continue;
    obstacle.type = spawn.obstacle;
    obstacle.x = SCREEN_W + sprite(spawn.obstacle->frames[0])->header.w / 2;
    if (spawn.message) showTrialMessage(spawn.message, COLOR_BLACK);
    nextSpawn++;
    return;
  }
}

static void moveObstacles(float step) {
  if (nextSpawn < runner->spawnCount && elapsed >= runner->spawns[nextSpawn].timeMs) spawn(runner->spawns[nextSpawn]);
  for (Obstacle &obstacle : obstacles) {
    if (!obstacle.type) continue;
    obstacle.x -= step * obstacle.type->speedRatio;
    drawObstacle(obstacle);
    const lv_image_dsc_t *image = sprite(obstacle.type->frames[0]);
    if (obstacle.x < -(int)image->header.w / 2) obstacle.type = nullptr;
  }
}

static bool isTouching(const Obstacle &obstacle) {
  if (!obstacle.type) return false;
  const lv_image_dsc_t *image = sprite(obstacle.type->frames[0]);
  const float reach = (runner->hitWidth + image->header.w * HIT_RATIO) / 2;
  return fabsf(obstacle.x - heroX) < reach && heroHeight() < image->header.h * HIT_RATIO;
}

static LevelEvent checkHits() {
  if (invulnerableMsLeft > 0) return LevelEvent::None;
  for (const Obstacle &obstacle : obstacles) {
    if (!isTouching(obstacle)) continue;
    invulnerableMsLeft = INVULNERABLE_MS;
    showTrialMessage(obstacle.type->hitMessage, COLOR_RED);
    Serial.printf("RUNNER hit %s at %u ms\n", obstacle.type->frames[0], (unsigned)elapsed);
    return LevelEvent::Hit;
  }
  return LevelEvent::None;
}

// Temps de jeu écoulé depuis le tour précédent.
static uint32_t takeStep(uint32_t now) {
  if (!started) lastUpdate = now;
  started = true;
  const uint32_t stepMs = LV_MIN(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;
  return stepMs;
}

static float currentSpeed() {
  return runner->startSpeed + (runner->endSpeed - runner->startSpeed) * elapsed / runner->durationMs;
}

LevelEvent updateRunner(uint32_t now) {
  const uint32_t stepMs = takeStep(now);
  elapsed += stepMs;
  if (elapsed >= runner->durationMs) return LevelEvent::Done;
  if (!isFinishing && elapsed >= runner->durationMs - FINISH_MS) {
    isFinishing = true;
    showTrialMessage(runner->endMessage, COLOR_GREEN);
  }

  const float step = currentSpeed() * stepMs;
  distance += step;
  invulnerableMsLeft -= LV_MIN(stepMs, invulnerableMsLeft);
  moveSideways(stepMs);
  updateJump(now);
  moveStreaks(step);
  moveObstacles(step);
  drawHero();
  return checkHits();
}
