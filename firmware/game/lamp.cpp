// Épreuve 1 du génie : secouer la banane de gauche à droite pour frotter sa lampe.
#include <Arduino.h>
#include "actors.h"
#include "effects.h"
#include "trial.h"
#include "ui.h"

using gestures::SwingStrength;

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 22000;
static const float RUBS_NEEDED = 60;          // bons frottements à réussir (30 allers-retours)
static const float BURN_PENALTY = 2;          // frottements perdus quand la lampe chauffe
static const uint32_t BURN_MS = 600;          // lampe brûlante : les frottements ne comptent pas
static const uint32_t SLEEP_DELAY_MS = 800;   // sans bon frottement : le génie se rendort
static const float SLEEP_LOSS_PER_S = 5;      // frottements perdus par seconde de sommeil
static const float EYES_AT = RUBS_NEEDED / 2;       // le génie ouvre les yeux
static const float GENTLE_AT = RUBS_NEEDED * 0.7f;  // surprise : il faut frotter doucement
static const uint32_t GENTLE_MS = 3000;

static const uint32_t SOFT_MESSAGE_GAP_MS = 1500;
static const uint32_t SHAKE_MS = 90;
static const uint32_t GAUGE_SLIDE_MS = 120;   // la jauge glisse vers sa valeur
static const uint32_t LIDS_MS = 300;
static const uint32_t SPARKS_MS = 350;
static const int RUBS_PER_SPARKS = 4;
static const int RUBS_PER_PUFF = 5;
static const uint32_t PUFF_MS = 900;
static const uint32_t PUFF_DELAY_MS = 150;    // écart entre les volutes de la victoire
static const uint32_t WIN_MS = 1000;

// ---- Placement (pixels) ------------------------------------------------------
static const int LAMP_X = 269;
static const int PEDESTAL_Y = 372;    // la lampe est posée à cette hauteur
static const int GOOD_SHAKE = 7;      // décalage de la lampe à chaque frottement
static const int SOFT_SHAKE = 3;
static const int KEVIN_X = 220;
static const int GROUND_Y = 428;
static const int GAUGE_W = 400;

static Burst sparks = {
  .count = 4, .x = 400, .y = 280, .size = 20, .color = COLOR_YELLOW, .fall = 0,
  .path = {{-130, -60}, {-50, -110}, {45, -115}, {110, -70}},
};

static const int PUFF_COUNT = 4;
static const int PUFF_SIZE = 26;
static const int SPOUT_X = 508;       // bout du bec, d'où sort la fumée
static const int SPOUT_Y = 245;
static const int PUFF_RISE = 150;
static const int PUFF_SWAY = 14;

// Nuage au bout du bec : cercles (x, y, diamètre) et yeux, depuis son coin haut gauche.
static const int CLOUD_X = 425;
static const int CLOUD_Y = 132;
static const int CLOUD_CIRCLES[][3] = {{0, 28, 72}, {48, 3, 100}, {118, 26, 72}, {84, 92, 32}, {84, 114, 20}};
static const int EYES_X[2] = {52, 102};
static const int EYES_Y = 38;
static const int EYE_W = 42;
static const int EYE_H = 36;
static const int LID_CLOSED = EYE_H;  // hauteur d'une paupière
static const int LID_BORED = EYE_H / 2;

static const uint32_t COLOR_SMOKE = 0xB98CF0;

// ---- État --------------------------------------------------------------------
enum class Phase { Rubbing, Burning, Won };

static Phase phase;
static uint32_t phaseStart;
static uint32_t lastUpdate;
static uint32_t lastGoodRub;
static uint32_t lastSoftMessage;
static uint32_t gentleStart;
static bool gentle;
static bool gentleDone;     // la surprise n'arrive qu'une fois
static bool eyesOpened;
static bool asleep;
static float desire;        // désir du génie, de 0 à RUBS_NEEDED
static float shownDesire;   // valeur affichée par la jauge
static int goodRubs;
static int shakeSide;       // -1 ou 1 : côté du prochain décalage de la lampe
static gestures::SwingDetector detector;

static lv_obj_t *lamp;
static lv_obj_t *gaugeFill;
static lv_obj_t *cloud;
static lv_obj_t *lids[2];
static lv_obj_t *puffs[PUFF_COUNT];

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

// ---- Dessin ------------------------------------------------------------------

