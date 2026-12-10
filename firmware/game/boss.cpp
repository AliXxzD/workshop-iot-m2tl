// Combat final contre Maître Goon : trois manches de fusées, chacune suivie d'un coup spécial de
// Goon, puis le bouquet final.
// boss_goon : Maître Goon ; boss_kevin : Kevin et sa fusée ; boss_bomb : les bombes de Goon ;
// boss_shield, boss_beard, boss_giant_rocket, boss_bouquet : ses coups spéciaux et le bouquet ;
// boss_scene : jauges et feux d'artifice.
#include "trial.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_attack.h"
#include "boss_bomb.h"
#include "boss_goon.h"
#include "boss_kevin.h"
#include "boss_scene.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 130000;
static const int GOON_HP = 8;

// Une manche : toucher Goon jusqu'à hpAtEnd, puis contrer son coup spécial.
struct Round {
  uint32_t crossingMs;   // durée d'une traversée de Goon
  uint32_t bombMs;       // temps entre deux bombes
  int hpAtEnd;
  const Attack &attack;
};

static const int ROUND_COUNT = 3;
static const Round ROUNDS[ROUND_COUNT] = {
  {6500, 5000, 5, SHIELD_ATTACK},
  {5500, 4200, 3, BEARD_ATTACK},
  {4500, 3500, 1, GIANT_ROCKET_ATTACK},
};

static const uint32_t EARLY_STRIKE_MS = 200;   // coup donné juste avant que la fusée soit prête : gardé
static const int BOMB_RANGE = 45;              // Kevin est touché à moins de 45 px de la bombe
static const uint32_t LAUGH_EVERY_MS = 6000;   // Goon s'arrête pour rire
static const uint32_t RESULT_MS = 1400;        // pause après un coup spécial
static const uint32_t FINALE_MS = 2400;        // feux d'artifice de la victoire
static const uint32_t FINALE_SHOT_MS = 300;

// Hauteur des explosions (pixels, à partir du centre de l'écran).
static const int GOON_CHEST_Y = -18;
static const int KEVIN_CHEST_Y = 130;
static const int GROUND_Y = 200;

// ---- État --------------------------------------------------------------------
enum class Phase { Rockets, Attack, Result, Finale };

static Phase phase;
static uint32_t phaseStart;
static int roundIndex;
static const Attack *attack;   // coup spécial en cours
static int hp;
static uint32_t lastBomb;
static uint32_t lastLaugh;
static uint32_t shownSeconds;
static int finaleShots;
static gestures::StrikeDetector strikes;
static bool hasStruck;           // coup donné, dont la fusée n'est pas encore partie
static uint32_t strikeTime;
static uint32_t lastAligned;     // dernière fois que le viseur était sur Goon
static uint32_t lastGreen;       // dernière fois qu'il était vert
static bool isRocketGuided;      // tirée viseur sur Goon : elle le touchera

static const Round &currentRound() { return ROUNDS[roundIndex]; }

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

static void setHp(int value) {
  hp = LV_MIN(value, GOON_HP);
  showBossLife(hp, GOON_HP);
}

// Goon a eu Kevin : il se moque et reprend un point de vie.
static void hurtKevin(const char *message, uint32_t now) {
  explodeAt(kevinX(), KEVIN_CHEST_Y, now);
  stunKevin(now);
  setHp(hp + 1);
  showTrialMessage(message, COLOR_RED);
  makeGoonLaugh(now);
}

// ---- Manche : fusées ---------------------------------------------------------

static void startRound(int index, uint32_t now) {
  roundIndex = index;
  hasStruck = false;
  lastAligned = lastGreen = now - 2 * INPUT_LATENCY_MS;   // pas encore visé
  lastBomb = now - currentRound().bombMs / 2;   // la première bombe arrive plus tôt
  lastLaugh = now;
  startStrut(currentRound().crossingMs, now);
  startKevinRound(now);
  setTrialStatus("Maître Goon");
  Serial.printf("TRIAL_BOSS round %d hp=%d\n", index + 1, hp);
  enterPhase(Phase::Rockets, now);
}

