#include "dialogue.h"

#include "ui.h"

static const int BOX_W = 760;
static const int TEXT_W = 720;
static const int NAME_H = 34;

static const int HINT_Y = 436;
static const int HINT_ABOVE_BOX_Y = 344;   // boîte en bas : le rappel passe au-dessus

// Boîte de texte aussi haute que son contenu.
static lv_obj_t *createTextBox(lv_obj_t *parent, BoxPlace place, uint32_t color) {
  lv_obj_t *box = createPanel(parent, 0, 0, BOX_W, LV_SIZE_CONTENT);
  lv_obj_set_style_bg_color(box, lv_color_hex(color), 0);
  lv_obj_set_style_pad_hor(box, (BOX_W - TEXT_W) / 2 - 3, 0);
  lv_obj_set_style_pad_ver(box, 8, 0);
  if (place == BoxPlace::Top) lv_obj_align(box, LV_ALIGN_TOP_MID, 0, 12);
  else lv_obj_align(box, LV_ALIGN_BOTTOM_MID, 0, -8);
  return box;
}

static void fillDialogue(lv_obj_t *box, const Line &line) {
  lv_obj_t *name = createLabel(box, line.speaker->name, FONT_BOLD, line.speaker->color);
  lv_obj_align(name, LV_ALIGN_TOP_LEFT, 0, 0);
  lv_obj_t *text = createLabel(box, line.text, FONT_TEXT, COLOR_BLACK);
  lv_obj_set_width(text, TEXT_W);
  lv_obj_set_style_text_align(text, LV_TEXT_ALIGN_LEFT, 0);
  lv_obj_align(text, LV_ALIGN_TOP_LEFT, 0, NAME_H);
}

static void fillCenteredText(lv_obj_t *box, const char *text, const lv_font_t *font, uint32_t color) {
  lv_obj_t *label = createLabel(box, text, font, color);
  lv_obj_set_width(label, TEXT_W);
  lv_obj_align(label, LV_ALIGN_TOP_LEFT, 0, 0);
}

void showLine(lv_obj_t *parent, const Line &line, BoxPlace place) {
  switch (line.kind) {
    case LineKind::Dialogue:
      fillDialogue(createTextBox(parent, place, COLOR_CREAM), line);
      break;
    case LineKind::Narration:
      fillCenteredText(createTextBox(parent, place, COLOR_YELLOW), line.text, FONT_TEXT, COLOR_BLACK);
      break;
    case LineKind::Shout:
      fillCenteredText(createTextBox(parent, place, COLOR_CREAM), line.text, FONT_TITLE, COLOR_RED);
      break;
  }
  createStartHint(parent, place == BoxPlace::Top ? HINT_Y : HINT_ABOVE_BOX_Y);
}
