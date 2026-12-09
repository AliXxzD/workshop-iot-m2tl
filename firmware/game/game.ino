// Vengeance of the Goon, sur Waveshare ESP32-S3-Touch-LCD-7-U (800x480).
//
// Core « esp32 by Espressif Systems » 3.x, LVGL 9.5.0 et le lv_conf.h du TP 2.
// Outils : ESP32S3 Dev Module, OPI PSRAM, Flash 16MB, QIO 80MHz,
// partition « 16M Flash (3MB APP/9.9MB FATFS) », USB CDC On Boot Disabled.
// Les images sont à flasher à part : voir tools/README.md.
// Sans contrôleur, jouer avec tools/keyboard_controller.html (Chrome) ou l'écran tactile.

#include <lvgl.h>
#include "comic.h"
#include "controller_input.h"
#include "curtain.h"
#include "display.h"
#include "image_pack.h"
#include "ui.h"

enum class Screen { Home, Comic, ToBeContinued, Error };
enum class Transition { None, Closing, Opening };

static const uint32_t SKIP_HOLD_MS = 1500;   // Start maintenu : passe la BD

static Screen screen;
static int comicPanel = 0;
static int comicLine = 0;

static Transition transition;
static Screen nextScreen;
static int nextComicPanel;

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
  lv_obj_t *banner = createBox(content, 40, 8, 720, 64, COLOR_CREAM, 4);
  createLabel(banner, "VENGEANCE OF THE GOON", FONT_TITLE, COLOR_RED);
  touchTarget = createStartButton();
}

static void showToBeContinued() {
  createLabel(content, "À suivre", FONT_TITLE, COLOR_WHITE);
  createStartHint(content);
}

static void showError() {
  createLabel(content,
              "Images du jeu absentes ou illisibles.\n"
              "Flasher build/images.bin : voir tools/README.md.\n"
              "Détail de l'erreur sur le port série.",
              FONT_TEXT, COLOR_WHITE);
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
  if (s == Screen::Home) return "home";
  if (s == Screen::Comic) return comicImage(comicPanel);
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
    case Screen::Comic:   // la première réplique attend l'ouverture du rideau
      Serial.printf("SCREEN comic %d\n", comicPanel + 1);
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
static void goTo(Screen next, int panel = 0) {
  nextScreen = next;
  nextComicPanel = panel;
  transition = Transition::Closing;
  closeCurtain();
}

static void updateTransition() {
  if (transition == Transition::None || isCurtainMoving()) return;

  if (transition == Transition::Closing) {
    lv_refr_now(NULL);   // rideau fermé à l'écran avant le chargement, qui bloque l'affichage
    comicPanel = nextComicPanel;
    comicLine = 0;
    showScreen(nextScreen);
    openCurtain();
    transition = Transition::Opening;
    return;
  }

  transition = Transition::None;
  if (screen == Screen::Comic) showComicLine(content, comicPanel, comicLine);
}

// ---- Start ------------------------------------------------------------------

// Relit le bouton et le tactile ; vrai au moment où Start vient d'être enfoncé.
static bool updateStart() {
  const bool wasHeld = startHeld;
  startHeld = controllerSample().button || lv_obj_has_state(touchTarget, LV_STATE_PRESSED);
  if (!startHeld) skipArmed = false;
  return startHeld && !wasHeld;
}

static void nextComicLine() {
  comicLine++;
  if (comicLine < comicLineCount(comicPanel)) {
    showComicLine(content, comicPanel, comicLine);
  } else if (comicPanel + 1 < COMIC_PANEL_COUNT) {
    goTo(Screen::Comic, comicPanel + 1);
  } else {
    goTo(Screen::ToBeContinued);
  }
}

static void updateComic(bool startPressed) {
  if (startPressed) {
    skipArmed = true;
    skipHoldStart = millis();
    nextComicLine();
  } else if (skipArmed && millis() - skipHoldStart >= SKIP_HOLD_MS) {
    skipArmed = false;
    goTo(Screen::ToBeContinued);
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
  while (readControllerSample()) startPressed |= updateStart();
  if (transition == Transition::None) updateScreen(startPressed);

  delay(1);
}
