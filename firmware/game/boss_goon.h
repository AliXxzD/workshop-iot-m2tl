// Maître Goon pendant le combat final : sa démarche et ses poses. Règles : boss.cpp.
#pragma once

#include <lvgl.h>

// Pixels depuis le centre de l'écran.
inline constexpr int GOON_RANGE = 270;      // il va de -270 à 270
inline constexpr int ATTACK_GOON_X = 160;   // sa place pendant ses coups spéciaux

enum class GoonPose { Step1, Step2, Laugh, Hurt, Throw, Shield, Beard };

void createGoon(lv_obj_t *parent);

// Se pavane d'un bord à l'autre, en partant de la droite.
void startStrut(uint32_t crossingMs, uint32_t now);

// Va en x, puis y reste dans cette pose.
void sendGoonTo(int x, GoonPose waitingPose);
bool hasGoonArrived();

// S'arrête le temps d'une pose ; rire et douleur changent aussi les visages du haut de l'écran.
void makeGoonLaugh(uint32_t now);
void hurtGoon(uint32_t now);
void makeGoonThrow(uint32_t now);
bool isGoonPosing(uint32_t now);

int goonX();

// Place qu'il aura à cet instant s'il continue à se pavaner.
int goonXAt(uint32_t time);

void updateGoon(uint32_t now);
