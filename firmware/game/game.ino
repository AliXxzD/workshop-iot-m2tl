// Vengeance of the Goon, sur Waveshare ESP32-S3-Touch-LCD-7-U (800x480).
//
// Core « esp32 by Espressif Systems » 3.x, LVGL 9.5.0 et le lv_conf.h du TP 2.
// Outils : ESP32S3 Dev Module, OPI PSRAM, Flash 16MB, QIO 80MHz,
// partition « 16M Flash (3MB APP/9.9MB FATFS) », USB CDC On Boot Disabled.
// Les images sont à flasher à part : voir tools/README.md.
// Sans contrôleur, jouer avec tools/keyboard_controller.html (Chrome).

#include <esp_heap_caps.h>
#include <lvgl.h>
#include "comic.h"
#include "controller_input.h"
#include "curtain.h"
#include "dialogue.h"
#include "display.h"
#include "floors.h"
#include "hud.h"
#include "image_pack.h"
#include "level_runner.h"
#include "sake.h"
#include "trial_runner.h"
#include "ui.h"
#include "walk.h"

enum class Screen { Home, Comic, Level, Walk, Versus, Trial, Victory, Sake, GameOver, GoonKing, Error };
enum class Transition { None, Closing, Opening };

static const uint32_t SKIP_HOLD_MS = 1500;   // Start maintenu : passe la BD
static const uint32_t GAME_OVER_LOCK_MS = 500;   // Start ignoré au début de l'écran GAME OVER
static const int RUN_STEP = 0;   // niveau joué avant l'étage 1 ; les suivants sont numérotés par étage

static const Line ENDING_LINE =
    dialogue(KEVIN, "Tu m'as fait sauter du temple. Moi, je fais sauter le bouchon.");

static Screen screen;
static int floorIndex = 0;  // étage, de 0 à FLOOR_COUNT - 1 ; FLOOR_COUNT pour le champagne
static int step = 0;        // case de la BD, niveau (RUN_STEP ou numéro d'étage) ou épreuve de l'étage
static int lineIndex = 0;   // réplique affichée
static int lives = MAX_LIVES;
static bool drunk = false;  // Kevin a bu avant cet étage

static Transition transition;
static Screen nextScreen;
static int nextStep;
static uint32_t screenStart = 0;   // fin de l'ouverture du rideau

static lv_obj_t *background;    // image de fond
static lv_obj_t *content;       // éléments de l'écran en cours
static lv_obj_t *touchTarget;   // zone tactile qui vaut Start

static bool startHeld = false;
static bool skipArmed = false;       // Start enfoncé pendant la BD et pas encore relâché
static uint32_t skipHoldStart = 0;

static const Floor &currentFloor() { return FLOORS[floorIndex]; }
static bool isChampagne() { return floorIndex == FLOOR_COUNT; }
static const Level &currentLevel() { return step == RUN_STEP ? RUN_LEVEL : *FLOORS[step - 1].level; }
static const Trial &currentTrial() { return isChampagne() ? CHAMPAGNE_TRIAL : *currentFloor().trials[step]; }

// Gardien de l'épreuve en cours ; nullptr s'il ne s'est pas encore montré, ou au champagne.
static const char *trialGuardian() {
  if (isChampagne() || step < currentFloor().trialsBeforeVersus) return nullptr;
  return currentFloor().guardian;
}

static void startTrial() { showTrial(content, currentTrial(), lives, trialGuardian(), drunk); }

// ---- Écrans -----------------------------------------------------------------

static void pulseButton(void *button, int32_t growth) {
  lv_obj_set_style_transform_width((lv_obj_t *)button, growth, 0);
  lv_obj_set_style_transform_height((lv_obj_t *)button, growth, 0);
}

