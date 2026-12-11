#include "controller_input.h"

#include <Arduino.h>
#include "gourd_receiver.h"

using gestures::ControllerSample;

static const uint32_t SILENCE_MS = 500;        // sans ligne valide depuis ce délai : retour au repos
static const uint32_t LOST_MS = 1000;          // ... puis contrôleur perdu
static const size_t RX_BUFFER_BYTES = 2048;    // ~1,5 s de lignes : rien ne se perd pendant un chargement

static const ControllerSample NEUTRAL = {
  {0, 0, gestures::ONE_G}, {0, 0, 0}, gestures::JOY_CENTER, gestures::JOY_CENTER, 0, 0
};

static ControllerSample sample = NEUTRAL;
static uint32_t lastSampleMs = 0;

static char line[64];
static size_t lineLength = 0;
static unsigned invalidLines = 0;
static const Shortcut NO_SHORTCUT = {'\0', 0};
static Shortcut shortcut = NO_SHORTCUT;

void initController() {
  Serial.setRxBufferSize(RX_BUFFER_BYTES);
  Serial.begin(115200);
  initGourd();
}

static bool isBetween(int value, int low, int high) { return value >= low && value <= high; }

// Ligne attendue : j <joy_x> <joy_y> <button> <ax> <ay> <az> <sound>
static bool parseLine() {
  int joyX, joyY, button, ax, ay, az, sound;
  int end = 0;
  if (sscanf(line, "j %d %d %d %d %d %d %d %n", &joyX, &joyY, &button, &ax, &ay, &az, &sound, &end) != 7) return false;
  if (line[end] != '\0') return false;
  if (!isBetween(joyX, 0, gestures::ADC_MAX) || !isBetween(joyY, 0, gestures::ADC_MAX)) return false;
  if (!isBetween(sound, 0, gestures::ADC_MAX) || !isBetween(button, 0, 1)) return false;
  for (int accel : {ax, ay, az}) {
    if (!isBetween(accel, INT16_MIN, INT16_MAX)) return false;
  }
  sample = NEUTRAL;
  sample.joy_x = joyX;
  sample.joy_y = joyY;
  sample.button = button;
  sample.accel[0] = ax;
  sample.accel[1] = ay;
  sample.accel[2] = az;
  sample.sound = sound;
  return true;
}

// Ajoute les caractères reçus à la ligne en cours ; true quand elle est complète.
static bool readLine() {
  while (Serial.available()) {
    const char c = Serial.read();
    if (c == '\n') {
      line[lineLength] = '\0';
      lineLength = 0;
      return true;
    }
    if (lineLength < sizeof(line) - 1) line[lineLength++] = c;   // ligne trop longue : coupée, donc invalide
  }
  return false;
}

// Ligne attendue : g <1 à 7> ou k <0 à 6>
static bool parseShortcut() {
  Shortcut received;
  if (sscanf(line, "%c %d", &received.kind, &received.number) != 2) return false;
  const bool valid = (received.kind == 'g' && isBetween(received.number, 1, 7)) ||
                     (received.kind == 'k' && isBetween(received.number, 0, 6));
  if (valid) shortcut = received;
  return valid;
}

Shortcut takeShortcut() {
  const Shortcut taken = shortcut;
  shortcut = NO_SHORTCUT;
  return taken;
}

bool readControllerSample() {
  if (readGourdSample(sample)) {
    lastSampleMs = millis();
    return true;
  }
  while (readLine()) {
    if (parseLine()) {
      lastSampleMs = millis();
      return true;
    }
    if (parseShortcut()) continue;
    invalidLines++;
    Serial.printf("INPUT %u lignes invalides\n", invalidLines);
  }
  if (millis() - lastSampleMs >= SILENCE_MS) sample = NEUTRAL;
  return false;
}

bool isControllerConnected() { return millis() - lastSampleMs < LOST_MS; }

const ControllerSample &controllerSample() { return sample; }
