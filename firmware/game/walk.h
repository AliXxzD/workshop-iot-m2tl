// Marche de Kevin dans une scène du temple.
#pragma once

#include <lvgl.h>
#include "floors.h"

// Place Kevin à l'entrée de la scène, et le gardien s'il s'y trouve.
void showWalk(lv_obj_t *parent, const Scene &scene);

// Déplace Kevin selon le joystick ; vrai quand il atteint la sortie.
bool updateWalk(uint16_t joyX, uint32_t now);
