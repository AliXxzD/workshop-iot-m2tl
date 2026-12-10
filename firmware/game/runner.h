// Moteur de course : le héros court tout seul, les obstacles viennent de la droite, il faut les sauter.
// Chaque niveau de course remplit une structure Runner.
#pragma once

#include <lvgl.h>
#include "level.h"

struct RunnerObstacle {
  const char *frames[2];     // deux images alternées, ou deux fois la même
  float speedRatio;          // 1 = posé au sol ; plus = il fonce vers le héros
  const char *hitMessage;
};

// Un obstacle qui entre à l'écran.
struct RunnerSpawn {
  uint32_t timeMs;           // depuis le début du niveau
  const RunnerObstacle *obstacle;
  const char *message;       // crié à son entrée, ou nullptr
};

// Petit trait qui défile, pour donner l'impression de vitesse.
struct RunnerStreak {
  int startX, y, w, h;
  uint32_t color;
  float speedRatio;          // 1 = au sol ; moins = plus loin
};

struct Runner {
  int groundY;
  const char *runFrames[8];
  int frameCount;
  const char *jumpFrame;
  int hitWidth;              // largeur du héros qui compte pour les chocs
  int shadowWidth;
  float startSpeed, endSpeed;   // pixels par ms
  int jumpHeight;
  uint32_t jumpMs;
  uint32_t durationMs;       // fin comprise
  const char *endMessage;
  const RunnerSpawn *spawns;    // dans l'ordre
  int spawnCount;
  const RunnerStreak *streaks;
  int streakCount;           // au plus MAX_STREAKS
};

static const int MAX_STREAKS = 6;

void showRunner(lv_obj_t *parent, const Runner &runner);
void feedRunner(const gestures::ControllerSample &sample, uint32_t now);
LevelEvent updateRunner(uint32_t now);
