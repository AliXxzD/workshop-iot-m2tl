#include "home.h"

#include "ambiance.h"
#include "trial.h"   // createSprite()
#include "ui.h"

static lv_obj_t *createPlayButton(lv_obj_t *parent) {
  lv_obj_t *button = createSprite(parent, "play_button", 0, 0);
  lv_obj_align(button, LV_ALIGN_BOTTOM_MID, 0, -14);
  lv_obj_add_flag(button, LV_OBJ_FLAG_CLICKABLE);
  bob(button, 4, 900);
  return button;
}

lv_obj_t *showHomeScreen(lv_obj_t *parent) {
  showAmbiance(parent, "home");
  createTitle(parent, "VENGEANCE OF THE GOON");
  return createPlayButton(parent);
}
