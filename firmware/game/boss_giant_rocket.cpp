// La fusée géante : sa mèche brûle, il faut souffler pour l'éteindre avant qu'elle parte sur Kevin.
#include "boss_attack.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_goon.h"
#include "boss_kevin.h"
#include "boss_scene.h"
#include "trial.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t BURN_MS = 10000;        // temps pour que la mèche brûle en entier
static const uint32_t BLOW_GOAL_MS = 1500;    // souffle à fournir en tout
static const int REWIND = 2;                  // en soufflant, l'étincelle recule 2 fois plus vite qu'elle n'avance
static const uint32_t MAX_STEP_MS = 50;
static const uint32_t ARRIVAL_MS = 800;
static const uint32_t FLIGHT_MS = 500;
static const uint32_t FLICKER_MS = 80;

// ---- Placement (pixels, à partir du centre de l'écran) -----------------------
static const int ROCKET_X = -20;
static const int ROCKET_Y = 135;
static const int HIDDEN_X = 600;              // hors de l'écran
static const int IMPACT_Y = -20;
static const int KNOT_COUNT = 16;             // la mèche : des nœuds, de la fusée vers son bout
static const int KNOT_X = 164;
static const int KNOT_STEP = 14;
static const int FUSE_Y = 145;
static const int FUSE_WAVE = 14;

// ---- État --------------------------------------------------------------------
static lv_obj_t *rocket;
static lv_obj_t *knots[KNOT_COUNT];
static lv_obj_t *spark;
static gestures::BlowDetector blow(0);
static bool wasBlowing;
static uint32_t startTime;
static uint32_t lastUpdate;
static int burntMs;        // de 0 à BURN_MS
static uint32_t blownMs;

static int knotY(int i) { return FUSE_Y + FUSE_WAVE * sinf(0.8f * i); }

static void create(lv_obj_t *parent) {
  sprite("giant_rocket_back");
  rocket = createCentered(parent, "giant_rocket", ROCKET_X, ROCKET_Y);
  setVisible(rocket, false);
  for (int i = 0; i < KNOT_COUNT; i++) {
    knots[i] = createDot(parent, 16, COLOR_CREAM);
    lv_obj_set_pos(knots[i], KNOT_X + KNOT_STEP * i, knotY(i));
    setVisible(knots[i], false);
  }
  spark = createDot(parent, 30, COLOR_YELLOW);
  setVisible(spark, false);
}

// ---- Fusée -------------------------------------------------------------------

static void setRocketX(void *, int32_t x) { lv_obj_set_x(rocket, x); }

static void hideFuse() {
  setVisible(spark, false);
  for (lv_obj_t *knot : knots) setVisible(knot, false);
}

// Retournée, la fusée vole vers Goon et explose sur lui.
static void flyBack(void *, int32_t percent) {
  lv_obj_set_pos(rocket, ROCKET_X + (ATTACK_GOON_X - ROCKET_X) * percent / 100,
                 ROCKET_Y + (IMPACT_Y - ROCKET_Y) * percent / 100);
  if (percent < 100) return;
  setVisible(rocket, false);
  explodeAt(ATTACK_GOON_X, IMPACT_Y, millis());
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t now) {
  using namespace gestures;
  blow = BlowDetector(soundThreshold(roomNoise(), BLOW_FACTOR_PCT, BLOW_MARGIN).level);
  wasBlowing = false;
  startTime = now;
  lastUpdate = now;
  burntMs = 0;
  blownMs = 0;
  sendGoonTo(ATTACK_GOON_X, GoonPose::Laugh);
  sendKevinTo(KEVIN_LEFT_X);
  setVisible(rocket, true);
  animate(rocket, setRocketX, HIDDEN_X, ROCKET_X, ARRIVAL_MS, lv_anim_path_ease_out);
  setTrialStatus("Souffle !");
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  const bool blowing = blow.update(sample, now);
  if (blowing && !wasBlowing) kevinActs(now);
  wasBlowing = blowing;
}

// La mèche brûle ; le souffle fait reculer l'étincelle.
static void burn(uint32_t elapsed) {
  if (!blow.blowing()) {
    burntMs += elapsed;
    return;
  }
  blownMs += elapsed;
  burntMs = LV_MAX(0, burntMs - REWIND * (int)elapsed);
  showAttackGauge(LV_MIN(blownMs, BLOW_GOAL_MS), BLOW_GOAL_MS);
}

static void drawFuse(uint32_t now) {
  const int left = KNOT_COUNT - 1 - (KNOT_COUNT - 1) * burntMs / (int)BURN_MS;   // dernier nœud intact
  for (int i = 0; i < KNOT_COUNT; i++) setVisible(knots[i], i <= left);
  lv_obj_set_pos(spark, KNOT_X + KNOT_STEP * left, knotY(left));
  lv_obj_set_style_bg_color(spark, lv_color_hex(now / FLICKER_MS % 2 ? COLOR_YELLOW : COLOR_ORANGE), 0);
  setVisible(spark, true);
}

static AttackStatus update(uint32_t now) {
  const uint32_t elapsed = LV_MIN(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;
  if (now - startTime < ARRIVAL_MS) return AttackStatus::Running;
  burn(elapsed);
  if (blownMs >= BLOW_GOAL_MS) return AttackStatus::Won;
  if (burntMs >= (int)BURN_MS) return AttackStatus::Lost;
  drawFuse(now);
  return AttackStatus::Running;
}

static void finish(bool won, uint32_t) {
  hideFuse();
  if (!won) {   // elle explose sur Kevin
    setVisible(rocket, false);
    return;
  }
  lv_image_set_src(rocket, sprite("giant_rocket_back"));
  animate(rocket, flyBack, 0, 100, FLIGHT_MS, lv_anim_path_ease_in);
}

const Attack GIANT_ROCKET_ATTACK = {
  .order = "« Encore une mèche\ntrop courte, Kevin ? »\nSOUFFLE pour l'éteindre !",
  .praise = "RETOUR À L'ENVOYEUR !",
  .reproach = "BOUM ! GOON +1",
  .durationMs = 0,   // la mèche sert de chrono
  .create = create,
  .start = start,
  .feed = feed,
  .update = update,
  .finish = finish,
};
