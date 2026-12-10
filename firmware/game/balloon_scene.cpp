#include "balloon_scene.h"

#include "actors.h"
#include "trial.h"   // sprite(), createSprite(), preloadSprites()
#include "ui.h"

// ---- Placement (pixels) ------------------------------------------------------
static const int GROUND_Y = 408;
static const int KEVIN_X = 245;
static const int CLOWN_X = 500;
static const int BALLOON_CENTER_X = 455;
static const int BALLOON_Y = 168;             // ballon dégonflé
static const int BALLOON_LIFT = 40;           // montée du ballon à 100 %
static const int POP_CENTER_X = 400;
static const int POP_Y = 140;
static const int SWORD_Y = 160;
static const int SWORD_DROP = 60;             // hauteur de chute du sabre
static const int BREATH_X = 285;              // bouche de Kevin
static const int BREATH_Y = 258;
static const int BREATH_LENGTH = 140;
static const int NOSE_X = 490;                // nez du clown
static const int NOSE_Y = 265;
static const int GAUGE_X = 664;
static const int GAUGE_Y = 124;
static const int GAUGE_W = 48;
static const int GAUGE_H = 300;

static const uint32_t WOBBLE_MS = 50;
static const uint32_t BREATH_MS = 450;        // trajet d'une bouffée d'air
static const uint32_t BITS_MS = 450;
static const uint32_t BOUNCE_MS = 600;

static const uint32_t BALLOON_COLOR = 0xFF3478;
static const uint32_t SNOT_COLOR = 0x9ED36A;
static const char *const BALLOON_IMAGES[] = {"balloon_1", "balloon_2", "balloon_3"};
static const int IMAGE_STEPS[] = {0, GREEN_LOW / 2, GREEN_LOW, 100};   // pression au début de chaque image
static const int IMAGE_GROWTH_PCT = 40;       // élargissement avant de passer à l'image suivante

static const int BREATH_COUNT = 3;
static const int BREATH_SIZE = 14;
static const int BIT_COUNT = 6;               // morceaux projetés : caoutchouc, postillons, étincelles
static const int BIT_SIZE = 12;
static const int BIT_PATHS[BIT_COUNT][2] = {{-90, -20}, {-60, -70}, {-20, 40}, {25, -85}, {65, -45}, {-110, 30}};

// ---- État --------------------------------------------------------------------
static int shownImage;         // indice dans BALLOON_IMAGES
static int bitsX, bitsY;       // départ des morceaux projetés

static lv_obj_t *balloon;
static lv_obj_t *popped;
static lv_obj_t *sword;
static lv_obj_t *gaugeFill;
static lv_obj_t *breaths[BREATH_COUNT];
static lv_obj_t *bits[BIT_COUNT];

// ---- Création ----------------------------------------------------------------

// Abscisse d'un sprite de milieu centerX.
static int leftOf(const char *name, int centerX) { return centerX - sprite(name)->header.w / 2; }

static lv_obj_t *createHiddenSprite(lv_obj_t *parent, const char *name, int centerX, int y) {
  lv_obj_t *image = createSprite(parent, name, leftOf(name, centerX), y);
  setVisible(image, false);
  return image;
}

static lv_obj_t *createHiddenDot(lv_obj_t *parent, int size, uint32_t color) {
  lv_obj_t *dot = createBox(parent, 0, 0, size, size, color, 2);
  lv_obj_set_style_radius(dot, LV_RADIUS_CIRCLE, 0);
  setVisible(dot, false);
  return dot;
}

static void createPressureGauge(lv_obj_t *parent) {
  lv_obj_t *gauge = createGauge(parent, GAUGE_X, GAUGE_Y, GAUGE_W, GAUGE_H);
  createBox(gauge, 0, GAUGE_H * (100 - GREEN_HIGH) / 100, GAUGE_W,
            GAUGE_H * (GREEN_HIGH - GREEN_LOW) / 100, COLOR_GREEN, 0);
  gaugeFill = createGaugeFill(gauge, BALLOON_COLOR);
  lv_obj_set_size(gaugeFill, lv_pct(50), 0);   // plus étroit : le vert reste visible
  lv_obj_set_align(gaugeFill, LV_ALIGN_BOTTOM_MID);
}

