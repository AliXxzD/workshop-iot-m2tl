// Kevin pendant le combat final : déplacement, viseur et fusée. Règles : boss.cpp.
#pragma once

#include <lvgl.h>

inline constexpr int HIT_RANGE = 70;            // une fusée touche à moins de 70 px de Goon
inline constexpr uint32_t ROCKET_MS = 400;      // vol d'une fusée

void createBossKevin(lv_obj_t *parent);

// Kevin revient au milieu, puis le joueur le déplace ; le viseur le suit, une fusée est prête.
void startKevinRound(uint32_t now);
// Kevin va attendre à gauche, sans viseur ni fusée.
void parkKevin();

void steerKevin(int joyX);            // écart du joystick au centre
void stunKevin(uint32_t now);
void updateBossKevin(uint32_t now);

// Position du milieu, en pixels depuis le centre de l'écran.
int kevinX();
int aimX();
int rocketX();
void showAim(bool aligned);

// Lance la fusée ; faux si elle n'est pas prête.
bool launchRocket(uint32_t now);
bool isRocketReady(uint32_t now);
bool isRocketFlying();
// Vrai une seule fois, quand la fusée arrive à la hauteur de Goon.
bool hasRocketLanded(uint32_t now);
