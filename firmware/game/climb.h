// Montée vers le gardien : Kevin grimpe un échafaudage pendant que le gardien lui lance des objets.
#pragma once

#include <lvgl.h>
#include "gestures.h"

enum class ClimbEvent { None, Hit, Reached };

// Place Kevin en bas et le gardien en haut. floorIndex : étage, de 0 à 5. drunk : Kevin a bu, sa
// gauche et sa droite s'inversent par moments.
void showClimb(lv_obj_t *parent, int floorIndex, int lives, bool drunk);

// Image de fond de l'étage, dans le pack.
const char *climbImage(int floorIndex);

// Reçoit chaque échantillon du contrôleur.
void feedClimb(const gestures::ControllerSample &sample, uint32_t now);

// À appeler à chaque tour de loop(), avec les vies restantes. Hit : Kevin vient d'être touché
// et repart de la poutre où il était ; l'appelant retire la vie. Reached : il a atteint le gardien.
ClimbEvent updateClimb(int lives, uint32_t now);
