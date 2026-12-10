// Étage 2 : Kevin grimpe dans la cheminée du ramoneur, de chaîne en chaîne.
#include "shaft.h"
#include "trial.h"

static const ShaftTheme CHIMNEY = {
  .rope = "chain",
  .objects = {"brick", "soot_small"},
  .fallSpeed = 300,
  .waveIntervalMs = 1900,
  .doubleWavePct = 0,
  .breakPct = 15,
  .knotColor = 0x8A8A92,
  .wallColor = 0xA8452E,
  .markRadius = 4,
  .gag = "ÇA SENT LE ROUSSI !",
};

static void show(lv_obj_t *parent) { showShaft(parent, CHIMNEY); }

const Level CHIMNEY_LEVEL = {
  .name = "CHIMNEY",
  .background = "chimney",
  .goal = "Sors de la cheminée : environ 24 secondes d'escalade. Kevin grimpe tout seul.",
  .gesture = "Joystick à gauche ou à droite : sauter sur une autre chaîne. Vers le haut : grimper plus vite.",
  .hint = Hint::Climb,
  .warning = "« ! » annonce une brique ou de la suie.\nUne chaîne qui tremble va casser.\n2 chocs = 1 cœur perdu.",
  .show = show,
  .feed = feedShaft,
  .update = updateShaft,
};
