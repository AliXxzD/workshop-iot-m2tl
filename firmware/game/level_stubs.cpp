// Provisoire : niveaux pas encore livrés, réussis après 3 s. Retirer la ligne d'un niveau quand
// son fichier arrive.
#include <Arduino.h>
#include "level.h"
#include "ui.h"

static const uint32_t STUB_MS = 3000;
static uint32_t startTime;

static void showStub(lv_obj_t *parent, bool) {
  createLabel(parent, "En construction", FONT_TITLE, COLOR_WHITE);
  startTime = millis();
}

static void ignoreSample(const gestures::ControllerSample &, uint32_t) {}

static LevelEvent waitStub(uint32_t now) { return now - startTime >= STUB_MS ? LevelEvent::Done : LevelEvent::None; }

static constexpr Level stub(const char *name) {
  return {name, nullptr, "En construction", showStub, ignoreSample, waitStub};
}

const Level RUN_LEVEL = stub("run");
const Level CHIMNEY_LEVEL = stub("chimney");
const Level BALLOONS_LEVEL = stub("balloons");
const Level SHEEP_RIDE_LEVEL = stub("ride");
const Level CARPET_LEVEL = stub("carpet");
const Level TOWER_LEVEL = stub("tower");
