// Étage 6 : Kevin grimpe à l'extérieur de la tour, de nuit, sous les projectiles de Maître Goon.
#include "shaft.h"
#include "trial.h"

static const ShaftTheme TOWER = {
  .rope = "chain_gold",
  .objects = {"banana_bunch", "throw_bomb"},
  .fallSpeed = 400,
  .waveIntervalMs = 1300,
  .doubleWavePct = 60,
  .breakPct = 30,
  .knotColor = 0xB83228,
  .wallColor = 0xF0A030,
  .markRadius = 5,
  .gag = "GOON VIDE SON STOCK !",
};

static void show(lv_obj_t *parent) { showShaft(parent, TOWER); }

const Level TOWER_LEVEL = {
  .name = "TOWER",
  .background = "tower",
  .goal = "Atteins le sommet de la tour : environ 24 secondes d'escalade. Kevin grimpe tout seul.",
  .gesture = "Joystick à gauche ou à droite : sauter sur une autre chaîne. Vers le haut : grimper plus vite.",
  .hint = Hint::Climb,
  .warning = "« ! » annonce une bombe ou des bananes.\nUne chaîne qui tremble va casser.\n2 chocs = 1 cœur perdu.",
  .show = show,
  .feed = feedShaft,
  .update = updateShaft,
};
