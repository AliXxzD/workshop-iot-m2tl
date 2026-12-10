// Bombe lancée par Maître Goon sur Kevin ; une marque au sol annonce où elle tombe.
#pragma once

#include <lvgl.h>

void createBomb(lv_obj_t *parent);

// Positions en pixels depuis le centre de l'écran.
void throwBomb(int throwerX, int targetX, uint32_t now);
bool isBombFlying();
int bombTarget();
void removeBomb();

// Déplace la bombe ; vrai une seule fois, quand elle touche le sol.
bool updateBomb(uint32_t now);
