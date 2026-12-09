// Épreuve du charpentier : enfoncer des clous d'un coup sec, curseur dans la zone verte.
#pragma once

#include <lvgl.h>
#include "gestures.h"

enum class NailsEvent { None, Won, Lost };

// Affiche l'épreuve et sa consigne.
void showNails(lv_obj_t *parent, int lives);

// Cherche un coup sec dans un échantillon du contrôleur : à appeler pour chaque échantillon reçu.
void feedNails(const gestures::ControllerSample &sample, uint32_t now);

// Fait avancer l'épreuve ; Won ou Lost quand elle est terminée.
NailsEvent updateNails(bool startPressed, uint32_t now);
