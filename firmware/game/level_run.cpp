// Début du jeu : Kevin court vers le temple.
#include "level.h"

#include "runner.h"

static const RunnerObstacle BARREL = {{"sake_barrel", "sake_barrel"}, 1, "AÏE ! DU SI BON SAKÉ !"};
static const RunnerObstacle PEEL = {{"banana_peel", "banana_peel"}, 1, "ÇA GLISSE !"};
static const RunnerObstacle DISCIPLE = {{"disciple", "disciple"}, 1, "POUSSE-TOI, GAMIN !"};

static const RunnerSpawn SPAWNS[] = {
  {1200, &BARREL, nullptr},
  {3300, &PEEL, nullptr},
  {5200, &BARREL, nullptr},
  {7000, &DISCIPLE, "« L'ÉLU EST REVENU ! »"},
  {8800, &PEEL, nullptr},
  {10400, &BARREL, nullptr},
  {12000, &DISCIPLE, "« IL A PRIS DU BIDE ! »"},
  {13500, &PEEL, nullptr},
  {14800, &BARREL, nullptr},
};

static const uint32_t DUST = 0x5A3A30;
static const uint32_t PETAL = 0xF79AC8;

// Quatre traits au sol et deux pétales au loin.
static const RunnerStreak STREAKS[] = {
  {60, 386, 34, 4, DUST, 1},
  {270, 398, 46, 4, DUST, 1},
  {480, 388, 28, 4, DUST, 1},
  {690, 399, 40, 4, DUST, 1},
  {350, 250, 12, 8, PETAL, 0.5f},
  {760, 190, 10, 7, PETAL, 0.4f},
};

static const Runner RUN = {
  .groundY = 392,
  .runFrames = {"kevin_right_1", "kevin_right_2", "kevin_right_3", "kevin_right_4",
                "kevin_right_5", "kevin_right_6", "kevin_right_7", "kevin_right_8"},
  .frameCount = 8,
  .jumpFrame = "kevin_jump_right",
  .hitWidth = 34,
  .shadowWidth = 56,
  .startSpeed = 0.22f,
  .endSpeed = 0.30f,
  .jumpHeight = 118,
  .jumpMs = 760,
  .durationMs = 20000,
  .endMessage = "LE TEMPLE !",
  .spawns = SPAWNS,
  .spawnCount = sizeof(SPAWNS) / sizeof(SPAWNS[0]),
  .streaks = STREAKS,
  .streakCount = sizeof(STREAKS) / sizeof(STREAKS[0]),
};

static void showRun(lv_obj_t *parent, bool) { showRunner(parent, RUN); }

const Level RUN_LEVEL = {
  .name = "run",
  .background = "courtyard",
  .hint = "Saute ! (bouton ou coup sec)",
  .show = showRun,
  .feed = feedRunner,
  .update = updateRunner,
};
