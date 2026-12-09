#include "curtain.h"

#include "ui.h"

static const int PANEL_W = 400;   // moitié de l'écran
static const int PANEL_H = 480;
static const uint32_t MOVE_MS = 250;

static lv_obj_t *leftPanel;
static lv_obj_t *rightPanel;

// opening : 0 = fermé, PANEL_W = ouvert
static void moveCurtain(void *, int32_t opening) {
  lv_obj_set_x(leftPanel, -opening);
  lv_obj_set_x(rightPanel, PANEL_W + opening);
}

static void animateCurtain(int from, int to) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, leftPanel);
  lv_anim_set_exec_cb(&anim, moveCurtain);
  lv_anim_set_values(&anim, from, to);
  lv_anim_set_duration(&anim, MOVE_MS);
  lv_anim_start(&anim);
}

void createCurtain() {
  leftPanel = createBox(lv_layer_top(), 0, 0, PANEL_W, PANEL_H, COLOR_BLACK, 0);
  rightPanel = createBox(lv_layer_top(), PANEL_W, 0, PANEL_W, PANEL_H, COLOR_BLACK, 0);
}

void closeCurtain() { animateCurtain(PANEL_W, 0); }

void openCurtain() { animateCurtain(0, PANEL_W); }

bool isCurtainMoving() { return lv_anim_get(leftPanel, moveCurtain) != nullptr; }
