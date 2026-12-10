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

static void show(lv_obj_t *parent, bool) { showShaft(parent, TOWER); }

const Level VINES_LEVEL = {
  .name = "TOWER",
  .background = "tower",
  .hint = "Joystick : saute de chaîne en chaîne",
  .show = show,
  .feed = feedShaft,
  .update = updateShaft,
};
