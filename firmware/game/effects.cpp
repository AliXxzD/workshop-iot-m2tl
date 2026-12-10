#include "effects.h"

#include "ui.h"

lv_obj_t *createCircle(lv_obj_t *parent, int x, int y, int size, uint32_t color, int border) {
  lv_obj_t *circle = createBox(parent, x, y, size, size, color, border);
  lv_obj_set_style_radius(circle, LV_RADIUS_CIRCLE, 0);
  return circle;
}

void animate(lv_obj_t *object, lv_anim_exec_xcb_t apply, int from, int to, uint32_t durationMs,
             lv_anim_path_cb_t path, uint32_t delayMs, lv_anim_completed_cb_t onEnd) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, object);
  lv_anim_set_exec_cb(&anim, apply);
  lv_anim_set_values(&anim, from, to);
  lv_anim_set_duration(&anim, durationMs);
  lv_anim_set_path_cb(&anim, path);
  lv_anim_set_delay(&anim, delayMs);
  lv_anim_set_completed_cb(&anim, onEnd);
  lv_anim_start(&anim);
}

void createBurst(lv_obj_t *parent, Burst &burst) {
  for (int i = 0; i < burst.count; i++) {
    burst.circles[i] = createCircle(parent, burst.x, burst.y, burst.size, burst.color, 3);
    setVisible(burst.circles[i], false);
  }
  lv_obj_set_user_data(burst.circles[0], &burst);
}

// Place les ronds sur leur arc ; percent va de 0 à 100.
static void moveBurst(void *firstCircle, int32_t percent) {
  const Burst &burst = *(Burst *)lv_obj_get_user_data((lv_obj_t *)firstCircle);
  const int fall = burst.fall * percent * percent / 10000;
  for (int i = 0; i < burst.count; i++) {
    lv_obj_set_pos(burst.circles[i], burst.x + burst.path[i][0] * percent / 100,
                   burst.y + burst.path[i][1] * percent / 100 + fall);
    setVisible(burst.circles[i], percent < 100);
  }
}

void throwBurst(const Burst &burst, uint32_t durationMs) {
  animate(burst.circles[0], moveBurst, 0, 100, durationMs);
}
