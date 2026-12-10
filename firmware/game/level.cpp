#include "level.h"

#include <Arduino.h>
#include "hud.h"
#include "level_runner.h"
#include "ui.h"

static const int SHOCKS_PER_LIFE = 2;
static const uint32_t HINT_MS = 3000;

static const Level *level;
static bool started;          // premier updateLevel() passé
static uint32_t startTime;
static int shocks;            // depuis le début du niveau

static lv_obj_t *hearts;
static lv_obj_t *hintBox;

static void createHint(lv_obj_t *parent) {
  hintBox = createPanel(parent, 200, 8, 588, 36);
  createLabel(hintBox, level->hint, FONT_TEXT, COLOR_BLACK);
}

void showLevel(lv_obj_t *parent, const Level &newLevel, int lives, bool isDrunk) {
  level = &newLevel;
  started = false;
  shocks = 0;

  lv_obj_t *scene = createLayer(parent);
  createAvatars(parent, nullptr, isDrunk);
  hearts = createHearts(parent, 96, 10, lives);
  createHint(parent);
  createMessage(parent);
  level->show(scene, isDrunk);
}

void feedLevel(const gestures::ControllerSample &sample, uint32_t now) { level->feed(sample, now); }

static void start(uint32_t now) {
  Serial.printf("LEVEL %s start\n", level->name);
  started = true;
  startTime = now;
}

// Un choc entame le dernier cœur, le suivant le vide.
static LevelEvent takeShock(int lives) {
  shocks++;
  Serial.printf("LEVEL %s shock %d\n", level->name, shocks);
  showKevinMissed();
  const bool losesLife = shocks % SHOCKS_PER_LIFE == 0;
  showHearts(hearts, losesLife ? lives - 1 : lives, !losesLife);
  return losesLife ? LevelEvent::Hit : LevelEvent::None;
}

LevelEvent updateLevel(int lives, uint32_t now) {
  if (!started) start(now);
  if (now - startTime >= HINT_MS) setVisible(hintBox, false);
  updateAvatars(now);
  updateMessage(now);

  const LevelEvent event = level->update(now);
  if (event == LevelEvent::Hit) return takeShock(lives);
  if (event == LevelEvent::Done) {
    Serial.printf("LEVEL %s done\n", level->name);
    showKevinScored(now);
  }
  return event;
}
