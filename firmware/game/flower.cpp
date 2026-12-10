// Épreuve 2 du génie : agiter le joystick pour arroser sa fleur de giclées de saké.
#include <Arduino.h>
#include "actors.h"
#include "effects.h"
#include "trial.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 20000;
static const float WATER_NEEDED = 30;   // allers-retours du joystick pour faire éclore la fleur
static const float MIN_SPEED = 1.5;     // allers-retours par seconde : en dessous, la fleur sèche
static const float MAX_SPEED = 3;       // au-dessus, l'arrosage ne va pas plus vite
static const float DRY_PER_S = 1;       // allers-retours perdus par seconde quand elle sèche
static const float HEAT_AT = WATER_NEEDED * 0.6f;   // surprise : un coup de soleil
static const uint32_t HEAT_MS = 3000;
static const float HEAT_DRY_PER_S = 2 * DRY_PER_S;  // perdus même en arrosant

static const uint32_t JET_MS = 90;      // vol de la giclée
static const uint32_t SPLASH_MS = 110;
static const uint32_t DROPS_MS = 300;
static const uint32_t SUN_MS = 400;
static const uint32_t SLOW_MESSAGE_GAP_MS = 1500;
static const uint32_t LAUGH_GAP_MS = 1500;   // le génie rit si la fleur sèche depuis ce délai
static const int SQUIRTS_PER_MESSAGE = 15;
static const int PLEASURE_STEPS = 4;    // paliers d'arrosage qui font frémir le génie
static const uint32_t FLOWER_BOUNCE_MS = 600;
static const uint32_t BLOOM_MS = 1000;

// ---- Placement (pixels) ------------------------------------------------------
static const int GENIE_X = 215;
static const int GROUND_Y = 428;
static const int FLOWER_X = 328;
static const int POT_BOTTOM_Y = 432;
static const int FLOWER_JUMP = 24;
static const int FLOWER_RECOIL = 5;
static const int IMPACT_X = 400;        // la giclée éclate derrière le bouton
static const int IMPACT_Y = 270;
static const int JET_X = 378;
static const int JET_BOTTOM_Y = 292;
static const int GOURD_X = 477;
static const int GOURD_Y = 274;
static const int GOURD_KICK_X = 16;     // coup de la gourde vers la fleur
static const int GOURD_KICK_Y = 10;
static const int SUN_X = 610;
static const int SUN_Y = 68;
static const int SUN_SIZE = 78;
static const int GAUGE_W = 400;
static const uint32_t COLOR_PETAL = 0xFFA6CE;
static const uint32_t COLOR_SUN = 0xFF8A1E;

static Burst drops = {
  .count = 2, .x = IMPACT_X, .y = IMPACT_Y, .size = 14, .color = COLOR_CREAM, .fall = 330,
  .path = {{-130, -260}, {70, -280}},
};
static Burst petals = {
  .count = 6, .x = 390, .y = 205, .size = 18, .color = COLOR_PETAL, .fall = 330,
  .path = {{-190, -150}, {-120, -230}, {-45, -270}, {50, -270}, {125, -230}, {190, -150}},
};

// ---- État --------------------------------------------------------------------
static uint32_t lastUpdate;
static uint32_t lastSlowMessage;
static uint32_t lastWet;      // dernier arrosage, ou dernier rire du génie
static uint32_t bloomStart;
static uint32_t jetStart;
static uint32_t splashStart;
static uint32_t heatStart;
static bool blooming;
static bool budOpened;        // moitié de l'arrosage atteinte : image flower_2
static bool jetFlying;
static bool splashing;
static bool hot;
static bool heatDone;         // la surprise n'arrive qu'une fois
static float water;           // saké reçu, de 0 à WATER_NEEDED
static int pleasure;          // paliers déjà atteints
static int squirtCount;
static gestures::AgitationDetector detector;

static lv_obj_t *flower;
static lv_obj_t *gourd;
static lv_obj_t *jet;
static lv_obj_t *splashImage;
static lv_obj_t *sun;
static lv_obj_t *gaugeFill;

// ---- Dessin ------------------------------------------------------------------

static int flowerY() { return POT_BOTTOM_Y - sprite("flower_1")->header.h; }

static void createSun(lv_obj_t *parent) {
  sun = createCircle(parent, SUN_X, SUN_Y, SUN_SIZE, COLOR_YELLOW, 6);
  lv_obj_set_style_border_color(sun, lv_color_hex(COLOR_SUN), 0);
  setVisible(sun, false);
}

static void createSquirt(lv_obj_t *parent) {
  const lv_image_header_t &size = sprite("splash_1")->header;
  splashImage = createSprite(parent, "splash_1", IMPACT_X - size.w / 2, IMPACT_Y - size.h);
  jet = createSprite(parent, "sake_jet", JET_X, JET_BOTTOM_Y - sprite("sake_jet")->header.h);
  setVisible(splashImage, false);
  setVisible(jet, false);
}

static void show(lv_obj_t *parent) {
  water = 0;
  pleasure = 0;
  squirtCount = 0;
  budOpened = blooming = jetFlying = splashing = hot = heatDone = false;
  preloadSprites({"flower_2", "flower_3", "genie_laugh", "genie_hurt"});
  // De l'arrière-plan au premier plan : le saké ne cache jamais la fleur.
  createSun(parent);
  gaugeFill = createGaugeFill(createGauge(parent, 200, 444, GAUGE_W, 28), COLOR_GREEN);
  lv_obj_set_width(gaugeFill, 0);
  createGuardian(parent, "genie", GENIE_X, GROUND_Y);
  createSquirt(parent);
  flower = createSprite(parent, "flower_1", FLOWER_X, flowerY());
  createBurst(parent, drops);
  createBurst(parent, petals);
  gourd = createSprite(parent, "gourd", GOURD_X, GOURD_Y);
}

