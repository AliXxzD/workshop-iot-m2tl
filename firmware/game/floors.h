// Les six étages du temple : niveau d'action, salle du gardien, répliques et épreuves.
#pragma once

#include "dialogue.h"
#include "level.h"
#include "trial.h"

const int FLOOR_COUNT = 6;

// Scène que Kevin traverse à pied, de gauche à droite. Positions en pixels.
struct Scene {
  const char *image;      // fond, dans le pack
  int groundY;            // sol, sous les pieds
  int startX;             // milieu de Kevin à l'arrivée, qu'il ne peut pas dépasser vers la gauche
  int exitX;              // milieu de Kevin à la sortie
  int guardianX;          // milieu du gardien, 0 s'il n'est pas dans la scène
  const char *guardian;   // son sprite
  const char *hint;       // consigne affichée, ou nullptr
};

// Le chemin jusqu'au temple, avant le premier étage.
const int INTRO_SCENE_COUNT = 3;
extern const Scene INTRO_SCENES[INTRO_SCENE_COUNT];

struct Floor {
  const char *guardian;     // nom de ses sprites
  const Level *level;       // joué avant d'entrer dans la salle
  Scene room;               // salle du gardien
  const char *versusImage;
  int versusLineCount;
  Line versusLines[3];
  int trialCount;
  const Trial *trials[2];
  int trialsBeforeVersus;   // épreuves jouées avant que le gardien se montre
  const char *victoryImage;
  Line victoryLine;
};

extern const Floor FLOORS[FLOOR_COUNT];
