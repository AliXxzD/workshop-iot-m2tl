#include "walk.h"

#include <Arduino.h>
#include "ambiance.h"
#include "gestures.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const float WALK_SPEED = 0.12f;       // pixels par ms (120 px/s)
static const int JOY_DEADZONE = 800;         // écart au centre ignoré
static const float PIXELS_PER_FRAME = 10;    // distance entre deux images de la marche
static const uint32_t MAX_STEP_MS = 50;      // après une pause, Kevin ne fait pas de bond
static const int FRAME_COUNT = 8;            // images de la marche
static const uint32_t HICCUP_PERIOD_MS = 6000;   // ivre : un hoquet par période...
static const uint32_t HICCUP_MS = 2000;          // ... pendant lequel gauche et droite s'inversent

static const Scene *scene;
static bool isDrunk;
static uint32_t sceneStart;
static lv_obj_t *kevin;
static lv_obj_t *hiccupBox;
static float kevinX;         // milieu de Kevin
static float walked;         // distance parcourue, choisit l'image de marche
static bool facingLeft;
static uint32_t lastUpdate;

// ---- Kevin -------------------------------------------------------------------

// Image de la marche, de 1 à FRAME_COUNT.
static const lv_image_dsc_t *walkSprite(bool left, int frame) {
  char name[24];
  snprintf(name, sizeof(name), "%s_%s_%d", isDrunk ? "drunk" : "kevin", left ? "left" : "right", frame);
  return sprite(name);
}

static const lv_image_dsc_t *idleSprite(bool left) {
  if (isDrunk) return walkSprite(left, 2);   // pieds joints
  return sprite(left ? "kevin_left_idle" : "kevin_right_idle");
}

// Charge toutes les images de Kevin : pendant la marche, chaque chargement ferait une saccade.
static void loadKevin() {
  for (bool left : {false, true}) {
    idleSprite(left);
    for (int frame = 1; frame <= FRAME_COUNT; frame++) walkSprite(left, frame);
  }
}

static void drawKevin(const lv_image_dsc_t *image) {
  if (lv_image_get_src(kevin) != image) lv_image_set_src(kevin, image);
  lv_obj_set_pos(kevin, (int)kevinX - image->header.w / 2, scene->groundY - image->header.h);
  lv_obj_set_pos(hiccupBox, (int)kevinX + 10, scene->groundY - image->header.h - 40);
}

static void drawKevinIdle() {
  walked = 0;   // la marche repartira du premier pas
  drawKevin(idleSprite(facingLeft));
}

static void drawKevinWalking() {
  const int frame = (int)(walked / PIXELS_PER_FRAME) % FRAME_COUNT + 1;
  drawKevin(walkSprite(facingLeft, frame));
}

// ---- Décor -------------------------------------------------------------------

static void breathe(void *character, int32_t offset) {
  lv_obj_set_style_translate_y((lv_obj_t *)character, offset, 0);
}

static void createGuardian(lv_obj_t *parent) {
  const lv_image_dsc_t *image = sprite(scene->guardian);
  lv_obj_t *guardian = createSprite(parent, scene->guardian, scene->guardianX - image->header.w / 2,
                                    scene->groundY - image->header.h);
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, guardian);
  lv_anim_set_exec_cb(&anim, breathe);
  lv_anim_set_values(&anim, 0, -4);
  lv_anim_set_duration(&anim, 1000);
  lv_anim_set_reverse_duration(&anim, 1000);
  lv_anim_set_repeat_count(&anim, LV_ANIM_REPEAT_INFINITE);
  lv_anim_start(&anim);
}

static void createHint(lv_obj_t *parent, const char *text) {
  lv_obj_t *box = createBox(parent, 20, 214, 220, 40, COLOR_CREAM, 3);
  lv_obj_set_style_radius(box, 12, 0);
  createLabel(box, text, FONT_TEXT, COLOR_BLACK);
}

static void createHiccupBox(lv_obj_t *parent) {
  hiccupBox = createBox(parent, 0, 0, 80, 34, COLOR_CREAM, 3);
  lv_obj_set_style_radius(hiccupBox, 12, 0);
  createLabel(hiccupBox, "*hic*", FONT_TEXT, COLOR_BLACK);
  setVisible(hiccupBox, false);
}

// ---- Marche ------------------------------------------------------------------

void showWalk(lv_obj_t *parent, const Scene &newScene, bool drunk) {
  scene = &newScene;
  isDrunk = drunk;
  sceneStart = millis();
  loadKevin();
  showAmbiance(parent, scene->image);
  if (scene->hint) createHint(parent, scene->hint);
  if (scene->guardian) createGuardian(parent);

  kevin = lv_image_create(parent);
  createHiccupBox(parent);
  kevinX = scene->startX;
  facingLeft = false;
  drawKevinIdle();
}

// -1 vers la gauche, 1 vers la droite, 0 à l'arrêt.
static int walkDirection(uint16_t joyX) {
  const int offset = gestures::joyOffset(joyX);
  if (offset > JOY_DEADZONE) return 1;
  if (offset < -JOY_DEADZONE) return -1;
  return 0;
}

// Vrai à la fin de chaque période, si Kevin est ivre.
static bool isHiccuping(uint32_t now) {
  return isDrunk && (now - sceneStart) % HICCUP_PERIOD_MS >= HICCUP_PERIOD_MS - HICCUP_MS;
}

bool updateWalk(uint16_t joyX, uint32_t now) {
  const uint32_t elapsed = LV_MIN(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;

  const bool hiccuping = isHiccuping(now);
  setVisible(hiccupBox, hiccuping);
  const int direction = hiccuping ? -walkDirection(joyX) : walkDirection(joyX);
  if (direction == 0) {
    drawKevinIdle();
    return false;
  }
  facingLeft = direction < 0;
  kevinX += direction * WALK_SPEED * elapsed;
  walked += WALK_SPEED * elapsed;
  if (kevinX < scene->startX) kevinX = scene->startX;
  drawKevinWalking();
  return kevinX >= scene->exitX;
}
