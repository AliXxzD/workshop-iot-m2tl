#include "guide.h"

#include "ui.h"

// ---- Placement (pixels) ------------------------------------------------------
static const int BOX_X = 20;
static const int BOX_Y = 10;
static const int BOX_W = 755;
static const int BOX_H = 450;
static const int TITLE_Y = 8;
static const int FIRST_ROW_Y = 86;
static const int ROW_STEP = 112;
static const int ROW_H = 96;
static const int TAB_X = 18;
static const int TAB_W = 142;
static const int TEXT_X = 176;
static const int HINT_X = 552;      // à côté des deux premières lignes
static const int HINT_Y = 98;
static const int SHORT_TEXT_W = HINT_X - TEXT_X - 14;
static const int LONG_TEXT_W = 545;
static const int START_X = 640;
static const int START_Y = 426;

static const uint32_t COLOR_BLUE = 0x2F6FB0;

// Un onglet de couleur, et son texte à droite.
static void createRow(lv_obj_t *box, int index, const char *name, uint32_t color, const char *text, int textWidth) {
  const int y = FIRST_ROW_Y + index * ROW_STEP;
  lv_obj_t *tab = createBox(box, TAB_X, y, TAB_W, ROW_H, color, 4);
  lv_obj_set_style_radius(tab, 12, 0);
  createLabel(tab, name, FONT_BOLD, COLOR_WHITE);

  lv_obj_t *label = createLabel(box, text, FONT_TEXT, COLOR_BLACK);
  lv_obj_set_width(label, textWidth);
  lv_obj_set_style_text_align(label, LV_TEXT_ALIGN_LEFT, 0);
  lv_obj_align_to(label, tab, LV_ALIGN_LEFT_MID, TEXT_X - TAB_X, 0);
}

void showGuide(lv_obj_t *parent, const char *goal, const char *gesture, Hint hint, const char *warning) {
  lv_obj_t *box = createComicBox(parent, BOX_X, BOX_Y, BOX_W, BOX_H, COLOR_CREAM, 18);
  lv_obj_align(createLabel(box, "COMMENT JOUER", FONT_TITLE, COLOR_RED), LV_ALIGN_TOP_MID, 0, TITLE_Y);
  createRow(box, 0, "BUT", COLOR_GREEN, goal, SHORT_TEXT_W);
  createRow(box, 1, "GESTE", COLOR_BLUE, gesture, SHORT_TEXT_W);
  createRow(box, 2, "ATTENTION", COLOR_RED, warning, LONG_TEXT_W);
  createLargeHint(box, hint, HINT_X, HINT_Y);
  createStartHint(parent, START_Y, START_X);
}
