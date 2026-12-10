// Déroulement d'une épreuve, commun à toutes : consigne, Start, décompte, jeu, réplique d'échec.
#pragma once

#include "trial.h"

enum class TrialEvent { None, Won, Lost };

// Affiche l'épreuve et sa consigne. guardian : nom du gardien, nullptr s'il n'est pas là.
void showTrial(lv_obj_t *parent, const Trial &trial, int lives, const char *guardian, bool isDrunk);

// Vrai pendant le jeu : ni consigne, ni étalonnage, ni décompte, ni résultat.
bool isTrialPlaying();

// À appeler pour chaque échantillon reçu du contrôleur.
void feedTrial(const gestures::ControllerSample &sample, uint32_t now);

// Fait avancer l'épreuve ; Won ou Lost quand elle est terminée.
TrialEvent updateTrial(bool startPressed, uint32_t now);
