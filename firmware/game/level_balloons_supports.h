// Appuis du niveau des ballons : deux estrades, et entre elles des ballons qui éclatent sous le poids
// de Kevin puis repoussent. Déplacements de Kevin et chocs : level_balloons.cpp.
#pragma once

#include <lvgl.h>

// Appuis numérotés de gauche à droite.
inline constexpr int SUPPORT_COUNT = 8;
inline constexpr int START_SUPPORT = 0;
inline constexpr int CHECKPOINT_SUPPORT = 3;   // ballon doré : n'éclate pas
inline constexpr int GOAL_SUPPORT = SUPPORT_COUNT - 1;

// Le spectacle a deux actes : mêmes estrades, ballons placés autrement.
inline constexpr int ACT_COUNT = 2;

// Crée les appuis, disposés pour le premier acte.
void createSupports(lv_obj_t *parent, uint32_t now);
void showAct(int act);

// Fait repousser tous les ballons éclatés.
void restoreBalloons();

// Milieu d'un appui, et hauteur actuelle des pieds de Kevin posé dessus.
int supportX(int index);
float supportTop(int index, uint32_t now);

// Vrai si Kevin, de milieu x, peut se tenir sur cet appui.
bool canStandOn(int index, float x);

// Anime les ballons. loaded : appui sous Kevin depuis landTime, ou -1. Vrai s'il vient d'éclater.
bool updateSupports(int loaded, uint32_t landTime, uint32_t elapsed, uint32_t now);
