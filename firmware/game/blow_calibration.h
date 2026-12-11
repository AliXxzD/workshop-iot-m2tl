// Étalonnage du micro : bruit de la salle, puis force du souffle du joueur.
// Les épreuves en lisent le résultat : blowThreshold(), voir trial.h.
#pragma once

#include <lvgl.h>
#include "gestures.h"

// Nouveau joueur : tout sera remesuré.
void forgetPlayer();

// Vrai si le souffle du joueur n'a pas encore été mesuré.
bool needsCalibration();

// Mesure silencieuse du bruit de la salle, refaite avant chaque épreuve.
void startNoiseMeasure();
void measureNoise(const gestures::ControllerSample &sample);
bool isNoiseMeasured();

// Petit jeu d'étalonnage : « CHUUUT... », puis « SOUFFLE À FOND ! ».
void showCalibration(lv_obj_t *parent, uint32_t now);
void feedCalibration(const gestures::ControllerSample &sample);
// Vrai quand il est fini.
bool updateCalibration(uint32_t now);
