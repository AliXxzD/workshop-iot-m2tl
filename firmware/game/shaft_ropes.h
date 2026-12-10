// Les trois cordes d'un niveau vertical et leurs dangers : objets qui tombent, cordes qui cassent.
// Il reste toujours une corde sûre, que Kevin peut atteindre d'où qu'il soit.
#pragma once

#include <lvgl.h>
#include "shaft.h"

const int ROPE_COUNT = 3;
const int ROPE_X[ROPE_COUNT] = {250, 400, 550};   // milieu de chaque corde

const int KEVIN_Y = 330;   // milieu de Kevin, toujours à la même hauteur d'écran

void createRopes(lv_obj_t *parent, const ShaftTheme &theme);

// À appeler après createRopes() : les objets passent devant les cordes.
void createFallingObjects(lv_obj_t *parent);

// Début du jeu.
void startRopes(uint32_t now);

// Fait tomber les objets et lance les dangers, souvent sur la corde de Kevin.
void updateRopes(int kevinRope, uint32_t elapsedMs, uint32_t now);

// Vrai si la corde existe et n'a pas cassé.
bool canHold(int rope);

// Corde voisine où se rattraper quand celle-ci vient de casser.
int refugeFrom(int rope);

// Vrai si un objet touche Kevin, dont le milieu est en (x, y).
bool isHitByObject(float x, float y);
