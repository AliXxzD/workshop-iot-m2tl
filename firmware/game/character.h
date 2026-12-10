// Personnage dessiné par un sprite, qui change de pose un instant puis revient au repos.
#pragma once

#include <lvgl.h>

struct Character {
  lv_obj_t *image = nullptr;   // nullptr tant qu'il n'est pas à l'écran
  int x = 0;                   // milieu
  int bottom = 0;              // bas
  char restSprite[24] = "";
  bool isPosing = false;
  uint32_t poseEnd = 0;
};

// Ajoute le personnage, au repos. Il s'oublie tout seul quand son écran est vidé ; les fonctions
// suivantes sont alors sans effet.
void createCharacter(Character &character, lv_obj_t *parent, const char *restSprite, int x, int bottom);

// Prend une pose jusqu'à l'heure donnée.
void pose(Character &character, const char *spriteName, uint32_t until);

// À appeler à chaque tour : remet au repos à la fin de la pose.
void updateCharacter(Character &character, uint32_t now);

// Petits sauts ; petit tremblement ; élan vers l'avant.
void hop(Character &character, int height, int count);
void shake(Character &character);
void lunge(Character &character);
