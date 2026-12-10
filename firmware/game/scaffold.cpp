#include "scaffold.h"

#include <Arduino.h>
#include "trial.h"   // createSprite()

// ---- Réglages ----------------------------------------------------------------
static const int OBJECT_COUNT = 7;           // assez pour lancer régulièrement à tous les étages
static const int FALL_SPEED = 250;           // pixels par seconde
static const int LADDER_ODDS = 4;            // un objet sur 4 descend par l'échelle
static const int OBJECT_SIZE = 36;
static const int OBJECT_RADIUS = OBJECT_SIZE / 2;
static const int KEVIN_HALF_HEIGHT = 32;
// Écart entre les milieux de Kevin et d'un objet en dessous duquel ils se touchent : environ
// 50 % de la taille des sprites, pour pardonner les frôlements.
static const int TOUCH_X = 18;
static const int TOUCH_Y = 26;

// ---- Objets ------------------------------------------------------------------

struct RollingObject {
  lv_obj_t *image;
  bool active;
  bool falling;   // vers la poutre level - 1
  int level;      // poutre où il roule, ou qu'il vient de quitter
  float x;        // milieu
  float y;        // bas
};

static RollingObject objects[OBJECT_COUNT];

// Les objets vont à droite sur la poutre du haut, puis changent de sens à chaque niveau.
static int rollDirection(int level) { return (TOP_LEVEL - level) % 2 == 0 ? 1 : -1; }

static void drawObject(const RollingObject &object) {
  static const float TENTHS_PER_RADIAN = 572.96f;
  lv_obj_set_pos(object.image, (int)object.x - OBJECT_RADIUS, (int)object.y - OBJECT_SIZE);
  lv_image_set_rotation(object.image, (int)(object.x / OBJECT_RADIUS * TENTHS_PER_RADIAN));
}

static void removeObject(RollingObject &object) {
  object.active = false;
  lv_obj_add_flag(object.image, LV_OBJ_FLAG_HIDDEN);
}

void createRollingObjects(lv_obj_t *parent, const char *spriteName) {
  for (RollingObject &object : objects) {
    object.image = createSprite(parent, spriteName, 0, 0);
    removeObject(object);
  }
}

bool throwObject(float x) {
  for (RollingObject &object : objects) {
    if (object.active) continue;
    object = {object.image, true, false, TOP_LEVEL, x, (float)BEAMS[TOP_LEVEL].y};
    drawObject(object);
    lv_obj_remove_flag(object.image, LV_OBJ_FLAG_HIDDEN);
    return true;
  }
  return false;
}

void clearRollingObjects() {
  for (RollingObject &object : objects) removeObject(object);
}

// ---- Mouvement ---------------------------------------------------------------

static bool isPastEnd(const RollingObject &object) {
  const Beam &beam = BEAMS[object.level];
  return object.x < beam.left - OBJECT_RADIUS || object.x > beam.right + OBJECT_RADIUS;
}

// Vrai si l'objet vient de passer au-dessus de l'échelle qui descend de sa poutre.
static bool hasCrossedLadder(const RollingObject &object, float previousX) {
  if (object.level == 0) return false;
  const int ladderX = LADDERS[object.level - 1];
  return (previousX < ladderX) != (object.x < ladderX);
}

static void roll(RollingObject &object, float distance) {
  const float previousX = object.x;
  object.x += rollDirection(object.level) * distance;
  if (hasCrossedLadder(object, previousX) && random(LADDER_ODDS) == 0) {
    object.x = LADDERS[object.level - 1];
    object.falling = true;
  } else if (isPastEnd(object)) {
    if (object.level == 0) removeObject(object);   // sorti de l'écran
    else object.falling = true;
  }
}

static void fall(RollingObject &object, float distance) {
  const int groundY = BEAMS[object.level - 1].y;
  object.y += distance;
  if (object.y < groundY) return;
  object.y = groundY;
  object.level--;
  object.falling = false;
}

void moveRollingObjects(int rollSpeed, uint32_t elapsedMs) {
  for (RollingObject &object : objects) {
    if (!object.active) continue;
    if (object.falling) fall(object, FALL_SPEED * elapsedMs / 1000.0f);
    else roll(object, rollSpeed * elapsedMs / 1000.0f);
    drawObject(object);
  }
}

// ---- Collision ---------------------------------------------------------------

bool isKevinTouched(float x, float feetY) {
  const float kevinY = feetY - KEVIN_HALF_HEIGHT;
  for (const RollingObject &object : objects) {
    if (!object.active) continue;
    const float objectY = object.y - OBJECT_RADIUS;
    if (fabsf(object.x - x) < TOUCH_X && fabsf(objectY - kevinY) < TOUCH_Y) return true;
  }
  return false;
}
