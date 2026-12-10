#include "sake.h"

#include "dialogue.h"
#include "gestures.h"
#include "trial.h"
#include "ui.h"

static const int JOY_DEADZONE = 800;
static const int CHOICE_Y = 300;
static const int CHOICE_W = 248;
static const int CHOICE_H = 120;
static const uint32_t COLOR_GREY = 0x8A8A8A;

struct Choice {
  lv_obj_t *box;
  lv_obj_t *title;
  lv_obj_t *detail;
};

static Choice drink;
static Choice sober;
static bool canDrink;
static bool isDrinkSelected;

static Choice createChoice(lv_obj_t *parent, int x, const char *title, const char *detail) {
  Choice choice;
  choice.box = createBox(parent, x, CHOICE_Y, CHOICE_W, CHOICE_H, COLOR_CREAM, 4);
  choice.title = createLabel(choice.box, title, FONT_BOLD, COLOR_RED);
  lv_obj_align(choice.title, LV_ALIGN_TOP_MID, 0, 14);
  choice.detail = createLabel(choice.box, detail, FONT_TEXT, COLOR_BLACK);
  lv_obj_align(choice.detail, LV_ALIGN_TOP_MID, 0, 54);
  return choice;
}

// Le choix sélectionné est jaune.
static void select(bool selectDrink) {
  isDrinkSelected = selectDrink;
  lv_obj_set_style_bg_color(drink.box, lv_color_hex(selectDrink ? COLOR_YELLOW : COLOR_CREAM), 0);
  lv_obj_set_style_bg_color(sober.box, lv_color_hex(selectDrink ? COLOR_CREAM : COLOR_YELLOW), 0);
}

static void showLives(lv_obj_t *parent, int lives) {
  lv_obj_t *label = createLabel(createBox(parent, 640, 92, 148, 40, COLOR_CREAM, 3), "", FONT_TEXT, COLOR_BLACK);
  lv_label_set_text_fmt(label, "Vies : %d", lives);
}

void showSake(lv_obj_t *parent, int lives, int maxLives) {
  canDrink = lives < maxLives;
  showLine(parent, dialogue(KEVIN, "Une gorgée de saké ?"));
  showLives(parent, lives);
  createSprite(parent, "sake_pour", 400, 100);
  drink = createChoice(parent, 284, "BOIRE", canDrink ? "+1 vie, mais Kevin\nsera ivre" : "Vies déjà pleines");
  sober = createChoice(parent, 540, "RESTER SOBRE", "et marcher droit");
  if (!canDrink) lv_obj_set_style_text_color(drink.title, lv_color_hex(COLOR_GREY), 0);
  select(false);
}

static void refuseDrink() { lv_label_set_text(drink.detail, "Plein. Même Kevin\na une limite !"); }

SakeChoice updateSake(uint16_t joyX, bool startPressed) {
  const int offset = gestures::joyOffset(joyX);
  if (offset < -JOY_DEADZONE && !isDrinkSelected) select(true);
  if (offset > JOY_DEADZONE && isDrinkSelected) select(false);

  if (!startPressed) return SakeChoice::None;
  if (!isDrinkSelected) return SakeChoice::StaySober;
  if (canDrink) return SakeChoice::Drink;
  refuseDrink();
  return SakeChoice::None;
}
