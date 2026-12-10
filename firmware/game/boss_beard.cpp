// La barbe tornade : elle aspire Kevin, il faut l'enrouler en tournant le joystick.
#include "boss_attack.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_goon.h"
#include "boss_kevin.h"
#include "boss_scene.h"
#include "effects.h"
#include "trial.h"
#include "ui.h"

static const int GOAL = 4;               // tours de joystick
static const uint32_t DURATION_MS = 10000;

// Placement (pixels, à partir du centre de l'écran).
static const int KEVIN_CAUGHT_X = 20;    // au pied de la tornade
static const int TORNADO_X = 105;
static const int TORNADO_Y = 130;
static const int TORNADO_SWAY = 18;
static const uint32_t SPIN_MS = 90;      // durée d'une image

// Une fois emmêlée, la barbe ligote Goon.
static const int LOOP_COUNT = 4;
static const int LOOP_TOP = -35;
static const int LOOP_STEP = 24;
static const uint32_t TIED_MS = 1200;

static lv_obj_t *tornado;
static lv_obj_t *loops[LOOP_COUNT];
static gestures::CircleDetector circles;
static int turns;
static uint32_t startTime;

static void create(lv_obj_t *parent) {
  sprite("tornado_2");
  tornado = createCentered(parent, "tornado_1", TORNADO_X, TORNADO_Y);
  setVisible(tornado, false);
  for (int i = 0; i < LOOP_COUNT; i++) {
    loops[i] = createBox(parent, ATTACK_GOON_X, LOOP_TOP + LOOP_STEP * i, 130, 30, COLOR_CREAM, 3);
    lv_obj_set_align(loops[i], LV_ALIGN_CENTER);
    lv_obj_set_style_radius(loops[i], LV_RADIUS_CIRCLE, 0);
    setVisible(loops[i], false);
  }
}

static void start(uint32_t now) {
  circles = gestures::CircleDetector();
  turns = 0;
  startTime = now;
  sendGoonTo(ATTACK_GOON_X, GoonPose::Beard);
  sendKevinTo(KEVIN_LEFT_X);
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  if (!circles.update(sample, now)) return;
  turns++;
  showAttackGauge(turns, GOAL);
  kevinActs(now);
}

static void spinTornado(uint32_t now) {
  const lv_image_dsc_t *image = sprite(now / SPIN_MS % 2 ? "tornado_1" : "tornado_2");
  if (lv_image_get_src(tornado) != image) lv_image_set_src(tornado, image);
  lv_obj_set_x(tornado, TORNADO_X + TORNADO_SWAY * sinf(now / 300.0f));
  setVisible(tornado, true);
}

static AttackStatus update(uint32_t now) {
  if (turns >= GOAL) return AttackStatus::Won;
  if (hasGoonArrived()) spinTornado(now);
  const int elapsed = LV_MIN(now - startTime, DURATION_MS);
  sendKevinTo(KEVIN_LEFT_X + (KEVIN_CAUGHT_X - KEVIN_LEFT_X) * elapsed / (int)DURATION_MS);
  return AttackStatus::Running;
}

// Montre la barbe enroulée autour de Goon, jusqu'à 100 %.
static void tieGoon(void *, int32_t percent) {
  for (lv_obj_t *loop : loops) setVisible(loop, percent < 100);
}

static void finish(bool won, uint32_t) {
  setVisible(tornado, false);
  if (!won) return;
  sendKevinTo(KEVIN_LEFT_X);
  animate(loops[0], tieGoon, 0, 100, TIED_MS, lv_anim_path_linear);
}

const Attack BEARD_ATTACK = {
  .order = "« Vingt ans que je\nla laisse pousser ! »\nSA BARBE T'ASPIRE !\nEnroule-la : TOURNE le joystick !",
  .hint = Hint::SpinJoystick,
  .praise = "SAUCISSONNÉ !",
  .reproach = "ASPIRÉ ! GOON +1",
  .durationMs = DURATION_MS,
  .create = create,
  .start = start,
  .feed = feed,
  .update = update,
  .finish = finish,
};
