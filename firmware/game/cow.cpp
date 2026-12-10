// Épreuve du fermier, 2e partie : traire la vache en tirant la banane vers le bas, en rythme.
#include "trial.h"

#include <Arduino.h>
#include <cmath>
#include "actors.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const gestures::Axis MILK_AXIS = gestures::VERTICAL_AXIS;   // à régler une fois le capteur collé
static const int32_t MILK_DEADBAND = 600;        // mouvement minimal (~0,15 g) : un geste doux suffit

// Durée d'un aller-retour de la banane
static const uint32_t TARGET_PERIOD_MS = 700;    // celle de la boule
static const uint32_t SLOWEST_PERIOD_MS = 910;   // dans le rythme : cible +/- 30 %
static const uint32_t FASTEST_PERIOD_MS = 490;
static const uint32_t KICK_PERIOD_MS = 400;      // plus rapide : la vache rue
static const uint32_t BOUNCE_MS = 250;           // plus rapide encore : tremblement, ignoré

static const uint32_t TRIAL_MS = 26000;
static const int MILK_GOAL = 14;           // bons coups pour gagner
static const uint32_t ANGRY_MS = 600;      // durée de la ruade
static const uint32_t SQUIRT_MS = 180;     // durée du filet de lait
static const uint32_t SPLASH_MS = 420;     // durée du vol des gouttes
static const uint32_t WIN_MS = 700;        // laisse voir le dernier jet

// Surprise à mi-jauge : le rythme accélère (700 ms -> 636 ms par aller-retour)
static const uint32_t FRENZY_BOOST_PCT = 10;

// ---- Placement (pixels) ------------------------------------------------------
static const int COW_X = 170;
static const int COW_Y = 122;
static const int KICK_SHIFT = 8;    // recul de la vache qui rue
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
static const int BAR_Y = 150;       // jauge de lait à gauche, repère du rythme à droite
static const int BAR_H = 260;
static const int GAUGE_X = 116;
static const int GUIDE_X = 628;     // milieu du rail
static const int RAIL_W = 12;
static const int KNOB_SIZE = 52;    // boule à suivre avec la banane

static const int BUCKET_COUNT = 3;
static const char *const BUCKETS[BUCKET_COUNT] = {"bucket_1", "bucket_2", "bucket_3"};

// ---- État --------------------------------------------------------------------
static int milk;            // bons coups
static bool isAngry;
static bool isFrenzied;     // rythme accéléré
static uint32_t angryStart;
static uint32_t squirtStart;
static uint32_t rhythmStart;
static uint32_t frenzyStart;
static bool hasStroked;     // au moins un coup depuis le début
static uint32_t lastStroke; // en temps du rythme
static gestures::SwingDetector detector;

static const int DROP_COUNT = 5;
static lv_obj_t *drops[DROP_COUNT];
static lv_obj_t *cow;
static lv_obj_t *straw;
static lv_obj_t *bucket;
static lv_obj_t *squirt;
static lv_obj_t *gaugeFill;
static int gaugePercent;    // hauteur affichée de la jauge
static lv_obj_t *knob;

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
  lv_anim_t anim = makeAnim(gaugeFill, setGauge, gaugePercent, 100 * milk / MILK_GOAL, 300);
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

static void setImage(lv_obj_t *object, const char *name) {
  const lv_image_dsc_t *image = sprite(name);
  if (lv_image_get_src(object) != image) lv_image_set_src(object, image);
}

static void showMilk() {
  char text[16];
  snprintf(text, sizeof(text), "Lait %d/%d", milk, MILK_GOAL);
  setTrialStatus(text);
  setImage(bucket, BUCKETS[milk * BUCKET_COUNT / (MILK_GOAL + 1)]);
  slideGauge();
}

static void createMilkGauge(lv_obj_t *parent) {
  lv_obj_t *gauge = createGauge(parent, GAUGE_X, BAR_Y + 4, 36, BAR_H - 8);
  lv_obj_set_style_bg_color(gauge, lv_color_hex(COLOR_BLACK), 0);   // le lait se voit mieux
  gaugeFill = createGaugeFill(gauge, COLOR_CREAM);
  setGauge(gaugeFill, 0);
}

static void createGuide(lv_obj_t *parent) {
  createBox(parent, GUIDE_X - RAIL_W / 2, BAR_Y, RAIL_W, BAR_H, COLOR_BLACK, 0);
  knob = createBox(parent, GUIDE_X - KNOB_SIZE / 2, BAR_Y, KNOB_SIZE, KNOB_SIZE, COLOR_RED, 4);
  lv_obj_set_style_radius(knob, KNOB_SIZE / 2, 0);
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
  isAngry = false;
  isFrenzied = false;
  milk = 0;
  preloadSprites({"cow_angry", "bucket_2", "bucket_3", "act_milk_2", "farmer_laugh", "farmer_hurt"});
  createGuardian(parent, "farmer", FARMER_X, FARMER_GROUND_Y);
  cow = createSprite(parent, "cow_calm", COW_X, COW_Y);
  createStraw(parent);
  chewStraw();
  createKevin(parent, "milk", KEVIN_X, KEVIN_GROUND_Y);
  bucket = createSprite(parent, BUCKETS[0], BUCKET_X, BUCKET_Y);
  createMilk(parent);
  createMilkGauge(parent);
  createGuide(parent);
  showMilk();
}

