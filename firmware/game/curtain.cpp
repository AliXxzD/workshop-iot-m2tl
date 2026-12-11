#include "curtain.h"

#include <Arduino.h>
#include <core/lv_refr_private.h>   // lv_inv_area()
#include <esp_heap_caps.h>
#include <utility>   // std::swap()
#include "trial.h"   // sprite()
#include "ui.h"

static const int STEP_COUNT = 10;   // images de la gourde : spin_1 à spin_10 dans le pack
static const int FULL_STEP = 8;     // étape où la carte couvre tout l'écran
static const int BORDER = 8;        // bord noir de la carte, hors de l'écran quand elle le couvre
static const uint32_t STEP_MS = 45;

static int step;         // 0 = ouvert, STEP_COUNT = fermé
static int targetStep;   // étape où le rideau s'arrête
static lv_timer_t *stepTimer;

static lv_image_dsc_t raysImage;
static lv_image_dsc_t gourdImages[STEP_COUNT];
static lv_obj_t *card;    // jaune, avec des rayons
static lv_obj_t *gourd;

// Copie d'une image du pack gardée pendant tout le jeu : freeSprites() libère l'original.
static lv_image_dsc_t keepImage(const char *name) {
  lv_image_dsc_t image = *sprite(name);
  void *pixels = heap_caps_malloc(image.data_size, MALLOC_CAP_SPIRAM);
  if (!pixels) {
    Serial.printf("RIDEAU erreur : PSRAM insuffisante pour %s\n", name);
    return {};
  }
  memcpy(pixels, image.data, image.data_size);
  image.data = (const uint8_t *)pixels;
  return image;
}

// Donne à la carte la taille de l'étape, sans la redessiner. Chaque étape ajoute la même surface.
static void resizeCard() {
  const float scale = sqrtf(LV_MIN(step, FULL_STEP) / (float)FULL_STEP);
  lv_obj_update_layout(card);   // rien d'autre ne doit bouger pendant que le dessin est coupé
  lv_display_enable_invalidation(nullptr, false);
  lv_obj_set_size(card, 2 * lroundf((400 + BORDER) * scale), 2 * lroundf((240 + BORDER) * scale));
  setVisible(card, step > 0);
  lv_obj_update_layout(card);
  lv_display_enable_invalidation(nullptr, true);
}

// Redessine outer, sauf son milieu inner.
static void redrawRing(const lv_area_t &outer, const lv_area_t &inner) {
  const lv_area_t sides[] = {
    {outer.x1, outer.y1, outer.x2, inner.y1},
    {outer.x1, inner.y2, outer.x2, outer.y2},
    {outer.x1, inner.y1, inner.x1, inner.y2},
    {inner.x2, inner.y1, outer.x2, inner.y2},
  };
  for (const lv_area_t &side : sides) lv_obj_invalidate_area(lv_screen_active(), &side);
}

// Redessiner toute la carte à chaque étape serait trop lent : seul le tour qui apparaît ou disparaît
// l'est, avec le bord noir.
static void showCard() {
  lv_area_t small, large;
  lv_obj_get_coords(card, &small);
  resizeCard();
  lv_obj_get_coords(card, &large);
  if (lv_area_get_width(&small) > lv_area_get_width(&large)) std::swap(small, large);
  lv_area_increase(&small, -BORDER, -BORDER);
  redrawRing(large, small);
}

// Passe à l'étape suivante. Une image lente retarde les étapes sans en sauter.
static void advance(lv_timer_t *) {
  step += step < targetStep ? 1 : -1;
  showCard();
  if (targetStep == STEP_COUNT) lv_image_set_src(gourd, &gourdImages[step - 1]);
  if (step != targetStep) return;
  lv_timer_pause(stepTimer);
  if (step == 0) lv_timer_resume(lv_anim_get_timer());
}

// Les animations de l'écran s'arrêtent jusqu'à la fin de l'ouverture : elles ralentiraient le rideau.
static void moveTo(int target) {
  targetStep = target;
  lv_timer_pause(lv_anim_get_timer());
  lv_timer_resume(stepTimer);
}

void createCurtain() {
  raysImage = keepImage("rays");
  for (int i = 0; i < STEP_COUNT; i++) {
    char name[24];
    snprintf(name, sizeof(name), "spin_%d", i + 1);
    gourdImages[i] = keepImage(name);
  }

  // Dans l'écran et non sur lv_layer_top() : LVGL ne dessine pas ce que la carte cache.
  card = createBox(lv_screen_active(), 0, 0, 0, 0, COLOR_YELLOW, BORDER);
  lv_obj_add_flag(card, LV_OBJ_FLAG_FLOATING);   // plus grande que l'écran, sans le faire défiler
  lv_obj_set_style_border_post(card, true, 0);   // bord noir par-dessus les rayons
  lv_obj_center(card);
  lv_obj_t *rays = lv_image_create(card);
  lv_image_set_src(rays, &raysImage);
  lv_obj_center(rays);
  gourd = lv_image_create(card);
  lv_obj_center(gourd);
  lv_image_set_src(gourd, &gourdImages[STEP_COUNT - 1]);
  step = targetStep = STEP_COUNT;
  showCard();

  stepTimer = lv_timer_create(advance, STEP_MS, nullptr);
  lv_timer_pause(stepTimer);
}

void closeCurtain() { moveTo(STEP_COUNT); }

void openCurtain() {
  lv_obj_update_layout(card);
  lv_inv_area(nullptr, nullptr);   // la carte, déjà à l'écran, cache tout : rien à redessiner
  step = FULL_STEP;                // la gourde reste immobile
  moveTo(0);
}

bool isCurtainMoving() { return step != targetStep; }
