#include "climb.h"

#include <Arduino.h>
#include "floors.h"
#include "hud.h"
#include "scaffold.h"
#include "trial.h"   // sprite(), createSprite()
#include "ui.h"

// ---- Difficulté --------------------------------------------------------------

struct ClimbStage {
  const char *background;
  const char *guardian;
  const char *object;         // planche de l'objet lancé par le gardien
  int objectSpeed;            // pixels par seconde
  uint32_t throwIntervalMs;
};

// Un par étage.
static const ClimbStage STAGES[] = {
  {"climb_1", "small_carpenter",   "roll_log",  140, 2600},
  {"climb_2", "small_sweep",       "roll_soot", 152, 2480},
  {"climb_3", "small_clown",       "roll_ball", 164, 2360},
  {"climb_4", "small_farmer",      "roll_hay",  176, 2240},
  {"climb_5", "small_genie",       "roll_vase", 188, 2120},
  {"climb_6", "small_master_goon", "roll_bomb", 200, 2000},
};

// ---- Réglages ----------------------------------------------------------------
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
static const uint32_t HICCUP_PERIOD_MS = 6000;  // ivre : commandes inversées à la fin de chaque période
static const uint32_t HICCUP_MS = 2000;
static const uint32_t HINT_MS = 4000;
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
static const FirstObject FIRST_OBJECTS[] = {{1, 480}, {2, 250}, {2, 600}};

// ---- État --------------------------------------------------------------------
enum class Pose { Walking, Jumping, Climbing };

static const ClimbStage *stage;
static bool drunk;
static bool started;          // premier updateClimb() passé
static uint32_t startTime;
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
static lv_obj_t *hearts;
static int shownLives;
static lv_obj_t *messageBox;
static lv_obj_t *messageLabel;
static const char *shownMessage;

// ---- Commandes ---------------------------------------------------------------

void feedClimb(const gestures::ControllerSample &sample, uint32_t now) {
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

static bool isHiccuping(uint32_t now) {
  return drunk && (now - startTime) % HICCUP_PERIOD_MS >= HICCUP_PERIOD_MS - HICCUP_MS;
}

static int horizontalDirection(uint32_t now) {
  const int direction = joyDirection(joyX, JOY_X_DEADZONE);
  return isHiccuping(now) ? -direction : direction;
}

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
  walkDirection = horizontalDirection(now);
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

static const char *currentMessage(uint32_t now) {
  if (isInvulnerable(now)) return "AÏE !";
  if (isHiccuping(now)) return "*hic*";
  if (now - startTime < HINT_MS) return "Grimpe ! Bouton : sauter";
  return nullptr;
}

static void drawMessage(uint32_t now) {
  const char *message = currentMessage(now);
  if (message == shownMessage) return;
  shownMessage = message;
  setVisible(messageBox, message != nullptr);
  if (!message) return;
  lv_label_set_text(messageLabel, message);
  dropIn(messageBox, 40);
}

static void drawLives(int lives) {
  if (lives == shownLives) return;
  shownLives = lives;
  showHearts(hearts, lives);
}

// ---- Déroulement -------------------------------------------------------------

const char *climbImage(int floorIndex) { return STAGES[floorIndex].background; }

static void createGuardian(lv_obj_t *parent) {
  const lv_image_dsc_t *image = sprite(stage->guardian);
  createSprite(parent, stage->guardian, GUARDIAN_X - image->header.w / 2,
               BEAMS[TOP_LEVEL].y - image->header.h);
}

void showClimb(lv_obj_t *parent, int floorIndex, int lives, bool isDrunk) {
  stage = &STAGES[floorIndex];
  drunk = isDrunk;
  started = false;
  joyX = 0;
  joyY = 0;
  buttonHeld = true;   // l'appui sur Start qui a amené ici n'est pas un saut
  jumpRequested = false;
  strikeDetector = gestures::StrikeDetector();
  walked = 0;

  loadKevin();
  createGuardian(parent);
  createRollingObjects(parent, stage->object);
  for (const FirstObject &object : FIRST_OBJECTS) throwObject(object.level, object.x);
  kevin = lv_image_create(parent);
  placeAtStart();
  drawKevin();

  messageBox = createPanel(parent, 250, 8, 300, 36);
  messageLabel = createLabel(messageBox, "", FONT_TEXT, COLOR_BLACK);
  shownMessage = nullptr;
  setVisible(messageBox, false);

  createAvatars(parent, FLOORS[floorIndex].guardian, isDrunk);
  hearts = createHearts(parent, 600, 10, lives);
  shownLives = lives;
}

static void start(uint32_t now) {
  Serial.printf("CLIMB start %s\n", stage->background);
  started = true;
  startTime = now;
  lastUpdate = now;
  lastThrow = now - stage->throwIntervalMs;   // le gardien lance tout de suite
  hitTime = now - INVULNERABLE_MS;
}

static void updateThrows(uint32_t now) {
  if (now - lastThrow < stage->throwIntervalMs) return;
  if (level == TOP_LEVEL && kevinX < NO_THROW_X) return;
  if (throwObject(TOP_LEVEL, THROW_X)) lastThrow = now;
}

// Touché, Kevin reprend sur la poutre où il était ; s'il grimpait, au pied de l'échelle.
static void hitKevin(uint32_t now) {
  Serial.println("CLIMB hit");
  removeObjectsNear(kevinX, feetY, HIT_CLEARANCE);
  showKevinMissed();
  standOn(level);
  walkDirection = 0;
  hitTime = now;
}

static ClimbEvent checkKevin(uint32_t now) {
  if (!isInvulnerable(now) && isKevinTouched(kevinX, feetY)) {
    hitKevin(now);
    return ClimbEvent::Hit;
  }
  if (level == TOP_LEVEL && kevinX <= REACHED_X) {
    Serial.println("CLIMB reached");
    showKevinScored(now);
    return ClimbEvent::Reached;
  }
  return ClimbEvent::None;
}

ClimbEvent updateClimb(int lives, uint32_t now) {
  if (!started) start(now);
  const uint32_t elapsed = LV_MIN(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;
  if (now - lastSample >= SILENCE_MS) joyX = joyY = 0;

  moveKevin(elapsed, now);
  moveRollingObjects(stage->objectSpeed, elapsed);
  updateThrows(now);
  const ClimbEvent event = checkKevin(now);

  drawLives(lives);
  updateAvatars(now);
  drawKevin();
  blinkKevin(now);
  drawMessage(now);
  return event;
}