static void startAttack(const Attack &next, uint32_t now) {
  Serial.printf("TRIAL_BOSS attack hp=%d\n", hp);
  attack = &next;
  shownSeconds = 0;
  removeBomb();
  showOrder(attack->order, attack->hint);
  attack->start(now);
  enterPhase(Phase::Attack, now);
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
  if (hp <= currentRound().hpAtEnd) startAttack(currentRound().attack, now);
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
  hurtKevin("AÏE ! GOON +1", now);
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

// Vert quand le viseur est sur Goon et la fusée prête : c'est le moment de lancer.
static void updateAim(uint32_t now) {
  const bool isAligned = abs(goonX() - aimX()) <= HIT_RANGE;
  const bool isGreen = isAligned && isRocketReady(now);
  if (isAligned) lastAligned = now;
  if (isGreen) lastGreen = now;
  showAim(isGreen);
}

// Vrai si le joueur voyait encore l'écran de cet instant quand il a donné son coup.
static bool wasSeen(uint32_t time) { return (int32_t)(time + INPUT_LATENCY_MS - strikeTime) >= 0; }

// Lance la fusée demandée par un coup sec. Donné au vert, il part et touche toujours.
static void launchIfAsked(uint32_t now) {
  if (!hasStruck) return;
  if (isRocketReady(now) || wasSeen(lastGreen)) {
    hasStruck = false;
    isRocketGuided = wasSeen(lastAligned);
    fireRocket(now);
    kevinActs(now);
  } else if (now - strikeTime >= EARLY_STRIKE_MS) {
    hasStruck = false;
  }
}

static void updateRockets(uint32_t now) {
  updateAim(now);
  launchIfAsked(now);
  if (isRocketFlying() && isRocketGuided) guideRocketTo(goonX());
  if (updateBomb(now)) resolveBomb(now);
  updateGoonMood(now);
  if (hasRocketLanded(now)) resolveRocket(now);
}

// ---- Coups spéciaux ----------------------------------------------------------

static void finishAttack(bool won, uint32_t now) {
  Serial.printf("TRIAL_BOSS attack %s\n", won ? "won" : "lost");
  hideOrder();
  sendGoonTo(ATTACK_GOON_X, won ? GoonPose::Hurt : GoonPose::Laugh);
  attack->finish(won, now);
  if (won) {
    showTrialMessage(attack->praise, COLOR_GREEN);
    hurtGoon(now);
  } else {
    hurtKevin(attack->reproach, now);
  }
  if (attack != &BOUQUET_ATTACK) {
    enterPhase(Phase::Result, now);
    return;
  }
  setHp(0);
  finaleShots = 0;
  enterPhase(Phase::Finale, now);
}

static void showAttackTime(uint32_t leftMs) {
  const uint32_t seconds = (leftMs + 999) / 1000;
  if (seconds == shownSeconds) return;
  shownSeconds = seconds;
  char text[24];
  snprintf(text, sizeof(text), "Vite ! %u s", (unsigned)seconds);
  setTrialStatus(text);
}

static void updateAttack(uint32_t now) {
  const AttackStatus status = attack->update(now);
  const uint32_t elapsed = now - phaseStart;
  const bool timeUp = attack->durationMs > 0 && elapsed >= attack->durationMs;
  if (status == AttackStatus::Won) finishAttack(true, now);
  else if (status == AttackStatus::Lost || timeUp) finishAttack(false, now);
  else if (attack->durationMs > 0) showAttackTime(attack->durationMs - elapsed);
}

static void updateResult(uint32_t now) {
  if (now - phaseStart < RESULT_MS) return;
  if (roundIndex + 1 < ROUND_COUNT) startRound(roundIndex + 1, now);
  else startAttack(BOUQUET_ATTACK, now);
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

// ---- Déroulement -------------------------------------------------------------

// L'ordre de création décide qui passe devant.
static void show(lv_obj_t *parent) {
  createBossLife(parent);
  createGoon(parent);
  for (const Round &round : ROUNDS) round.attack.create(parent);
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
  if (phase == Phase::Attack) attack->feed(sample, now);
  if (phase != Phase::Rockets) return;
  steerKevin(gestures::joyOffset(sample.joy_x));
  if (!strikes.update(sample, now)) return;
  hasStruck = true;
  strikeTime = now;
}

static TrialStatus update(uint32_t now) {
  updateActors(now);
  updateGoon(now);
  updateBossKevin(now);
  updateFireworks(now);
  switch (phase) {
    case Phase::Rockets: updateRockets(now); break;
    case Phase::Attack:  updateAttack(now); break;
    case Phase::Result:  updateResult(now); break;
    case Phase::Finale:  return updateFinale(now);
  }
  return TrialStatus::Playing;
}

const Trial BOSS_TRIAL = {
  .name = "boss",
  .background = "boss",
  .goal = "Vide la barre de vie de Maître Goon en 130 secondes, malgré ses 3 coups spéciaux.",
  .gesture = "Joystick : viser.\nCoup sec quand le viseur est vert : touché !",
  .hint = Hint::AimThenStrike,
  .warning = "Esquive les bombes : chaque coup reçu rend de la vie à Goon.\nTemps écoulé : 1 cœur perdu.",
  .failure = dialogue(GOON, "Deux minutes et plus personne, Kevin ? Vingt ans que tu t'entraînes tout seul, pourtant."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