static lv_obj_t *createStartButton() {
  lv_obj_t *button = createBox(content, 300, 396, 200, 60, COLOR_RED, 4);
  lv_obj_set_style_radius(button, 12, 0);
  lv_obj_add_flag(button, LV_OBJ_FLAG_CLICKABLE);
  createLabel(button, "START", FONT_BOLD, COLOR_WHITE);

  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, button);
  lv_anim_set_exec_cb(&anim, pulseButton);
  lv_anim_set_values(&anim, 0, 8);
  lv_anim_set_duration(&anim, 500);
  lv_anim_set_reverse_duration(&anim, 500);
  lv_anim_set_repeat_count(&anim, LV_ANIM_REPEAT_INFINITE);
  lv_anim_start(&anim);
  return button;
}

// Remet la partie à neuf, à l'étage donné.
static void resetGame(int floor) {
  lives = MAX_LIVES;
  drunk = false;
  floorIndex = floor;
}

static void showHome() {
  resetGame(0);
  createTitle(content, "VENGEANCE OF THE GOON");
  touchTarget = createStartButton();
}

static void showGameOver() {
  createTitle(content, "GAME OVER");
  createStartHint(content, 436);
}

static void showError() {
  createLabel(content,
              "Images du jeu absentes ou illisibles.\n"
              "Flasher build/images.bin : voir tools/README.md.\n"
              "Détail de l'erreur sur le port série.",
              FONT_TEXT, COLOR_WHITE);
}

// Affiche une réplique à la place de la précédente.
static void showOnlyLine(const Line &line, BoxPlace place = BoxPlace::Top) {
  lv_obj_clean(content);
  showLine(content, line, place);
}

static void showEnding() {
  showOnlyLine(ENDING_LINE, BoxPlace::Bottom);
  createTitle(content, "GOON KING");
}

// Le « VS » tombe entre Kevin et le gardien à la première réplique.
static void showVersusLine() {
  showOnlyLine(currentFloor().versusLines[lineIndex]);
  const lv_image_dsc_t *image = sprite("versus");
  lv_obj_t *versus = createSprite(content, "versus", 400 - image->header.w / 2, 190);
  if (lineIndex == 0) dropIn(versus, 200);
}

// Affiche la réplique en cours de l'écran, s'il en a.
static void showCurrentLine() {
  if (screen == Screen::Comic) showOnlyLine(comicLine(step, lineIndex), comicBoxPlace(step));
  if (screen == Screen::Versus) showVersusLine();
  if (screen == Screen::Victory) showOnlyLine(currentFloor().victoryLine);
  if (screen == Screen::GoonKing) showEnding();
}

// Affiche une image du pack en fond, ou un fond noir si name est nullptr.
static bool setBackground(const char *name) {
  lv_obj_add_flag(background, LV_OBJ_FLAG_HIDDEN);
  if (!name) return true;
  if (!loadImage(name)) return false;
  lv_image_set_src(background, &backgroundImage);
  lv_obj_remove_flag(background, LV_OBJ_FLAG_HIDDEN);
  return true;
}

static const char *backgroundName(Screen s) {
  switch (s) {
    case Screen::Home:     return "home";
    case Screen::Comic:    return comicImage(step);
    case Screen::Level:    return currentLevel().background;
    case Screen::Walk:     return currentFloor().room.image;
    case Screen::Versus:   return currentFloor().versusImage;
    case Screen::Trial:    return currentTrial().background;
    case Screen::Victory:  return currentFloor().victoryImage;
    case Screen::Sake:     return "sake";
    case Screen::GameOver: return "game_over";
    case Screen::GoonKing: return "goon_king";
    case Screen::Error:    return nullptr;
  }
  return nullptr;
}

