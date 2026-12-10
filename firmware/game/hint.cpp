#include "hint.h"

#include <stdio.h>
#include "trial.h"   // sprite(), createSprite()
#include "ui.h"

static const int BORDER = 4;
static const int PADDING = 4;
static const uint32_t FRAME_MS = 200;

// Rappel
static const int REMINDER_X = 4;
static const int REMINDER_Y = 280;
static const uint32_t IDLE_MS = 4000;        // sans geste utile depuis ce délai
static const uint32_t REMINDER_MS = 2000;    // durée d'une apparition
static const uint32_t REMINDER_PERIOD_MS = IDLE_MS + REMINDER_MS;

// Nom de la planche d'un conseil dans le pack, sans « hint_ ».
static const char *hintName(Hint hint) {
  switch (hint) {
    case Hint::Strike:         return "strike";
    case Hint::AimThenStrike:  return "aim_strike";
    case Hint::UpDown:         return "up_down";
    case Hint::UpDownThenTilt: return "up_down_tilt";
    case Hint::LeftRight:      return "left_right";
    case Hint::Tilt:           return "tilt";
    case Hint::Blow:           return "blow";
    case Hint::ShakeJoystick:  return "shake_joystick";
    case Hint::RunAndJump:     return "run_jump";
    case Hint::Climb:          return "climb";
    case Hint::SpinJoystick:   return "spin";
  }
  return "";
}

// Fait glisser la planche derrière l'objet, large d'une seule image.
static void showFrame(void *object, int32_t frame) {
  lv_obj_t *image = (lv_obj_t *)object;
  const lv_image_dsc_t *sheet = (const lv_image_dsc_t *)lv_image_get_src(image);
  lv_image_set_offset_x(image, -(frame * sheet->header.h) % sheet->header.w);
}

// La planche du pack contient les images du conseil, carrées, côte à côte.
static void createAnimation(lv_obj_t *box, const char *sheetName) {
  lv_obj_t *image = createSprite(box, sheetName, PADDING, PADDING);
  const lv_image_header_t &sheet = sprite(sheetName)->header;
  const int frameCount = sheet.w / sheet.h;
  lv_obj_set_size(image, sheet.h, sheet.h);
  lv_image_set_inner_align(image, LV_IMAGE_ALIGN_TOP_LEFT);

  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, image);
  lv_anim_set_exec_cb(&anim, showFrame);
  lv_anim_set_values(&anim, 0, frameCount);   // le dernier pas est le premier du tour suivant
  lv_anim_set_duration(&anim, frameCount * FRAME_MS);
  lv_anim_set_repeat_count(&anim, LV_ANIM_REPEAT_INFINITE);
  lv_anim_start(&anim);
}

static lv_obj_t *createHint(lv_obj_t *parent, const char *nameFormat, Hint hint, int x, int y, int size) {
  char sheetName[24];
  snprintf(sheetName, sizeof(sheetName), nameFormat, hintName(hint));
  lv_obj_t *box = createBox(parent, x, y, size, size, COLOR_WHITE, BORDER);
  lv_obj_set_style_radius(box, 12, 0);
  createAnimation(box, sheetName);
  return box;
}

lv_obj_t *createLargeHint(lv_obj_t *parent, Hint hint, int x, int y) {
  return createHint(parent, "hint_%s", hint, x, y, LARGE_HINT_SIZE);
}

lv_obj_t *createSmallHint(lv_obj_t *parent, Hint hint, int x, int y) {
  return createHint(parent, "tip_%s", hint, x, y, SMALL_HINT_SIZE);
}

// ---- Rappel ------------------------------------------------------------------

static lv_obj_t *reminder;
static uint32_t lastGesture;

void createReminder(lv_obj_t *parent, Hint hint) {
  reminder = createSmallHint(parent, hint, REMINDER_X, REMINDER_Y);
  setVisible(reminder, false);
}

void noteGesture(uint32_t now) { lastGesture = now; }

void updateReminder(uint32_t now) {
  const uint32_t idle = now - lastGesture;
  setVisible(reminder, idle >= IDLE_MS && idle % REMINDER_PERIOD_MS >= IDLE_MS);
}
