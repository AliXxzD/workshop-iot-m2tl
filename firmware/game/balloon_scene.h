// Dessin de l'épreuve du clown : Kevin, le clown, le ballon et la jauge. Règles : balloon.cpp.
#pragma once

#include <lvgl.h>

// Zone verte de la jauge, en % de pression.
inline constexpr int GREEN_LOW = 72;
inline constexpr int GREEN_HIGH = 84;

void createBalloonScene(lv_obj_t *parent);

// Règle la jauge et la grosseur du ballon, de 0 à 100.
void showPressure(float pressure);
// Place le ballon à sa hauteur, en le faisant trembler de shake pixels.
void placeBalloon(float pressure, int shake, uint32_t now);
// Bouffées d'air, de la bouche de Kevin au ballon.
void drawBreath(bool isVisible, uint32_t now);

void showFreshBalloon();
void showPoppedBalloon();
void showBalloonSword();
// Postillons du clown.
void showSneeze();
