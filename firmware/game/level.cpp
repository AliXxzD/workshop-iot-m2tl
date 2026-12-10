#include "level.h"

#include <Arduino.h>
#include "guide.h"
#include "hud.h"
#include "level_runner.h"
#include "ui.h"

static const int SHOCKS_PER_LIFE = 2;

static const Level *level;
static bool isPlaying;        // la fiche « Comment jouer » est passée
static int shocks;            // depuis le début du niveau

static lv_obj_t *banner;      // visage et cœurs, cachés par la fiche
static lv_obj_t *hearts;
static lv_obj_t *guide;

void showLevel(lv_obj_t *parent, const Level &newLevel, int lives, bool isDrunk) {
  level = &newLevel;
  isPlaying = false;
  shocks = 0;

  lv_obj_t *scene = createLayer(parent);
  banner = createLayer(parent);
  createAvatars(banner, nullptr, isDrunk);
  hearts = createHearts(banner, 96, 10, lives);
  setVisible(banner, false);
  createMessage(parent);
  guide = createLayer(parent);
  level->show(scene);
  showGuide(guide, level->goal, level->gesture, level->hint, level->warning);
}

bool isLevelPlaying() { return isPlaying; }

void feedLevel(const gestures::ControllerSample &sample, uint32_t now) {
  if (isPlaying) level->feed(sample, now);
}

static void start() {
  Serial.printf("LEVEL %s start\n", level->name);
  isPlaying = true;
  lv_obj_clean(guide);
  setVisible(banner, true);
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

LevelEvent updateLevel(bool startPressed, int lives, uint32_t now) {
  if (!isPlaying && startPressed) start();
  if (!isPlaying) return LevelEvent::None;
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
