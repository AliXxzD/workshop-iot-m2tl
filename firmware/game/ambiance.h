// Décors animés des salles des gardiens : lanternes, flammes, vapeur...
#pragma once

#include <lvgl.h>

// Ajoute les animations du décor (rien si la scène n'en a pas). Les objets disparaissent avec parent.
void showAmbiance(lv_obj_t *parent, const char *sceneImage);
