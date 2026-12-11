// Déroulement d'un niveau d'action, commun à tous : fiche « Comment jouer », avatar, cœurs, chocs.
#pragma once

#include "level.h"

// Affiche le niveau et sa fiche.
void showLevel(lv_obj_t *parent, const Level &level, int lives, bool isDrunk);

// Vrai une fois la fiche passée.
bool isLevelPlaying();

// À appeler pour chaque échantillon reçu du contrôleur.
void feedLevel(const gestures::ControllerSample &sample, uint32_t now);

// Fait avancer le niveau, avec les vies restantes ; Start passe la fiche. Hit : Kevin perd une vie
// (2 chocs), l'appelant la retire. Done : niveau réussi.
LevelEvent updateLevel(bool startPressed, int lives, uint32_t now);
