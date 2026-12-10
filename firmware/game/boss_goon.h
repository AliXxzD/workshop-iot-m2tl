// Maître Goon pendant le combat final : sa démarche et ses poses. Règles : boss.cpp.
#pragma once

#include <lvgl.h>

inline constexpr int GOON_RANGE = 270;   // il va de -270 à 270 pixels du centre de l'écran

void createGoon(lv_obj_t *parent);

// Se pavane d'un bord à l'autre, en partant de la droite.
void startStrut(uint32_t crossingMs, uint32_t now);

// Va en x, puis attend en riant.
void sendGoonTo(int x);

// S'arrête le temps d'une pose ; rire et douleur changent aussi les visages du haut de l'écran.
void makeGoonLaugh(uint32_t now);
void hurtGoon(uint32_t now);
void makeGoonThrow(uint32_t now);
bool isGoonPosing(uint32_t now);

int goonX();

// Place qu'il aura à cet instant s'il continue à se pavaner.
int goonXAt(uint32_t time);

void updateGoon(uint32_t now);
