// Habillage du combat final : jauges, consignes, feux d'artifice. Règles : boss.cpp.
#pragma once

#include <lvgl.h>
#include "hint.h"

// Barre de vie, derrière les personnages.
void createBossLife(lv_obj_t *parent);
// Explosions et consigne, devant les personnages.
void createForeground(lv_obj_t *parent);

// Consigne d'un coup spécial et geste à faire, avec sa jauge vide.
void showOrder(const char *order, Hint hint);
void hideOrder();

// Jauges, qui glissent vers leur valeur.
void showBossLife(int hp, int maxHp);
void showAttackGauge(int value, int goal);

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

// Animation d'une valeur ; elle s'arrête d'elle-même si l'objet est détruit.
void animate(lv_obj_t *obj, lv_anim_exec_xcb_t apply, int from, int to, uint32_t durationMs,
             lv_anim_path_cb_t path);

// Hauteur d'un rebond qui se répète, pour une démarche.
int hopHeight(int height, uint32_t periodMs, uint32_t now);
