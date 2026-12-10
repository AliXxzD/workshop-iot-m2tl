#include "boss_scene.h"

#include <Arduino.h>
#include "trial.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t FLASH_MS = 150;      // première image d'une explosion
static const uint32_t FIREWORK_MS = 500;   // durée totale d'une explosion
static const int FIREWORK_COUNT = 2;       // à 3 lancers par seconde, deux explosions au plus se chevauchent

static const int SPARK_COUNT = 6;          // étincelles, réutilisées à chaque explosion
static const uint32_t SPARK_MS = 650;
static const float SPARK_SPEED = 0.26f;    // pixels par ms
static const float GRAVITY = 0.0005f;      // pixels par ms²
static const uint32_t SPARK_COLORS[SPARK_COUNT] = {COLOR_YELLOW, COLOR_RED, COLOR_CREAM,
                                                   COLOR_GREEN, 0x4FB3E8, 0xE86FC0};

static const uint32_t GAUGE_SLIDE_MS = 250;

static const int HINT_X = 672;             // geste à faire, à droite de Goon (coin de l'écran)
static const int HINT_Y = 100;

// ---- Placement (pixels, à partir du centre de l'écran) -----------------------
struct Place { int x, y; };

static const int BURST_COUNT = 6;   // autour de Goon, à sa place du bouquet
static const Place BURSTS[BURST_COUNT] = {{60, -60}, {260, 80}, {160, -60}, {70, 80}, {280, -60}, {170, 30}};

struct Firework {
  lv_obj_t *image;
  uint32_t start;
  bool burning;
};

static lv_obj_t *lifeFill;
static lv_obj_t *gauge;
static lv_obj_t *gaugeFill;
static lv_obj_t *orderBox;
static lv_obj_t *orderLabel;
static lv_obj_t *orderHint;   // geste du coup spécial en cours, ou nullptr

static Firework fireworks[FIREWORK_COUNT];
static int nextFirework;

static lv_obj_t *sparks[SPARK_COUNT];
static bool sparkling;
static uint32_t sparkStart;
static Place sparkPlace;

// ---- Création ----------------------------------------------------------------

lv_obj_t *createCentered(lv_obj_t *parent, const char *name, int x, int y) {
  lv_obj_t *image = createSprite(parent, name, x, y);
  lv_obj_set_align(image, LV_ALIGN_CENTER);
  return image;
}

lv_obj_t *createDot(lv_obj_t *parent, int diameter, uint32_t color) {
  lv_obj_t *dot = createBox(parent, 0, 0, diameter, diameter, color, 2);
  lv_obj_set_align(dot, LV_ALIGN_CENTER);
  lv_obj_set_style_radius(dot, LV_RADIUS_CIRCLE, 0);
  return dot;
}

// Une parabole par période.
int hopHeight(int height, uint32_t periodMs, uint32_t now) {
  const float progress = (float)(now % periodMs) / periodMs;   // de 0 à 1
  return height * 4 * progress * (1 - progress);
}

void animate(lv_obj_t *obj, lv_anim_exec_xcb_t apply, int from, int to, uint32_t durationMs,
             lv_anim_path_cb_t path) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, obj);
  lv_anim_set_exec_cb(&anim, apply);
  lv_anim_set_values(&anim, from, to);
  lv_anim_set_path_cb(&anim, path);
  lv_anim_set_duration(&anim, durationMs);
  lv_anim_start(&anim);
}

void createBossLife(lv_obj_t *parent) {
  lifeFill = createGaugeFill(createGauge(parent, 104, 66, 250, 14), COLOR_RED);
}

static void createOrder(lv_obj_t *parent) {
  orderBox = createPanel(parent, 20, 134, 390, 118);
  orderLabel = createLabel(orderBox, "", FONT_TEXT, COLOR_BLACK);
  gauge = createGauge(parent, 30, 270, 370, 16);
  gaugeFill = createGaugeFill(gauge, COLOR_GREEN);
  orderHint = nullptr;
  hideOrder();
}

