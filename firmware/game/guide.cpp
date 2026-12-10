#include "guide.h"

#include "ui.h"

// ---- Placement (pixels) ------------------------------------------------------
static const int BOX_X = 40;
static const int BOX_Y = 16;
static const int BOX_W = 720;
static const int BOX_H = 440;
static const int TITLE_Y = 16;
static const int FIRST_ROW_Y = 92;
static const int ROW_STEP = 100;
static const int ROW_H = 84;
static const int TAB_X = 24;
static const int TAB_W = 162;
static const int TEXT_X = 206;
static const int TEXT_W = 482;
static const int START_X = 622;
static const int START_Y = 426;

static const uint32_t COLOR_BLUE = 0x2F6FB0;

// Un onglet de couleur, et son texte à droite.
static void createRow(lv_obj_t *box, int index, const char *name, uint32_t color, const char *text) {
  const int y = FIRST_ROW_Y + index * ROW_STEP;
  lv_obj_t *tab = createBox(box, TAB_X, y, TAB_W, ROW_H, color, 4);
  lv_obj_set_style_radius(tab, 12, 0);
  createLabel(tab, name, FONT_BOLD, COLOR_WHITE);

  lv_obj_t *label = createLabel(box, text, FONT_TEXT, COLOR_BLACK);
  lv_obj_set_width(label, TEXT_W);
  lv_obj_set_style_text_align(label, LV_TEXT_ALIGN_LEFT, 0);
  lv_obj_align_to(label, tab, LV_ALIGN_LEFT_MID, TEXT_X - TAB_X, 0);
}

void showGuide(lv_obj_t *parent, const char *goal, const char *gesture, const char *warning) {
  lv_obj_t *box = createComicBox(parent, BOX_X, BOX_Y, BOX_W, BOX_H, COLOR_CREAM, 18);
  lv_obj_align(createLabel(box, "COMMENT JOUER", FONT_TITLE, COLOR_RED), LV_ALIGN_TOP_MID, 0, TITLE_Y);
  createRow(box, 0, "BUT", COLOR_GREEN, goal);
  createRow(box, 1, "GESTE", COLOR_BLUE, gesture);
  createRow(box, 2, "ATTENTION", COLOR_RED, warning);
  createStartHint(parent, START_Y, START_X);
}
