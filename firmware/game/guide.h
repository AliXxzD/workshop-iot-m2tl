// Fiche « Comment jouer », affichée avant chaque niveau et chaque épreuve, jusqu'à Start.
#pragma once

#include <lvgl.h>
#include "hint.h"

// goal : ce qu'il faut réussir ; gesture : quoi faire avec la banane, et hint son dessin ;
// warning : ce qui fait perdre.
void showGuide(lv_obj_t *parent, const char *goal, const char *gesture, Hint hint, const char *warning);
