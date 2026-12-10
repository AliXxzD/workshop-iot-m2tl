// Épreuve 1 du génie : secouer la gourde de gauche à droite pour frotter sa lampe.
#include <Arduino.h>
#include "trial.h"
#include "ui.h"

using gestures::SwingStrength;

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 25000;
static const float RUBS_NEEDED = 48;          // bons frottements à réussir (24 allers-retours)
static const float BURN_PENALTY = 2;          // frottements perdus quand la lampe chauffe
static const uint32_t BURN_MS = 600;          // lampe brûlante : les frottements ne comptent pas
static const uint32_t SLEEP_DELAY_MS = 1500;  // sans bon frottement : le génie se rendort
static const float SLEEP_LOSS_PER_S = 2;      // frottements perdus par seconde de sommeil

static const uint32_t SOFT_MESSAGE_GAP_MS = 1500;
static const uint32_t SMOKE_MS = 800;         // fumée de la victoire
static const uint32_t PUFF_DELAY_MS = 100;    // écart entre deux ronds de fumée
static const int PUFF_COUNT = 4;

// ---- Placement (pixels) ------------------------------------------------------
static const int LAMP_X = 269;
static const int PEDESTAL_Y = 372;    // la lampe est posée à cette hauteur
static const int GOOD_SHAKE = 6;      // décalage de la lampe à chaque frottement
static const int SOFT_SHAKE = 2;
static const int SPOUT_X = 516;       // bout du bec, d'où sort la fumée
static const int SPOUT_Y = 250;
static const int SMOKE_TOP_Y = 110;
static const int PUFF_SIZE = 30;
static const int GAUGE_W = 400;
static const int GAUGE_H = 28;
static const int GAUGE_Y = 436;
static const uint32_t COLOR_SMOKE = 0xB98CF0;

static constexpr Speaker LAMP_GENIE = {"Génie", 0x7A4FB0};

// ---- État --------------------------------------------------------------------
enum class Phase { Rubbing, Burning, Smoking };

static Phase phase;
static uint32_t phaseStart;
static uint32_t lastUpdate;
static uint32_t lastGoodRub;
static uint32_t lastSoftMessage;
static bool asleep;
static float desire;        // désir du génie, de 0 à RUBS_NEEDED
static int shakeSide;       // -1 ou 1 : côté du prochain décalage de la lampe
static gestures::SwingDetector detector;

static lv_obj_t *root;
static lv_obj_t *lamp;
static lv_obj_t *gaugeFill;
static int shownFill;       // largeur affichée de la jauge

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

// ---- Dessin ------------------------------------------------------------------

static void show(lv_obj_t *parent) {
  root = parent;
  desire = 0;
  shownFill = 0;
  lamp = createSprite(root, "lamp", LAMP_X, PEDESTAL_Y - sprite("lamp")->header.h);
  const int border = 4;
  lv_obj_t *gauge = createBox(root, (800 - GAUGE_W) / 2 - border, GAUGE_Y, GAUGE_W + 2 * border,
                              GAUGE_H + 2 * border, COLOR_CREAM, border);
  gaugeFill = createBox(gauge, 0, 0, shownFill, GAUGE_H, COLOR_SMOKE, 0);
}

static void changeDesire(float change) {
  desire = constrain(desire + change, 0.0f, RUBS_NEEDED);
  const int fill = GAUGE_W * desire / RUBS_NEEDED;
  if (fill == shownFill) return;
  shownFill = fill;
  lv_obj_set_width(gaugeFill, fill);
}

static void shakeLamp(int pixels) {
  lv_obj_set_x(lamp, LAMP_X + shakeSide * pixels);
  shakeSide = -shakeSide;
}

static void movePuff(void *puff, int32_t y) { lv_obj_set_y((lv_obj_t *)puff, y); }

