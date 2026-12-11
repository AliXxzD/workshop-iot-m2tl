// Le bouquet final : la jauge se remplit par des lancers, et redescend si le joueur tarde.
#include "boss_attack.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_goon.h"
#include "boss_kevin.h"
#include "boss_scene.h"
#include "trial.h"
#include "ui.h"

static const int GOAL = 12;                   // lancers
static const uint32_t PAUSE_MS = 1500;        // pause permise entre deux lancers...
static const uint32_t PAUSE_STEP_MS = 50;     // ... raccourcie à chaque lancer réussi

static gestures::StrikeDetector strikes;
static int shots;
static uint32_t lastShot;

static void start(uint32_t now) {
  strikes = gestures::StrikeDetector();
  shots = 0;
  lastShot = now;
  sendGoonTo(ATTACK_GOON_X, GoonPose::Laugh);
  sendKevinTo(KEVIN_LEFT_X);
  setTrialStatus("Bouquet final !");
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  if (!strikes.update(sample, now)) return;
  lastShot = now;
  explodeAround(shots, now);
  hurtGoon(now);
  kevinActs(now);
  shots++;
  showAttackGauge(shots, GOAL);
}

static AttackStatus update(uint32_t now) {
  if (shots >= GOAL) return AttackStatus::Won;
  if (shots == 0 || now - lastShot < PAUSE_MS - PAUSE_STEP_MS * shots) return AttackStatus::Running;
  lastShot = now;
  shots--;
  showAttackGauge(shots, GOAL);
  showTrialMessage("PLUS VITE !", COLOR_RED);
  return AttackStatus::Running;
}

static void finish(bool, uint32_t) {}

const Attack BOUQUET_ATTACK = {
  .order = "TIENS JUSQU'AU BOUT !\nLance, lance, de plus en plus vite !",
  .hint = Hint::Strike,
  .praise = "QUEL BOUQUET !",
  .reproach = "",   // sans limite de temps : jamais perdu
  .durationMs = 0,
  .create = nullptr,   // rien à créer
  .start = start,
  .feed = feed,
  .update = update,
  .finish = finish,
};
