// État du contrôleur, reçu par le port série depuis tools/keyboard_controller.html.
#pragma once

#include "gestures.h"

// Ouvre le port série.
void initController();

// Lit le prochain échantillon reçu ; false s'il n'y en a plus à lire.
bool readControllerSample();

// Raccourci de test reçu depuis le dernier appel : étage 1 à 6, 7 pour le champagne, 0 si aucun.
int takeShortcut();

// Dernier échantillon lu, ou contrôleur au repos si plus rien n'arrive.
const gestures::ControllerSample &controllerSample();
