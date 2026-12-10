// Épreuve du ramoneur : pomper la banane de haut en bas plonge le hérisson et retire de la suie.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "effects.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const gestures::Axis PUMP_AXIS = gestures::VERTICAL_AXIS;
// Quand la main arrive en bas, l'axe donne un pic du même signe que la gravité, négatif dans nos
// mesures. Mettre 1 si le hérisson bouge à l'envers de la main.
static const int DOWN_SIGN = -1;
static const int32_t PUMP_DEADBAND = 5000;   // au-delà, tout mouvement compte ; pics mesurés vers 30000

static const uint32_t TRIAL_MS = 28000;
static const int SOOT_COUNT = 8;
static const int STROKES_PER_SOOT = 3;
static const int STROKES_TO_WIN = SOOT_COUNT * STROKES_PER_SOOT;
static const int SOOTFALL_STROKE = 13;   // « COUP DE SUIE ! » à ce coup-là, une seule fois
static const int SOOTFALL_COUNT = 3;     // nuages de suie qui retombent
static const uint32_t MOCK_MS = 3000;    // sans un coup depuis ce délai, le ramoneur se moque

static const uint32_t BRUSH_MS = 110;
static const uint32_t SOOT_FALL_MS = 350;
static const uint32_t SOOT_LAND_MS = 600;
static const uint32_t GAUGE_MS = 300;
static const uint32_t CRUMBS_MS = 400;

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
  {482, 268}, {108, 262}, {592, 200}, {112, 168}, {486, 166}, {594, 98}, {478, 66}, {160, 72}
};

static const uint32_t ROD_COLOR = 0xB9773E;
static const uint32_t SOOT_COLOR = 0x3A3033;

// Miettes de suie, projetées depuis le nuage en cours.
static Burst crumbs = {
  .count = 6, .x = 0, .y = 0, .size = 14, .color = SOOT_COLOR, .fall = 130,
  .path = {{-95, -30}, {-62, -80}, {-22, -50}, {24, -95}, {60, -55}, {98, -25}},
};

// Un mot par nuage de suie retiré, sauf le dernier : l'épreuve est alors gagnée.
static const char *const CHEERS[SOOT_COUNT - 1] = {
  "ÇA RAMONE !", "PLUS PROFOND !", "ÇA COULISSE !", "ENCORE !", "QUEL COUP DE REINS !", "PLUS VITE !",
  "JUSQU'AU BOUT !"
};

// ---- État --------------------------------------------------------------------
static int strokes;                    // coups de hérisson
static bool sootHasFallen;             // le coup de suie a déjà eu lieu
static uint32_t lastStroke;            // dernier coup, ou dernière moquerie
static int shownLevel;                 // niveau affiché de la jauge, en %
static gestures::SwingDetector detector;
static int32_t lastSwingValue;         // accélération au dernier demi-coup

static lv_obj_t *brush;
static lv_obj_t *rod;                  // manche, du haut de l'écran au hérisson
static lv_obj_t *soots[SOOT_COUNT];
static lv_obj_t *gaugeFill;

// ---- Animations --------------------------------------------------------------

// Longueur du manche quand le haut du hérisson est à la hauteur y.
static int rodHeight(int y) { return y + ROD_OVERLAP; }

static void moveBrush(void *, int32_t y) {
  lv_obj_set_y(brush, y);
  lv_obj_set_height(rod, rodHeight(y));
}

// Envoie le hérisson à la hauteur y, d'où qu'il soit.
static void slideBrush(int y) {
  animate(brush, moveBrush, lv_obj_get_y_aligned(brush), y, BRUSH_MS, lv_anim_path_ease_out);
}

static void moveSoot(void *soot, int32_t y) { lv_obj_set_y(static_cast<lv_obj_t *>(soot), y); }

static void hideSoot(lv_anim_t *anim) { setVisible(static_cast<lv_obj_t *>(anim->var), false); }

