// Choix du niveau, pour tester sans tout refaire : une grille de boutons, au toucher ou au joystick.
#pragma once

#include <lvgl.h>
#include "controller_input.h"

void showLevelSelect(lv_obj_t *parent);

// Déplace la sélection au joystick. Rend le raccourci choisi, au toucher ou par Start ; nullptr tant
// qu'il n'y en a pas. Son kind vaut '\0' pour revenir à l'accueil.
const Shortcut *updateLevelSelect(const gestures::ControllerSample &sample, bool startPressed);
