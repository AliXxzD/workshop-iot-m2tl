// Kevin pendant le combat final : déplacement, viseur et fusée. Règles : boss.cpp.
#pragma once

#include <lvgl.h>

inline constexpr int HIT_RANGE = 70;            // une fusée touche à moins de 70 px de Goon
inline constexpr uint32_t ROCKET_MS = 400;      // vol d'une fusée

// Pixels, horizontalement.
inline constexpr int ROCKET_DX = 75;            // la fusée part de la main tendue de Kevin
inline constexpr int KEVIN_LEFT_X = -290;       // bord gauche, depuis le centre de l'écran

void createBossKevin(lv_obj_t *parent);

// Kevin revient au milieu, puis le joueur le déplace ; le viseur le suit, une fusée est prête.
void startKevinRound(uint32_t now);
// Kevin va en x et y reste, sans viseur ni fusée.
void sendKevinTo(int x);

void steerKevin(int joyX);            // écart du joystick au centre
void stunKevin(uint32_t now);
void updateBossKevin(uint32_t now);

// Position du milieu, en pixels depuis le centre de l'écran.
int kevinX();
int aimX();
int rocketX();
void showAim(bool aligned);

// Le joueur lance la fusée ; faux si elle n'est pas prête.
bool launchRocket(uint32_t now);
bool isRocketReady(uint32_t now);
// Lance une fusée dans tous les cas.
void fireRocket(uint32_t now);
bool isRocketFlying();
// Vrai une seule fois, quand la fusée arrive à la hauteur de Goon.
bool hasRocketLanded(uint32_t now);
