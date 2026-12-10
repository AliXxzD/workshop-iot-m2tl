// Épreuve du fermier : traire la vache en secouant la banane de haut en bas.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const int32_t MILK_DEADBAND = 1500;   // mouvement minimal : un geste doux suffit
static const uint32_t PULL_INTERVAL_MS = 250;   // deux tractions ne comptent pas plus rapprochées
static const uint32_t TRIAL_MS = 28000;
static const int MILK_GOAL = 24;           // tractions pour gagner
static const uint32_t SQUIRT_MS = 180;     // durée du filet de lait
static const uint32_t SPLASH_MS = 420;     // durée du vol des gouttes
static const uint32_t WIN_MS = 700;        // laisse voir le dernier jet

// ---- Placement (pixels) ------------------------------------------------------
static const int COW_X = 171;
static const int COW_Y = 122;
static const int KEVIN_X = 322;     // à gauche du seau, les mains vers le pis
static const int KEVIN_GROUND_Y = 444;
static const int FARMER_X = 738;
static const int FARMER_GROUND_Y = 440;
static const int BUCKET_X = 379;    // seau et lait sous le pis
static const int BUCKET_Y = 315;
static const int SQUIRT_X = 429;
static const int SQUIRT_Y = 344;
static const int SPLASH_X = 430;    // ouverture du seau
static const int SPLASH_Y = 384;
static const int STRAW_X = 222;     // brin de paille mâché
static const int STRAW_Y = 270;
static const int GAUGE_X = 116;
static const int GAUGE_Y = 154;
static const int GAUGE_W = 36;
static const int GAUGE_H = 252;

static const int BUCKET_COUNT = 3;
static const char *const BUCKETS[BUCKET_COUNT] = {"bucket_1", "bucket_2", "bucket_3"};

// ---- État --------------------------------------------------------------------
static int milk;             // tractions
static uint32_t lastPull;
static gestures::SwingDetector detector;

static const int DROP_COUNT = 5;
static lv_obj_t *drops[DROP_COUNT];
static lv_obj_t *straw;
static lv_obj_t *bucket;
static lv_obj_t *squirt;
static lv_obj_t *gaugeFill;
static int gaugePercent;     // hauteur affichée de la jauge

// ---- Animations --------------------------------------------------------------

static void setY(void *object, int32_t y) { lv_obj_set_y((lv_obj_t *)object, y); }

static void setGauge(void *fill, int32_t percent) {
  gaugePercent = percent;
  lv_obj_set_height((lv_obj_t *)fill, lv_pct(percent));
}

// Prépare une animation adoucie ; LVGL l'arrête tout seul si l'objet est supprimé.
static lv_anim_t makeAnim(lv_obj_t *object, lv_anim_exec_xcb_t setter, int from, int to, uint32_t ms) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, object);
  lv_anim_set_exec_cb(&anim, setter);
  lv_anim_set_values(&anim, from, to);
  lv_anim_set_duration(&anim, ms);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_out);
  return anim;
}

static void slideGauge() {
  lv_anim_t anim = makeAnim(gaugeFill, setGauge, gaugePercent, 100 * milk / MILK_GOAL, 200);
  lv_anim_start(&anim);
}

static void bounceBucket() {
  lv_anim_t anim = makeAnim(bucket, setY, BUCKET_Y, BUCKET_Y - 8, 90);
  lv_anim_set_reverse_duration(&anim, 140);
  lv_anim_start(&anim);
}

static void chewStraw() {
  lv_anim_t anim = makeAnim(straw, setY, STRAW_Y, STRAW_Y + 6, 350);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_in_out);
  lv_anim_set_reverse_duration(&anim, 350);
  lv_anim_set_repeat_count(&anim, LV_ANIM_REPEAT_INFINITE);
  lv_anim_start(&anim);
}

// ---- Dessin ------------------------------------------------------------------

static void showMilk() {
  char text[16];
  snprintf(text, sizeof(text), "Lait %d/%d", milk, MILK_GOAL);
  setTrialStatus(text);
  const lv_image_dsc_t *image = sprite(BUCKETS[milk * BUCKET_COUNT / (MILK_GOAL + 1)]);
  if (lv_image_get_src(bucket) != image) lv_image_set_src(bucket, image);
  slideGauge();
}

static void createMilkGauge(lv_obj_t *parent) {
  lv_obj_t *gauge = createGauge(parent, GAUGE_X, GAUGE_Y, GAUGE_W, GAUGE_H);
  lv_obj_set_style_bg_color(gauge, lv_color_hex(COLOR_BLACK), 0);   // le lait se voit mieux
  gaugeFill = createGaugeFill(gauge, COLOR_CREAM);
  setGauge(gaugeFill, 0);
}

