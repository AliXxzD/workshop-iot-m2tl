// Défis imposés par Maître Goon entre deux manches de fusées. Règles du combat : boss.cpp.
#pragma once

#include "gestures.h"

enum class Challenge { Polish, Sweep, Bouquet };
enum class ChallengeStatus { Running, Won, Lost };

// Affiche la consigne et la jauge vide.
void announceChallenge(Challenge challenge);
// Pendant la lecture de la consigne : mesure la gravité sur la manette au repos.
void calibrateChallenge(const gestures::ControllerSample &sample, uint32_t now);

void startChallenge(uint32_t now);
void feedChallenge(const gestures::ControllerSample &sample, uint32_t now);
ChallengeStatus updateChallenge(uint32_t now);
