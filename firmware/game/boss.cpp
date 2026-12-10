// Combat final contre Maître Goon : trois manches de fusées, chacune suivie d'un défi.
// boss_goon : Maître Goon ; boss_kevin : Kevin et sa fusée ; boss_bomb : la contre-attaque ;
// boss_challenge : les défis ; boss_scene : jauges et feux d'artifice.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_bomb.h"
#include "boss_challenge.h"
#include "boss_goon.h"
#include "boss_kevin.h"
#include "boss_scene.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 100000;
static const int GOON_HP = 11;

// Une manche : toucher Goon jusqu'à hpAtEnd, puis relever son défi.
struct Round {
  uint32_t crossingMs;   // durée d'une traversée de Goon
  uint32_t bombMs;       // temps entre deux bombes
  int hpAtEnd;
  Challenge challenge;
};

static const int ROUND_COUNT = 3;
static const Round ROUNDS[ROUND_COUNT] = {
  {5000, 5000, 7, Challenge::Polish},
  {4200, 4200, 4, Challenge::Sweep},
  {3400, 3500, 1, Challenge::Bouquet},
};

static const int BOMB_RANGE = 45;              // Kevin est touché à moins de 45 px de la bombe
static const uint32_t LAUGH_EVERY_MS = 6000;   // Goon s'arrête pour rire
static const uint32_t ANNOUNCE_MS = 2200;      // lecture du défi, bras au repos
static const uint32_t RESULT_MS = 1200;        // pause après un défi
static const uint32_t FINALE_MS = 2400;        // feux d'artifice de la victoire
static const uint32_t FINALE_SHOT_MS = 300;

// Hauteur des explosions (pixels, à partir du centre de l'écran).
static const int GOON_CHEST_Y = -18;
static const int KEVIN_CHEST_Y = 130;
static const int GROUND_Y = 200;

// ---- État --------------------------------------------------------------------
enum class Phase { Rockets, Announce, Challenge, Result };

static Phase phase;
static uint32_t phaseStart;
static int roundIndex;
static int hp;
static uint32_t lastBomb;
static uint32_t lastLaugh;
static int finaleShots;
static gestures::StrikeDetector strikes;

static const Round &currentRound() { return ROUNDS[roundIndex]; }

static bool isLastRound() { return roundIndex + 1 == ROUND_COUNT; }

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

static void setHp(int value) {
  hp = value;
  showBossLife(hp, GOON_HP);
}

// ---- Manche : fusées ---------------------------------------------------------

static void startRound(int index, uint32_t now) {
  roundIndex = index;
  lastBomb = now - currentRound().bombMs / 2;   // la première bombe arrive plus tôt
  lastLaugh = now;
  hideChallenge();
  startStrut(currentRound().crossingMs, now);
  startKevinRound(now);
  setTrialStatus("Maître Goon");
  Serial.printf("TRIAL_BOSS round %d hp=%d\n", index + 1, hp);
  enterPhase(Phase::Rockets, now);
}

static void finishRound(uint32_t now) {
  removeBomb();
  parkKevin();
  sendGoonTo(GOON_RANGE);
  announceChallenge(currentRound().challenge);
  enterPhase(Phase::Announce, now);
}

static void resolveRocket(uint32_t now) {
  if (abs(goonX() - rocketX()) > HIT_RANGE) {
    Serial.println("TRIAL_BOSS miss");
    showTrialMessage("RATÉ !", COLOR_RED);
    makeGoonLaugh(now);
    return;
  }
  setHp(hp - 1);
  Serial.printf("TRIAL_BOSS hit hp=%d\n", hp);
  explodeAt(goonX(), GOON_CHEST_Y, now);
  showTrialMessage("BOUM !", COLOR_GREEN);
  hurtGoon(now);
  if (hp <= currentRound().hpAtEnd) finishRound(now);
}

static void throwGoonBomb(uint32_t now) {
  lastBomb = now;
  makeGoonThrow(now);
  throwBomb(goonX(), kevinX(), now);
  showTrialMessage("BOMBE ! ESQUIVE !", COLOR_RED);
}

static void resolveBomb(uint32_t now) {
  if (abs(kevinX() - bombTarget()) > BOMB_RANGE) {
    burstAt(bombTarget(), GROUND_Y, now);
    return;
  }
  Serial.println("TRIAL_BOSS bomb hit");
  explodeAt(kevinX(), KEVIN_CHEST_Y, now);
  stunKevin(now);
  setHp(LV_MIN(hp + 1, GOON_HP));
  showTrialMessage("AÏE ! GOON +1", COLOR_RED);
  makeGoonLaugh(now);
}

