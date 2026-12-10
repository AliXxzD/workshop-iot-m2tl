// Combat final contre Maître Goon : trois manches de fusées, chacune suivie d'un défi.
#include "trial.h"

#include <Arduino.h>
#include "boss_scene.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t TRIAL_MS = 120000;
static const int GOON_HP = 9;
static const uint32_t ROCKET_MS = 400;       // vol d'une fusée
static const uint32_t RELOAD_MS = 900;       // attente de la fusée suivante
static const uint32_t CHALLENGE_MS = 8000;   // temps pour polir ou ramoner
static const uint32_t BOUQUET_PAUSE_MS = 1500;       // bouquet : pause permise entre deux lancers...
static const uint32_t BOUQUET_PAUSE_STEP_MS = 50;    // ... raccourcie à chaque lancer réussi

static const uint32_t ANNOUNCE_MS = 2200;    // lecture du défi, bras au repos
static const uint32_t RESULT_MS = 1200;      // pause après un défi
static const int RUB_SHIFT = 15;             // glissement du bâton à chaque frottement
static const int BRUSH_RANGE = 25;           // déplacement du hérisson, joystick à fond

enum class Challenge { Polish, Sweep, Bouquet };

// Une manche : toucher Goon jusqu'à hpAtEnd, puis relever son défi.
struct Round {
  uint32_t crossingMs;    // durée d'une traversée de Goon
  int hpAtEnd;
  Challenge challenge;
  int goal;               // frottements, tours ou lancers à réussir
  const char *prop;       // sprite du défi ; nullptr = aucun
  const char *doneProp;   // le même après réussite
  const char *order;
  const char *praise;
};

static const int ROUND_COUNT = 3;
static const Round ROUNDS[ROUND_COUNT] = {
  {4000, 6, Challenge::Polish, 8, "staff_dull", "staff_shiny",
   "« Attends... mon bâton est terni. Polis-le ! »\n(secoue la gourde de gauche à droite)", "ÇA BRILLE !"},
  {3000, 3, Challenge::Sweep, 3, "sweep_brush", "sweep_brush",
   "« Et ma cheminée ? Personne ne la ramone ! »\n(fais tourner le joystick)", "BIEN RAMONÉ !"},
  {2300, 1, Challenge::Bouquet, 12, nullptr, nullptr,
   "TIENS JUSQU'AU BOUT !\n(lance, lance, de plus en plus vite !)", "QUEL BOUQUET !"},
};

// ---- État --------------------------------------------------------------------
enum class Phase { Rockets, Announce, Challenge, Result };

static Phase phase;
static uint32_t phaseStart;
static int roundIndex;
static int hp;
static bool rocketFlying;
static uint32_t rocketStart;
static uint32_t reloadStart;
static bool aimAligned;          // couleur actuelle du viseur
static int progress;             // avancement du défi
static uint32_t lastShot;        // bouquet : dernier lancer
static uint32_t shownSeconds;

static gestures::StrikeDetector strikes;
static gestures::SwingDetector swings;
static gestures::CircleDetector circles;

static const Round &currentRound() { return ROUNDS[roundIndex]; }

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

static void setHp(int value) {
  hp = value;
  showBossLife(hp, GOON_HP);
}

static void setProgress(int value) {
  progress = value;
  showChallengeGauge(progress, currentRound().goal);
}

// ---- Manche : fusées ---------------------------------------------------------

static void startRound(int index, uint32_t now) {
  roundIndex = index;
  rocketFlying = false;
  reloadStart = now - RELOAD_MS;   // première fusée prête
  showRocketScene();
  setTrialStatus("Maître Goon");
  Serial.printf("TRIAL_BOSS round %d hp=%d\n", index + 1, hp);
  enterPhase(Phase::Rockets, now);
}

