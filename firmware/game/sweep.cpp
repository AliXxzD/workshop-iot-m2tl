// Épreuve du ramoneur : chaque tour de joystick plonge le hérisson dans le conduit et retire de la suie.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 28000;
static const int SOOT_COUNT = 7;
static const int TURNS_PER_SOOT = 2;
static const int TURNS_TO_WIN = SOOT_COUNT * TURNS_PER_SOOT;
static const int SOOTFALL_TURN = 9;      // « COUP DE SUIE ! » à ce tour-là, une seule fois
static const int SOOTFALL_COUNT = 3;     // nuages de suie qui retombent
static const uint32_t MOCK_MS = 3000;    // sans un tour depuis ce délai, le ramoneur se moque

static const uint32_t BRUSH_DOWN_MS = 120;
static const uint32_t BRUSH_UP_MS = 260;
static const uint32_t SOOT_FALL_MS = 350;
static const uint32_t SOOT_LAND_MS = 600;
static const uint32_t GAUGE_MS = 300;
static const uint32_t CRUMBS_MS = 450;

// ---- Placement (pixels) ------------------------------------------------------
static const int FLUE_X = 400;           // milieu du conduit
static const int BRUSH_REST_Y = 110;
static const int BRUSH_LOW_Y = 178;      // le hérisson touche le foyer
static const int ROD_W = 14;
static const int ROD_OVERLAP = 6;        // bout du manche caché par le hérisson
static const int KEVIN_X = 300;          // debout sur le foyer, contre le hérisson
static const int KEVIN_GROUND_Y = 362;
static const int SWEEP_X = 645;
static const int SWEEP_GROUND_Y = 474;
static const int SOOT_START_Y = -90;     // au-dessus de l'écran
static const int SOOT_END_Y = 400;
static const int GAUGE_X = 726;
static const int GAUGE_Y = 164;
static const int GAUGE_W = 40;
static const int GAUGE_H = 250;

struct Position {
  int x;
  int y;
};
// Du bas vers le haut : un nuage qui tombe n'en croise pas d'autre.
static const Position SOOT_POSITIONS[SOOT_COUNT] = {
  {482, 268}, {108, 262}, {592, 200}, {112, 168}, {486, 166}, {594, 98}, {160, 72}
};
// Trajet de chaque miette de suie, avant l'effet de la pesanteur.
static const int CRUMB_COUNT = 6;
static const int CRUMB_SIZE = 14;
static const int CRUMB_DROP = 130;
static const Position CRUMB_PATHS[CRUMB_COUNT] = {
  {-95, -30}, {-62, -80}, {-22, -50}, {24, -95}, {60, -55}, {98, -25}
};

static const uint32_t ROD_COLOR = 0xB9773E;
static const uint32_t SOOT_COLOR = 0x3A3033;

// Un mot par nuage de suie retiré, sauf le dernier : l'épreuve est alors gagnée.
static const char *const CHEERS[SOOT_COUNT - 1] = {
  "ÇA RAMONE !", "PLUS PROFOND !", "ÇA COULISSE !", "ENCORE !", "PLUS VITE !", "JUSQU'AU BOUT !"
};

// ---- État --------------------------------------------------------------------
static int turns;
static bool sootHasFallen;             // le coup de suie a déjà eu lieu
static uint32_t lastTurn;              // dernier tour, ou dernière moquerie
static int shownLevel;                 // niveau affiché de la jauge, en %
static Position crumbsStart;
static gestures::CircleDetector detector;

static lv_obj_t *brush;
static lv_obj_t *rod;                  // manche, du haut de l'écran au hérisson
static lv_obj_t *soots[SOOT_COUNT];
static lv_obj_t *crumbs[CRUMB_COUNT];
static lv_obj_t *gaugeFill;

// ---- Animations --------------------------------------------------------------

