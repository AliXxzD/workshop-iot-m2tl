#include "ambiance.h"

#include <string.h>
#include "trial.h"   // sprite(), createSprite()

// Objet animé du décor. Sa planche, dans le pack, contient ses images côte à côte.
// À chaque pas, il passe à l'image suivante et se déplace un peu.
struct Effect {
  const char *sheet;
  int frameCount;    // images de la planche
  int x, y;          // coin haut gauche au départ
  int stepMs;        // durée d'un pas
  int stepCount;     // pas d'un cycle, multiple de frameCount
  int startMs;       // attente avant le premier cycle
  int restMs;        // pause entre deux cycles, sur la première image
  int fall;          // descente pendant un cycle, en pixels (négatif : monte)
  int sway;          // balancement de gauche à droite, en pixels
  int drift;         // déplacement vers la gauche pendant un cycle, en pixels
};

struct Ambiance {
  static const int MAX_EFFECTS = 8;
  const char *sceneImage;
  Effect effects[MAX_EFFECTS];   // les places inutilisées ont sheet == nullptr
};

static const int SWAY_STEPS = 24;   // pas d'un aller-retour du balancement

// ---- Effets ------------------------------------------------------------------

// (x, y) : crochet de la lanterne.
static constexpr Effect lantern(int x, int y, int startMs) {
  return {.sheet = "lantern", .frameCount = 6, .x = x - 16, .y = y - 4,
          .stepMs = 220, .stepCount = 6, .startMs = startMs};
}

// (x, y) : milieu du bas de la flamme.
static constexpr Effect flame(int x, int y, int startMs) {
  return {.sheet = "flame", .frameCount = 6, .x = x - 24, .y = y - 37,
          .stepMs = 110, .stepCount = 6, .startMs = startMs};
}

// (x, y) : point d'où sort la fumée.
static constexpr Effect smoke(int x, int y) {
  return {.sheet = "smoke", .frameCount = 6, .x = x - 20, .y = y - 137, .stepMs = 200, .stepCount = 6};
}

static constexpr Effect steam(int x, int y) {
  return {.sheet = "steam", .frameCount = 6, .x = x - 18, .y = y - 80, .stepMs = 200, .stepCount = 6};
}

// Part d'une branche en fleurs et sort par le bas de l'écran.
static constexpr Effect petal(int x, int y, int startMs) {
  return {.sheet = "petal", .frameCount = 6, .x = x, .y = y,
          .stepMs = 110, .stepCount = 72, .startMs = startMs, .fall = 480 - y, .sway = 16};
}

// Entre par le haut de l'écran et le traverse en diagonale.
static constexpr Effect windyPetal(int x, int startMs) {
  return {.sheet = "petal", .frameCount = 6, .x = x, .y = -12,
          .stepMs = 80, .stepCount = 96, .startMs = startMs, .fall = 492, .sway = 12, .drift = 240};
}

static constexpr Effect straw(int x, int top, int bottom, int startMs) {
  return {.sheet = "straw", .frameCount = 4, .x = x, .y = top,
          .stepMs = 110, .stepCount = 48, .startMs = startMs, .fall = bottom - top, .sway = 6};
}

static constexpr Effect sparkle(int x, int y, int startMs) {
  return {.sheet = "sparkle", .frameCount = 1, .x = x, .y = y,
          .stepMs = 110, .stepCount = 24, .startMs = startMs, .fall = -100, .sway = 10};
}

static constexpr Effect balloons(const char *sheet, int x, int y, int startMs) {
  return {.sheet = sheet, .frameCount = 1, .x = x, .y = y,
          .stepMs = 220, .stepCount = SWAY_STEPS, .startMs = startMs, .sway = 2};
}

// (x, y) : centre du reflet.
static constexpr Effect glint(int x, int y, int startMs) {
  return {.sheet = "glint", .frameCount = 4, .x = x - 7, .y = y - 7,
          .stepMs = 130, .stepCount = 4, .startMs = startMs, .restMs = 1800};
}

// (x, y) : centre du feu d'artifice.
static constexpr Effect burst(int x, int y, int startMs) {
  return {.sheet = "burst", .frameCount = 7, .x = x - 40, .y = y - 40,
          .stepMs = 120, .stepCount = 7, .startMs = startMs, .restMs = 1600};
}

// ---- Scènes ------------------------------------------------------------------

