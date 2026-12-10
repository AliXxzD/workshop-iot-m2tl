#include "level_balloons_supports.h"

#include <Arduino.h>
#include "trial.h"   // sprite(), createSprite(), preloadSprites()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t POP_MS = 1600;       // un ballon éclate après ce temps sous Kevin
static const uint32_t TREMBLE_MS = 1000;   // il tremble à partir d'ici
static const uint32_t BURST_MS = 250;      // l'éclatement reste affiché
static const uint32_t REGROW_MS = 2500;
static const uint32_t SWAY_PERIOD_MS = 3600;

// ---- Placement (pixels) ------------------------------------------------------
struct Support {
  const char *image;   // ballon, ou nullptr pour une estrade
  int x;               // milieu
  int y;               // hauteur des pieds de Kevin posé dessus
  int sway;            // balancement vertical
};
// Un saut monte de 95 px au plus. Seuls x, y et le balancement changent d'un acte à l'autre.
static const Support ACTS[ACT_COUNT][SUPPORT_COUNT] = {
  {
    {nullptr, 45, 415, 0},
    {"balloon_red", 160, 360, 0},
    {"balloon_blue", 262, 300, 12},
    {"balloon_yellow", 370, 235, 0},
    {"balloon_blue", 490, 400, 0},
    {"balloon_red", 575, 335, 0},
    {"balloon_blue", 665, 268, 0},
    {nullptr, 755, 205, 0},
  },
  {
    {nullptr, 45, 415, 0},
    {"balloon_red", 150, 350, 0},
    {"balloon_blue", 245, 405, 14},
    {"balloon_yellow", 350, 340, 0},
    {"balloon_blue", 455, 278, 0},
    {"balloon_red", 560, 345, 14},
    {"balloon_blue", 662, 275, 0},
    {nullptr, 755, 205, 0},
  },
};
static const int SWAY_STEP = 2;            // balancement par pas de 2 px : moins à redessiner
static const int HALF_WIDTH = 50;          // Kevin tient debout à cette distance du milieu
static const int FEET_IN_BALLOON = 8;      // le dessus du ballon est arrondi
static const int SINK_DEPTH = 10;          // enfoncement sous le poids de Kevin

static const uint32_t STAGE_COLOR = 0xC0392B;
static const uint32_t POST_COLOR = 0x7A4A22;

// ---- État --------------------------------------------------------------------
struct Balloon {
  lv_obj_t *image;     // nullptr pour une estrade
  float sink;          // enfoncement actuel
  bool isPopped;
  uint32_t popTime;
};
static Balloon balloons[SUPPORT_COUNT];
static const Support *supports = ACTS[0];   // acte en cours

// ---- Appuis ------------------------------------------------------------------

int supportX(int index) { return supports[index].x; }

float supportTop(int index, uint32_t now) {
  const float angle = (now % SWAY_PERIOD_MS) * 2 * PI / SWAY_PERIOD_MS + index;
  const int steps = supports[index].sway * sinf(angle) / SWAY_STEP;
  return supports[index].y + steps * SWAY_STEP + balloons[index].sink;
}

bool canStandOn(int index, float x) {
  return !balloons[index].isPopped && fabsf(x - supports[index].x) <= HALF_WIDTH;
}

// ---- Création ----------------------------------------------------------------

// Estrade rouge à bord doré, sur un pied qui descend jusqu'en bas de l'écran.
static void createStage(lv_obj_t *parent, const Support &stage) {
  const int left = stage.x - HALF_WIDTH;
  createBox(parent, stage.x - 12, stage.y, 24, 480 - stage.y, POST_COLOR, 3);
  createBox(parent, left, stage.y, 2 * HALF_WIDTH, 28, STAGE_COLOR, 4);
  createBox(parent, left + 4, stage.y + 4, 2 * HALF_WIDTH - 8, 5, COLOR_YELLOW, 0);
}

static void drawBalloon(int index, int shake, uint32_t now) {
  lv_obj_t *image = balloons[index].image;
  const int left = supports[index].x - lv_image_get_src_width(image) / 2;
  lv_obj_set_pos(image, left + shake, (int)supportTop(index, now) - FEET_IN_BALLOON);
}

void createSupports(lv_obj_t *parent, uint32_t now) {
  preloadSprites({"balloon_burst"});
  supports = ACTS[0];
  for (int i = 0; i < SUPPORT_COUNT; i++) {
    balloons[i] = Balloon();
    if (!supports[i].image) {
      createStage(parent, supports[i]);
      continue;
    }
    balloons[i].image = createSprite(parent, supports[i].image, 0, 0);
    drawBalloon(i, 0, now);
  }
}

void showAct(int act) { supports = ACTS[act]; }   // les ballons s'y placent au tour suivant

// ---- Éclatement --------------------------------------------------------------

static void setPopped(int index, bool isPopped) {
  Balloon &balloon = balloons[index];
  balloon.isPopped = isPopped;
  lv_image_set_src(balloon.image, sprite(isPopped ? "balloon_burst" : supports[index].image));
  setVisible(balloon.image, true);
}

void restoreBalloons() {
  for (int i = 0; i < SUPPORT_COUNT; i++) {
    if (balloons[i].isPopped) setPopped(i, false);
  }
}

static void updatePopped(int index, uint32_t now) {
  const uint32_t elapsed = now - balloons[index].popTime;
  if (elapsed >= REGROW_MS) setPopped(index, false);
  else if (elapsed >= BURST_MS) setVisible(balloons[index].image, false);
}

// ---- Animation ---------------------------------------------------------------

bool updateSupports(int loaded, uint32_t landTime, uint32_t elapsed, uint32_t now) {
  bool hasPopped = false;
  for (int i = 0; i < SUPPORT_COUNT; i++) {
    Balloon &balloon = balloons[i];
    if (!balloon.image) continue;
    const uint32_t loadedMs = i == loaded && i != CHECKPOINT_SUPPORT ? now - landTime : 0;
    if (balloon.isPopped) {
      updatePopped(i, now);
    } else if (loadedMs >= POP_MS) {
      Serial.printf("LEVEL BALLOONS pop %d\n", i);
      setPopped(i, true);
      balloon.popTime = now;
      hasPopped = true;
    }
    balloon.sink += ((i == loaded ? SINK_DEPTH : 0) - balloon.sink) * elapsed / 100;   // en douceur
    const int shake = loadedMs < TREMBLE_MS ? 0 : (now / 50) % 2 == 0 ? 2 : -2;
    drawBalloon(i, shake, now);
  }
  return hasPopped;
}
