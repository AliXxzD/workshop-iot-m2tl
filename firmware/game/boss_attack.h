// Coups spéciaux de Maître Goon, un par fichier. Le joueur les contre par un geste. Règles du
// combat : boss.cpp, qui gère la consigne, le temps et la sanction.
#pragma once

#include <lvgl.h>
#include "gestures.h"
#include "hint.h"

enum class AttackStatus { Running, Won, Lost };

struct Attack {
  const char *order;       // réplique de Goon, puis consigne
  Hint hint;               // dessin du geste
  const char *praise;      // message de réussite
  const char *reproach;    // message d'échec
  uint32_t durationMs;     // temps pour le contrer ; 0 = sans limite

  // Crée les objets, cachés, derrière Kevin.
  void (*create)(lv_obj_t *parent);
  void (*start)(uint32_t now);
  void (*feed)(const gestures::ControllerSample &sample, uint32_t now);
  AttackStatus (*update)(uint32_t now);
  void (*finish)(bool won, uint32_t now);
};

extern const Attack SHIELD_ATTACK;         // le bouclier doré : frotter
extern const Attack BEARD_ATTACK;          // la barbe tornade : tourner
extern const Attack GIANT_ROCKET_ATTACK;   // la fusée géante : souffler
extern const Attack BOUQUET_ATTACK;        // le bouquet final : lancer de plus en plus vite
