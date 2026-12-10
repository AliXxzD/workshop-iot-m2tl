// Images du jeu, produites par tools/make_image_pack.py et stockées en flash : fonds 800x480
// et sprites, chargés écran par écran (voir sprite() dans trial.h).
#pragma once

#include <lvgl.h>

// Donne accès au pack en flash. À appeler une seule fois, avant initDisplay().
void openImagePack();

// Libère les sprites de l'écran précédent : plus aucun objet LVGL ne doit s'en servir.
void freeSprites();

// Décompresse un fond du pack dans backgroundImage ; false s'il est absent ou abîmé.
bool loadImage(const char *name);

// Dernier fond chargé : un seul tampon, réutilisé à chaque chargement. Après loadImage(),
// rappeler lv_image_set_src() pour redessiner (le cache d'images de LVGL est désactivé).
extern lv_image_dsc_t backgroundImage;