// Aller-retour de Goon, parti du bord gauche au début de la manche.
static int goonX(uint32_t now) {
  const uint32_t crossing = currentRound().crossingMs;
  const uint32_t elapsed = (now - phaseStart) % (2 * crossing);
  const int fromLeft = elapsed < crossing ? elapsed : 2 * crossing - elapsed;
  return 2 * GOON_RANGE * fromLeft / (int)crossing - GOON_RANGE;
}

// Vrai si une fusée lancée à cet instant touche Goon à son arrivée.
static bool willHit(uint32_t launchMs) { return abs(goonX(launchMs + ROCKET_MS)) <= HIT_RANGE; }

// Viseur vert quand c'est le moment de lancer.
static void updateAim(uint32_t now) {
  const bool aligned = willHit(now);
  if (aligned == aimAligned) return;
  aimAligned = aligned;
  showAim(aligned);
}

static bool isRocketReady(uint32_t now) { return !rocketFlying && now - reloadStart >= RELOAD_MS; }

static void launchRocket(uint32_t now) {
  if (!isRocketReady(now)) return;
  rocketFlying = true;
  rocketStart = now;
}

static void announceChallenge(uint32_t now) {
  showChallengeScene(currentRound().prop, currentRound().order);
  setProgress(0);
  swings = gestures::SwingDetector();
  circles = gestures::CircleDetector();
  enterPhase(Phase::Announce, now);
}

static void landRocket(uint32_t now) {
  rocketFlying = false;
  reloadStart = now;
  placeRocket(0);
  if (!willHit(rocketStart)) {
    Serial.println("TRIAL_BOSS miss");
    showTrialMessage("RATÉ !", COLOR_RED);
    return;
  }
  setHp(hp - 1);
  Serial.printf("TRIAL_BOSS hit hp=%d\n", hp);
  explodeOnGoon(now);
  showTrialMessage("BOUM !", COLOR_GREEN);
  if (hp <= currentRound().hpAtEnd) announceChallenge(now);
}

static void updateRockets(uint32_t now) {
  placeGoon(goonX(now));
  updateAim(now);
  showRocket(rocketFlying || isRocketReady(now));
  if (!rocketFlying) return;
  const uint32_t elapsed = now - rocketStart;
  if (elapsed >= ROCKET_MS) landRocket(now);
  else placeRocket(100 * elapsed / ROCKET_MS);
}

// ---- Défi imposé par Goon ----------------------------------------------------

static void startChallenge(uint32_t now) {
  shownSeconds = 0;
  lastShot = now;
  if (currentRound().challenge == Challenge::Bouquet) {
    showBouquetScene();
    setTrialStatus("Bouquet final !");
  }
  Serial.printf("TRIAL_BOSS challenge %d\n", roundIndex + 1);
  enterPhase(Phase::Challenge, now);
}

static void finishChallenge(bool success, uint32_t now) {
  const Round &round = currentRound();
  Serial.printf("TRIAL_BOSS challenge %s\n", success ? "won" : "lost");
  if (success) {
    if (round.doneProp) setProp(round.doneProp);
    if (round.challenge == Challenge::Bouquet) setHp(0);
    showTrialMessage(round.praise, COLOR_GREEN);
  } else {
    setHp(hp + 1);
    setTrialStatus("Goon reprend 1 vie");
    showTrialMessage("TROP MOU !", COLOR_RED);
  }
  enterPhase(Phase::Result, now);
}

static void addProgress(uint32_t now) {
  setProgress(progress + 1);
  if (progress == currentRound().goal) finishChallenge(true, now);
}

static void feedPolish(const gestures::ControllerSample &sample, uint32_t now) {
  const gestures::SwingStrength strength = swings.update(sample, now);
  if (strength == gestures::SwingStrength::None) return;
  if (strength == gestures::SwingStrength::TooSoft) {
    showTrialMessage("PLUS FORT !", COLOR_RED);
    return;
  }
  shiftProp(progress % 2 ? -RUB_SHIFT : RUB_SHIFT, 0);
  addProgress(now);
}

