// Hoquet de Kevin ivre : par moments, il ne maîtrise plus ses gestes.
#pragma once

#include "gestures.h"

// À appeler à chaque tour de loop(). isAtRisk : Kevin est ivre et le joueur a la main.
void updateHiccup(bool isAtRisk, uint32_t now);

// Échantillon de la manette tel que Kevin le ressent. Pendant un hoquet :
// - dans un niveau, le joystick est inversé ; le tapis, lui, inverse l'inclinaison ;
gestures::ControllerSample feltInLevel(gestures::ControllerSample sample, uint32_t now);
bool isHiccupingInLevel(uint32_t now);
// - dans une épreuve, aucun geste ne compte.
gestures::ControllerSample feltInTrial(gestures::ControllerSample sample, uint32_t now);