// Un œil dont la paupière, de la couleur du nuage, cache le haut.
static lv_obj_t *createEye(int x) {
  lv_obj_t *eye = createBox(cloud, x, EYES_Y, EYE_W, EYE_H, COLOR_WHITE, 3);
  lv_obj_set_style_radius(eye, LV_RADIUS_CIRCLE, 0);
  createCircle(cloud, x + EYE_W / 2 - 6, EYES_Y + EYE_H / 2, 12, COLOR_BLACK, 0);
  lv_obj_t *lid = createBox(cloud, x - 2, EYES_Y - 2, EYE_W + 4, LID_CLOSED, COLOR_SMOKE, 4);
  lv_obj_set_style_border_side(lid, LV_BORDER_SIDE_BOTTOM, 0);
  return lid;
}

static void createCloud(lv_obj_t *parent) {
  cloud = createBox(parent, CLOUD_X, CLOUD_Y, 194, 138, COLOR_BLACK, 0);
  lv_obj_set_style_bg_opa(cloud, LV_OPA_TRANSP, 0);
  // Les cercles noirs d'abord : seul leur bord dépasse, c'est le contour du nuage.
  for (const auto &[x, y, size] : CLOUD_CIRCLES) createCircle(cloud, x, y, size, COLOR_BLACK, 0);
  for (const auto &[x, y, size] : CLOUD_CIRCLES) createCircle(cloud, x + 3, y + 3, size - 6, COLOR_SMOKE, 0);
  for (int i = 0; i < 2; i++) lids[i] = createEye(EYES_X[i]);
  setVisible(cloud, false);
}

static void show(lv_obj_t *parent) {
  desire = 0;
  shownDesire = 0;
  goodRubs = 0;
  eyesOpened = false;
  preloadSprites({"lamp_hot", "act_rub_2"});
  for (lv_obj_t *&puff : puffs) {
    puff = createCircle(parent, SPOUT_X, SPOUT_Y, PUFF_SIZE, COLOR_SMOKE, 3);
    setVisible(puff, false);
  }
  createCloud(parent);
  lamp = createSprite(parent, "lamp", LAMP_X, PEDESTAL_Y - sprite("lamp")->header.h);
  createKevin(parent, "rub", KEVIN_X, GROUND_Y);
  createBurst(parent, sparks);
  gaugeFill = createGaugeFill(createGauge(parent, 200, 440, GAUGE_W, 28), COLOR_SMOKE);
  lv_obj_set_width(gaugeFill, 0);
}

static void changeDesire(float change) { desire = constrain(desire + change, 0.0f, RUBS_NEEDED); }

static void slideGauge(uint32_t elapsedMs) {
  shownDesire += (desire - shownDesire) * min(1.0f, (float)elapsedMs / GAUGE_SLIDE_MS);
  lv_obj_set_width(gaugeFill, (int)(GAUGE_W * shownDesire / RUBS_NEEDED + 0.5f));
}

// ---- Animations --------------------------------------------------------------

static void moveLamp(void *, int32_t x) { lv_obj_set_x(lamp, x); }

static void shakeLamp(int pixels) {
  const int from = lv_obj_get_x_aligned(lamp);
  animate(lamp, moveLamp, from, LAMP_X + shakeSide * pixels, SHAKE_MS, lv_anim_path_overshoot);
  shakeSide = -shakeSide;
}

static void moveLids(void *, int32_t height) {
  for (lv_obj_t *lid : lids) lv_obj_set_height(lid, height);
}

static void slideLids(int from, int to) { animate(lids[0], moveLids, from, to, LIDS_MS, lv_anim_path_ease_out); }

// Une volute sort du bec et monte en ondulant.
static void movePuff(void *puff, int32_t percent) {
  const int sway = PUFF_SWAY * lv_trigo_sin(percent * 720 / 100) / 32767;
  lv_obj_set_pos((lv_obj_t *)puff, SPOUT_X + sway, SPOUT_Y - PUFF_RISE * percent / 100);
  setVisible((lv_obj_t *)puff, percent < 100);
}

static void blowPuff(int index, uint32_t delayMs) {
  animate(puffs[index], movePuff, 0, 100, PUFF_MS, lv_anim_path_ease_out, delayMs);
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t now) {
  detector = gestures::SwingDetector();
  lastUpdate = now;
  lastGoodRub = now;
  lastSoftMessage = now;
  asleep = false;
  gentle = false;
  gentleDone = false;
  shakeSide = 1;
  setTrialStatus("Astique la lampe");
  enterPhase(Phase::Rubbing, now);
}

