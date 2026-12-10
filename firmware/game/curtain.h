// Rideau tiré entre deux écrans : une carte jaune et la gourde de saké foncent vers le joueur en
// tournoyant, puis repartent en découvrant l'écran suivant.
#pragma once

// Crée le rideau, fermé. À appeler après les autres objets de l'écran : il passe devant eux.
void createCurtain();

void closeCurtain();
void openCurtain();

// Vrai pendant que le rideau se ferme ou s'ouvre.
bool isCurtainMoving();
