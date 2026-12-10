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

static void show(lv_obj_t *parent, bool) { showShaft(parent, CHIMNEY); }

const Level CHIMNEY_LEVEL = {
  .name = "CHIMNEY",
  .background = "chimney",
  .hint = "Joystick : saute de chaîne en chaîne",
  .show = show,
  .feed = feedShaft,
  .update = updateShaft,
};