// Temps du rythme : le temps réel, qui s'écoule plus vite quand la vache s'emballe.
static uint32_t rhythmTime(uint32_t now) {
  const uint32_t boost = isFrenzied ? (now - frenzyStart) * FRENZY_BOOST_PCT / 100 : 0;
  return now - rhythmStart + boost;
}

// La boule descend puis remonte, une fois par période du rythme ; elle part du haut.
static void moveKnob(uint32_t now) {
  const float turns = rhythmTime(now) % TARGET_PERIOD_MS / (float)TARGET_PERIOD_MS;
  const float depth = (1 - cosf(turns * 2 * (float)M_PI)) / 2;   // 0 en haut, 1 en bas
  lv_obj_set_y(knob, BAR_Y + (int)((BAR_H - KNOB_SIZE) * depth));
}

// Après un bon coup : le filet de lait, et des gouttes qui jaillissent du seau et y retombent.
static void drawMilk(uint32_t now) {
  const uint32_t age = now - squirtStart;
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
  detector = gestures::SwingDetector(MILK_AXIS, MILK_DEADBAND);
  hasStroked = false;
  rhythmStart = now;
}

static void startFrenzy(uint32_t now) {
  isFrenzied = true;
  frenzyStart = now;
  showTrialMessage("ELLE S'EMBALLE !", COLOR_RED);
  Serial.println("TRIAL_COW frenzy");
}

static void fillBucket(uint32_t now) {
  milk++;
  squirtStart = now;
  bounceBucket();
  showMilk();
  if (milk == MILK_GOAL / 2 && !isFrenzied) startFrenzy(now);
  if (milk == MILK_GOAL) guardianSuffers(now);
}

static void angerCow(uint32_t now) {
  if (milk > 0) milk--;
  isAngry = true;
  angryStart = now;
  setImage(cow, "cow_angry");
  lv_obj_set_x(cow, COW_X - KICK_SHIFT);
  setVisible(straw, false);
  guardianLaughs(now);
  showMilk();
  showTrialMessage("DOUCEMENT !", COLOR_RED);
}

// Un aller-retour = deux demi-mouvements : on en compte un sur deux, toujours dans le même sens.
static bool detectStroke(const gestures::ControllerSample &sample, uint32_t now) {
  if (detector.update(sample, now) == gestures::SwingStrength::None) return false;
  return detector.swings() % 2 == 0;
}

static void judgeStroke(uint32_t period, uint32_t now) {
  if (period > SLOWEST_PERIOD_MS) showTrialMessage("PLUS VITE !", COLOR_RED);
  else if (period >= FASTEST_PERIOD_MS) fillBucket(now);
  else if (period >= KICK_PERIOD_MS) showTrialMessage("DOUCEMENT !", COLOR_RED);
  else angerCow(now);
  Serial.printf("TRIAL_COW stroke period=%u milk=%d\n", (unsigned)period, milk);
}

static void feedCow(const gestures::ControllerSample &sample, uint32_t now) {
  if (milk == MILK_GOAL || !detectStroke(sample, now)) return;
  const uint32_t stroke = rhythmTime(now);
  const uint32_t period = stroke - lastStroke;
  if (hasStroked && period < BOUNCE_MS) return;

  kevinActs(now);
  if (hasStroked) judgeStroke(period, now);
  hasStroked = true;
  lastStroke = stroke;
}

static void calmCow(uint32_t now) {
  if (!isAngry || now - angryStart < ANGRY_MS) return;
  isAngry = false;
  setImage(cow, "cow_calm");
  lv_obj_set_x(cow, COW_X);
  setVisible(straw, true);
}

static TrialStatus updateCow(uint32_t now) {
  moveKnob(now);
  drawMilk(now);
  calmCow(now);
  updateActors(now);
  if (milk < MILK_GOAL) return TrialStatus::Playing;
  return now - squirtStart < WIN_MS ? TrialStatus::Winning : TrialStatus::Won;
}

const Trial COW_TRIAL = {
  .name = "cow",
  .background = "cow",
  .instructions = narration("Trais la vache : banane vers le bas, vers le haut, en suivant la boule !"),
  .failure = dialogue(FARMER, "Tout ça pour trois gouttes ? C'est le poignet, petit. Tout est dans le poignet."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showCow,
  .start = startCow,
  .feed = feedCow,
  .update = updateCow,
};
