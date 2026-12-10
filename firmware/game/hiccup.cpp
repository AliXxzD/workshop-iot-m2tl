#include "hiccup.h"

#include <Arduino.h>
#include "hud.h"
#include "trial.h"   // showTrialMessage()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t MIN_WAIT_MS = 6000;   // avant le premier hoquet, puis entre deux
static const uint32_t MAX_WAIT_MS = 9000;
static const uint32_t LEVEL_HICCUP_MS = 1800;
static const uint32_t TRIAL_HICCUP_MS = 1200;

// ---- État --------------------------------------------------------------------
static bool wasAtRisk;
static bool hasHiccuped;        // depuis que le joueur a la main
static uint32_t lastHiccup;
static uint32_t nextHiccup;
static gestures::GravityFilter gravity;

static void planNext(uint32_t now) { nextHiccup = now + random(MIN_WAIT_MS, MAX_WAIT_MS + 1); }

static void hiccup(uint32_t now) {
  Serial.println("HICCUP");
  hasHiccuped = true;
  lastHiccup = now;
  planNext(now);
  showTrialMessage("*HIC !*", COLOR_BLACK);
  showKevinHiccup();
}

void updateHiccup(bool isAtRisk, uint32_t now) {
  if (isAtRisk && !wasAtRisk) planNext(now);
  wasAtRisk = isAtRisk;
  if (!isAtRisk) hasHiccuped = false;
  else if ((int32_t)(now - nextHiccup) >= 0) hiccup(now);
}

static bool isHiccuping(uint32_t durationMs, uint32_t now) { return hasHiccuped && now - lastHiccup < durationMs; }

bool isHiccupingInLevel(uint32_t now) { return isHiccuping(LEVEL_HICCUP_MS, now); }

gestures::ControllerSample feltInLevel(gestures::ControllerSample sample, uint32_t now) {
  if (!isHiccupingInLevel(now)) return sample;
  sample.joy_x = gestures::JOY_CENTER - gestures::joyOffset(sample.joy_x);
  sample.joy_y = gestures::JOY_CENTER - gestures::joyOffset(sample.joy_y);
  return sample;
}

// Manette immobile, tenue comme le joueur la tient.
static gestures::ControllerSample restingSample() {
  gestures::ControllerSample sample = {};
  sample.accel[0] = gravity.value().x;
  sample.accel[1] = gravity.value().y;
  sample.accel[2] = gravity.value().z;
  sample.joy_x = gestures::JOY_CENTER;
  sample.joy_y = gestures::JOY_CENTER;
  return sample;
}

gestures::ControllerSample feltInTrial(gestures::ControllerSample sample, uint32_t now) {
  gravity.update(sample);
  return isHiccuping(TRIAL_HICCUP_MS, now) ? restingSample() : sample;
}
