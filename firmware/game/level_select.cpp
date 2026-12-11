#include "level_select.h"

#include <stdlib.h>
#include "ui.h"

// Une colonne par étage : son niveau d'action, puis ses épreuves.
struct Choice {
  const char *label;
  int column, row;
  Shortcut shortcut;
};

static const Choice CHOICES[] = {
  {"1\nKong", 0, 0, {'k', 1}},      {"2\nCheminée", 1, 0, {'k', 2}}, {"3\nBallons", 2, 0, {'k', 3}},
  {"4\nMouton", 3, 0, {'k', 4}},    {"5\nTapis", 4, 0, {'k', 5}},    {"6\nTour", 5, 0, {'k', 6}},
  {"1\nClous", 0, 1, {'t', 1}},     {"2\nRamoneur", 1, 1, {'t', 2}}, {"3\nGonfler", 2, 1, {'t', 3}},
  {"4\nVache", 3, 1, {'t', 4}},     {"5\nLampe", 4, 1, {'t', 5, 0}}, {"6\nGoon", 5, 1, {'t', 6}},
  {"RETOUR", 0, 2, {'\0', 0}},      {"Début", 1, 2, {'k', 0}},       {"5\nFleur", 4, 2, {'t', 5, 1}},
  {"Fin", 5, 2, {'t', 7}},
};
static const int CHOICE_COUNT = sizeof(CHOICES) / sizeof(CHOICES[0]);
static const int NONE = -1;

// ---- Placement (pixels) ------------------------------------------------------
static const int LEFT = 16;
static const int TOP = 84;
static const int COLUMN_STEP = 130;
static const int ROW_STEP = 130;
static const int BUTTON_W = 118;
static const int BUTTON_H = 118;

static const int JOY_PUSHED = 1200;     // écart au centre : joystick poussé, puis relâché
static const int JOY_RELEASED = 700;

static lv_obj_t *buttons[CHOICE_COUNT];
static int selected;
static bool isJoystickFree;   // revenu au centre depuis le dernier déplacement
static bool isTouchFree;      // le doigt qui a ouvert cet écran s'est levé

static void select(int index) {
  lv_obj_set_style_bg_color(buttons[selected], lv_color_hex(COLOR_CREAM), 0);
  lv_obj_set_style_bg_color(buttons[index], lv_color_hex(COLOR_YELLOW), 0);
  selected = index;
}

void showLevelSelect(lv_obj_t *parent) {
  lv_obj_align(createLabel(parent, "NIVEAUX", FONT_TITLE, COLOR_WHITE), LV_ALIGN_TOP_MID, 0, 16);
  for (int i = 0; i < CHOICE_COUNT; i++) {
    const Choice &choice = CHOICES[i];
    buttons[i] = createPanel(parent, LEFT + choice.column * COLUMN_STEP, TOP + choice.row * ROW_STEP, BUTTON_W, BUTTON_H);
    lv_obj_add_flag(buttons[i], LV_OBJ_FLAG_CLICKABLE);
    createLabel(buttons[i], choice.label, FONT_TEXT, COLOR_BLACK);
  }
  selected = 0;
  select(0);
  isJoystickFree = false;
  isTouchFree = false;
}

// Va au bouton le plus proche dans cette direction, s'il y en a un.
static void moveSelection(int dx, int dy) {
  int best = selected;
  int bestDistance = INT32_MAX;
  for (int i = 0; i < CHOICE_COUNT; i++) {
    const int right = CHOICES[i].column - CHOICES[selected].column;
    const int down = CHOICES[i].row - CHOICES[selected].row;
    const int ahead = right * dx + down * dy;
    const int aside = abs(right * dy) + abs(down * dx);
    if (ahead <= 0 || ahead + 10 * aside >= bestDistance) continue;
    best = i;
    bestDistance = ahead + 10 * aside;
  }
  select(best);
}

static void readJoystick(int right, int up) {
  if (abs(right) < JOY_RELEASED && abs(up) < JOY_RELEASED) isJoystickFree = true;
  if (!isJoystickFree || (abs(right) < JOY_PUSHED && abs(up) < JOY_PUSHED)) return;
  isJoystickFree = false;
  if (abs(right) > abs(up)) moveSelection(right > 0 ? 1 : -1, 0);
  else moveSelection(0, up > 0 ? -1 : 1);
}

static int touchedButton() {
  for (int i = 0; i < CHOICE_COUNT; i++) {
    if (lv_obj_has_state(buttons[i], LV_STATE_PRESSED)) return i;
  }
  return NONE;
}

const Shortcut *updateLevelSelect(const gestures::ControllerSample &sample, bool startPressed) {
  readJoystick(gestures::joyOffset(sample.joy_x), gestures::joyOffset(sample.joy_y));
  if (startPressed) return &CHOICES[selected].shortcut;
  const int touched = touchedButton();
  if (touched == NONE) isTouchFree = true;
  return touched != NONE && isTouchFree ? &CHOICES[touched].shortcut : nullptr;
}