static void showScreen(Screen s) {
  lv_obj_clean(content);
  freeSprites();   // ceux de l'écran précédent
  touchTarget = content;
  const char *name = backgroundName(s);
  Serial.printf("SCREEN %s\n", name ? name : "error");
  screen = setBackground(name) ? s : Screen::Error;

  if (screen == Screen::Home) showHome();
  if (screen == Screen::Level) showLevel(content, currentLevel(), lives, drunk);
  if (screen == Screen::Walk) showWalk(content, currentFloor().room, drunk);
  if (screen == Screen::Versus) sprite("versus");   // chargé rideau fermé
  if (screen == Screen::Trial) startTrial();
  if (screen == Screen::Sake) showSake(content, lives);
  if (screen == Screen::GameOver) showGameOver();
  if (screen == Screen::Error) showError();
}

// ---- Passage d'un écran à l'autre -------------------------------------------

// Ferme le rideau ; updateTransition() affichera l'écran demandé.
static void goTo(Screen next, int firstStep = 0) {
  nextScreen = next;
  nextStep = firstStep;
  transition = Transition::Closing;
  closeCurtain();
}

static void updateTransition() {
  if (transition == Transition::None || isCurtainMoving()) return;

  if (transition == Transition::Closing) {
    lv_refr_now(NULL);   // rideau fermé à l'écran avant le chargement, qui bloque l'affichage
    step = nextStep;
    lineIndex = 0;
    showScreen(nextScreen);
    openCurtain();
    transition = Transition::Opening;
    return;
  }

  transition = Transition::None;
  screenStart = millis();
  showCurrentLine();
}

// Rencontre du gardien, ou première épreuve s'il ne se montre qu'après.
static void meetGuardian() {
  goTo(currentFloor().trialsBeforeVersus > 0 ? Screen::Trial : Screen::Versus);
}

// Raccourci de test, voir controller_input.h.
static void jumpTo(const Shortcut &shortcut) {
  resetGame(max(shortcut.number - 1, 0));
  if (shortcut.kind == 'k') goTo(Screen::Level, shortcut.number);
  else if (isChampagne()) goTo(Screen::Trial);
  else meetGuardian();
}

// ---- Start ------------------------------------------------------------------

// Relit le bouton et le tactile ; vrai au moment où Start vient d'être enfoncé.
static bool updateStart() {
  const bool wasHeld = startHeld;
  startHeld = controllerSample().button || lv_obj_has_state(touchTarget, LV_STATE_PRESSED);
  if (!startHeld) skipArmed = false;
  return startHeld && !wasHeld;
}

// ---- Enchaînements ----------------------------------------------------------

static void nextComicLine() {
  lineIndex++;
  if (lineIndex < comicLineCount(step)) showCurrentLine();
  else if (step + 1 < COMIC_PANEL_COUNT) goTo(Screen::Comic, step + 1);
  else goTo(Screen::Level, RUN_STEP);
}

static void updateComic(bool startPressed) {
  if (startPressed) {
    skipArmed = true;
    skipHoldStart = millis();
    nextComicLine();
  } else if (skipArmed && millis() - skipHoldStart >= SKIP_HOLD_MS) {
    skipArmed = false;
    goTo(Screen::Level, RUN_STEP);
  }
}

static void updateWalkScreen() {
  if (updateWalk(controllerSample().joy_x, millis())) meetGuardian();
}

// Retire une vie ; faux s'il n'en reste plus, la partie est alors finie.
static bool loseLife() {
  lives--;
  if (lives > 0) return true;
  goTo(Screen::GameOver);
  return false;
}

// La course mène au niveau de l'étage 1 ; les autres niveaux, à la salle du gardien.
static void finishLevel() {
  if (step == RUN_STEP) goTo(Screen::Level, RUN_STEP + 1);
  else goTo(Screen::Walk);
}

static void updateLevelScreen() {
  switch (updateLevel(lives, millis())) {
    case LevelEvent::Hit:  loseLife(); break;
    case LevelEvent::Done: finishLevel(); break;
    case LevelEvent::None: break;
  }
}

static void nextVersusLine() {
  lineIndex++;
  if (lineIndex < currentFloor().versusLineCount) showCurrentLine();
  else goTo(Screen::Trial, currentFloor().trialsBeforeVersus);
}

