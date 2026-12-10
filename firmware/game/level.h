// Niveau d'action joué avant un gardien. Chaque niveau remplit une structure Level dans son fichier ;
// level.cpp gère ce qui est commun : avatar, cœurs, chocs (2 chocs = 1 cœur), consigne de départ.
#pragma once

#include <lvgl.h>
#include "gestures.h"

enum class LevelEvent { None, Hit, Done };

struct Level {
  const char *name;          // trace série
  const char *background;    // image de fond, dans le pack
  const char *hint;          // consigne courte, affichée 3 s au départ

  // Crée les objets du niveau dans un parent vide et le remet à son état de départ.
  // drunk : Kevin est ivre (à ignorer si le niveau n'en fait rien).
  void (*show)(lv_obj_t *parent, bool drunk);
  // Reçoit chaque échantillon de la manette.
  void (*feed)(const gestures::ControllerSample &sample, uint32_t now);
  // Appelée à chaque tour de loop(). Hit : Kevin vient d'être touché (le niveau gère lui-même son
  // invulnérabilité et continue). Done : niveau réussi.
  LevelEvent (*update)(uint32_t now);
};

// Une ligne par niveau, définie dans son fichier.
extern const Level RUN_LEVEL;        // course vers le temple (début du jeu)
extern const Level KONG_LEVEL;       // étage 1 : échafaudage et barils
extern const Level CHIMNEY_LEVEL;    // étage 2 : la vue monte, sauts entre des chaînes
extern const Level BALLOONS_LEVEL;   // étage 3 : sauts de ballon en ballon
extern const Level SHEEP_RIDE_LEVEL; // étage 4 : course à dos de mouton
extern const Level CARPET_LEVEL;     // étage 5 : tapis volant
extern const Level TOWER_LEVEL;      // étage 6 : la vue monte, sauts entre des chaînes dorées