static const Ambiance AMBIANCES[] = {
  {"home", {
    windyPetal(150, 2900), windyPetal(290, 0), windyPetal(410, 4800), windyPetal(520, 1900),
    windyPetal(630, 5800), windyPetal(740, 900), windyPetal(850, 3800), windyPetal(960, 6700),
  }},
  {"courtyard", {
    petal(90, 130, 1200), petal(255, 170, 0), petal(230, 60, 3600),
    petal(330, 110, 2400), petal(385, 130, 600), petal(450, 70, 4800),
    {.sheet = "crow", .frameCount = 4, .x = 166, .y = 171, .stepMs = 900, .stepCount = 4},
    {.sheet = "koi", .frameCount = 4, .x = 748, .y = 428, .stepMs = 200, .stepCount = SWAY_STEPS, .sway = 5},
  }},
  {"hall", {lantern(230, 83, 0), lantern(360, 83, 300), lantern(600, 83, 600), smoke(300, 334)}},
  {"workshop", {lantern(100, 83, 0), lantern(410, 83, 300), lantern(600, 83, 600)}},
  {"landing_2", {lantern(230, 83, 0), lantern(420, 83, 300), smoke(700, 345)}},
  {"room_2", {
    lantern(120, 83, 0), lantern(620, 83, 300),
    flame(344, 376, 0), flame(420, 376, 200), flame(496, 376, 400),
    steam(420, 236),
  }},
  {"landing_3", {
    lantern(196, 83, 0), lantern(470, 83, 300),
    balloons("balloons_1", 70, 77, 0), balloons("balloons_2", 310, 75, 1300), balloons("balloons_3", 552, 75, 2600),
  }},
  {"room_3", {
    lantern(150, 83, 0), lantern(700, 83, 300),
    {.sheet = "rain", .frameCount = 4, .x = 366, .y = 132, .stepMs = 130, .stepCount = 4},
  }},
  {"landing_4", {
    lantern(210, 83, 0), lantern(470, 83, 300),
    straw(676, 140, 385, 0), straw(706, 140, 385, 1800), straw(738, 140, 385, 3500),
  }},
  {"room_4", {
    lantern(200, 83, 0), lantern(700, 83, 300),
    {.sheet = "cowbell", .frameCount = 6, .x = 414, .y = 154, .stepMs = 220, .stepCount = 6},
    straw(380, 150, 385, 0), straw(464, 150, 385, 1800), straw(540, 150, 385, 3500),
  }},
  {"landing_5", {
    lantern(230, 83, 0), lantern(430, 83, 300), smoke(360, 280),
    sparkle(680, 340, 0), sparkle(694, 350, 900), sparkle(702, 335, 1800),
  }},
  {"room_5", {
    lantern(150, 83, 0), lantern(680, 83, 300),
    {.sheet = "wisp", .frameCount = 6, .x = 456, .y = 164, .stepMs = 200, .stepCount = 6},
  }},
  {"landing_6", {
    lantern(210, 83, 0), lantern(400, 83, 300),
    glint(330, 186, 0), glint(386, 176, 800), glint(608, 200, 1600), glint(738, 200, 400),
  }},
  {"room_6", {
    lantern(120, 67, 0), lantern(680, 67, 300), flame(150, 320, 0), flame(740, 320, 300),
    burst(290, 75, 0), burst(475, 80, 1200),
  }},
};

// ---- Animation ---------------------------------------------------------------

// Fait glisser la planche derrière l'objet, large d'une seule image.
static void showFrame(lv_obj_t *image, int frame) {
  const int offset = -frame * lv_obj_get_style_width(image, LV_PART_MAIN);
  if (lv_image_get_offset_x(image) != offset) lv_image_set_offset_x(image, offset);
}

static void showStep(void *object, int32_t step) {
  lv_obj_t *image = (lv_obj_t *)object;
  const Effect &effect = *(const Effect *)lv_obj_get_user_data(image);
  step %= effect.stepCount;   // le dernier pas est le premier du cycle suivant

  showFrame(image, step % effect.frameCount);
  const int sway = effect.sway * lv_trigo_sin(360 * (step % SWAY_STEPS) / SWAY_STEPS) / LV_TRIGO_SIN_MAX;
  lv_obj_set_pos(image, effect.x + sway - effect.drift * step / effect.stepCount,
                 effect.y + effect.fall * step / effect.stepCount);
}

static void createEffect(lv_obj_t *parent, const Effect &effect) {
  lv_obj_t *image = createSprite(parent, effect.sheet, effect.x, effect.y);
  const lv_image_dsc_t *sheet = sprite(effect.sheet);
  lv_obj_set_size(image, sheet->header.w / effect.frameCount, sheet->header.h);
  lv_image_set_inner_align(image, LV_IMAGE_ALIGN_TOP_LEFT);
  lv_obj_set_user_data(image, (void *)&effect);

  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, image);
  lv_anim_set_exec_cb(&anim, showStep);
  lv_anim_set_values(&anim, 0, effect.stepCount);
  lv_anim_set_duration(&anim, effect.stepCount * effect.stepMs);
  lv_anim_set_delay(&anim, effect.startMs);
  lv_anim_set_repeat_count(&anim, LV_ANIM_REPEAT_INFINITE);
  lv_anim_set_repeat_delay(&anim, effect.restMs);
  lv_anim_start(&anim);
}

void showAmbiance(lv_obj_t *parent, const char *sceneImage) {
  for (const Ambiance &ambiance : AMBIANCES) {
    if (strcmp(ambiance.sceneImage, sceneImage) != 0) continue;
    for (const Effect &effect : ambiance.effects) {
      if (effect.sheet) createEffect(parent, effect);
    }
  }
}
