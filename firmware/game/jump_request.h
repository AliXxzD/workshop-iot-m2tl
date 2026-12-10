// Saut demandé par le bouton ou par un coup sec, commun aux niveaux d'action.
#pragma once

#include "gestures.h"

// Au début d'un niveau : un bouton déjà tenu n'est pas un saut.
void resetJumpRequest();

// À appeler pour chaque échantillon de la manette.
void feedJumpRequest(const gestures::ControllerSample &sample, uint32_t now);

// À appeler quand Kevin peut sauter : vrai si un saut vient d'être demandé, une seule fois.
bool takeJumpRequest(uint32_t now);
