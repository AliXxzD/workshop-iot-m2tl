// Épreuve du ramoneur : chaque tour de joystick plonge le hérisson dans le conduit et retire de la suie.
#include "trial.h"

#include <Arduino.h>
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 25000;
static const int SOOT_COUNT = 6;
static const int TURNS_PER_SOOT = 2;
static const int TURNS_TO_WIN = SOOT_COUNT * TURNS_PER_SOOT;

static const uint32_t BRUSH_DOWN_MS = 130;
static const uint32_t BRUSH_UP_MS = 220;
static const uint32_t SOOT_FALL_MS = 350;

// ---- Placement (pixels) ------------------------------------------------------
static const int FLUE_X = 400;           // milieu du conduit
static const int FLUE_TOP = 60;
static const int FLUE_W = 344;
static const int BRUSH_REST_Y = 110;
static const int BRUSH_LOW_Y = 178;      // le hérisson touche le foyer
static const int ROD_W = 14;
static const int ROD_OVERLAP = 6;        // bout du manche caché par le hérisson
static const int HEARTH_Y = 360;         // la suie y disparaît
static const int GAUGE_X = 722;
static const int GAUGE_Y = 130;
static const int GAUGE_W = 40;
static const int GAUGE_H = 300;

struct Position {
  int x;
  int y;
};
// Du bas vers le haut : un nuage qui tombe n'en croise pas d'autre.
static const Position SOOT_POSITIONS[SOOT_COUNT] = {
  {473, 272}, {235, 264}, {470, 184}, {240, 172}, {474, 92}, {236, 80}
};

static const uint32_t FLUE_COLOR = 0x7A6253;   // plus clair que le fond : le hérisson noir ressort
static const uint32_t ROD_COLOR = 0xB9773E;
static const uint32_t SOOT_COLOR = 0x3A3033;

// Un mot par nuage de suie retiré, sauf le dernier : l'épreuve est alors gagnée.
static const char *const CHEERS[SOOT_COUNT - 1] = {
  "ÇA RAMONE !", "PLUS PROFOND !", "ÇA COULISSE !", "ENCORE !", "PLUS VITE !"
};

static constexpr Speaker SWEEP_SPEAKER = {"Ramoneur", 0x3A3033};

// ---- État --------------------------------------------------------------------
static int turns;
static gestures::CircleDetector detector;

static lv_obj_t *brush;
static lv_obj_t *rod;                  // manche, du haut du conduit au hérisson
static lv_obj_t *soots[SOOT_COUNT];
static lv_obj_t *gaugeFill;

// ---- Dessin ------------------------------------------------------------------

static void createGauge(lv_obj_t *parent) {
  const int border = 4;
  lv_obj_t *title = createBox(parent, GAUGE_X - 18, GAUGE_Y - 44, GAUGE_W + 2 * border + 36, 36, COLOR_CREAM, 3);
  createLabel(title, "SUIE", FONT_TEXT, COLOR_BLACK);
  lv_obj_t *gauge = createBox(parent, GAUGE_X, GAUGE_Y, GAUGE_W + 2 * border, GAUGE_H + 2 * border,
                              COLOR_CREAM, border);
  gaugeFill = createBox(gauge, 0, 0, GAUGE_W, GAUGE_H, SOOT_COLOR, 0);
  lv_obj_align(gaugeFill, LV_ALIGN_BOTTOM_MID, 0, 0);
}

// Longueur du manche quand le haut du hérisson est à la hauteur y.
static int rodHeight(int y) { return y - FLUE_TOP + ROD_OVERLAP; }

static void showSweep(lv_obj_t *parent) {
  turns = 0;
  createBox(parent, FLUE_X - FLUE_W / 2, FLUE_TOP, FLUE_W, HEARTH_Y - FLUE_TOP, FLUE_COLOR, 4);
  for (int i = 0; i < SOOT_COUNT; i++) {
    soots[i] = createSprite(parent, "soot", SOOT_POSITIONS[i].x, SOOT_POSITIONS[i].y);
  }
  rod = createBox(parent, FLUE_X - ROD_W / 2, FLUE_TOP, ROD_W, rodHeight(BRUSH_REST_Y), ROD_COLOR, 3);
  const int brushWidth = sprite("sweep_brush")->header.w;
  brush = createSprite(parent, "sweep_brush", FLUE_X - brushWidth / 2, BRUSH_REST_Y);
  createGauge(parent);
}

// Déplace le hérisson et allonge son manche.
static void moveBrush(void *, int32_t y) {
  lv_obj_set_y(brush, y);
  lv_obj_set_height(rod, rodHeight(y));
}

static void plungeBrush() {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, brush);
  lv_anim_set_exec_cb(&anim, moveBrush);
  lv_anim_set_values(&anim, BRUSH_REST_Y, BRUSH_LOW_Y);
  lv_anim_set_duration(&anim, BRUSH_DOWN_MS);
  lv_anim_set_reverse_duration(&anim, BRUSH_UP_MS);
  lv_anim_start(&anim);
}

static void moveSoot(void *soot, int32_t y) { lv_obj_set_y(static_cast<lv_obj_t *>(soot), y); }

static void hideSoot(lv_anim_t *anim) {
  lv_obj_add_flag(static_cast<lv_obj_t *>(anim->var), LV_OBJ_FLAG_HIDDEN);
}

// Fait tomber un nuage de suie, qui disparaît au niveau du foyer.
static void dropSoot(int index) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, soots[index]);
  lv_anim_set_exec_cb(&anim, moveSoot);
  lv_anim_set_values(&anim, SOOT_POSITIONS[index].y, HEARTH_Y);
  lv_anim_set_duration(&anim, SOOT_FALL_MS);
  lv_anim_set_path_cb(&anim, lv_anim_path_ease_in);
  lv_anim_set_completed_cb(&anim, hideSoot);
  lv_anim_start(&anim);
}

static void showTurns() {
  char text[24];
  snprintf(text, sizeof(text), "Ramonage %d/%d", turns, TURNS_TO_WIN);
  setTrialStatus(text);
  lv_obj_set_height(gaugeFill, GAUGE_H * (TURNS_TO_WIN - turns) / TURNS_TO_WIN);
}

// ---- Déroulement -------------------------------------------------------------

static void startSweep(uint32_t) {
  detector = gestures::CircleDetector();
  showTurns();
}

static void clearSoot(int index) {
  dropSoot(index);
  Serial.printf("TRIAL_SWEEP soot %d/%d\n", index + 1, SOOT_COUNT);
  if (index + 1 < SOOT_COUNT) showTrialMessage(CHEERS[index], COLOR_GREEN);
}

static void feedSweep(const gestures::ControllerSample &sample, uint32_t now) {
  if (turns == TURNS_TO_WIN || !detector.update(sample, now)) return;
  turns++;
  showTurns();
  plungeBrush();
  if (turns % TURNS_PER_SOOT == 0) clearSoot(turns / TURNS_PER_SOOT - 1);
}

static TrialStatus updateSweep(uint32_t) {
  return turns == TURNS_TO_WIN ? TrialStatus::Won : TrialStatus::Playing;
}

const Trial SWEEP_TRIAL = {
  .name = "SWEEP",
  .background = "sweep",
  .instructions = narration("Fais tourner le joystick en rond pour ramoner le conduit !\n"
                            "(clavier : flèches en rond, sans jamais tout lâcher)"),
  .failure = dialogue(SWEEP_SPEAKER, "Trois petits tours et puis s'en va ? Mon conduit mérite mieux que ça."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showSweep,
  .start = startSweep,
  .feed = feedSweep,
  .update = updateSweep,
};