void createBalloonScene(lv_obj_t *parent) {
  preloadSprites({"balloon_2", "balloon_3", "act_blow_2", "clown_laugh", "clown_hurt"});
  createKevin(parent, "blow", KEVIN_X, GROUND_Y);
  popped = createHiddenSprite(parent, "balloon_pop", POP_CENTER_X, POP_Y);
  createGuardian(parent, "clown", CLOWN_X, GROUND_Y);
  shownImage = 0;
  balloon = createSprite(parent, BALLOON_IMAGES[0], leftOf(BALLOON_IMAGES[0], BALLOON_CENTER_X), BALLOON_Y);
  sword = createHiddenSprite(parent, "balloon_sword", BALLOON_CENTER_X, SWORD_Y);
  for (lv_obj_t *&breath : breaths) breath = createHiddenDot(parent, BREATH_SIZE, COLOR_WHITE);
  for (lv_obj_t *&bit : bits) bit = createHiddenDot(parent, BIT_SIZE, BALLOON_COLOR);
  createPressureGauge(parent);
}

// ---- Ballon ------------------------------------------------------------------

// Épaissit le ballon : chaque image s'élargit jusqu'à la largeur de la suivante.
static void growBalloon(float pressure) {
  const int image = pressure < IMAGE_STEPS[1] ? 0 : pressure < IMAGE_STEPS[2] ? 1 : 2;
  if (image != shownImage) {
    shownImage = image;
    lv_image_set_src(balloon, sprite(BALLOON_IMAGES[image]));
  }
  const float progress = (pressure - IMAGE_STEPS[image]) / (IMAGE_STEPS[image + 1] - IMAGE_STEPS[image]);
  lv_image_set_scale_x(balloon, LV_SCALE_NONE * (100 + (int)(IMAGE_GROWTH_PCT * progress)) / 100);
}

void showPressure(float pressure) {
  growBalloon(pressure);
  lv_obj_set_height(gaugeFill, lv_pct((int)pressure));
}

void placeBalloon(float pressure, int shake, uint32_t now) {
  const int offset = (now / WOBBLE_MS) % 2 == 0 ? shake : -shake;
  const int lift = pressure * BALLOON_LIFT / 100;
  lv_obj_set_pos(balloon, leftOf(BALLOON_IMAGES[0], BALLOON_CENTER_X) + offset, BALLOON_Y - lift);
}

void drawBreath(bool isVisible, uint32_t now) {
  for (int i = 0; i < BREATH_COUNT; i++) {
    setVisible(breaths[i], isVisible);
    if (!isVisible) continue;
    const int progress = (now + i * BREATH_MS / BREATH_COUNT) % BREATH_MS * 100 / BREATH_MS;
    lv_obj_set_pos(breaths[i], BREATH_X + BREATH_LENGTH * progress / 100, BREATH_Y + BREATH_SIZE * (i - 1));
  }
}

// ---- Moments forts -----------------------------------------------------------

static void animate(lv_obj_t *obj, lv_anim_exec_xcb_t apply, int from, int to, uint32_t ms,
                    lv_anim_path_cb_t path, lv_anim_completed_cb_t onEnd = nullptr) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, obj);
  lv_anim_set_exec_cb(&anim, apply);
  lv_anim_set_values(&anim, from, to);
  lv_anim_set_duration(&anim, ms);
  lv_anim_set_path_cb(&anim, path);
  lv_anim_set_completed_cb(&anim, onEnd);
  lv_anim_start(&anim);
}

// Place les morceaux projetés ; progress va de 0 à 100.
static void moveBits(void *, int32_t progress) {
  for (int i = 0; i < BIT_COUNT; i++) {
    lv_obj_set_pos(bits[i], bitsX + BIT_PATHS[i][0] * progress / 100, bitsY + BIT_PATHS[i][1] * progress / 100);
  }
}

static void hideBits(lv_anim_t *) {
  for (lv_obj_t *bit : bits) setVisible(bit, false);
}

static void throwBits(int x, int y, uint32_t color) {
  bitsX = x;
  bitsY = y;
  for (lv_obj_t *bit : bits) {
    lv_obj_set_style_bg_color(bit, lv_color_hex(color), 0);
    setVisible(bit, true);
  }
  animate(bits[0], moveBits, 0, 100, BITS_MS, lv_anim_path_ease_out, hideBits);
}

void showFreshBalloon() {
  showPressure(0);
  setVisible(popped, false);
  setVisible(balloon, true);
}

void showPoppedBalloon() {
  lv_obj_set_height(gaugeFill, 0);
  setVisible(balloon, false);
  setVisible(popped, true);
  throwBits(POP_CENTER_X, POP_Y + 100, BALLOON_COLOR);
}

static void moveSword(void *, int32_t y) { lv_obj_set_y(sword, y); }

void showBalloonSword() {
  setVisible(balloon, false);
  setVisible(sword, true);
  animate(sword, moveSword, SWORD_Y - SWORD_DROP, SWORD_Y, BOUNCE_MS, lv_anim_path_bounce);
  throwBits(BALLOON_CENTER_X, SWORD_Y + 120, COLOR_YELLOW);
}

void showSneeze() { throwBits(NOSE_X, NOSE_Y, SNOT_COLOR); }
