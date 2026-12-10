#include "character.h"

#include <string.h>
#include "trial.h"   // sprite()

static const int SHAKE_WIDTH = 5;
static const int LUNGE_WIDTH = 10;

static void showSprite(Character &character, const char *name) {
  const lv_image_dsc_t *image = sprite(name);
  if (lv_image_get_src(character.image) == image) return;
  lv_image_set_src(character.image, image);
  lv_obj_set_pos(character.image, character.x - image->header.w / 2, character.bottom - image->header.h);
}

// LVGL détruit l'image : le personnage n'est plus à l'écran.
static void forget(lv_event_t *event) { ((Character *)lv_event_get_user_data(event))->image = nullptr; }

void createCharacter(Character &character, lv_obj_t *parent, const char *restSprite, int x, int bottom) {
  character.image = lv_image_create(parent);
  character.x = x;
  character.bottom = bottom;
  character.isPosing = false;
  strlcpy(character.restSprite, restSprite, sizeof(character.restSprite));
  lv_obj_add_event_cb(character.image, forget, LV_EVENT_DELETE, &character);
  showSprite(character, restSprite);
}

void pose(Character &character, const char *spriteName, uint32_t until) {
  if (!character.image) return;
  character.isPosing = true;
  character.poseEnd = until;
  showSprite(character, spriteName);
}

void updateCharacter(Character &character, uint32_t now) {
  if (!character.image || !character.isPosing) return;
  if ((int32_t)(now - character.poseEnd) < 0) return;
  character.isPosing = false;
  showSprite(character, character.restSprite);
}

// ---- Mouvements --------------------------------------------------------------

static void setOffsetX(void *image, int32_t offset) { lv_obj_set_style_translate_x((lv_obj_t *)image, offset, 0); }
static void setOffsetY(void *image, int32_t offset) { lv_obj_set_style_translate_y((lv_obj_t *)image, offset, 0); }

// Aller-retour de 0 à offset ; remplace le mouvement en cours.
static void swing(Character &character, lv_anim_exec_xcb_t setOffset, int offset, uint32_t durationMs, int count) {
  if (!character.image) return;
  lv_anim_delete(character.image, nullptr);
  setOffsetX(character.image, 0);
  setOffsetY(character.image, 0);

  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, character.image);
  lv_anim_set_exec_cb(&anim, setOffset);
  lv_anim_set_values(&anim, 0, offset);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_out);
  lv_anim_set_duration(&anim, durationMs);
  lv_anim_set_reverse_duration(&anim, durationMs);
  lv_anim_set_repeat_count(&anim, count);
  lv_anim_start(&anim);
}

void hop(Character &character, int height, int count) { swing(character, setOffsetY, -height, 120, count); }

void shake(Character &character) { swing(character, setOffsetX, SHAKE_WIDTH, 45, 4); }

void lunge(Character &character) { swing(character, setOffsetX, LUNGE_WIDTH, 80, 1); }
