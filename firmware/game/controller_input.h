// État du contrôleur : la gourde (sans fil), ou le clavier (port série, tools/keyboard_controller.html).
// Ne pas utiliser les deux en même temps : le clavier au repos couvrirait les gestes de la gourde.
#pragma once

#include "gestures.h"

// Ouvre le port série et la radio. À appeler avant l'écran.
void initController();

// Lit le prochain échantillon reçu ; false s'il n'y en a plus à lire.
bool readControllerSample();

// Raccourci de test reçu depuis le dernier appel : étage 1 à 6, 7 pour le champagne, 0 si aucun.
int takeShortcut();

// Dernier échantillon lu, ou contrôleur au repos si plus rien n'arrive.
const gestures::ControllerSample &controllerSample();
