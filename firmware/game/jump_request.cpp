#include "jump_request.h"

static const uint32_t KEPT_MS = 150;   // un saut demandé un peu trop tôt est gardé

static bool isButtonHeld;
static bool isRequested;
static uint32_t requestTime;
static gestures::StrikeDetector strikes;

void resetJumpRequest() {
  isButtonHeld = true;
  isRequested = false;
  strikes = gestures::StrikeDetector();
}

void feedJumpRequest(const gestures::ControllerSample &sample, uint32_t now) {
  const bool isPressed = sample.button && !isButtonHeld;
  isButtonHeld = sample.button;
  const bool hasStruck = strikes.update(sample, now);
  if (!isPressed && !hasStruck) return;
  isRequested = true;
  requestTime = now;
}

bool takeJumpRequest(uint32_t now) {
  const bool jump = isRequested && now - requestTime < KEPT_MS;
  isRequested = false;
  return jump;
}
