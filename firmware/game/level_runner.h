// Déroulement d'un niveau d'action, commun à tous : avatar, cœurs, consigne, chocs.
#pragma once

#include "level.h"

// Affiche le niveau et sa consigne.
void showLevel(lv_obj_t *parent, const Level &level, int lives, bool isDrunk);

// À appeler pour chaque échantillon reçu du contrôleur.
void feedLevel(const gestures::ControllerSample &sample, uint32_t now);

// Fait avancer le niveau, avec les vies restantes. Hit : Kevin perd une vie (2 chocs), l'appelant
// la retire. Done : niveau réussi.
LevelEvent updateLevel(int lives, uint32_t now);