// Les ronds de fumée sortent du bec l'un après l'autre et montent.
static void blowSmoke() {
  for (int i = 0; i < PUFF_COUNT; i++) {
    lv_obj_t *puff = createBox(root, SPOUT_X + i * 8, SPOUT_Y, PUFF_SIZE, PUFF_SIZE, COLOR_SMOKE, 3);
    lv_obj_set_style_radius(puff, LV_RADIUS_CIRCLE, 0);

    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, puff);
    lv_anim_set_exec_cb(&anim, movePuff);
    lv_anim_set_values(&anim, SPOUT_Y, SMOKE_TOP_Y + i * PUFF_SIZE);
    lv_anim_set_delay(&anim, i * PUFF_DELAY_MS);
    lv_anim_set_duration(&anim, SMOKE_MS - PUFF_COUNT * PUFF_DELAY_MS);
    lv_anim_start(&anim);
  }
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t now) {
  detector = gestures::SwingDetector();
  lastUpdate = now;
  lastGoodRub = now;
  lastSoftMessage = now;
  asleep = false;
  shakeSide = 1;
  setTrialStatus("Désir du génie");
  enterPhase(Phase::Rubbing, now);
}

static void rubSoftly(uint32_t now) {
  shakeLamp(SOFT_SHAKE);
  if (now - lastSoftMessage < SOFT_MESSAGE_GAP_MS) return;
  lastSoftMessage = now;
  showTrialMessage("PLUS FORT !", COLOR_RED);
}

static void burnLamp(uint32_t now) {
  Serial.println("TRIAL_LAMP burn");
  lv_image_set_src(lamp, sprite("lamp_hot"));
  changeDesire(-BURN_PENALTY);
  showTrialMessage("AÏE, ÇA BRÛLE !", COLOR_RED);
  enterPhase(Phase::Burning, now);
}

static void rubWell(uint32_t now) {
  lastGoodRub = now;
  asleep = false;
  const bool wasCold = desire < RUBS_NEEDED / 2;
  shakeLamp(GOOD_SHAKE);
  changeDesire(1);
  if (desire >= RUBS_NEEDED) {
    Serial.println("TRIAL_LAMP full");
    showTrialMessage("ÇA VIENT !", COLOR_GREEN);
    blowSmoke();
    enterPhase(Phase::Smoking, now);
  } else if (wasCold && desire >= RUBS_NEEDED / 2) {
    Serial.println("TRIAL_LAMP half");
    showTrialMessage("OUI, LÀ, CONTINUE !", COLOR_GREEN);
  }
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  const SwingStrength rub = detector.update(sample, now);
  if (phase != Phase::Rubbing) return;
  switch (rub) {
    case SwingStrength::None:    break;
    case SwingStrength::TooSoft: rubSoftly(now); break;
    case SwingStrength::Good:    rubWell(now); break;
    case SwingStrength::TooHard: burnLamp(now); break;
  }
}

// Sans bon frottement, le génie se rendort et son désir redescend.
static void updateSleep(uint32_t elapsedMs, uint32_t now) {
  if (now - lastGoodRub < SLEEP_DELAY_MS) return;
  changeDesire(-SLEEP_LOSS_PER_S * elapsedMs / 1000);
  if (asleep) return;
  asleep = true;
  Serial.println("TRIAL_LAMP asleep");
  showTrialMessage("Zzz...", COLOR_BLACK);
}

static void coolLamp(uint32_t now) {
  lv_image_set_src(lamp, sprite("lamp"));
  lastGoodRub = now;
  enterPhase(Phase::Rubbing, now);
}

static TrialStatus update(uint32_t now) {
  const uint32_t elapsedMs = now - lastUpdate;
  lastUpdate = now;
  switch (phase) {
    case Phase::Rubbing:
      updateSleep(elapsedMs, now);
      break;
    case Phase::Burning:
      if (now - phaseStart >= BURN_MS) coolLamp(now);
      break;
    case Phase::Smoking:
      if (now - phaseStart >= SMOKE_MS) return TrialStatus::Won;
      break;
  }
  return TrialStatus::Playing;
}

const Trial LAMP_TRIAL = {
  .name = "LAMP",
  .background = "lamp",
  .instructions = narration("Frotte la lampe : secoue la gourde de gauche à droite.\n"
                            "Ni trop mou, ni trop fort !"),
  .failure = dialogue(LAMP_GENIE, "Trois mille ans que j'attends, et tu ne m'as rien fait. Je me rendors."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
