// Grandes images 800x480 du jeu, produites par tools/make_image_pack.py et stockées en flash.
#pragma once

#include <lvgl.h>

// Donne accès au pack en flash. À appeler une seule fois, avant initDisplay().
void openImagePack();

// Décompresse une image du pack dans backgroundImage ; false si elle est absente ou abîmée.
bool loadImage(const char *name);

// Dernière image chargée : un seul tampon, réutilisé à chaque chargement. Après loadImage(),
// rappeler lv_image_set_src() pour redessiner (le cache d'images de LVGL est désactivé).
extern lv_image_dsc_t backgroundImage;
