#include "boss_bomb.h"

#include <Arduino.h>
#include "boss_scene.h"
#include "ui.h"

static const uint32_t BOMB_MS = 900;       // vol de la bombe, le temps d'esquiver
static const uint32_t BLINK_MS = 120;      // clignotement de la marque
static const int HAND_DX = 85;             // main de Goon, par rapport à son milieu
static const int HAND_Y = 25;
static const int GROUND_Y = 215;
static const int ARC = 110;                // hauteur de la courbe

static lv_obj_t *bomb;
static lv_obj_t *mark;
static bool flying;
static uint32_t throwStart;
static int startX;
static int target;

void createBomb(lv_obj_t *parent) {
  mark = createBox(parent, 0, GROUND_Y + 12, 110, 22, COLOR_RED, 3);
  lv_obj_set_align(mark, LV_ALIGN_CENTER);
  lv_obj_set_style_radius(mark, LV_RADIUS_CIRCLE, 0);
  bomb = createCentered(parent, "throw_bomb", 0, 0);
  removeBomb();
}

void throwBomb(int throwerX, int targetX, uint32_t now) {
  flying = true;
  throwStart = now;
  startX = throwerX + HAND_DX;
  target = targetX;
  lv_obj_set_x(mark, target);
  setVisible(bomb, true);
}

bool isBombFlying() { return flying; }

int bombTarget() { return target; }

void removeBomb() {
  flying = false;
  setVisible(bomb, false);
  setVisible(mark, false);
}

bool updateBomb(uint32_t now) {
  if (!flying) return false;
  const uint32_t elapsed = now - throwStart;
  if (elapsed >= BOMB_MS) {
    removeBomb();
    return true;
  }
  const float progress = (float)elapsed / BOMB_MS;
  const int curve = ARC * 4 * progress * (1 - progress);
  lv_obj_set_pos(bomb, startX + (target - startX) * progress, HAND_Y + (GROUND_Y - HAND_Y) * progress - curve);
  setVisible(mark, elapsed / BLINK_MS % 2 == 0);
  return false;
}
