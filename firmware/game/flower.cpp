// Épreuve 2 du génie : agiter le joystick pour arroser sa fleur à grandes giclées de saké.
#include <Arduino.h>
#include "trial.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 20000;
static const float WATER_NEEDED = 40;   // allers-retours du joystick pour faire éclore la fleur
static const float MIN_SPEED = 1.5;     // allers-retours par seconde : en dessous, la fleur sèche
static const float MAX_SPEED = 3;       // au-dessus, l'arrosage ne va pas plus vite
static const float DRY_PER_S = 1;       // allers-retours perdus par seconde quand elle sèche

static const uint32_t JET_MS = 90;      // vol de la giclée
static const uint32_t BURST_MS = 70;    // splash_1
static const uint32_t SPREAD_MS = 110;  // splash_2
static const uint32_t DROPS_MS = 350;
static const int DROP_COUNT = 4;

static const uint32_t SLOW_MESSAGE_GAP_MS = 1500;
static const int SQUIRTS_PER_MESSAGE = 15;
static const int BLOOM_BOUNCES = 2;     // rebonds de la fleur éclose
static const uint32_t BLOOM_STEP_MS = 200;   // durée d'une montée ou d'une descente
static const uint32_t BLOOM_MS = 2 * BLOOM_BOUNCES * BLOOM_STEP_MS;

// ---- Placement (pixels) ------------------------------------------------------
static const int FLOWER_X = 328;
static const int POT_BOTTOM_Y = 432;
static const int BLOOM_JUMP = 24;
static const int FLOWER_RECOIL = 5;
static const int IMPACT_X = 400;        // la giclée éclate sur la terre du pot
static const int IMPACT_Y = 360;
static const int JET_X = 385;
static const int JET_Y = 146;
static const int BURST_DROP = 42;       // splash_1 est dessiné plus haut que splash_2 dans sa boîte
static const int GOURD_X = 622;
static const int GOURD_Y = 60;
static const int GOURD_KICK_X = 10;     // coup de la gourde vers la fleur
static const int GOURD_KICK_Y = 8;
static const int DROP_SIZE = 18;
static const int DROP_SPEED_X[DROP_COUNT] = {-230, -120, 100, 210};   // trajet des gouttes pendant DROPS_MS
static const int DROP_SPEED_Y[DROP_COUNT] = {-330, -520, -480, -300};
static const int DROP_FALL = 400;
static const int GAUGE_Y = 444;

// ---- État --------------------------------------------------------------------
enum class Splash { None, Burst, Spread };

static uint32_t lastUpdate;
static uint32_t lastSlowMessage;
static uint32_t bloomStart;
static bool blooming;
static bool budOpened;      // moitié de l'arrosage atteinte : image flower_2
static float water;         // saké reçu, de 0 à WATER_NEEDED
static bool jetFlying;
static uint32_t jetStart;
static Splash splash;
static uint32_t splashStart;
static int squirtCount;
static gestures::AgitationDetector detector;

static lv_obj_t *flower;
static lv_obj_t *gourd;
static lv_obj_t *jet;
static lv_obj_t *splashImage;
static lv_obj_t *drops[DROP_COUNT];
static lv_obj_t *gaugeFill;

// ---- Dessin ------------------------------------------------------------------

static int flowerY() { return POT_BOTTOM_Y - sprite("flower_1")->header.h; }

static void setVisible(lv_obj_t *object, bool visible) {
  if (visible) lv_obj_remove_flag(object, LV_OBJ_FLAG_HIDDEN);
  else lv_obj_add_flag(object, LV_OBJ_FLAG_HIDDEN);
}

static void createSquirt(lv_obj_t *parent) {
  jet = createSprite(parent, "sake_jet", JET_X, JET_Y);
  splashImage = createSprite(parent, "splash_1", IMPACT_X - sprite("splash_1")->header.w / 2, 0);
  setVisible(jet, false);
  setVisible(splashImage, false);
  for (lv_obj_t *&drop : drops) {
    drop = createBox(parent, 0, 0, DROP_SIZE, DROP_SIZE, COLOR_CREAM, 3);
    lv_obj_set_style_radius(drop, LV_RADIUS_CIRCLE, 0);
    setVisible(drop, false);
  }
}

static void show(lv_obj_t *parent) {
  water = 0;
  budOpened = false;
  blooming = false;
  jetFlying = false;
  splash = Splash::None;
  squirtCount = 0;
  flower = createSprite(parent, "flower_1", FLOWER_X, flowerY());
  gourd = createSprite(parent, "gourd", GOURD_X, GOURD_Y);
  createSquirt(parent);
  gaugeFill = createGaugeFill(createGauge(parent, 200, GAUGE_Y, 400, 28), COLOR_GREEN);
  lv_obj_set_width(gaugeFill, 0);
}

// La fleur monte en bouton à la moitié de l'arrosage, et se recroqueville si elle sèche.
static void updateBud() {
  const bool opened = water >= WATER_NEEDED / 2;
  if (opened == budOpened) return;
  budOpened = opened;
  lv_image_set_src(flower, sprite(opened ? "flower_2" : "flower_1"));
  if (!opened) return;
  Serial.println("TRIAL_FLOWER half");
  showTrialMessage("ELLE SE DRESSE !", COLOR_GREEN);
}

static void moveFlower(void *object, int32_t y) { lv_obj_set_y((lv_obj_t *)object, y); }

