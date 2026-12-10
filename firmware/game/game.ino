// Vengeance of the Goon, sur Waveshare ESP32-S3-Touch-LCD-7-U (800x480).
//
// Core « esp32 by Espressif Systems » 3.x, LVGL 9.5.0 et le lv_conf.h du TP 2.
// Outils : ESP32S3 Dev Module, OPI PSRAM, Flash 16MB, QIO 80MHz,
// partition « 16M Flash (3MB APP/9.9MB FATFS) », USB CDC On Boot Disabled.
// Les images sont à flasher à part : voir tools/README.md.
// Sans contrôleur, jouer avec tools/keyboard_controller.html (Chrome).

#include <esp_heap_caps.h>
#include <lvgl.h>
#include "blow_calibration.h"
#include "comic.h"
#include "controller_input.h"
#include "curtain.h"
#include "dialogue.h"
#include "display.h"
#include "floors.h"
#include "hiccup.h"
#include "hud.h"
#include "image_pack.h"
#include "level_runner.h"
#include "level_select.h"
#include "sake.h"
#include "trial_runner.h"
#include "ui.h"
#include "walk.h"

// Intro : le chemin vers le temple. Walk : la salle d'un gardien.
enum class Screen { Home, LevelSelect, Comic, Intro, Level, Walk, Versus, Trial, Victory, Sake, GameOver, GoonKing, Error };
enum class Transition { None, Closing, Opening };

static const uint32_t SKIP_HOLD_MS = 1500;   // Start maintenu : passe la BD
static const uint32_t GAME_OVER_LOCK_MS = 500;   // Start ignoré au début de l'écran GAME OVER
static const uint32_t GO_HOME_HOLD_MS = 2000;    // Start maintenu sur cet écran : retour à l'accueil
static const int NO_CHECKPOINT = -1;

static const Line ENDING_LINE =
    dialogue(KEVIN, "Tu m'as fait sauter du temple. Moi, je fais sauter le bouchon.");

static Screen screen;
static int floorIndex = 0;  // étage, de 0 à FLOOR_COUNT - 1 ; FLOOR_COUNT pour le champagne
static int step = 0;        // case de la BD, scène du chemin ou épreuve de l'étage
static int lineIndex = 0;   // réplique affichée
static int checkpoint = NO_CHECKPOINT;   // étage du dernier gardien rencontré
static int lives = MAX_LIVES;
static bool drunk = false;  // Kevin a bu avant cet étage

static Transition transition;
static Screen nextScreen;
static int nextStep;
static uint32_t screenStart = 0;   // fin de l'ouverture du rideau

static lv_obj_t *background;    // image de fond
static lv_obj_t *content;       // éléments de l'écran en cours
static lv_obj_t *touchTarget;   // zone tactile qui vaut Start
static lv_obj_t *levelsButton;  // sur l'accueil

static bool startHeld = false;
static bool skipArmed = false;       // Start enfoncé pendant la BD et pas encore relâché
static bool gameOverArmed = false;   // de même sur l'écran GAME OVER
static uint32_t holdStart = 0;

static const Floor &currentFloor() { return FLOORS[floorIndex]; }
static bool isChampagne() { return floorIndex == FLOOR_COUNT; }
static const Trial &currentTrial() { return isChampagne() ? CHAMPAGNE_TRIAL : *currentFloor().trials[step]; }

// Gardien de l'épreuve en cours ; nullptr s'il ne s'est pas encore montré, ou au champagne.
static const char *trialGuardian() {
  if (isChampagne() || step < currentFloor().trialsBeforeVersus) return nullptr;
  return currentFloor().guardian;
}

static void startTrial() { showTrial(content, currentTrial(), lives, trialGuardian(), drunk); }

// ---- Écrans -----------------------------------------------------------------

static void liftButton(void *button, int32_t height) { lv_obj_set_style_translate_y((lv_obj_t *)button, -height, 0); }

