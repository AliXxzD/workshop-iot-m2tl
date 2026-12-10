// Réception sans fil (ESP-NOW) des paquets de la gourde.
#pragma once

#include "gestures.h"

// Démarre la radio. À appeler avant l'écran : elle écrit en flash à son démarrage.
void initGourd();

// Lit le prochain échantillon reçu ; false s'il n'y en a plus.
bool readGourdSample(gestures::ControllerSample &sample);
