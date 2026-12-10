#include "hud.h"

#include <stdio.h>
#include "character.h"
#include "trial.h"   // sprite(), createSprite()
#include "ui.h"

static const int HEART_STEP = 32;      // pixels d'un cœur au suivant
static const int AVATAR_X = 45;        // milieu du médaillon de Kevin ; celui du gardien est en face
static const int AVATAR_BOTTOM = 84;
static const uint32_t EXPRESSION_MS = 800;
static const int HOP_HEIGHT = 8;

// ---- Cœurs -------------------------------------------------------------------

lv_obj_t *createHearts(lv_obj_t *parent, int x, int y, int lives) {
  lv_obj_t *hearts = createLayer(parent);
  lv_obj_set_pos(hearts, x, y);
  lv_obj_set_size(hearts, MAX_LIVES * HEART_STEP, HEART_STEP);
  preloadSprites({"heart_full", "heart_empty"});
  for (int i = 0; i < MAX_LIVES; i++) createSprite(hearts, "heart_full", i * HEART_STEP, 0);
  showHearts(hearts, lives);
  return hearts;
}

void showHearts(lv_obj_t *hearts, int lives) {
  for (int i = 0; i < MAX_LIVES; i++) {
    lv_image_set_src(lv_obj_get_child(hearts, i), sprite(i < lives ? "heart_full" : "heart_empty"));
  }
}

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

void showKevinMissed() {
  shake(kevin);
  hop(guardian, HOP_HEIGHT, 3);
}
