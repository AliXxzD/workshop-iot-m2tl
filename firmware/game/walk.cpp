#include "walk.h"

#include "gestures.h"
#include "sprites.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const float WALK_SPEED = 0.12f;       // pixels par ms (120 px/s)
static const int JOY_DEADZONE = 800;         // écart au centre ignoré
static const float PIXELS_PER_FRAME = 10;    // distance entre deux images de la marche
static const uint32_t MAX_STEP_MS = 50;      // après une pause, Kevin ne fait pas de bond
static const int CARPENTER_X = 620;

struct Scene {
  const char *image;
  int groundY;             // sol, sous les pieds
  int startX;              // milieu de Kevin à l'arrivée, qu'il ne peut pas dépasser vers la gauche
  int exitX;               // milieu de Kevin à la sortie
  const char *hint;        // consigne affichée, ou nullptr
  bool hasCarpenter;
};

static const Scene SCENES[WALK_SCENE_COUNT] = {
  {"courtyard", 392,  60, 768, "Joystick : marcher", false},
  {"entrance",  386,  40, 462, nullptr, false},   // sortie : le portail, au milieu
  {"hall",      400, 130, 670, nullptr, false},   // sortie : le pied de l'escalier
  {"workshop",  400, 140, CARPENTER_X - 110, nullptr, true},
};

// ---- Kevin -------------------------------------------------------------------
static const int FRAME_COUNT = 8;

static const lv_image_dsc_t *const WALK_RIGHT[FRAME_COUNT] = {
  &sprite_kevin_right_1, &sprite_kevin_right_2, &sprite_kevin_right_3, &sprite_kevin_right_4,
  &sprite_kevin_right_5, &sprite_kevin_right_6, &sprite_kevin_right_7, &sprite_kevin_right_8
};
static const lv_image_dsc_t *const WALK_LEFT[FRAME_COUNT] = {
  &sprite_kevin_left_1, &sprite_kevin_left_2, &sprite_kevin_left_3, &sprite_kevin_left_4,
  &sprite_kevin_left_5, &sprite_kevin_left_6, &sprite_kevin_left_7, &sprite_kevin_left_8
};

static const Scene *scene;
static lv_obj_t *kevin;
static float kevinX;         // milieu de Kevin
static float walked;         // distance parcourue, choisit l'image de marche
static bool facingLeft;
static uint32_t lastUpdate;

const char *walkImage(int sceneIndex) { return SCENES[sceneIndex].image; }

static void drawKevin(const lv_image_dsc_t *image) {
  if (lv_image_get_src(kevin) != image) lv_image_set_src(kevin, image);
  lv_obj_set_pos(kevin, (int)kevinX - image->header.w / 2, scene->groundY - image->header.h);
}

static void drawKevinIdle() {
  walked = 0;   // la marche repartira du premier pas
  drawKevin(facingLeft ? &sprite_kevin_left_idle : &sprite_kevin_right_idle);
}

static void drawKevinWalking() {
  const int frame = (int)(walked / PIXELS_PER_FRAME) % FRAME_COUNT;
  drawKevin(facingLeft ? WALK_LEFT[frame] : WALK_RIGHT[frame]);
}

static void breathe(void *character, int32_t offset) {
  lv_obj_set_style_translate_y((lv_obj_t *)character, offset, 0);
}

static void createCarpenter(lv_obj_t *parent) {
  lv_obj_t *carpenter = lv_image_create(parent);
  lv_image_set_src(carpenter, &sprite_carpenter);
  lv_obj_set_pos(carpenter, CARPENTER_X - sprite_carpenter.header.w / 2,
                 scene->groundY - sprite_carpenter.header.h);

  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, carpenter);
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

void showWalk(lv_obj_t *parent, int sceneIndex) {
  scene = &SCENES[sceneIndex];
  if (scene->hint) createHint(parent, scene->hint);
  if (scene->hasCarpenter) createCarpenter(parent);

  kevin = lv_image_create(parent);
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

bool updateWalk(uint16_t joyX, uint32_t now) {
  const uint32_t elapsed = LV_MIN(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;

  const int direction = walkDirection(joyX);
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
