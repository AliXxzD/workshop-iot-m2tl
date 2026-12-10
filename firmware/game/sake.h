// Gorgée de saké proposée à Kevin après un gardien : une vie contre un étage ivre.
#pragma once

#include <lvgl.h>

enum class SakeChoice { None, Drink, StaySober };

void showSake(lv_obj_t *parent, int lives, int maxLives);

// Choix au joystick, validé par Start ; None tant que le joueur n'a pas décidé.
SakeChoice updateSake(uint16_t joyX, bool startPressed);
