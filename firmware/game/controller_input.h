// État du contrôleur : la gourde (sans fil), ou le clavier (port série, tools/keyboard_controller.html).
// Ne pas utiliser les deux en même temps : le clavier au repos couvrirait les gestes de la gourde.
#pragma once

#include "gestures.h"

// Ouvre le port série et la radio. À appeler avant l'écran.
void initController();

// Lit le prochain échantillon reçu ; false s'il n'y en a plus à lire.
bool readControllerSample();

// Faux si plus rien n'arrive, ni de la banane ni du clavier.
bool isControllerConnected();

// Raccourci de test : 'g' et 1 à 6 pour le gardien d'un étage, 7 pour le champagne ; 'k' et 1 à 6
// pour le niveau d'action d'un étage, 0 pour la marche du début ; 't' pour une épreuve d'un étage.
struct Shortcut {
  char kind;       // '\0' : aucun raccourci
  int number;
  int trial = 0;   // numéro de l'épreuve dans l'étage, pour 't'
};

// Raccourci reçu depuis le dernier appel.
Shortcut takeShortcut();

// Dernier échantillon lu, ou contrôleur au repos si plus rien n'arrive.
const gestures::ControllerSample &controllerSample();
