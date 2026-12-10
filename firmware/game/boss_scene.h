// Dessin du combat final : Maître Goon, fusées, barre de vie, objets des défis. Règles : boss.cpp.
#pragma once

#include <lvgl.h>

// Écarts horizontaux au centre de l'écran, en pixels.
inline constexpr int GOON_RANGE = 270;   // Goon va de -270 à 270
inline constexpr int HIT_RANGE = 70;     // une fusée touche si Goon est à moins de 70 px du centre

void createBossScene(lv_obj_t *parent);

// Manche de fusées : viseur, sans objet de défi.
void showRocketScene();
// Défi : consigne, jauge, et l'objet prop (nullptr = aucun). Goon attend à gauche.
void showChallengeScene(const char *prop, const char *order);
// Bouquet final : Goon au centre, sans consigne.
void showBouquetScene();

void showBossLife(int hp, int maxHp);
void showChallengeGauge(int value, int goal);

void placeGoon(int x);
void hopGoon(bool up);
void showAim(bool aligned);

void showRocket(bool visible);
void placeRocket(int flightPct);   // 0 = prête à partir, 100 = arrivée sur Goon

void setProp(const char *name);
void shiftProp(int dx, int dy);

void explodeOnGoon(uint32_t now);
void explodeAround(int shot, uint32_t now);   // à un endroit différent à chaque tir
void updateFireworks(uint32_t now);