static void createStraw(lv_obj_t *parent) {
  static const lv_point_precise_t points[] = {{36, 0}, {0, 26}};
  straw = lv_line_create(parent);
  lv_line_set_points(straw, points, 2);
  lv_obj_set_style_line_width(straw, 5, 0);
  lv_obj_set_style_line_color(straw, lv_color_hex(COLOR_YELLOW), 0);
  lv_obj_set_pos(straw, STRAW_X, STRAW_Y);
}

static void createMilk(lv_obj_t *parent) {
  squirt = createBox(parent, SQUIRT_X, SQUIRT_Y, 10, 40, COLOR_WHITE, 2);
  setVisible(squirt, false);
  for (lv_obj_t *&drop : drops) {
    drop = createBox(parent, 0, 0, 12, 12, COLOR_WHITE, 2);
    lv_obj_set_style_radius(drop, 6, 0);
    setVisible(drop, false);
  }
}

static void showCow(lv_obj_t *parent) {
  milk = 0;
  preloadSprites({"bucket_2", "bucket_3", "act_milk_2", "farmer_laugh", "farmer_hurt"});
  createGuardian(parent, "farmer", FARMER_X, FARMER_GROUND_Y);
  createSprite(parent, "cow_calm", COW_X, COW_Y);
  createStraw(parent);
  chewStraw();
  createKevin(parent, "milk", KEVIN_X, KEVIN_GROUND_Y);
  bucket = createSprite(parent, BUCKETS[0], BUCKET_X, BUCKET_Y);
  createMilk(parent);
  createMilkGauge(parent);
  showMilk();
}

// Après une traction : le filet de lait, et des gouttes qui jaillissent du seau et y retombent.
static void drawMilk(uint32_t now) {
  const uint32_t age = now - lastPull;
  const float progress = age / (float)SPLASH_MS;
  setVisible(squirt, age < SQUIRT_MS);
  for (int i = 0; i < DROP_COUNT; i++) {
    setVisible(drops[i], age < SPLASH_MS);
    if (age >= SPLASH_MS) continue;
    const int side = i - DROP_COUNT / 2;
    const int top = 60 - 10 * abs(side);   // hauteur de l'arc
    lv_obj_set_pos(drops[i], SPLASH_X + side * 40 * progress, SPLASH_Y - 4 * top * progress * (1 - progress));
  }
}

// ---- Déroulement -------------------------------------------------------------

static void startCow(uint32_t now) {
  detector = gestures::SwingDetector(gestures::VERTICAL_AXIS, MILK_DEADBAND);
  lastPull = now - SPLASH_MS;   // pas de lait au début
}

static void pullUdder(uint32_t now) {
  milk++;
  lastPull = now;
  kevinActs(now);
  bounceBucket();
  showMilk();
  Serial.printf("TRIAL_COW milk %d/%d\n", milk, MILK_GOAL);
  if (milk == MILK_GOAL / 2) showTrialMessage("QUEL POIGNET !", COLOR_GREEN);
  if (milk == MILK_GOAL) guardianSuffers(now);
}

// Chaque mouvement, vers le haut ou vers le bas, est une traction.
static void feedCow(const gestures::ControllerSample &sample, uint32_t now) {
  if (detector.update(sample, now) == gestures::SwingStrength::None) return;
  if (milk < MILK_GOAL && now - lastPull >= PULL_INTERVAL_MS) pullUdder(now);
}

static TrialStatus updateCow(uint32_t now) {
  drawMilk(now);
  updateActors(now);
  if (milk < MILK_GOAL) return TrialStatus::Playing;
  return now - lastPull < WIN_MS ? TrialStatus::Winning : TrialStatus::Won;
}

const Trial COW_TRIAL = {
  .name = "cow",
  .background = "cow",
  .goal = "Tire 24 fois sur le pis en 28 secondes pour remplir le seau.",
  .gesture = "Secoue la banane de haut en bas.\nChaque mouvement compte.",
  .hint = Hint::UpDown,
  .warning = "Ne t'arrête pas !\nTemps écoulé : 1 cœur perdu.",
  .failure = dialogue(FARMER, "Tout ça pour trois gouttes ? C'est le poignet, petit. Tout est dans le poignet."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showCow,
  .start = startCow,
  .feed = feedCow,
  .update = updateCow,
};
