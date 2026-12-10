#include "shaft_ropes.h"

#include <Arduino.h>
#include "trial.h"   // sprite(), createSprite()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t FIRST_DANGER_MS = 1200;
static const uint32_t WARNING_MS = 800;       // « ! » avant la chute
static const uint32_t RETRY_MS = 200;         // danger injuste : on en essaie un autre
static const int AIMED_PCT = 65;              // dangers qui visent la corde de Kevin, en %
static const uint32_t SHAKE_MS = 1000;        // la corde tremble avant de casser
static const uint32_t SHAKE_STEP_MS = 70;
static const int SHAKE_WIDTH = 3;
static const uint32_t MISSING_MS = 2200;      // une corde cassée revient après ce délai
static const int BREAK_SPEED = 900;           // chute de la corde cassée, en pixels par seconde

static const int OBJECT_COUNT = 4;            // objets qui tombent en même temps au plus
static const int SCREEN_HEIGHT = 480;
static const int WARNING_Y = 92;
// Écarts entre les milieux de Kevin et d'un objet en dessous desquels ils se touchent : environ
// 55 % de la taille des sprites, pour pardonner les frôlements.
static const int TOUCH_X = 23;
static const int TOUCH_Y = 30;

// ---- État --------------------------------------------------------------------
enum class RopeState { Solid, Shaking, Missing };

struct Rope {
  lv_obj_t *column;    // morceaux empilés
  lv_obj_t *warning;   // « ! »
  RopeState state;
  uint32_t stateStart;
};

struct FallingObject {
  lv_obj_t *image;
  bool active;         // annoncé ou en chute
  int rope;
  uint32_t fallStart;
  float y;             // milieu
};

static const ShaftTheme *theme;
static Rope ropes[ROPE_COUNT];
static FallingObject objects[OBJECT_COUNT];
static uint32_t nextDanger;

static bool isTime(uint32_t now, uint32_t date) { return (int32_t)(now - date) >= 0; }

// ---- Création ----------------------------------------------------------------

static lv_obj_t *createColumn(lv_obj_t *parent, int x) {
  const lv_image_dsc_t *piece = sprite(theme->rope);
  lv_obj_t *column = createBox(parent, x - piece->header.w / 2, 0, piece->header.w, SCREEN_HEIGHT, COLOR_BLACK, 0);
  lv_obj_set_style_bg_opa(column, LV_OPA_TRANSP, 0);
  for (int y = 0; y < SCREEN_HEIGHT; y += piece->header.h) createSprite(column, theme->rope, 0, y);
  return column;
}

static lv_obj_t *createWarning(lv_obj_t *parent, int x) {
  lv_obj_t *warning = createBox(parent, x - 17, WARNING_Y, 34, 40, COLOR_CREAM, 3);
  createLabel(warning, "!", FONT_BOLD, COLOR_RED);
  setVisible(warning, false);
  return warning;
}

void createRopes(lv_obj_t *parent, const ShaftTheme &newTheme) {
  theme = &newTheme;
  for (int i = 0; i < ROPE_COUNT; i++) {
    ropes[i] = {createColumn(parent, ROPE_X[i]), nullptr, RopeState::Solid, 0};
  }
}

void createFallingObjects(lv_obj_t *parent) {
  preloadSprites({theme->objects[0], theme->objects[1]});
  for (FallingObject &object : objects) {
    object = {createSprite(parent, theme->objects[0], 0, 0)};
    setVisible(object.image, false);
  }
  for (int i = 0; i < ROPE_COUNT; i++) ropes[i].warning = createWarning(parent, ROPE_X[i]);
}

void startRopes(uint32_t now) { nextDanger = now + FIRST_DANGER_MS; }

// ---- Dangers à venir ---------------------------------------------------------

// Pour chaque corde : menacée par un objet, ou cassée (ou sur le point de casser).
struct Outlook {
  bool threatened[ROPE_COUNT] = {};
  bool broken[ROPE_COUNT] = {};
};

static Outlook currentOutlook() {
  Outlook outlook;
  for (const FallingObject &object : objects) {
    const bool isPast = object.y > KEVIN_Y + 2 * TOUCH_Y;
    if (object.active && !isPast) outlook.threatened[object.rope] = true;
  }
  for (int i = 0; i < ROPE_COUNT; i++) outlook.broken[i] = ropes[i].state != RopeState::Solid;
  return outlook;
}

// Vrai si chaque groupe de cordes voisines entières en compte au moins une sans menace.
static bool isFair(const Outlook &outlook) {
  bool hasRope = false;   // dans le groupe en cours
  bool hasSafeRope = false;
  for (int i = 0; i <= ROPE_COUNT; i++) {
    if (i < ROPE_COUNT && !outlook.broken[i]) {
      hasRope = true;
      if (!outlook.threatened[i]) hasSafeRope = true;
      continue;
    }
    if (hasRope && !hasSafeRope) return false;
    hasRope = hasSafeRope = false;
  }
  return true;
}

static int freeObjectCount() {
  int count = 0;
  for (const FallingObject &object : objects) count += !object.active;
  return count;
}