static void bounceFlower() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, flower);
  lv_anim_set_exec_cb(&anim, moveFlower);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_out);
  lv_anim_set_values(&anim, flowerY(), flowerY() - BLOOM_JUMP);
  lv_anim_set_duration(&anim, BLOOM_STEP_MS);
  lv_anim_set_reverse_duration(&anim, BLOOM_STEP_MS);
  lv_anim_set_repeat_count(&anim, BLOOM_BOUNCES);
  lv_anim_start(&anim);
}

// ---- Giclée ------------------------------------------------------------------

// Place les gouttes sur leur arc ; percent va de 0 (impact) à 100, où elles disparaissent.
static void moveDrops(void *, int32_t percent) {
  for (int i = 0; i < DROP_COUNT; i++) {
    const int fall = DROP_FALL * percent * percent / 10000;
    lv_obj_set_pos(drops[i], IMPACT_X + DROP_SPEED_X[i] * percent / 100,
                   IMPACT_Y + DROP_SPEED_Y[i] * percent / 100 + fall);
    setVisible(drops[i], percent < 100);
  }
}

// Une nouvelle gerbe de gouttes remplace celle en cours.
static void throwDrops() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, drops[0]);   // l'animation s'arrête si l'écran est vidé
  lv_anim_set_exec_cb(&anim, moveDrops);
  lv_anim_set_values(&anim, 0, 100);
  lv_anim_set_duration(&anim, DROPS_MS);
  lv_anim_start(&anim);
}

static void showSplash(Splash next) {
  splash = next;
  setVisible(splashImage, splash != Splash::None);
  if (splash == Splash::None) return;
  const bool burst = splash == Splash::Burst;
  const lv_image_dsc_t *image = sprite(burst ? "splash_1" : "splash_2");
  lv_image_set_src(splashImage, image);
  lv_obj_set_y(splashImage, IMPACT_Y - image->header.h + (burst ? BURST_DROP : 0));
  lv_obj_set_x(flower, burst ? FLOWER_X - FLOWER_RECOIL : FLOWER_X);
}

// La giclée éclate sur la fleur, qui recule.
static void hitFlower(uint32_t now) {
  jetFlying = false;
  setVisible(jet, false);
  lv_obj_set_pos(gourd, GOURD_X, GOURD_Y);
  splashStart = now;
  showSplash(Splash::Burst);
  throwDrops();
}

static void squirt(uint32_t now) {
  if (jetFlying) hitFlower(now);   // la précédente éclate tout de suite
  jetFlying = true;
  jetStart = now;
  squirtCount++;
  setVisible(jet, true);
  lv_obj_set_pos(gourd, GOURD_X - GOURD_KICK_X, GOURD_Y + GOURD_KICK_Y);
}

static void updateSquirt(uint32_t now) {
  if (jetFlying && now - jetStart >= JET_MS) hitFlower(now);
  if (splash == Splash::Burst && now - splashStart >= BURST_MS) showSplash(Splash::Spread);
  if (splash == Splash::Spread && now - splashStart >= BURST_MS + SPREAD_MS) showSplash(Splash::None);
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t now) {
  detector = gestures::AgitationDetector();
  lastUpdate = now;
  lastSlowMessage = now;
  setTrialStatus("Arrosage au saké");
}

// Encourage le joueur trop lent, ou salue ses giclées de temps en temps.
static void commentSquirt(uint32_t now) {
  if (detector.strokesPerSecond(now) < MIN_SPEED) {
    if (now - lastSlowMessage < SLOW_MESSAGE_GAP_MS) return;
    lastSlowMessage = now;
    showTrialMessage("PLUS FORT !", COLOR_RED);
  } else if (squirtCount % SQUIRTS_PER_MESSAGE == 0) {
    const bool even = squirtCount / SQUIRTS_PER_MESSAGE % 2 == 0;
    showTrialMessage(even ? "EN PLEIN DEDANS !" : "ÇA GICLE !", COLOR_GREEN);
  }
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  const bool changedSide = detector.update(sample, now);
  if (!changedSide || blooming) return;
  squirt(now);
  commentSquirt(now);
}

static void startBlooming(uint32_t now) {
  Serial.println("TRIAL_FLOWER bloom");
  blooming = true;
  bloomStart = now;
  lv_image_set_src(flower, sprite("flower_3"));
  showTrialMessage("ELLE EST ÉPANOUIE !", COLOR_GREEN);
  bounceFlower();
}

static void updateWater(uint32_t elapsedMs, uint32_t now) {
  const float speed = detector.strokesPerSecond(now);
  const float change = speed >= MIN_SPEED ? min(speed, MAX_SPEED) : -DRY_PER_S;
  water = constrain(water + change * elapsedMs / 1000, 0.0f, WATER_NEEDED);
  lv_obj_set_width(gaugeFill, lv_pct((int)(100 * water / WATER_NEEDED)));
  if (water >= WATER_NEEDED) startBlooming(now);
  else updateBud();
}

static TrialStatus update(uint32_t now) {
  const uint32_t elapsedMs = now - lastUpdate;
  lastUpdate = now;
  updateSquirt(now);
  if (!blooming) updateWater(elapsedMs, now);
  if (!blooming) return TrialStatus::Playing;   // updateWater a pu faire éclore la fleur
  return now - bloomStart >= BLOOM_MS ? TrialStatus::Won : TrialStatus::Winning;
}

const Trial FLOWER_TRIAL = {
  .name = "FLOWER",
  .background = "flower",
  .instructions = narration("Arrose ma fleur de saké :\nagite le joystick le plus vite possible !"),
  .failure = dialogue(GENIE, "Trois mille ans de sécheresse, et tu t'essouffles avant la fin. Typique."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
