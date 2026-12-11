#include "sake.h"

#include "dialogue.h"
#include "gestures.h"
#include "hud.h"
#include "trial.h"
#include "ui.h"

static const int JOY_DEADZONE = 800;
static const int CHOICE_Y = 198;
static const int CHOICE_H = 268;
static const int DRINK_X = 284;
static const int DRINK_W = 310;
static const int SOBER_X = 604;
static const int SOBER_W = 184;
static const int TEXT_MARGIN = 13;
static const uint32_t COLOR_GREY = 0x8A8A8A;

static const char *const DRINK_TEXT =
    "+1 cœur, MAIS Kevin a le hoquet pendant tout le prochain étage :\n"
    "- commandes inversées dans les niveaux\n"
    "- gestes bloqués dans les épreuves";

struct Choice {
  lv_obj_t *box;
  lv_obj_t *title;
  lv_obj_t *detail;
};

static Choice drink;
static Choice sober;
static bool canDrink;
static bool isDrinkSelected;

static Choice createChoice(lv_obj_t *parent, int x, int width, const char *title, const char *detail) {
  Choice choice;
  choice.box = createComicBox(parent, x, CHOICE_Y, width, CHOICE_H, COLOR_CREAM, 18);
  choice.title = createLabel(choice.box, title, FONT_BOLD, COLOR_RED);
  lv_obj_align(choice.title, LV_ALIGN_TOP_MID, 0, 14);
  choice.detail = createLabel(choice.box, detail, FONT_TEXT, COLOR_BLACK);
  lv_obj_set_width(choice.detail, width - 2 * TEXT_MARGIN);
  lv_obj_align(choice.detail, LV_ALIGN_TOP_MID, 0, 54);
  return choice;
}

// Le choix sélectionné est jaune.
static void select(bool selectDrink) {
  isDrinkSelected = selectDrink;
  lv_obj_set_style_bg_color(drink.box, lv_color_hex(selectDrink ? COLOR_YELLOW : COLOR_CREAM), 0);
  lv_obj_set_style_bg_color(sober.box, lv_color_hex(selectDrink ? COLOR_CREAM : COLOR_YELLOW), 0);
}

void showSake(lv_obj_t *parent, int lives) {
  canDrink = lives < MAX_LIVES;
  showLine(parent, dialogue(KEVIN, "Une gorgée de saké ?"));
  createHearts(parent, 490, 152, lives);
  drink = createChoice(parent, DRINK_X, DRINK_W, "BOIRE", canDrink ? DRINK_TEXT : "Tes cœurs sont\ndéjà pleins.");
  sober = createChoice(parent, SOBER_X, SOBER_W, "RESTER SOBRE", "Pas de cœur,\npas de hoquet.");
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
