#include "ui.h"

lv_obj_t *createBox(lv_obj_t *parent, int x, int y, int w, int h, uint32_t color, int border) {
  lv_obj_t *box = lv_obj_create(parent);
  lv_obj_remove_style_all(box);
  lv_obj_remove_flag(box, LV_OBJ_FLAG_CLICKABLE);
  lv_obj_remove_flag(box, LV_OBJ_FLAG_SCROLLABLE);
  lv_obj_set_pos(box, x, y);
  lv_obj_set_size(box, w, h);
  lv_obj_set_style_bg_opa(box, LV_OPA_COVER, 0);
  lv_obj_set_style_bg_color(box, lv_color_hex(color), 0);
  lv_obj_set_style_border_width(box, border, 0);
  lv_obj_set_style_border_color(box, lv_color_hex(COLOR_BLACK), 0);
  return box;
}

void setVisible(lv_obj_t *obj, bool visible) {
  if (lv_obj_has_flag(obj, LV_OBJ_FLAG_HIDDEN) == visible) lv_obj_set_flag(obj, LV_OBJ_FLAG_HIDDEN, !visible);
}

lv_obj_t *createLabel(lv_obj_t *parent, const char *text, const lv_font_t *font, uint32_t color) {
  lv_obj_t *label = lv_label_create(parent);
  lv_label_set_text(label, text);
  lv_obj_set_style_text_font(label, font, 0);
  lv_obj_set_style_text_color(label, lv_color_hex(color), 0);
  lv_obj_set_style_text_align(label, LV_TEXT_ALIGN_CENTER, 0);
  lv_obj_center(label);
  return label;
}

lv_obj_t *createGauge(lv_obj_t *parent, int x, int y, int w, int h) {
  const int border = 4;
  return createBox(parent, x - border, y - border, w + 2 * border, h + 2 * border, COLOR_CREAM, border);
}

lv_obj_t *createGaugeFill(lv_obj_t *gauge, uint32_t color) {
  lv_obj_t *fill = createBox(gauge, 0, 0, lv_pct(100), lv_pct(100), color, 0);
  lv_obj_set_align(fill, LV_ALIGN_BOTTOM_LEFT);
  return fill;
}

void createTitle(lv_obj_t *parent, const char *text) {
  lv_obj_t *banner = createBox(parent, 40, 8, 720, 64, COLOR_CREAM, 4);
  createLabel(banner, text, FONT_TITLE, COLOR_RED);
}

void createStartHint(lv_obj_t *parent, int y) {
  lv_obj_t *box = createBox(parent, 696, y, 92, 34, COLOR_CREAM, 2);
  createLabel(box, "Start >", FONT_TEXT, COLOR_BLACK);
}