static lv_obj_t *createStartButton() {
  lv_obj_t *button = createBox(content, 300, 396, 200, 60, COLOR_RED, 4);
  lv_obj_set_style_radius(button, 12, 0);
  lv_obj_add_flag(button, LV_OBJ_FLAG_CLICKABLE);
  createLabel(button, "START", FONT_BOLD, COLOR_WHITE);

  lv_anim_t anim;
  lv_anim_init(&anim);
  lv_anim_set_var(&anim, button);
  lv_anim_set_exec_cb(&anim, liftButton);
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

// Accès au choix du niveau, pour les tests.
static lv_obj_t *createLevelsButton() {
  lv_obj_t *button = createPanel(content, 662, 424, 128, 46);
  lv_obj_add_flag(button, LV_OBJ_FLAG_CLICKABLE);
  createLabel(button, "NIVEAUX", FONT_TEXT, COLOR_BLACK);
  return button;
}

static void showHome() {
  resetGame(0);
  checkpoint = NO_CHECKPOINT;
  forgetPlayer();
  createTitle(content, "VENGEANCE OF THE GOON");
  touchTarget = createStartButton();
  levelsButton = createLevelsButton();
}

static void showLevels() {
  showLevelSelect(content);
  touchTarget = background;   // insensible au toucher : ici, il faut viser un bouton
}

static void showGameOver() {
  gameOverArmed = false;
  createTitle(content, "GAME OVER");
  if (checkpoint == NO_CHECKPOINT) {
    createStartHint(content, 436);
    return;
  }
  lv_obj_t *panel = createPanel(content, 235, 376, 330, 88);
  lv_obj_align(createLabel(panel, "Start : CONTINUER", FONT_BOLD, COLOR_RED), LV_ALIGN_TOP_MID, 0, 10);
  lv_obj_align(createLabel(panel, "2 secondes : accueil", FONT_TEXT, COLOR_BLACK), LV_ALIGN_BOTTOM_MID, 0, -10);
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
    case Screen::LevelSelect: return nullptr;
    case Screen::Comic:    return comicImage(step);
    case Screen::Intro:    return INTRO_SCENES[step].image;
    case Screen::Level:    return currentFloor().level->background;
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
  if (screen == Screen::LevelSelect) showLevels();
  if (screen == Screen::Intro) showWalk(content, INTRO_SCENES[step], drunk);
  if (screen == Screen::Level) showLevel(content, *currentFloor().level, lives, drunk);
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
  checkpoint = shortcut.kind == 'k' ? NO_CHECKPOINT : floorIndex;
  if (shortcut.kind == 'k') goTo(shortcut.number == 0 ? Screen::Intro : Screen::Level);
  else if (shortcut.kind == 't' || isChampagne()) goTo(Screen::Trial, shortcut.trial);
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

static void updateHome(bool startPressed) {
  if (lv_obj_has_state(levelsButton, LV_STATE_PRESSED)) goTo(Screen::LevelSelect);
  else if (startPressed) goTo(Screen::Comic);
}

static void updateLevelSelectScreen(bool startPressed) {
  const Shortcut *choice = updateLevelSelect(controllerSample(), startPressed);
  if (!choice) return;
  if (choice->kind) jumpTo(*choice);
  else goTo(Screen::Home);
}

static void nextComicLine() {
  lineIndex++;
  if (lineIndex < comicLineCount(step)) showCurrentLine();
  else if (step + 1 < COMIC_PANEL_COUNT) goTo(Screen::Comic, step + 1);
  else goTo(Screen::Intro);
}

static void updateComic(bool startPressed) {
  if (startPressed) {
    skipArmed = true;
    holdStart = millis();
    nextComicLine();
  } else if (skipArmed && millis() - holdStart >= SKIP_HOLD_MS) {
    skipArmed = false;
    goTo(Screen::Intro);
  }
}

// Vrai quand Kevin a atteint la sortie de la scène.
static bool hasWalkedOut() {
  const uint32_t now = millis();
  return updateWalk(feltInLevel(controllerSample(), now).joy_x, now);
}

static void updateIntro() {
  if (!hasWalkedOut()) return;
  if (step + 1 < INTRO_SCENE_COUNT) goTo(Screen::Intro, step + 1);
  else goTo(Screen::Level);
}

// Retire une vie ; faux s'il n'en reste plus, la partie est alors finie.
static bool loseLife() {
  lives--;
  if (lives > 0) return true;
  goTo(Screen::GameOver);
  return false;
}

// Kevin entre dans la salle du gardien : c'est de là qu'il reprendra s'il perd.
static void enterGuardianRoom() {
  checkpoint = floorIndex;
  goTo(Screen::Walk);
}

// Start appuyé puis relâché : Kevin reprend devant le dernier gardien rencontré. Maintenu, ou sans
// gardien rencontré : retour à l'accueil.
static void updateGameOver(bool startPressed) {
  if (startPressed && millis() - screenStart >= GAME_OVER_LOCK_MS) {
    gameOverArmed = true;
    holdStart = millis();
  }
  if (!gameOverArmed) return;
  if (checkpoint == NO_CHECKPOINT || millis() - holdStart >= GO_HOME_HOLD_MS) {
    goTo(Screen::Home);
  } else if (!startHeld) {
    resetGame(checkpoint);
    goTo(Screen::Walk);
  }
}

static void updateLevelScreen() {
  switch (updateLevel(lives, millis())) {
    case LevelEvent::Hit:  loseLife(); break;
    case LevelEvent::Done: enterGuardianRoom(); break;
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
  goTo(isChampagne() ? Screen::Trial : Screen::Level);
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
      updateHome(startPressed);
      break;
    case Screen::LevelSelect:
      updateLevelSelectScreen(startPressed);
      break;
    case Screen::Comic:
      updateComic(startPressed);
      break;
    case Screen::Intro:
      updateIntro();
      break;
    case Screen::Level:
      updateLevelScreen();
      break;
    case Screen::Walk:
      if (hasWalkedOut()) meetGuardian();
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
      updateGameOver(startPressed);
      break;
    case Screen::GoonKing:
      if (startPressed) goTo(Screen::Home);
      break;
    case Screen::Error:
      break;
  }
}

// ---- Manette ----------------------------------------------------------------

// Vrai quand le joueur a la main : ni rideau, ni consigne.
static bool isPlaying() {
  if (transition != Transition::None) return false;
  return screen == Screen::Level || screen == Screen::Walk || (screen == Screen::Trial && isTrialPlaying());
}

// Transmet un échantillon de la manette à l'écran en cours.
static void feedScreen(const gestures::ControllerSample &sample, uint32_t now) {
  if (screen == Screen::Trial) feedTrial(feltInTrial(sample, now), now);
  if (screen == Screen::Level) feedLevel(feltInLevel(sample, now), now);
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
    feedScreen(controllerSample(), millis());
  }
  updateHiccup(drunk && isPlaying(), millis());
  const Shortcut shortcut = takeShortcut();
  if (shortcut.kind) jumpTo(shortcut);
  if (transition == Transition::None) updateScreen(startPressed);

  delay(1);
}