static void winTrial() {
  const int next = step + 1;
  if (isChampagne()) goTo(Screen::GoonKing);
  else if (next == currentFloor().trialsBeforeVersus) goTo(Screen::Versus);
  else if (next < currentFloor().trialCount) goTo(Screen::Trial, next);
  else goTo(Screen::Victory);
}

static void updateTrialScreen(bool startPressed) {
  switch (updateTrial(startPressed, millis())) {
    case TrialEvent::Won:
      winTrial();
      break;
    case TrialEvent::Lost:
      if (loseLife()) startTrial();
      break;
    case TrialEvent::None:
      break;
  }
}

static void climbToNextFloor() {
  floorIndex++;
  if (isChampagne()) goTo(Screen::Trial);
  else goTo(Screen::Level, floorIndex + 1);
}

// Pas de saké après Maître Goon : le champagne attend.
static void leaveVictory() {
  if (floorIndex + 1 < FLOOR_COUNT) goTo(Screen::Sake);
  else climbToNextFloor();
}

static void updateSakeScreen(bool startPressed) {
  const SakeChoice choice = updateSake(controllerSample().joy_x, startPressed);
  if (choice == SakeChoice::None) return;
  drunk = choice == SakeChoice::Drink;
  if (drunk) lives++;
  climbToNextFloor();
}

static void updateScreen(bool startPressed) {
  switch (screen) {
    case Screen::Home:
      if (startPressed) goTo(Screen::Comic);
      break;
    case Screen::Comic:
      updateComic(startPressed);
      break;
    case Screen::Level:
      updateLevelScreen();
      break;
    case Screen::Walk:
      updateWalkScreen();
      break;
    case Screen::Versus:
      if (startPressed) nextVersusLine();
      break;
    case Screen::Trial:
      updateTrialScreen(startPressed);
      break;
    case Screen::Victory:
      if (startPressed) leaveVictory();
      break;
    case Screen::Sake:
      updateSakeScreen(startPressed);
      break;
    case Screen::GameOver:
      if (startPressed && millis() - screenStart >= GAME_OVER_LOCK_MS) goTo(Screen::Home);
      break;
    case Screen::GoonKing:
      if (startPressed) goTo(Screen::Home);
      break;
    case Screen::Error:
      break;
  }
}

// ---- Programme --------------------------------------------------------------

static void createLayers() {
  lv_obj_t *root = lv_screen_active();
  lv_obj_set_style_bg_color(root, lv_color_hex(COLOR_BLACK), 0);
  background = lv_image_create(root);
  content = createBox(root, 0, 0, 800, 480, COLOR_BLACK, 0);
  lv_obj_set_style_bg_opa(content, LV_OPA_TRANSP, 0);
  lv_obj_add_flag(content, LV_OBJ_FLAG_CLICKABLE);
  createCurtain();
}

void setup() {
  initController();
  delay(300);
  openImagePack();   // avant l'écran : l'ouverture coupe le cache de la flash
  initDisplay();
  createLayers();
  showScreen(Screen::Home);
  lv_timer_handler();   // premier dessin avant d'allumer
  turnOnBacklight();
  Serial.printf("RAM interne libre : %u octets\n", (unsigned)heap_caps_get_free_size(MALLOC_CAP_INTERNAL));
  openCurtain();
  transition = Transition::Opening;
}

void loop() {
  lv_timer_handler();
  updateTransition();

  bool startPressed = updateStart();
  while (readControllerSample()) {
    startPressed |= updateStart();
    if (screen == Screen::Trial) feedTrial(controllerSample(), millis());
    if (screen == Screen::Level) feedLevel(controllerSample(), millis());
  }
  const Shortcut shortcut = takeShortcut();
  if (shortcut.kind) jumpTo(shortcut);
  if (transition == Transition::None) updateScreen(startPressed);

  delay(1);
}
