#include "actors.h"

#include <stdio.h>
#include "character.h"
#include "hint.h"
#include "hud.h"
#include "trial.h"   // sprite()

static const uint32_t ACT_MS = 180;
static const uint32_t LAUGH_MS = 800;
static const uint32_t HURT_MS = 500;
static const int HOP_HEIGHT = 12;

static Character kevin;
static Character guardian;
static char kevinActing[24];
static char guardianLaughing[24];
static char guardianHurt[24];

// Compose le nom d'un sprite et le charge d'avance.
static void nameSprite(char (&name)[24], const char *format, const char *word) {
  snprintf(name, sizeof(name), format, word);
  sprite(name);
}

void createKevin(lv_obj_t *parent, const char *action, int x, int groundY) {
  char resting[24];
  nameSprite(resting, "act_%s_1", action);
  nameSprite(kevinActing, "act_%s_2", action);
  createCharacter(kevin, parent, resting, x, groundY);
}

void createGuardian(lv_obj_t *parent, const char *name, int x, int groundY) {
  nameSprite(guardianLaughing, "%s_laugh", name);
  nameSprite(guardianHurt, "%s_hurt", name);
  createCharacter(guardian, parent, name, x, groundY);
}

void updateActors(uint32_t now) {
  updateCharacter(kevin, now);
  updateCharacter(guardian, now);
  updateAvatars(now);
}

void kevinActs(uint32_t now) {
  noteGesture(now);
  pose(kevin, kevinActing, now + ACT_MS);
  lunge(kevin);
}

void guardianLaughs(uint32_t now) {
  pose(guardian, guardianLaughing, now + LAUGH_MS);
  hop(guardian, HOP_HEIGHT, 3);
  showKevinMissed();
}

void guardianSuffers(uint32_t now) {
  pose(guardian, guardianHurt, now + HURT_MS);
  shake(guardian);
  showKevinScored(now);
}