// Goon décide de lancer une bombe ou de rire, jamais pendant qu'une fusée arrive sur lui.
static void updateGoonMood(uint32_t now) {
  if (isRocketFlying() || isBombFlying() || isGoonPosing(now)) return;
  if (now - lastBomb >= currentRound().bombMs) {
    throwGoonBomb(now);
  } else if (now - lastLaugh >= LAUGH_EVERY_MS) {
    lastLaugh = now;
    makeGoonLaugh(now);
  }
}

static void updateRockets(uint32_t now) {
  const bool aligned = abs(goonXAt(now + ROCKET_MS) - aimX()) <= HIT_RANGE;
  showAim(aligned && isRocketReady(now));   // vert : c'est le moment de lancer
  if (updateBomb(now)) resolveBomb(now);
  updateGoonMood(now);
  if (hasRocketLanded(now)) resolveRocket(now);
}

// ---- Défi --------------------------------------------------------------------

static void beginChallenge(uint32_t now) {
  startChallenge(now);
  enterPhase(Phase::Challenge, now);
}

static void finishChallenge(bool won, uint32_t now) {
  if (!won) {
    setHp(hp + 1);
    setTrialStatus("Goon reprend 1 vie");
    makeGoonLaugh(now);
  } else if (isLastRound()) {
    setHp(0);
    finaleShots = 0;
  }
  enterPhase(Phase::Result, now);
}

static void updateChallengePhase(uint32_t now) {
  switch (updateChallenge(now)) {
    case ChallengeStatus::Running: break;
    case ChallengeStatus::Won:     finishChallenge(true, now); break;
    case ChallengeStatus::Lost:    finishChallenge(false, now); break;
  }
}

// Victoire : les feux d'artifice continuent autour de Goon.
static TrialStatus updateFinale(uint32_t now) {
  const uint32_t elapsed = now - phaseStart;
  if (elapsed >= FINALE_SHOT_MS * (finaleShots + 1)) {
    explodeAround(finaleShots++, now);
    hurtGoon(now);
  }
  return elapsed >= FINALE_MS ? TrialStatus::Won : TrialStatus::Winning;
}

static TrialStatus updateResult(uint32_t now) {
  if (isLastRound()) return updateFinale(now);
  if (now - phaseStart >= RESULT_MS) startRound(roundIndex + 1, now);
  return TrialStatus::Playing;
}

// ---- Déroulement -------------------------------------------------------------

// L'ordre de création décide qui passe devant.
static void show(lv_obj_t *parent) {
  createChallenge(parent);
  createGoon(parent);
  createBomb(parent);
  createBossKevin(parent);
  createForeground(parent);
}

static void start(uint32_t now) {
  strikes = gestures::StrikeDetector();
  setHp(GOON_HP);
  startRound(0, now);
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  switch (phase) {
    case Phase::Rockets:
      steerKevin(gestures::joyOffset(sample.joy_x));
      if (strikes.update(sample, now) && launchRocket(now)) kevinActs(now);
      break;
    case Phase::Announce:
      calibrateChallenge(sample, now);
      break;
    case Phase::Challenge:
      feedChallenge(sample, now);
      break;
    case Phase::Result:
      break;
  }
}

static TrialStatus update(uint32_t now) {
  updateActors(now);
  updateGoon(now);
  updateBossKevin(now);
  updateFireworks(now);
  switch (phase) {
    case Phase::Rockets:
      updateRockets(now);
      break;
    case Phase::Announce:
      if (now - phaseStart >= ANNOUNCE_MS) beginChallenge(now);
      break;
    case Phase::Challenge:
      updateChallengePhase(now);
      break;
    case Phase::Result:
      return updateResult(now);
  }
  return TrialStatus::Playing;
}

const Trial BOSS_TRIAL = {
  .name = "boss",
  .background = "boss",
  .instructions = narration("Au joystick, place le viseur sur Maître Goon.\nCoup sec avec la banane : la fusée part !"),
  .failure = dialogue(GOON, "Même pas deux minutes, Kevin ? Vingt ans que tu t'entraînes tout seul, pourtant."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