// ---- Animations --------------------------------------------------------------

static void moveY(void *object, int32_t y) { lv_obj_set_y((lv_obj_t *)object, y); }

// La fleur saute et retombe en rebondissant.
static void bounceFlower() {
  animate(flower, moveY, flowerY() - FLOWER_JUMP, flowerY(), FLOWER_BOUNCE_MS, lv_anim_path_bounce);
}

// Le soleil descend du haut de l'écran.
static void dropSun() { animate(sun, moveY, -SUN_SIZE, SUN_Y, SUN_MS, lv_anim_path_overshoot); }

// ---- Giclée ------------------------------------------------------------------

// Pendant l'éclat, la fleur recule.
static void setSplashing(bool enabled) {
  splashing = enabled;
  setVisible(splashImage, enabled);
  lv_obj_set_x(flower, enabled ? FLOWER_X - FLOWER_RECOIL : FLOWER_X);
}

static void hitFlower(uint32_t now) {
  jetFlying = false;
  setVisible(jet, false);
  lv_obj_set_pos(gourd, GOURD_X, GOURD_Y);
  splashStart = now;
  setSplashing(true);
  throwBurst(drops, DROPS_MS);
}

static void squirt(uint32_t now) {
  if (jetFlying) hitFlower(now);   // la précédente éclate tout de suite
  jetFlying = true;
  jetStart = now;
  squirtCount++;
  setVisible(jet, true);
  lv_obj_set_pos(gourd, GOURD_X - GOURD_KICK_X, GOURD_Y - GOURD_KICK_Y);
}

static void updateSquirt(uint32_t now) {
  if (jetFlying && now - jetStart >= JET_MS) hitFlower(now);
  if (splashing && now - splashStart >= SPLASH_MS) setSplashing(false);
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t now) {
  detector = gestures::AgitationDetector();
  lastUpdate = lastSlowMessage = lastWet = now;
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
  noteGesture(now);
  squirt(now);
  commentSquirt(now);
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
  bounceFlower();
}

static void startBlooming(uint32_t now) {
  Serial.println("TRIAL_FLOWER bloom");
  blooming = true;
  bloomStart = now;
  setVisible(sun, false);
  lv_image_set_src(flower, sprite("flower_3"));
  showTrialMessage("ELLE EST ÉPANOUIE !", COLOR_GREEN);
  bounceFlower();
  throwBurst(petals, BLOOM_MS);
}

static void setHot(bool enabled, uint32_t now) {
  hot = enabled;
  heatStart = now;
  heatDone = true;
  setTrialStatus(enabled ? "Canicule : arrose !" : "Arrosage au saké");
  lv_obj_set_style_bg_color(gaugeFill, lv_color_hex(enabled ? COLOR_SUN : COLOR_GREEN), 0);
  setVisible(sun, enabled);
  if (!enabled) return;
  Serial.println("TRIAL_FLOWER heat");
  showTrialMessage("CANICULE !", COLOR_RED);
  dropSun();
}

static void updateHeat(uint32_t now) {
  if (!heatDone && water >= HEAT_AT) setHot(true, now);
  if (hot && now - heatStart >= HEAT_MS) setHot(false, now);
}

// Le génie rit quand sa fleur sèche, et frémit à chaque nouveau palier d'arrosage.
static void updateGenie(bool wet, uint32_t now) {
  if (wet) lastWet = now;
  if (now - lastWet >= LAUGH_GAP_MS) {
    lastWet = now;
    guardianLaughs(now);
  }
  const int step = PLEASURE_STEPS * water / WATER_NEEDED;
  if (step <= pleasure) return;
  pleasure = step;
  guardianSuffers(now);
}

static void updateWater(uint32_t elapsedMs, uint32_t now) {
  const float speed = detector.strokesPerSecond(now);
  const bool wet = speed >= MIN_SPEED;
  const float dry = hot ? HEAT_DRY_PER_S : wet ? 0 : DRY_PER_S;
  const float change = (wet ? min(speed, MAX_SPEED) : 0) - dry;
  water = constrain(water + change * elapsedMs / 1000, 0.0f, WATER_NEEDED);
  lv_obj_set_width(gaugeFill, (int)(GAUGE_W * water / WATER_NEEDED));
  updateGenie(wet, now);
  updateHeat(now);
  if (water >= WATER_NEEDED) startBlooming(now);
  else updateBud();
}

static TrialStatus update(uint32_t now) {
  const uint32_t elapsedMs = now - lastUpdate;
  lastUpdate = now;
  updateActors(now);
  updateSquirt(now);
  if (!blooming) updateWater(elapsedMs, now);
  if (!blooming) return TrialStatus::Playing;   // updateWater a pu faire éclore la fleur
  return now - bloomStart >= BLOOM_MS ? TrialStatus::Won : TrialStatus::Winning;
}

const Trial FLOWER_TRIAL = {
  .name = "FLOWER",
  .background = "flower",
  .goal = "Fais éclore la fleur du génie en 20 secondes.\nIl faut 30 allers-retours rapides.",
  .gesture = "Agite le joystick d'un côté à l'autre, le plus vite possible.",
  .hint = Hint::ShakeJoystick,
  .warning = "Trop lent, ou en pleine canicule, la fleur sèche. Temps écoulé : 1 cœur perdu.",
  .failure = dialogue(GENIE, "Trois mille ans de sécheresse, et tu t'essouffles avant la fin. Typique."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
