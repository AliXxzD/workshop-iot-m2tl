// Niveau de l'étage 1 : Kevin grimpe un échafaudage pendant que le gardien lui lance des objets.
#include "level.h"

#include <Arduino.h>
#include "scaffold.h"
#include "trial.h"   // sprite(), createSprite(), showTrialMessage()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const char *const GUARDIAN = "small_carpenter";
static const char *const OBJECT = "roll_log";   // planche de l'objet lancé par le gardien
static const int OBJECT_SPEED = 140;            // pixels par seconde
static const uint32_t THROW_INTERVAL_MS = 4600;
static const float WALK_SPEED = 0.135f;         // pixels par ms (135 px/s)
static const float CLIMB_SPEED = 0.09f;
static const int JUMP_HEIGHT = 45;
static const uint32_t JUMP_MS = 550;
static const uint32_t JUMP_REQUEST_MS = 150;    // saut demandé juste avant de pouvoir sauter : gardé
static const int JOY_X_DEADZONE = 800;          // écart au centre ignoré
static const int JOY_Y_DEADZONE = 1200;
static const int LADDER_REACH = 24;             // distance à laquelle Kevin attrape une échelle
static const uint32_t INVULNERABLE_MS = 1500;   // après un coup
static const uint32_t BLINK_MS = 100;
static const uint32_t SILENCE_MS = 500;         // sans échantillon : joystick au repos
static const uint32_t MAX_STEP_MS = 50;         // après une pause, rien ne fait de bond

static const float PIXELS_PER_WALK_FRAME = 7;
static const float PIXELS_PER_CLIMB_FRAME = 6;
static const int FRAME_COUNT = 8;

// ---- Placement (pixels) ------------------------------------------------------
static const int START_X = 60;
static const int BEAM_MARGIN = 18;     // Kevin s'arrête à cette distance du bout d'une poutre
static const int GUARDIAN_X = 130;     // milieu du gardien, sur la poutre du haut
static const int THROW_X = 170;
static const int REACHED_X = 190;      // Kevin touche le gardien
static const int NO_THROW_X = 300;     // sur la poutre du haut, plus de lancer à bout portant
static const int HIT_CLEARANCE = 250;  // touché, Kevin n'a plus d'objet à moins de cette distance

// Objets qui roulent déjà au lever du rideau, loin de Kevin ; le premier l'oblige à sauter dès
// la poutre du bas.
struct FirstObject {
  int level;
  int x;
};
static const FirstObject FIRST_OBJECTS[] = {{1, 480}, {2, 600}};

// ---- État --------------------------------------------------------------------
enum class Pose { Walking, Jumping, Climbing };

static bool started;          // premier updateClimb() passé
static uint32_t lastUpdate;
static uint32_t lastThrow;
static uint32_t hitTime;

static Pose pose;
static int level;             // poutre où se tient Kevin
static int ladder;            // échelle qu'il grimpe
static float kevinX;          // milieu
static float feetY;
static float walked;          // distance parcourue, choisit l'image de marche
static int walkDirection;     // -1 à gauche, 1 à droite, 0 à l'arrêt ; gardée pendant un saut
static bool facingLeft;
static uint32_t jumpStart;

static int joyX;              // écarts au centre
static int joyY;
static uint32_t lastSample;
static bool buttonHeld;
static bool jumpRequested;
static uint32_t jumpRequestTime;
static gestures::StrikeDetector strikeDetector;

static lv_obj_t *kevin;

// ---- Commandes ---------------------------------------------------------------

static void feedClimb(const gestures::ControllerSample &sample, uint32_t now) {
  joyX = gestures::joyOffset(sample.joy_x);
  joyY = gestures::joyOffset(sample.joy_y);
  lastSample = now;

  const bool pressed = sample.button && !buttonHeld;
  buttonHeld = sample.button;
  const bool struck = strikeDetector.update(sample, now);
  if (pressed || struck) {
    jumpRequested = true;
    jumpRequestTime = now;
  }
}

