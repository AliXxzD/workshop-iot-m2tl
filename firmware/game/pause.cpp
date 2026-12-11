#include "pause.h"

#include <Arduino.h>
#include "ui.h"

static bool paused = false;
static uint32_t pauseStart;
static uint32_t pausedMs = 0;   // durée totale des pauses finies

static lv_obj_t *panel;

uint32_t gameTime() { return (paused ? pauseStart : millis()) - pausedMs; }

void createPausePanel() {
  panel = createPanel(lv_layer_top(), 160, 170, 480, 140);
  lv_obj_align(createLabel(panel, "BANANE DÉCONNECTÉE", FONT_TITLE, COLOR_RED), LV_ALIGN_TOP_MID, 0, 22);
  lv_obj_align(createLabel(panel, "Le jeu reprendra dès son retour.", FONT_TEXT, COLOR_BLACK), LV_ALIGN_BOTTOM_MID, 0, -22);
  setVisible(panel, false);
}

bool isPaused() { return paused; }

void setPaused(bool newPaused) {
  if (newPaused == paused) return;
  Serial.println(newPaused ? "PAUSE banane perdue" : "PAUSE finie");
  if (newPaused) pauseStart = millis();
  else pausedMs += millis() - pauseStart;
  paused = newPaused;
  setVisible(panel, paused);
}
