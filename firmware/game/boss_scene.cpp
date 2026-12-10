#include "boss_scene.h"

#include <Arduino.h>
#include "trial.h"
#include "ui.h"

static const uint32_t FLASH_MS = 150;      // première image d'une explosion
static const uint32_t FIREWORK_MS = 500;   // durée totale d'une explosion
static const int FIREWORK_COUNT = 2;       // à 3 lancers par seconde, deux explosions au plus se chevauchent

// ---- Placement (pixels) ------------------------------------------------------
// Les sprites sont placés par leur milieu, à partir du centre de l'écran.
struct Point { int x, y; };

static const int GOON_Y = 15;
static const int GOON_HOP = 10;
static const int ROCKET_Y = 185;   // fusée prête à partir
static const int IMPACT_Y = 0;
static const Point PROP = {100, 75};
static const int LIFE_W = 225;
static const int GAUGE_W = 500;
static const int BORDER = 3;

static const int BURST_COUNT = 6;
static const Point BURSTS[BURST_COUNT] = {{-220, -60}, {190, 80}, {0, -50}, {-120, 90}, {250, -60}, {80, 20}};

struct Firework {
  lv_obj_t *image;
  uint32_t start;
  bool burning;
};

static lv_obj_t *goon;
static lv_obj_t *aimFrame;
static lv_obj_t *rocket;
static lv_obj_t *challengeProp;
static lv_obj_t *lifeFill;
static lv_obj_t *gauge;
static lv_obj_t *gaugeFill;
static lv_obj_t *orderBox;
static lv_obj_t *orderLabel;

static Firework fireworks[FIREWORK_COUNT];
static int nextFirework;

static void setVisible(lv_obj_t *obj, bool visible) { lv_obj_set_flag(obj, LV_OBJ_FLAG_HIDDEN, !visible); }

// ---- Création ----------------------------------------------------------------

static lv_obj_t *createCentered(lv_obj_t *parent, const char *name, int x, int y) {
  lv_obj_t *image = createSprite(parent, name, x, y);
  lv_obj_set_align(image, LV_ALIGN_CENTER);
  return image;
}

static void createAimFrame(lv_obj_t *parent) {
  aimFrame = createBox(parent, 0, GOON_Y, 2 * HIT_RANGE + 20, 276, COLOR_BLACK, 4);
  lv_obj_set_align(aimFrame, LV_ALIGN_CENTER);
  lv_obj_set_style_bg_opa(aimFrame, LV_OPA_TRANSP, 0);
  showAim(false);
}

static void createFireworks(lv_obj_t *parent) {
  for (Firework &firework : fireworks) {
    firework.image = createCentered(parent, "firework_1", 0, 0);
    firework.burning = false;
    setVisible(firework.image, false);
  }
  nextFirework = 0;
}

void createBossScene(lv_obj_t *parent) {
  goon = createCentered(parent, "goon_big", -GOON_RANGE, GOON_Y);
  createAimFrame(parent);
  rocket = createCentered(parent, "rocket", 0, ROCKET_Y);
  challengeProp = createCentered(parent, "staff_dull", PROP.x, PROP.y);
  createFireworks(parent);

  lv_obj_t *life = createBox(parent, 12, 88, LIFE_W + 2 * BORDER, 26, COLOR_CREAM, BORDER);
  lifeFill = createBox(life, 0, 0, LIFE_W, 26 - 2 * BORDER, COLOR_RED, 0);
  gauge = createBox(parent, 150, 432, GAUGE_W + 2 * BORDER, 36, COLOR_CREAM, BORDER);
  gaugeFill = createBox(gauge, 0, 0, 0, 36 - 2 * BORDER, COLOR_GREEN, 0);
  orderBox = createBox(parent, 240, 140, 545, 72, COLOR_CREAM, BORDER);
  orderLabel = createLabel(orderBox, "", FONT_TEXT, COLOR_BLACK);
  showRocketScene();
}

// ---- Scènes ------------------------------------------------------------------

void showRocketScene() {
  for (lv_obj_t *hidden : {challengeProp, gauge, orderBox}) setVisible(hidden, false);
  setVisible(aimFrame, true);
}

void showChallengeScene(const char *prop, const char *order) {
  for (lv_obj_t *hidden : {aimFrame, rocket}) setVisible(hidden, false);
  placeGoon(-GOON_RANGE);
  if (prop) {
    setProp(prop);
    shiftProp(0, 0);
    setVisible(challengeProp, true);
  }
  lv_label_set_text(orderLabel, order);
  for (lv_obj_t *visible : {orderBox, gauge}) setVisible(visible, true);
}

void showBouquetScene() {
  setVisible(orderBox, false);
  placeGoon(0);
}

// ---- Mises à jour ------------------------------------------------------------

void showBossLife(int hp, int maxHp) { lv_obj_set_width(lifeFill, LIFE_W * hp / maxHp); }

void showChallengeGauge(int value, int goal) { lv_obj_set_width(gaugeFill, GAUGE_W * value / goal); }

void placeGoon(int x) { lv_obj_set_x(goon, x); }

void hopGoon(bool up) { lv_obj_set_y(goon, up ? GOON_Y - GOON_HOP : GOON_Y); }

void showAim(bool aligned) {
  lv_obj_set_style_border_color(aimFrame, lv_color_hex(aligned ? COLOR_GREEN : COLOR_RED), 0);
}

void showRocket(bool visible) { setVisible(rocket, visible); }

void placeRocket(int flightPct) { lv_obj_set_y(rocket, ROCKET_Y + (IMPACT_Y - ROCKET_Y) * flightPct / 100); }

void setProp(const char *name) { lv_image_set_src(challengeProp, sprite(name)); }

void shiftProp(int dx, int dy) { lv_obj_set_pos(challengeProp, PROP.x + dx, PROP.y + dy); }

// ---- Feux d'artifice ---------------------------------------------------------

static void explode(Point place, uint32_t now) {
  Firework &firework = fireworks[nextFirework];
  nextFirework = (nextFirework + 1) % FIREWORK_COUNT;
  firework.start = now;
  firework.burning = true;
  lv_image_set_src(firework.image, sprite("firework_1"));
  lv_obj_set_pos(firework.image, place.x, place.y);
  setVisible(firework.image, true);
}

void explodeOnGoon(uint32_t now) { explode({0, IMPACT_Y}, now); }

void explodeAround(int shot, uint32_t now) { explode(BURSTS[shot % BURST_COUNT], now); }

void updateFireworks(uint32_t now) {
  for (Firework &firework : fireworks) {
    if (!firework.burning) continue;
    const uint32_t age = now - firework.start;
    if (age >= FIREWORK_MS) {
      firework.burning = false;
      setVisible(firework.image, false);
    } else if (age >= FLASH_MS && lv_image_get_src(firework.image) != sprite("firework_2")) {
      lv_image_set_src(firework.image, sprite("firework_2"));
    }
  }
}
