// Images du jeu, produites par tools/make_image_pack.py et stockées en flash : fonds 800x480
// chargés un par un, et sprites (voir sprite() dans trial.h).
#pragma once

#include <lvgl.h>

// Donne accès au pack en flash et charge tous les sprites en PSRAM.
// À appeler une seule fois, avant initDisplay().
void openImagePack();

// Décompresse un fond du pack dans backgroundImage ; false s'il est absent ou abîmé.
bool loadImage(const char *name);

// Dernier fond chargé : un seul tampon, réutilisé à chaque chargement. Après loadImage(),
// rappeler lv_image_set_src() pour redessiner (le cache d'images de LVGL est désactivé).
extern lv_image_dsc_t backgroundImage;
