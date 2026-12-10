// Provisoire : épreuves pas encore livrées, gagnées d'office. Retirer la ligne d'une épreuve
// quand son fichier arrive.
#include "trial.h"

static void showNothing(lv_obj_t *) {}
static void startNothing(uint32_t) {}
static void ignoreSample(const gestures::ControllerSample &, uint32_t) {}
static TrialStatus winAtOnce(uint32_t) { return TrialStatus::Won; }

static constexpr Trial stub(const char *name) {
  return {name, name, narration("Épreuve en construction : Start"), narration(""), 0, false,
          showNothing, startNothing, ignoreSample, winAtOnce};
}

const Trial SWEEP_TRIAL = stub("sweep");
const Trial BALLOON_TRIAL = stub("clown");
const Trial SHEEP_TRIAL = stub("sheep");
const Trial COW_TRIAL = stub("cow");
const Trial LAMP_TRIAL = stub("lamp");
const Trial FLOWER_TRIAL = stub("flower");
const Trial BOSS_TRIAL = stub("boss");
const Trial CHAMPAGNE_TRIAL = stub("champagne");
