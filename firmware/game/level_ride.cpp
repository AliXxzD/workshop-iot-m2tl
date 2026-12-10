// Étage du fermier : Kevin chevauche un mouton emballé.
#include "level.h"

#include "runner.h"

static const RunnerObstacle FENCE = {{"fence", "fence"}, 1, "AÏE ! MES BIJOUX !"};
static const RunnerObstacle MUD = {{"mud", "mud"}, 1, "SPLOTCH !"};
static const RunnerObstacle SHEEP = {{"sheep_1", "sheep_2"}, 1.5f, "BÊÊÊ !"};   // arrive en face

static const RunnerSpawn SPAWNS[] = {
  {1500, &FENCE, nullptr},
  {3200, &MUD, nullptr},
  {4700, &FENCE, nullptr},
  {6500, &SHEEP, "IL EST EN RUT ?!"},
  {7700, &MUD, nullptr},
  {9100, &FENCE, nullptr},
  {10900, &SHEEP, "C'ÉTAIT SA FEMME !"},
  {12000, &MUD, nullptr},
  {13300, &FENCE, nullptr},
  {15000, &SHEEP, "BONJOUR, BELLE-MAMAN !"},
  {16100, &MUD, nullptr},
  {17300, &FENCE, "DOUBLE CLÔTURE !"},
  {17480, &FENCE, nullptr},
};

static const uint32_t DUST = 0x6B4A2C;

// Cinq traits sur la route.
static const RunnerStreak STREAKS[] = {
  {30, 428, 60, 5, DUST, 1},
  {200, 446, 80, 5, DUST, 1},
  {380, 432, 50, 5, DUST, 1},
  {540, 450, 70, 5, DUST, 1},
  {720, 436, 60, 5, DUST, 1},
};

static const Runner RIDE = {
  .groundY = 420,
  .runFrames = {"ride_1", "ride_2"},
  .frameCount = 2,
  .jumpFrame = "ride_jump",
  .hitWidth = 64,
  .shadowWidth = 100,
  .startSpeed = 0.30f,
  .endSpeed = 0.42f,
  .jumpHeight = 135,
  .jumpMs = 800,
  .durationMs = 22000,
  .endMessage = "OUF... LE FERMIER !",
  .spawns = SPAWNS,
  .spawnCount = sizeof(SPAWNS) / sizeof(SPAWNS[0]),
  .streaks = STREAKS,
  .streakCount = sizeof(STREAKS) / sizeof(STREAKS[0]),
};

static void showRide(lv_obj_t *parent) { showRunner(parent, RIDE); }

const Level SHEEP_RIDE_LEVEL = {
  .name = "ride",
  .background = "ride",
  .goal = "Tiens 22 secondes sur le dos du mouton.",
  .gesture = "Bouton ou coup sec : sauter.\nJoystick : avancer ou reculer un peu.",
  .hint = Hint::RunAndJump,
  .warning = "Saute les clôtures, la boue et les autres moutons.\n2 chocs = 1 cœur perdu.",
  .show = showRide,
  .feed = feedRunner,
  .update = updateRunner,
};