// Anime une valeur ; remplace l'animation en cours du même objet par la même fonction.
static void animate(lv_obj_t *obj, lv_anim_exec_xcb_t apply, int from, int to, uint32_t ms,
                    lv_anim_path_cb_t path, lv_anim_completed_cb_t onEnd = nullptr) {
  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, obj);
  lv_anim_set_exec_cb(&anim, apply);
  lv_anim_set_values(&anim, from, to);
  lv_anim_set_duration(&anim, ms);
  lv_anim_set_path_cb(&anim, path);
  lv_anim_set_completed_cb(&anim, onEnd);
  lv_anim_start(&anim);
}

// Longueur du manche quand le haut du hérisson est à la hauteur y.
static int rodHeight(int y) { return y + ROD_OVERLAP; }

static void moveBrush(void *, int32_t y) {
  lv_obj_set_y(brush, y);
  lv_obj_set_height(rod, rodHeight(y));
}

static void raiseBrush(lv_anim_t *) {
  animate(brush, moveBrush, BRUSH_LOW_Y, BRUSH_REST_Y, BRUSH_UP_MS, lv_anim_path_overshoot);
}

static void plungeBrush() {
  const int y = lv_obj_get_y_aligned(brush);   // peut-être encore en train de remonter
  animate(brush, moveBrush, y, BRUSH_LOW_Y, BRUSH_DOWN_MS, lv_anim_path_ease_in, raiseBrush);
}

static void moveSoot(void *soot, int32_t y) { lv_obj_set_y(static_cast<lv_obj_t *>(soot), y); }

static void hideSoot(lv_anim_t *anim) { setVisible(static_cast<lv_obj_t *>(anim->var), false); }

// Fait tomber un nuage de suie décroché du mur.
static void dropSoot(int index) {
  animate(soots[index], moveSoot, SOOT_POSITIONS[index].y, SOOT_END_Y, SOOT_FALL_MS, lv_anim_path_ease_in, hideSoot);
}

// Fait retomber un nuage à sa place, depuis le haut du conduit.
static void landSoot(int index) {
  setVisible(soots[index], true);
  animate(soots[index], moveSoot, SOOT_START_Y, SOOT_POSITIONS[index].y, SOOT_LAND_MS, lv_anim_path_bounce);
}

static void moveGauge(void *, int32_t level) {
  shownLevel = level;
  lv_obj_set_height(gaugeFill, lv_pct(level));
}

// Place les miettes ; progress va de 0 à 100.
static void moveCrumbs(void *, int32_t progress) {
  for (int i = 0; i < CRUMB_COUNT; i++) {
    const int x = crumbsStart.x + CRUMB_PATHS[i].x * progress / 100;
    const int y = crumbsStart.y + CRUMB_PATHS[i].y * progress / 100 + CRUMB_DROP * progress * progress / 10000;
    lv_obj_set_pos(crumbs[i], x, y);
  }
}

static void hideCrumbs(lv_anim_t *) {
  for (lv_obj_t *crumb : crumbs) setVisible(crumb, false);
}

// Effrite un nuage de suie.
static void crumble(int index) {
  const lv_image_dsc_t *soot = sprite("soot");
  crumbsStart = {SOOT_POSITIONS[index].x + soot->header.w / 2, SOOT_POSITIONS[index].y + soot->header.h / 2};
  for (lv_obj_t *crumb : crumbs) setVisible(crumb, true);
  animate(crumbs[0], moveCrumbs, 0, 100, CRUMBS_MS, lv_anim_path_linear, hideCrumbs);
}

// ---- Scène -------------------------------------------------------------------

static void createSootGauge(lv_obj_t *parent) {
  lv_obj_t *title = createBox(parent, GAUGE_X - 22, GAUGE_Y - 48, GAUGE_W + 44, 36, COLOR_CREAM, 3);
  createLabel(title, "SUIE", FONT_TEXT, COLOR_BLACK);
  gaugeFill = createGaugeFill(createGauge(parent, GAUGE_X, GAUGE_Y, GAUGE_W, GAUGE_H), SOOT_COLOR);
  shownLevel = 100;
}

static void createCrumbs(lv_obj_t *parent) {
  for (lv_obj_t *&crumb : crumbs) {
    crumb = createBox(parent, 0, 0, CRUMB_SIZE, CRUMB_SIZE, SOOT_COLOR, 2);
    lv_obj_set_style_radius(crumb, LV_RADIUS_CIRCLE, 0);
    setVisible(crumb, false);
  }
}

