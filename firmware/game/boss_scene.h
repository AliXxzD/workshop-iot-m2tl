// Décor du combat final : barre de vie, défis, feux d'artifice. Règles : boss.cpp.
#pragma once

#include <lvgl.h>

// Barre de vie et objets des défis, derrière les personnages.
void createChallenge(lv_obj_t *parent);
// Explosions et consigne du défi, devant les personnages.
void createForeground(lv_obj_t *parent);

// Défi : consigne, jauge, et l'objet prop (nullptr = aucun).
void showChallenge(const char *prop, const char *order);
void hideOrder();
void hideChallenge();
void setProp(const char *name);
void shiftProp(int dx, int dy);

// Jauges, qui glissent vers leur valeur.
void showBossLife(int hp, int maxHp);
void showChallengeGauge(int value, int goal);

// Feux d'artifice ; x et y partent du centre de l'écran.
void explodeAt(int x, int y, uint32_t now);
void explodeAround(int shot, uint32_t now);   // à un endroit différent à chaque tir
void burstAt(int x, int y, uint32_t now);     // étincelles seules
void updateFireworks(uint32_t now);

// ---- Briques -----------------------------------------------------------------

// Sprite placé par son milieu, à partir du centre de l'écran.
lv_obj_t *createCentered(lv_obj_t *parent, const char *name, int x, int y);

// Rond de couleur, placé de la même façon.
lv_obj_t *createDot(lv_obj_t *parent, int diameter, uint32_t color);

// Hauteur d'un rebond qui se répète, pour une démarche.
int hopHeight(int height, uint32_t periodMs, uint32_t now);