static void dropObject(int rope, uint32_t now) {
  for (FallingObject &object : objects) {
    if (object.active) continue;
    lv_image_set_src(object.image, sprite(theme->objects[random(2)]));
    object = {object.image, true, rope, now + WARNING_MS, -(float)lv_image_get_src_height(object.image)};
    return;
  }
}

// Menace une corde ou deux ; faux si ce serait injuste.
static bool threatenRopes(int firstRope, uint32_t now) {
  const bool isDouble = random(100) < theme->doubleWavePct;
  const int secondRope = (firstRope + 1 + random(ROPE_COUNT - 1)) % ROPE_COUNT;
  Outlook outlook = currentOutlook();
  if (outlook.broken[firstRope] || freeObjectCount() < 2) return false;
  outlook.threatened[firstRope] = true;
  if (isDouble) outlook.threatened[secondRope] = true;
  if (!isFair(outlook)) return false;

  dropObject(firstRope, now);
  if (isDouble) dropObject(secondRope, now);
  return true;
}

static void setState(Rope &rope, RopeState state, uint32_t now) {
  rope.state = state;
  rope.stateStart = now;
}

// Fait trembler une corde, qui cassera ; faux si ce serait injuste.
static bool breakRope(int rope, uint32_t now) {
  for (const Rope &other : ropes) {
    if (other.state != RopeState::Solid) return false;   // une seule à la fois
  }
  Outlook outlook = currentOutlook();
  outlook.broken[rope] = true;
  if (!isFair(outlook)) return false;
  setState(ropes[rope], RopeState::Shaking, now);
  return true;
}

static void launchDanger(int kevinRope, uint32_t now) {
  const int rope = random(100) < AIMED_PCT ? kevinRope : random(ROPE_COUNT);
  const bool isBreak = random(100) < theme->breakPct;
  const bool launched = isBreak ? breakRope(rope, now) : threatenRopes(rope, now);
  nextDanger = now + (launched ? theme->waveIntervalMs : RETRY_MS);
}

// ---- Mouvement ---------------------------------------------------------------

static void moveObject(FallingObject &object, uint32_t elapsedMs, uint32_t now) {
  if (!object.active || !isTime(now, object.fallStart)) return;
  object.y += theme->fallSpeed * elapsedMs / 1000.0f;
  const lv_image_dsc_t *image = (const lv_image_dsc_t *)lv_image_get_src(object.image);
  lv_obj_set_pos(object.image, ROPE_X[object.rope] - image->header.w / 2, (int)object.y - image->header.h / 2);
  object.active = object.y < SCREEN_HEIGHT + image->header.h / 2;
  setVisible(object.image, object.active);
}

static void showWarnings(uint32_t now) {
  bool isWarned[ROPE_COUNT] = {};
  for (const FallingObject &object : objects) {
    if (object.active && !isTime(now, object.fallStart)) isWarned[object.rope] = true;
  }
  for (int i = 0; i < ROPE_COUNT; i++) setVisible(ropes[i].warning, isWarned[i]);
}

static void drawRope(int index, uint32_t now) {
  const Rope &rope = ropes[index];
  const uint32_t age = now - rope.stateStart;
  const int restX = ROPE_X[index] - sprite(theme->rope)->header.w / 2;
  const bool isShaking = rope.state == RopeState::Shaking;
  const bool isMissing = rope.state == RopeState::Missing;
  lv_obj_set_x(rope.column, isShaking && (age / SHAKE_STEP_MS) % 2 == 0 ? restX + SHAKE_WIDTH : restX);
  lv_obj_set_y(rope.column, isMissing ? LV_MIN((int)(BREAK_SPEED * age / 1000), SCREEN_HEIGHT) : 0);
}

static void updateRope(Rope &rope, uint32_t now) {
  const uint32_t age = now - rope.stateStart;
  if (rope.state == RopeState::Shaking && age >= SHAKE_MS) setState(rope, RopeState::Missing, now);
  else if (rope.state == RopeState::Missing && age >= MISSING_MS) setState(rope, RopeState::Solid, now);
}

void updateRopes(int kevinRope, uint32_t elapsedMs, uint32_t now) {
  if (isTime(now, nextDanger)) launchDanger(kevinRope, now);
  for (FallingObject &object : objects) moveObject(object, elapsedMs, now);
  showWarnings(now);
  for (int i = 0; i < ROPE_COUNT; i++) {
    updateRope(ropes[i], now);
    drawRope(i, now);
  }
}

// ---- Pour Kevin --------------------------------------------------------------

bool canHold(int rope) {
  return rope >= 0 && rope < ROPE_COUNT && ropes[rope].state != RopeState::Missing;
}

int refugeFrom(int rope) {
  const int left = rope - 1;
  const int right = rope + 1;
  if (!canHold(left)) return right;
  if (!canHold(right)) return left;
  return currentOutlook().threatened[left] ? right : left;
}

bool isHitByObject(float x, float y) {
  for (const FallingObject &object : objects) {
    if (object.active && fabsf(ROPE_X[object.rope] - x) < TOUCH_X && fabsf(object.y - y) < TOUCH_Y) return true;
  }
  return false;
}
