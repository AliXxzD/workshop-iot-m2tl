#include "hud.h"

#include <stdio.h>
#include "character.h"
#include "pause.h"
#include "trial.h"   // sprite(), createSprite()
#include "ui.h"

static const int HEART_STEP = 32;      // pixels d'un cœur au suivant
static const int AVATAR_X = 45;        // milieu du médaillon de Kevin ; celui du gardien est en face
static const int AVATAR_BOTTOM = 84;
static const uint32_t EXPRESSION_MS = 800;
static const int HOP_HEIGHT = 8;
static const uint32_t MESSAGE_MS = 1000;

// ---- Cœurs -------------------------------------------------------------------

lv_obj_t *createHearts(lv_obj_t *parent, int x, int y, int lives) {
  lv_obj_t *hearts = createLayer(parent);
  lv_obj_set_pos(hearts, x, y);
  lv_obj_set_size(hearts, MAX_LIVES * HEART_STEP, HEART_STEP);
  preloadSprites({"heart_full", "heart_half", "heart_empty"});
  for (int i = 0; i < MAX_LIVES; i++) createSprite(hearts, "heart_full", i * HEART_STEP, 0);
  showHearts(hearts, lives, false);
  return hearts;
}

void showHearts(lv_obj_t *hearts, int lives, bool lastIsHalf) {
  for (int i = 0; i < MAX_LIVES; i++) {
    const char *name = i >= lives ? "heart_empty" : lastIsHalf && i == lives - 1 ? "heart_half" : "heart_full";
    lv_image_set_src(lv_obj_get_child(hearts, i), sprite(name));
  }
}

// ---- Petits mots -------------------------------------------------------------

static lv_obj_t *messageBox;
static lv_obj_t *messageLabel;
static uint32_t messageStart;

void createMessage(lv_obj_t *parent) {
  messageBox = createPanel(parent, 0, 0, LV_SIZE_CONTENT, 60);
  lv_obj_set_style_pad_hor(messageBox, 24, 0);
  lv_obj_align(messageBox, LV_ALIGN_TOP_MID, 0, 70);
  messageLabel = createLabel(messageBox, "", FONT_BOLD, COLOR_BLACK);
  hideMessage();
}

void showTrialMessage(const char *text, uint32_t color) {
  lv_label_set_text(messageLabel, text);
  lv_obj_set_style_text_color(messageLabel, lv_color_hex(color), 0);
  setVisible(messageBox, true);
  dropIn(messageBox, 40);
  messageStart = gameTime();
}

void updateMessage(uint32_t now) {
  if (now - messageStart >= MESSAGE_MS) hideMessage();
}

void hideMessage() { setVisible(messageBox, false); }

// ---- Médaillons --------------------------------------------------------------

static Character kevin;
static Character guardian;
static char guardianHurt[24];

static void createKevinAvatar(lv_obj_t *parent, bool isDrunk) {
  sprite("kevin_face_glad");
  createCharacter(kevin, parent, isDrunk ? "kevin_face_drunk" : "kevin_face", AVATAR_X, AVATAR_BOTTOM);
}

static void createGuardianAvatar(lv_obj_t *parent, const char *name) {
  char calm[24];
  snprintf(calm, sizeof(calm), "%s_face", name);
  snprintf(guardianHurt, sizeof(guardianHurt), "%s_face_hurt", name);
  sprite(guardianHurt);
  createCharacter(guardian, parent, calm, 800 - AVATAR_X, AVATAR_BOTTOM);
}

void createAvatars(lv_obj_t *parent, const char *guardianName, bool isDrunk) {
  createKevinAvatar(parent, isDrunk);
  if (guardianName) createGuardianAvatar(parent, guardianName);
}

void updateAvatars(uint32_t now) {
  updateCharacter(kevin, now);
  updateCharacter(guardian, now);
}

void showKevinScored(uint32_t now) {
  pose(kevin, "kevin_face_glad", now + EXPRESSION_MS);
  hop(kevin, HOP_HEIGHT, 1);
  pose(guardian, guardianHurt, now + EXPRESSION_MS);
  shake(guardian);
}

void showKevinHiccup() { hop(kevin, 2 * HOP_HEIGHT, 2); }

void showKevinMissed() {
  shake(kevin);
  hop(guardian, HOP_HEIGHT, 3);
}
