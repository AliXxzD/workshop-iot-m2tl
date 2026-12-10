#include "ui.h"

#include "trial.h"   // createSprite()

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

lv_obj_t *createPanel(lv_obj_t *parent, int x, int y, int w, int h) {
  lv_obj_t *panel = createBox(parent, x, y, w, h, COLOR_CREAM, 3);
  lv_obj_set_style_radius(panel, 12, 0);
  return panel;
}

lv_obj_t *createComicBox(lv_obj_t *parent, int x, int y, int w, int h, uint32_t color, int radius) {
  const int shadowOffset = 5;
  lv_obj_t *shadow = createBox(parent, x + shadowOffset, y + shadowOffset, w, h, COLOR_BLACK, 0);
  lv_obj_set_style_radius(shadow, radius, 0);
  lv_obj_t *box = createBox(parent, x, y, w, h, color, 4);
  lv_obj_set_style_radius(box, radius, 0);
  return box;
}

lv_obj_t *createLayer(lv_obj_t *parent) {
  lv_obj_t *layer = createBox(parent, 0, 0, 800, 480, COLOR_BLACK, 0);
  lv_obj_set_style_bg_opa(layer, LV_OPA_TRANSP, 0);
  return layer;
}

static void setDropOffset(void *obj, int32_t offset) { lv_obj_set_style_translate_y((lv_obj_t *)obj, offset, 0); }

void dropIn(lv_obj_t *obj, int height, uint32_t durationMs) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, obj);
  lv_anim_set_exec_cb(&anim, setDropOffset);
  lv_anim_set_values(&anim, -height, 0);
  lv_anim_set_duration(&anim, durationMs);
  lv_anim_set_path_cb(&anim, lv_anim_path_overshoot);
  lv_anim_start(&anim);
}

void bob(lv_obj_t *obj, int height, uint32_t halfPeriodMs) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, obj);
  lv_anim_set_exec_cb(&anim, setDropOffset);
  lv_anim_set_values(&anim, 0, -height);
  lv_anim_set_duration(&anim, halfPeriodMs);
  lv_anim_set_reverse_duration(&anim, halfPeriodMs);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_out);
  lv_anim_set_repeat_count(&anim, LV_ANIM_REPEAT_INFINITE);
  lv_anim_start(&anim);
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
  lv_obj_t *title = createSprite(parent, text, 0, 0);
  lv_obj_align(title, LV_ALIGN_TOP_MID, 0, 2);
}

void createStartHint(lv_obj_t *parent, int y, int x) {
  lv_obj_t *pill = createBox(parent, x, y, START_HINT_W, START_HINT_H, COLOR_RED, 4);
  lv_obj_set_style_radius(pill, LV_RADIUS_CIRCLE, 0);
  createLabel(pill, "Start", FONT_BOLD, COLOR_WHITE);
  bob(pill, 6, 300);
}
