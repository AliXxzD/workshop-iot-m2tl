// Le bouclier doré : les fusées rebondissent, il faut le frotter pour éblouir Maître Goon.
#include "boss_attack.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_goon.h"
#include "boss_kevin.h"
#include "boss_scene.h"
#include "effects.h"
#include "trial.h"
#include "ui.h"

using gestures::SwingStrength;

static const int GOAL = 8;                   // frottements
static const int KEVIN_X = ATTACK_GOON_X - ROCKET_DX;   // sa fusée part droit sur le bouclier
static const int SHIELD_X = ATTACK_GOON_X + 7;   // par-dessus le bouclier de son image
static const int SHIELD_Y = -3;
static const int RUB_SHIFT = 8;
static const uint32_t FALL_MS = 700;
static const int FALL_HEIGHT = 420;

static lv_obj_t *shield;
static gestures::SwingDetector swings;
static int rubs;
static bool demoDone;          // Kevin a tiré une fusée, qui a rebondi

static void create(lv_obj_t *parent) {
  sprite("shield_shiny");
  shield = createCentered(parent, "shield_dull", SHIELD_X, SHIELD_Y);
  setVisible(shield, false);
}

static void start(uint32_t) {
  swings = gestures::SwingDetector();
  rubs = 0;
  demoDone = false;
  sendGoonTo(ATTACK_GOON_X, GoonPose::Shield);
  sendKevinTo(KEVIN_X);
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  const SwingStrength strength = swings.update(sample, now);
  if (strength == SwingStrength::None) return;
  if (strength == SwingStrength::TooSoft) {
    showTrialMessage("PLUS FORT !", COLOR_RED);
    return;
  }
  rubs++;
  showAttackGauge(rubs, GOAL);
  lv_obj_set_x(shield, SHIELD_X + (rubs % 2 ? RUB_SHIFT : -RUB_SHIFT));
  kevinActs(now);
}

// Montre au joueur que les fusées ne servent plus à rien.
static void updateDemo(bool guarding, uint32_t now) {
  if (guarding && !demoDone) {
    demoDone = true;
    fireRocket(now);
    kevinActs(now);
  }
  if (!hasRocketLanded(now)) return;
  burstAt(SHIELD_X, SHIELD_Y, now);
  showTrialMessage("CLANG !", COLOR_RED);
}

static AttackStatus update(uint32_t now) {
  const bool guarding = hasGoonArrived() && !isGoonPosing(now);
  setVisible(shield, guarding);
  updateDemo(guarding, now);
  return rubs >= GOAL ? AttackStatus::Won : AttackStatus::Running;
}

static void setShieldY(void *, int32_t y) { lv_obj_set_y(shield, y); }

static void finish(bool won, uint32_t now) {
  if (!won) {   // coup de bouclier
    setVisible(shield, false);
    sendKevinTo(KEVIN_LEFT_X);
    return;
  }
  lv_image_set_src(shield, sprite("shield_shiny"));
  setVisible(shield, true);
  explodeAt(SHIELD_X, SHIELD_Y, now);
  animate(shield, setShieldY, SHIELD_Y, SHIELD_Y + FALL_HEIGHT, FALL_MS, lv_anim_path_ease_in);
}

const Attack SHIELD_ATTACK = {
  .order = "« Personne ne touche\nà mon gros bouclier ! »\nFROTTE-LE jusqu'à l'éblouir !\n(de gauche à droite)",
  .hint = Hint::LeftRight,
  .praise = "ÉBLOUI !",
  .reproach = "BONG ! GOON +1",
  .durationMs = 10000,
  .create = create,
  .start = start,
  .feed = feed,
  .update = update,
  .finish = finish,
};
