// Parcours de Kevin, de la cour du temple jusqu'au charpentier. Scènes numérotées à partir de 0.
#pragma once

#include <lvgl.h>

const int WALK_SCENE_COUNT = 4;

// Nom de l'image de la scène dans le pack.
const char *walkImage(int scene);

// Place Kevin à l'entrée de la scène.
void showWalk(lv_obj_t *parent, int scene);

// Déplace Kevin selon le joystick ; vrai quand il atteint la sortie.
bool updateWalk(uint16_t joyX, uint32_t now);