static void showSweep(lv_obj_t *parent) {
  turns = 0;
  sootHasFallen = false;
  preloadSprites({"act_sweep_2", "sweep_laugh", "sweep_hurt"});
  for (int i = 0; i < SOOT_COUNT; i++) {
    soots[i] = createSprite(parent, "soot", SOOT_POSITIONS[i].x, SOOT_POSITIONS[i].y);
  }
  createGuardian(parent, "sweep", SWEEP_X, SWEEP_GROUND_Y);
  rod = createBox(parent, FLUE_X - ROD_W / 2, 0, ROD_W, rodHeight(BRUSH_REST_Y), ROD_COLOR, 3);
  const int brushWidth = sprite("sweep_brush")->header.w;
  brush = createSprite(parent, "sweep_brush", FLUE_X - brushWidth / 2, BRUSH_REST_Y);
  createKevin(parent, "sweep", KEVIN_X, KEVIN_GROUND_Y);
  createCrumbs(parent);
  createSootGauge(parent);
}

static void showTurns() {
  char text[24];
  snprintf(text, sizeof(text), "Ramonage %d/%d", turns, TURNS_TO_WIN);
  setTrialStatus(text);
  const int level = 100 * (TURNS_TO_WIN - turns) / TURNS_TO_WIN;
  if (level != shownLevel) animate(gaugeFill, moveGauge, shownLevel, level, GAUGE_MS, lv_anim_path_ease_out);
}

// ---- Déroulement -------------------------------------------------------------

static void startSweep(uint32_t now) {
  detector = gestures::CircleDetector();
  lastTurn = now;
  showTurns();
}

static void clearSoot(int index, uint32_t now) {
  dropSoot(index);
  guardianSuffers(now);
  Serial.printf("TRIAL_SWEEP soot %d/%d\n", index + 1, SOOT_COUNT);
  if (index + 1 < SOOT_COUNT) showTrialMessage(CHEERS[index], COLOR_GREEN);
}

// Surprise : les derniers nuages retirés retombent, il faut refaire leurs tours.
static void dropSootBack(uint32_t now) {
  Serial.println("TRIAL_SWEEP sootfall");
  sootHasFallen = true;
  const int cleared = turns / TURNS_PER_SOOT;
  for (int i = cleared - SOOTFALL_COUNT; i < cleared; i++) landSoot(i);
  turns -= SOOTFALL_COUNT * TURNS_PER_SOOT;
  showTrialMessage("COUP DE SUIE !", COLOR_RED);
  guardianLaughs(now);
}

static void completeTurn(uint32_t now) {
  crumble(turns / TURNS_PER_SOOT);   // le nuage en cours
  turns++;
  lastTurn = now;
  plungeBrush();
  kevinActs(now);
  if (turns % TURNS_PER_SOOT == 0) clearSoot(turns / TURNS_PER_SOOT - 1, now);
  if (turns == SOOTFALL_TURN && !sootHasFallen) dropSootBack(now);
  showTurns();
}

static void feedSweep(const gestures::ControllerSample &sample, uint32_t now) {
  if (turns < TURNS_TO_WIN && detector.update(sample, now)) completeTurn(now);
}

static TrialStatus updateSweep(uint32_t now) {
  updateActors(now);
  if (turns == TURNS_TO_WIN) return TrialStatus::Won;
  if (now - lastTurn >= MOCK_MS) {
    lastTurn = now;
    guardianLaughs(now);
  }
  return TrialStatus::Playing;
}

const Trial SWEEP_TRIAL = {
  .name = "SWEEP",
  .background = "sweep",
  .instructions = narration("Fais tourner le joystick en rond pour ramoner le conduit !\n"
                            "(clavier : flèches en rond)"),
  .failure = dialogue(SWEEP, "Trois petits tours et puis s'en va ? Mon conduit mérite mieux que ça."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showSweep,
  .start = startSweep,
  .feed = feedSweep,
  .update = updateSweep,
};