static void setGentle(bool enabled, uint32_t now) {
  gentle = enabled;
  gentleStart = now;
  gentleDone = true;
  setTrialStatus(enabled ? "Plus doucement..." : "Astique la lampe");
  if (enabled) showTrialMessage("PLUS DOUCEMENT...", COLOR_BLACK);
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
  shakeLamp(GOOD_SHAKE);
  changeDesire(gentle ? -2 * BURN_PENALTY : -BURN_PENALTY);
  showTrialMessage("AÏE, ÇA BRÛLE !", COLOR_RED);
  enterPhase(Phase::Burning, now);
}

// Deux yeux blasés s'ouvrent dans la fumée.
static void openEyes() {
  Serial.println("TRIAL_LAMP eyes");
  eyesOpened = true;
  setVisible(cloud, true);
  slideLids(LID_CLOSED, LID_BORED);
  showTrialMessage("OUI, LÀ, CONTINUE !", COLOR_GREEN);
}

static void win(uint32_t now) {
  Serial.println("TRIAL_LAMP full");
  showTrialMessage("ÇA VIENT !", COLOR_GREEN);
  throwBurst(sparks, SPARKS_MS);
  for (int i = 0; i < PUFF_COUNT; i++) blowPuff(i, i * PUFF_DELAY_MS);
  enterPhase(Phase::Won, now);
}

static void rubWell(uint32_t now) {
  lastGoodRub = now;
  goodRubs++;
  changeDesire(1);
  shakeLamp(GOOD_SHAKE);
  if (asleep && eyesOpened) slideLids(LID_CLOSED, LID_BORED);
  asleep = false;
  if (goodRubs % RUBS_PER_SPARKS == 0) throwBurst(sparks, SPARKS_MS);
  if (goodRubs % RUBS_PER_PUFF == 0) blowPuff(goodRubs / RUBS_PER_PUFF % PUFF_COUNT, 0);

  if (desire >= RUBS_NEEDED) win(now);
  else if (!eyesOpened && desire >= EYES_AT) openEyes();
  else if (!gentleDone && desire >= GENTLE_AT) setGentle(true, now);
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  const SwingStrength rub = detector.update(sample, now);
  if (rub == SwingStrength::None || phase != Phase::Rubbing) return;
  if (shakeSide > 0) kevinActs(now);   // un geste par aller-retour, sinon il reste figé
  if (rub == SwingStrength::TooHard) burnLamp(now);
  else if (rub == SwingStrength::Good || gentle) rubWell(now);
  else rubSoftly(now);
}

// Sans bon frottement, le génie se rendort et son désir redescend.
static void updateSleep(uint32_t elapsedMs, uint32_t now) {
  if (now - lastGoodRub < SLEEP_DELAY_MS) return;
  changeDesire(-SLEEP_LOSS_PER_S * elapsedMs / 1000);
  if (asleep) return;
  asleep = true;
  Serial.println("TRIAL_LAMP asleep");
  showTrialMessage("Zzz...", COLOR_BLACK);
  if (eyesOpened) slideLids(LID_BORED, LID_CLOSED);
}

static void coolLamp(uint32_t now) {
  lv_image_set_src(lamp, sprite("lamp"));
  lastGoodRub = now;
  enterPhase(Phase::Rubbing, now);
}

static TrialStatus update(uint32_t now) {
  const uint32_t elapsedMs = now - lastUpdate;
  lastUpdate = now;
  updateActors(now);
  slideGauge(elapsedMs);
  if (gentle && now - gentleStart >= GENTLE_MS) setGentle(false, now);
  switch (phase) {
    case Phase::Rubbing:
      updateSleep(elapsedMs, now);
      break;
    case Phase::Burning:
      if (now - phaseStart >= BURN_MS) coolLamp(now);
      break;
    case Phase::Won:
      return now - phaseStart >= WIN_MS ? TrialStatus::Won : TrialStatus::Winning;
  }
  return TrialStatus::Playing;
}

const Trial LAMP_TRIAL = {
  .name = "LAMP",
  .background = "lamp",
  .goal = "Frotte la lampe 60 fois en 22 secondes pour réveiller le génie.",
  .gesture = "Secoue la banane de gauche à droite, ni trop mou, ni trop fort.",
  .hint = Hint::LeftRight,
  .warning = "Trop fort, la lampe brûle. Si tu t'arrêtes, la jauge redescend.\nTemps écoulé : 1 cœur perdu.",
  .failure = dialogue(KEVIN, "J'ai frotté, frotté... et rien n'est sorti. Comme d'habitude."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