// -1, 0 ou 1 selon l'écart du joystick au centre.
static int joyDirection(int offset, int deadzone) {
  if (offset > deadzone) return 1;
  if (offset < -deadzone) return -1;
  return 0;
}

static int horizontalDirection() { return joyDirection(joyX, JOY_X_DEADZONE); }
static int verticalDirection() { return joyDirection(joyY, JOY_Y_DEADZONE); }   // 1 vers le haut

static bool takeJumpRequest(uint32_t now) {
  const bool jump = jumpRequested && now - jumpRequestTime < JUMP_REQUEST_MS;
  jumpRequested = false;
  return jump;
}

// ---- Kevin -------------------------------------------------------------------

static void standOn(int newLevel) {
  pose = Pose::Walking;
  level = newLevel;
  feetY = BEAMS[level].y;
}

static void placeAtStart() {
  standOn(0);
  kevinX = START_X;
  walkDirection = 0;
  facingLeft = false;
}

static void moveSideways(uint32_t elapsed) {
  if (walkDirection == 0) return;
  const Beam &beam = BEAMS[level];
  const float distance = WALK_SPEED * elapsed;
  kevinX = constrain(kevinX + walkDirection * distance, (float)beam.left + BEAM_MARGIN,
                     (float)beam.right - BEAM_MARGIN);
  walked += distance;
  facingLeft = walkDirection < 0;
}

// Attrape l'échelle qui va dans le sens du joystick, s'il y en a une tout près.
static bool grabLadder() {
  const int direction = verticalDirection();
  if (direction == 0) return false;
  const int index = direction > 0 ? level : level - 1;
  if (index < 0 || index >= TOP_LEVEL || fabsf(kevinX - LADDERS[index]) > LADDER_REACH) return false;
  pose = Pose::Climbing;
  ladder = index;
  kevinX = LADDERS[index];
  return true;
}

static void updateWalking(uint32_t elapsed, uint32_t now) {
  if (grabLadder()) return;
  walkDirection = horizontalDirection();
  moveSideways(elapsed);
  if (takeJumpRequest(now)) {
    pose = Pose::Jumping;
    jumpStart = now;
  }
}

static void updateJumping(uint32_t elapsed, uint32_t now) {
  moveSideways(elapsed);
  const float progress = (float)(now - jumpStart) / JUMP_MS;   // de 0 à 1
  if (progress >= 1) {
    standOn(level);
    return;
  }
  feetY = BEAMS[level].y - JUMP_HEIGHT * 4 * progress * (1 - progress);   // parabole
}

static void updateClimbing(uint32_t elapsed) {
  feetY -= verticalDirection() * CLIMB_SPEED * elapsed;
  if (feetY <= BEAMS[ladder + 1].y) standOn(ladder + 1);
  else if (feetY >= BEAMS[ladder].y) standOn(ladder);
}

static void moveKevin(uint32_t elapsed, uint32_t now) {
  switch (pose) {
    case Pose::Walking:  updateWalking(elapsed, now); break;
    case Pose::Jumping:  updateJumping(elapsed, now); break;
    case Pose::Climbing: updateClimbing(elapsed); break;
  }
}

// ---- Dessin ------------------------------------------------------------------

static int frameNumber(float distance, float pixelsPerFrame) {
  return (int)(distance / pixelsPerFrame) % FRAME_COUNT + 1;
}

// Charge toutes les images de Kevin : en cours de jeu, chaque chargement ferait une saccade.
static void loadKevin() {
  preloadSprites({"small_idle_left", "small_idle_right", "small_jump_left", "small_jump_right"});
  for (int frame = 1; frame <= FRAME_COUNT; frame++) {
    for (const char *animation : {"left", "right", "climb"}) {
      char name[24];
      snprintf(name, sizeof(name), "small_%s_%d", animation, frame);
      sprite(name);
    }
  }
}