static void feedSweep(const gestures::ControllerSample &sample, uint32_t now) {
  const int dx = gestures::joyOffset(sample.joy_x) * BRUSH_RANGE / gestures::JOY_CENTER;
  const int dy = gestures::joyOffset(sample.joy_y) * BRUSH_RANGE / gestures::JOY_CENTER;
  shiftProp(dx, -dy);
  if (circles.update(sample, now)) addProgress(now);
}

static void feedBouquet(const gestures::ControllerSample &sample, uint32_t now) {
  if (!strikes.update(sample, now)) return;
  lastShot = now;
  explodeAround(progress, now);
  hopGoon(progress % 2 == 0);
  addProgress(now);
}

// La jauge du bouquet redescend si le joueur tarde, et il a de moins en moins de temps.
static void updateBouquet(uint32_t now) {
  if (progress == 0 || now - lastShot < BOUQUET_PAUSE_MS - BOUQUET_PAUSE_STEP_MS * progress) return;
  lastShot = now;
  setProgress(progress - 1);
  showTrialMessage("PLUS VITE !", COLOR_RED);
}

static void updateChallenge(uint32_t now) {
  if (currentRound().challenge == Challenge::Bouquet) {
    updateBouquet(now);
    return;
  }
  const uint32_t elapsed = now - phaseStart;
  if (elapsed >= CHALLENGE_MS) {
    finishChallenge(false, now);
    return;
  }
  const uint32_t seconds = (CHALLENGE_MS - elapsed + 999) / 1000;
  if (seconds == shownSeconds) return;
  shownSeconds = seconds;
  char text[24];
  snprintf(text, sizeof(text), "Défi : %u s", (unsigned)seconds);
  setTrialStatus(text);
}

// ---- Déroulement -------------------------------------------------------------

static void show(lv_obj_t *parent) {
  createBossScene(parent);
  aimAligned = false;
}

static void start(uint32_t now) {
  strikes = gestures::StrikeDetector(gestures::FORWARD_AXIS);
  setHp(GOON_HP);
  startRound(0, now);
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  if (phase == Phase::Rockets && strikes.update(sample, now)) launchRocket(now);
  if (phase == Phase::Announce) swings.update(sample, now);   // mesure la gravité avant le défi
  if (phase != Phase::Challenge) return;
  switch (currentRound().challenge) {
    case Challenge::Polish:  feedPolish(sample, now); break;
    case Challenge::Sweep:   feedSweep(sample, now); break;
    case Challenge::Bouquet: feedBouquet(sample, now); break;
  }
}

// Après le dernier défi, le combat est gagné.
static TrialStatus updateResult(uint32_t now) {
  const bool isOver = now - phaseStart >= RESULT_MS;
  if (roundIndex + 1 == ROUND_COUNT) return isOver ? TrialStatus::Won : TrialStatus::Winning;
  if (isOver) startRound(roundIndex + 1, now);
  return TrialStatus::Playing;
}

static TrialStatus update(uint32_t now) {
  updateFireworks(now);
  switch (phase) {
    case Phase::Rockets:
      updateRockets(now);
      break;
    case Phase::Announce:
      if (now - phaseStart >= ANNOUNCE_MS) startChallenge(now);
      break;
    case Phase::Challenge:
      updateChallenge(now);
      break;
    case Phase::Result:
      return updateResult(now);
  }
  return TrialStatus::Playing;
}

const Trial BOSS_TRIAL = {
  .name = "boss",
  .background = "boss",
  .instructions = narration("Lance tes fusées sur Maître Goon :\ncoup sec avec la gourde quand il est dans le viseur !"),
  .failure = dialogue(GOON, "Deux minutes et plus personne, Kevin ? Vingt ans que tu t'entraînes tout seul, pourtant."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = show,
  .start = start,
  .feed = feed,
  .update = update,
};