// Fait tomber un nuage de suie décroché du mur.
static void dropSoot(int index) {
  animate(soots[index], moveSoot, SOOT_POSITIONS[index].y, SOOT_END_Y, SOOT_FALL_MS, lv_anim_path_ease_in, 0, hideSoot);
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

// Effrite un nuage de suie.
static void crumble(int index) {
  const lv_image_dsc_t *soot = sprite("soot");
  crumbs.x = SOOT_POSITIONS[index].x + soot->header.w / 2;
  crumbs.y = SOOT_POSITIONS[index].y + soot->header.h / 2;
  throwBurst(crumbs, CRUMBS_MS);
}

// ---- Scène -------------------------------------------------------------------

static void createSootGauge(lv_obj_t *parent) {
  lv_obj_t *title = createPanel(parent, GAUGE_X - 22, GAUGE_Y - 48, GAUGE_W + 44, 36);
  createLabel(title, "SUIE", FONT_TEXT, COLOR_BLACK);
  gaugeFill = createGaugeFill(createGauge(parent, GAUGE_X, GAUGE_Y, GAUGE_W, GAUGE_H), SOOT_COLOR);
  shownLevel = 100;
}

static void showSweep(lv_obj_t *parent) {
  strokes = 0;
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
  createBurst(parent, crumbs);
  createSootGauge(parent);
}

static void showStrokes() {
  char text[24];
  snprintf(text, sizeof(text), "Ramonage %d/%d", strokes, STROKES_TO_WIN);
  setTrialStatus(text);
  const int level = 100 * (STROKES_TO_WIN - strokes) / STROKES_TO_WIN;
  if (level != shownLevel) animate(gaugeFill, moveGauge, shownLevel, level, GAUGE_MS, lv_anim_path_ease_out);
}

// ---- Déroulement -------------------------------------------------------------

static void startSweep(uint32_t now) {
  detector = gestures::SwingDetector(PUMP_AXIS, PUMP_DEADBAND, 0, INT32_MAX);   // jamais trop mou ni trop fort
  lastSwingValue = DOWN_SIGN * gestures::ONE_G;   // banane au repos
  lastStroke = now;
  showStrokes();
}

static void clearSoot(int index, uint32_t now) {
  dropSoot(index);
  guardianSuffers(now);
  Serial.printf("TRIAL_SWEEP soot %d/%d\n", index + 1, SOOT_COUNT);
  if (index + 1 < SOOT_COUNT) showTrialMessage(CHEERS[index], COLOR_GREEN);
}

// Surprise : les derniers nuages retirés retombent, il faut refaire leurs coups.
static void dropSootBack(uint32_t now) {
  Serial.println("TRIAL_SWEEP sootfall");
  sootHasFallen = true;
  const int cleared = strokes / STROKES_PER_SOOT;
  for (int i = cleared - SOOTFALL_COUNT; i < cleared; i++) landSoot(i);
  strokes -= SOOTFALL_COUNT * STROKES_PER_SOOT;
  showTrialMessage("COUP DE SUIE !", COLOR_RED);
  guardianLaughs(now);
}

static void strike(uint32_t now) {
  crumble(strokes / STROKES_PER_SOOT);   // le nuage en cours
  strokes++;
  lastStroke = now;
  slideBrush(BRUSH_LOW_Y);
  kevinActs(now);
  if (strokes % STROKES_PER_SOOT == 0) clearSoot(strokes / STROKES_PER_SOOT - 1, now);
  if (strokes == SOOTFALL_STROKE && !sootHasFallen) dropSootBack(now);
  showStrokes();
}

// Le hérisson suit la main : un demi-coup vers le bas le plonge, un demi-coup vers le haut le remonte.
static void feedSweep(const gestures::ControllerSample &sample, uint32_t now) {
  if (strokes == STROKES_TO_WIN || detector.update(sample, now) == gestures::SwingStrength::None) return;
  const int32_t value = DOWN_SIGN * gestures::axisValue(sample, PUMP_AXIS);
  const bool goesDown = value > lastSwingValue;
  lastSwingValue = value;
  if (goesDown) strike(now);
  else slideBrush(BRUSH_REST_Y);
}

static TrialStatus updateSweep(uint32_t now) {
  updateActors(now);
  if (strokes == STROKES_TO_WIN) return TrialStatus::Won;
  if (now - lastStroke >= MOCK_MS) {
    lastStroke = now;
    guardianLaughs(now);
  }
  return TrialStatus::Playing;
}

const Trial SWEEP_TRIAL = {
  .name = "SWEEP",
  .background = "sweep",
  .goal = "Décroche les 8 tas de suie en 28 secondes.\nIl faut 3 coups par tas.",
  .gesture = "Secoue la banane de haut en bas, bien fort.",
  .hint = Hint::UpDown,
  .warning = "De la suie retombe en cours de route !\nTemps écoulé : 1 cœur perdu.",
  .failure = dialogue(SWEEP, "Trois petits coups et puis s'en va ? Mon conduit mérite mieux que ça."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = showSweep,
  .start = startSweep,
  .feed = feedSweep,
  .update = updateSweep,
};
