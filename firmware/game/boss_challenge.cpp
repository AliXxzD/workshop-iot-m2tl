#include "boss_challenge.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_goon.h"
#include "boss_scene.h"
#include "trial.h"
#include "ui.h"

using gestures::SwingStrength;

// ---- Réglages ----------------------------------------------------------------
static const uint32_t CHALLENGE_MS = 7000;           // temps pour polir ou ramoner
static const uint32_t BOUQUET_PAUSE_MS = 1500;       // bouquet : pause permise entre deux lancers...
static const uint32_t BOUQUET_PAUSE_STEP_MS = 50;    // ... raccourcie à chaque lancer réussi
static const int RUB_SHIFT = 15;                     // glissement du bâton à chaque frottement
static const int BRUSH_RANGE = 20;                   // déplacement du hérisson, joystick à fond

struct ChallengeInfo {
  int goal;               // frottements, tours ou lancers à réussir
  const char *prop;       // sprite ; nullptr = aucun
  const char *doneProp;   // le même après réussite
  const char *order;
  const char *praise;
};

// Dans l'ordre de l'énumération Challenge.
static const ChallengeInfo CHALLENGES[] = {
  {8, "staff_dull", "staff_shiny",
   "« Attends... mon bâton est terni. Polis-le ! »\n(secoue la banane de gauche à droite)", "ÇA BRILLE !"},
  {3, "sweep_brush", "sweep_brush",
   "« Et ma cheminée ? Personne ne la ramone ! »\n(fais tourner le joystick)", "BIEN RAMONÉ !"},
  {12, nullptr, nullptr,
   "TIENS JUSQU'AU BOUT !\n(lance, lance, de plus en plus vite !)", "QUEL BOUQUET !"},
};

// ---- État --------------------------------------------------------------------
static Challenge challenge;
static ChallengeStatus status;
static uint32_t startTime;
static int progress;
static uint32_t lastShot;        // bouquet : dernier lancer
static uint32_t shownSeconds;

static gestures::StrikeDetector strikes;
static gestures::SwingDetector swings;
static gestures::CircleDetector circles;

static const ChallengeInfo &info() { return CHALLENGES[(int)challenge]; }

static void setProgress(int value) {
  progress = value;
  showChallengeGauge(progress, info().goal);
}

// ---- Début -------------------------------------------------------------------

void announceChallenge(Challenge newChallenge) {
  challenge = newChallenge;
  strikes = gestures::StrikeDetector();
  swings = gestures::SwingDetector();
  circles = gestures::CircleDetector();
  showChallenge(info().prop, info().order);
  setProgress(0);
}

void calibrateChallenge(const gestures::ControllerSample &sample, uint32_t now) { swings.update(sample, now); }

void startChallenge(uint32_t now) {
  Serial.printf("TRIAL_BOSS challenge %d\n", (int)challenge + 1);
  status = ChallengeStatus::Running;
  startTime = now;
  lastShot = now;
  shownSeconds = 0;
  if (challenge != Challenge::Bouquet) return;
  hideOrder();
  sendGoonTo(0);
  setTrialStatus("Bouquet final !");
}

// ---- Gestes ------------------------------------------------------------------

static void win(uint32_t now) {
  Serial.println("TRIAL_BOSS challenge won");
  status = ChallengeStatus::Won;
  if (info().doneProp) setProp(info().doneProp);
  showTrialMessage(info().praise, COLOR_GREEN);
  hurtGoon(now);
}

static void addProgress(uint32_t now) {
  kevinActs(now);
  setProgress(progress + 1);
  if (progress == info().goal) win(now);
}

static void feedPolish(const gestures::ControllerSample &sample, uint32_t now) {
  const SwingStrength strength = swings.update(sample, now);
  if (strength == SwingStrength::None) return;
  if (strength == SwingStrength::TooSoft) {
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
  hurtGoon(now);
  addProgress(now);
}

void feedChallenge(const gestures::ControllerSample &sample, uint32_t now) {
  if (status != ChallengeStatus::Running) return;
  switch (challenge) {
    case Challenge::Polish:  feedPolish(sample, now); break;
    case Challenge::Sweep:   feedSweep(sample, now); break;
    case Challenge::Bouquet: feedBouquet(sample, now); break;
  }
}

// ---- Temps -------------------------------------------------------------------

// La jauge du bouquet redescend si le joueur tarde, et il a de moins en moins de temps.
static void updateBouquet(uint32_t now) {
  if (progress == 0 || now - lastShot < BOUQUET_PAUSE_MS - BOUQUET_PAUSE_STEP_MS * progress) return;
  lastShot = now;
  setProgress(progress - 1);
  showTrialMessage("PLUS VITE !", COLOR_RED);
}

static void showSecondsLeft(uint32_t seconds) {
  if (seconds == shownSeconds) return;
  shownSeconds = seconds;
  char text[24];
  snprintf(text, sizeof(text), "Défi : %u s", (unsigned)seconds);
  setTrialStatus(text);
}

static void updateTimer(uint32_t now) {
  const uint32_t elapsed = now - startTime;
  if (elapsed < CHALLENGE_MS) {
    showSecondsLeft((CHALLENGE_MS - elapsed + 999) / 1000);
    return;
  }
  Serial.println("TRIAL_BOSS challenge lost");
  status = ChallengeStatus::Lost;
  showTrialMessage("TROP MOU !", COLOR_RED);
}

ChallengeStatus updateChallenge(uint32_t now) {
  if (status != ChallengeStatus::Running) return status;
  if (challenge == Challenge::Bouquet) updateBouquet(now);
  else updateTimer(now);
  return status;
}