static const lv_image_dsc_t *kevinImage() {
  const char *side = facingLeft ? "left" : "right";
  char name[24];
  if (pose == Pose::Jumping) snprintf(name, sizeof(name), "small_jump_%s", side);
  else if (pose == Pose::Climbing) snprintf(name, sizeof(name), "small_climb_%d", frameNumber(feetY, PIXELS_PER_CLIMB_FRAME));
  else if (walkDirection == 0) snprintf(name, sizeof(name), "small_idle_%s", side);
  else snprintf(name, sizeof(name), "small_%s_%d", side, frameNumber(walked, PIXELS_PER_WALK_FRAME));
  return sprite(name);
}

static bool isInvulnerable(uint32_t now) { return now - hitTime < INVULNERABLE_MS; }

static void drawKevin() {
  const lv_image_dsc_t *image = kevinImage();
  if (lv_image_get_src(kevin) != image) lv_image_set_src(kevin, image);
  lv_obj_set_pos(kevin, (int)kevinX - image->header.w / 2, (int)feetY - image->header.h);
}

static void blinkKevin(uint32_t now) {
  setVisible(kevin, !isInvulnerable(now) || (now / BLINK_MS) % 2 == 1);
}

// ---- Déroulement -------------------------------------------------------------

static void createGuardian(lv_obj_t *parent) {
  const lv_image_dsc_t *image = sprite(GUARDIAN);
  createSprite(parent, GUARDIAN, GUARDIAN_X - image->header.w / 2, BEAMS[TOP_LEVEL].y - image->header.h);
}

static void showClimb(lv_obj_t *parent) {
  started = false;
  joyX = 0;
  joyY = 0;
  buttonHeld = true;   // l'appui sur Start qui a amené ici n'est pas un saut
  jumpRequested = false;
  strikeDetector = gestures::StrikeDetector();
  walked = 0;

  loadKevin();
  createGuardian(parent);
  createRollingObjects(parent, OBJECT);
  for (const FirstObject &object : FIRST_OBJECTS) throwObject(object.level, object.x);
  kevin = lv_image_create(parent);
  placeAtStart();
  drawKevin();
}

static void start(uint32_t now) {
  started = true;
  lastUpdate = now;
  lastThrow = now - THROW_INTERVAL_MS;   // le gardien lance tout de suite
  hitTime = now - INVULNERABLE_MS;
}

static void updateThrows(uint32_t now) {
  if (now - lastThrow < THROW_INTERVAL_MS) return;
  if (level == TOP_LEVEL && kevinX < NO_THROW_X) return;
  if (throwObject(TOP_LEVEL, THROW_X)) lastThrow = now;
}

// Touché, Kevin reprend sur la poutre où il était ; s'il grimpait, au pied de l'échelle.
static void hitKevin(uint32_t now) {
  removeObjectsNear(kevinX, feetY, HIT_CLEARANCE);
  showTrialMessage("AÏE !", COLOR_RED);
  standOn(level);
  walkDirection = 0;
  hitTime = now;
}

static LevelEvent checkKevin(uint32_t now) {
  if (!isInvulnerable(now) && isKevinTouched(kevinX, feetY)) {
    hitKevin(now);
    return LevelEvent::Hit;
  }
  return level == TOP_LEVEL && kevinX <= REACHED_X ? LevelEvent::Done : LevelEvent::None;
}

static LevelEvent updateClimb(uint32_t now) {
  if (!started) start(now);
  const uint32_t elapsed = LV_MIN(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;
  if (now - lastSample >= SILENCE_MS) joyX = joyY = 0;

  moveKevin(elapsed, now);
  moveRollingObjects(OBJECT_SPEED, elapsed);
  updateThrows(now);
  const LevelEvent event = checkKevin(now);

  drawKevin();
  blinkKevin(now);
  return event;
}

const Level KONG_LEVEL = {
  .name = "kong",
  .background = "climb_1",
  .goal = "Grimpe tout en haut, jusqu'au charpentier. Prends ton temps : il n'y a pas de chrono.",
  .gesture = "Joystick : marcher, et grimper aux échelles.\nBouton ou coup sec : sauter un rondin.",
  .hint = Hint::RunAndJump,
  .warning = "Le charpentier lance des rondins.\n2 chocs = 1 cœur perdu.",
  .show = showClimb,
  .feed = feedClimb,
  .update = updateClimb,
};
