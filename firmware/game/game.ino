// Vengeance of the Goon, sur Waveshare ESP32-S3-Touch-LCD-7-U (800x480).
//
// Core « esp32 by Espressif Systems » 3.x, LVGL 9.5.0 et le lv_conf.h du TP 2.
// Outils : ESP32S3 Dev Module, OPI PSRAM, Flash 16MB, QIO 80MHz,
// partition « 16M Flash (3MB APP/9.9MB FATFS) », USB CDC On Boot Disabled.
// Les images sont à flasher à part : voir tools/README.md.
// Sans contrôleur, jouer avec tools/keyboard_controller.html (Chrome).

#include <lvgl.h>
#include "comic.h"
#include "controller_input.h"
#include "curtain.h"
#include "dialogue.h"
#include "display.h"
#include "image_pack.h"
#include "nails.h"
#include "ui.h"
#include "walk.h"

enum class Screen { Home, Comic, Walk, Versus, Nails, Victory, GameOver, ToBeContinued, Error };
enum class Transition { None, Closing, Opening };

static const uint32_t SKIP_HOLD_MS = 1500;   // Start maintenu : passe la BD
static const int MAX_LIVES = 3;

static const int VERSUS_LINE_COUNT = 2;
static const Line VERSUS_LINES[VERSUS_LINE_COUNT] = {
  dialogue(CARPENTER, "Alors, le disciple ? On vient se faire planter ?"),
  dialogue(CARPENTER, "Montre-moi si tu sais taper là où il faut."),
};
static const Line VICTORY_LINE = dialogue(CARPENTER, "Trois coups et c'est rentré... Passe, maestro.");

static Screen screen;
static int step = 0;        // case de la BD ou scène du parcours
static int lineIndex = 0;   // réplique affichée
static int lives = MAX_LIVES;

static Transition transition;
static Screen nextScreen;
static int nextStep;

static lv_obj_t *background;    // image de fond
static lv_obj_t *content;       // éléments de l'écran en cours
static lv_obj_t *touchTarget;   // zone tactile qui vaut Start

static bool startHeld = false;
static bool skipArmed = false;       // Start enfoncé pendant la BD et pas encore relâché
static uint32_t skipHoldStart = 0;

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

static void showHome() {
  lives = MAX_LIVES;
  createTitle(content, "VENGEANCE OF THE GOON");
  touchTarget = createStartButton();
}

static void showGameOver() {
  createTitle(content, "GAME OVER");
  createStartHint(content, 436);
}

static void showToBeContinued() {
  createLabel(content, "À suivre", FONT_TITLE, COLOR_WHITE);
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

// Affiche la réplique en cours de l'écran, s'il en a.
static void showCurrentLine() {
  if (screen == Screen::Comic) showOnlyLine(comicLine(step, lineIndex), comicBoxPlace(step));
  if (screen == Screen::Versus) showOnlyLine(VERSUS_LINES[lineIndex]);
  if (screen == Screen::Victory) showOnlyLine(VICTORY_LINE);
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
    case Screen::Home:          return "home";
    case Screen::Comic:         return comicImage(step);
    case Screen::Walk:          return walkImage(step);
    case Screen::Versus:        return "vs_carpenter";
    case Screen::Nails:         return "nails";
    case Screen::Victory:       return "win_carpenter";
    case Screen::GameOver:      return "game_over";
    case Screen::ToBeContinued: return nullptr;
    case Screen::Error:         return nullptr;
  }
  return nullptr;
}

static void showScreen(Screen s) {
  lv_obj_clean(content);
  touchTarget = content;
  screen = setBackground(backgroundName(s)) ? s : Screen::Error;
  switch (screen) {
    case Screen::Home:
      Serial.println("SCREEN home");
      showHome();
      break;
    case Screen::Comic:
      Serial.printf("SCREEN comic %d\n", step + 1);
      break;
    case Screen::Walk:
      Serial.printf("SCREEN walk %s\n", walkImage(step));
      showWalk(content, step);
      break;
    case Screen::Versus:
      Serial.println("SCREEN versus");
      break;
    case Screen::Nails:
      Serial.println("SCREEN nails");
      showNails(content, lives);
      break;
    case Screen::Victory:
      Serial.println("SCREEN victory");
      break;
    case Screen::GameOver:
      Serial.println("SCREEN game_over");
      showGameOver();
      break;
    case Screen::ToBeContinued:
      Serial.println("SCREEN to_be_continued");
      showToBeContinued();
      break;
    case Screen::Error:
      Serial.println("SCREEN error");
      showError();
      break;
  }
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
  showCurrentLine();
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
  else goTo(Screen::Walk);
}

static void updateComic(bool startPressed) {
  if (startPressed) {
    skipArmed = true;
    skipHoldStart = millis();
    nextComicLine();
  } else if (skipArmed && millis() - skipHoldStart >= SKIP_HOLD_MS) {
    skipArmed = false;
    goTo(Screen::Walk);
  }
}

static void updateWalkScreen() {
  if (!updateWalk(controllerSample().joy_x, millis())) return;
  if (step + 1 < WALK_SCENE_COUNT) goTo(Screen::Walk, step + 1);
  else goTo(Screen::Versus);
}

static void nextVersusLine() {
  lineIndex++;
  if (lineIndex < VERSUS_LINE_COUNT) showCurrentLine();
  else goTo(Screen::Nails);
}

static void loseLife() {
  lives--;
  if (lives > 0) showNails(content, lives);
  else goTo(Screen::GameOver);
}

static void updateNailsScreen(bool startPressed) {
  switch (updateNails(startPressed, millis())) {
    case NailsEvent::Won:  goTo(Screen::Victory); break;
    case NailsEvent::Lost: loseLife(); break;
    case NailsEvent::None: break;
  }
}

static void updateScreen(bool startPressed) {
  switch (screen) {
    case Screen::Home:
      if (startPressed) goTo(Screen::Comic);
      break;
    case Screen::Comic:
      updateComic(startPressed);
      break;
    case Screen::Walk:
      updateWalkScreen();
      break;
    case Screen::Versus:
      if (startPressed) nextVersusLine();
      break;
    case Screen::Nails:
      updateNailsScreen(startPressed);
      break;
    case Screen::Victory:
      if (startPressed) goTo(Screen::ToBeContinued);
      break;
    case Screen::GameOver:
    case Screen::ToBeContinued:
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
  openCurtain();
  transition = Transition::Opening;
}

void loop() {
  lv_timer_handler();
  updateTransition();

  bool startPressed = updateStart();
  while (readControllerSample()) {
    startPressed |= updateStart();
    if (screen == Screen::Nails) feedNails(controllerSample(), millis());
  }
  if (transition == Transition::None) updateScreen(startPressed);

  delay(1);
}
