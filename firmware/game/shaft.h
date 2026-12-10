// Moteur des niveaux où la vue monte : Kevin grimpe entre trois cordes et saute de l'une à l'autre
// pour éviter ce qui tombe. Le fond et les cordes sont fixes ; de petits repères qui descendent
// donnent l'impression de monter.
#pragma once

#include <lvgl.h>
#include "gestures.h"
#include "level.h"

struct ShaftTheme {
  const char *rope;             // sprite d'un morceau de corde, à empiler
  const char *objects[2];       // sprites de ce qui tombe
  int fallSpeed;                // pixels par seconde
  uint32_t waveIntervalMs;      // entre deux dangers
  int doubleWavePct;            // dangers qui menacent deux cordes à la fois, en %
  int breakPct;                 // dangers qui sont une corde qui casse, en %
  uint32_t knotColor;           // repères qui descendent : sur les cordes, et sur les murs
  uint32_t wallColor;
  int markRadius;               // arrondi de leurs coins
  const char *gag;              // petit mot à mi-hauteur
};

// Crée le niveau dans un parent vide. theme doit rester valable tant que le niveau dure.
void showShaft(lv_obj_t *parent, const ShaftTheme &theme);

// À brancher tels quels dans la structure Level.
void feedShaft(const gestures::ControllerSample &sample, uint32_t now);
LevelEvent updateShaft(uint32_t now);