static void createFireworks(lv_obj_t *parent) {
  sprite("firework_2");
  for (Firework &firework : fireworks) {
    firework.image = createCentered(parent, "firework_1", 0, 0);
    firework.burning = false;
    setVisible(firework.image, false);
  }
  nextFirework = 0;
}

void createForeground(lv_obj_t *parent) {
  createFireworks(parent);
  for (int i = 0; i < SPARK_COUNT; i++) {
    sparks[i] = createDot(parent, 14, SPARK_COLORS[i]);
    setVisible(sparks[i], false);
  }
  sparkling = false;
  createOrder(parent);
}

// ---- Consigne ----------------------------------------------------------------

void showOrder(const char *order, Hint hint) {
  lv_label_set_text(orderLabel, order);
  showAttackGauge(0, 1);
  for (lv_obj_t *visible : {orderBox, gauge}) setVisible(visible, true);
  orderHint = createSmallHint(lv_obj_get_parent(orderBox), hint, HINT_X, HINT_Y);
}

void hideOrder() {
  for (lv_obj_t *hidden : {orderBox, gauge}) setVisible(hidden, false);
  if (orderHint) lv_obj_delete(orderHint);
  orderHint = nullptr;
}

// ---- Jauges ------------------------------------------------------------------

static void setWidthPct(void *fill, int32_t percent) { lv_obj_set_width((lv_obj_t *)fill, lv_pct(percent)); }

static void slideGauge(lv_obj_t *fill, int percent) {
  const int current = LV_COORD_GET_PCT(lv_obj_get_style_width(fill, LV_PART_MAIN));
  animate(fill, setWidthPct, current, percent, GAUGE_SLIDE_MS, lv_anim_path_ease_out);
}

void showBossLife(int hp, int maxHp) { slideGauge(lifeFill, 100 * hp / maxHp); }

void showAttackGauge(int value, int goal) { slideGauge(gaugeFill, 100 * value / goal); }

// ---- Feux d'artifice ---------------------------------------------------------

void burstAt(int x, int y, uint32_t now) {
  sparkPlace = {x, y};
  sparkStart = now;
  sparkling = true;
}

void explodeAt(int x, int y, uint32_t now) {
  Firework &firework = fireworks[nextFirework];
  nextFirework = (nextFirework + 1) % FIREWORK_COUNT;
  firework.start = now;
  firework.burning = true;
  lv_image_set_src(firework.image, sprite("firework_1"));
  lv_obj_set_pos(firework.image, x, y);
  setVisible(firework.image, true);
  burstAt(x, y, now);
}

void explodeAround(int shot, uint32_t now) {
  const Place &place = BURSTS[shot % BURST_COUNT];
  explodeAt(place.x, place.y, now);
}

static void updateFirework(Firework &firework, uint32_t now) {
  if (!firework.burning) return;
  const uint32_t age = now - firework.start;
  if (age >= FIREWORK_MS) {
    firework.burning = false;
    setVisible(firework.image, false);
  } else if (age >= FLASH_MS && lv_image_get_src(firework.image) != sprite("firework_2")) {
    lv_image_set_src(firework.image, sprite("firework_2"));
  }
}

// Les étincelles partent en étoile, puis retombent.
static void updateSparks(uint32_t now) {
  if (!sparkling) return;
  const uint32_t age = now - sparkStart;
  sparkling = age < SPARK_MS;
  for (int i = 0; i < SPARK_COUNT; i++) {
    const float angle = TWO_PI * i / SPARK_COUNT + 0.5f;
    const int dx = SPARK_SPEED * age * cosf(angle);
    const int dy = SPARK_SPEED * age * sinf(angle) + GRAVITY * age * age;
    lv_obj_set_pos(sparks[i], sparkPlace.x + dx, sparkPlace.y + dy);
    setVisible(sparks[i], sparkling);
  }
}

void updateFireworks(uint32_t now) {
  for (Firework &firework : fireworks) updateFirework(firework, now);
  updateSparks(now);
}
