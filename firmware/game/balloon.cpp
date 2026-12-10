// Épreuve du clown : souffler pour gonfler le ballon, et le garder dans le vert sans l'éclater.
#include "trial.h"

#include <Arduino.h>
#include <algorithm>
#include "actors.h"
#include "balloon_scene.h"
#include "ui.h"

// ---- Réglages (zone verte : balloon_scene.h) -----------------------------------
static const uint32_t TRIAL_MS = 26000;
static const uint32_t POP_PENALTY_MS = 3000;  // temps perdu quand le ballon éclate
static const float RISE_PER_S = 34;           // pression gagnée en soufflant, en % par seconde
static const float FALL_PER_S = 26;           // pression perdue sinon
static const uint32_t GREEN_GOAL_MS = 3500;   // temps cumulé dans le vert pour gagner
static const uint32_t SNEEZE_AFTER_MS = 1200; // temps dans le vert avant l'éternuement du clown
static const uint32_t SNEEZE_WARNING_MS = 700;
static const float SNEEZE_LOSS = 25;          // pression perdue quand le clown éternue
static const uint32_t POP_MS = 700;
static const uint32_t TWIST_MS = 1000;        // le clown tord le ballon
static const uint32_t SWORD_MS = 1200;        // le sabre est montré
static const int TWIST_SHAKE = 6;
static const uint32_t PUSH_MS = 150;          // élan de Kevin, répété tant qu'il souffle
static const uint32_t SAMPLE_TIMEOUT_MS = 300;   // manette muette : le souffle s'arrête
static const float EASING_PER_S = 12;         // vitesse à laquelle l'affichage rejoint la pression

// ---- État --------------------------------------------------------------------
enum class Phase { Blowing, Popped, Twisting, Sword };
enum class Zone { Low, Green, High };
enum class Sneeze { Waiting, Coming, Done };

static Phase phase;
static uint32_t phaseStart;
static uint32_t lastUpdate;
static float pressure;         // de 0 à 100
static float shownPressure;    // rejoint la pression en douceur
static uint32_t greenMs;       // temps cumulé dans le vert
static Zone zone;
static Sneeze sneeze;
static uint32_t sneezeStart;
static uint32_t lastPush;
static int shownProgress;      // avancement affiché, en %
static gestures::BlowDetector detector(0);
static uint32_t lastSampleTime;

static void enterPhase(Phase next, uint32_t now) {
  phase = next;
  phaseStart = now;
}

// ---- Affichage ---------------------------------------------------------------

// Rapproche l'affichage de la pression ; le ballon tremble près de la limite.
static void drawPressure(uint32_t now, uint32_t elapsed) {
  shownPressure += (pressure - shownPressure) * std::min(1.0f, elapsed * EASING_PER_S / 1000);
  showPressure(shownPressure);
  placeBalloon(shownPressure, pressure > GREEN_HIGH ? 4 : pressure > GREEN_LOW ? 1 : 0, now);
}

// Kevin gonfle les joues et s'élance tant que le joueur souffle.
static void drawKevin(bool isKevinBlowing, uint32_t now) {
  drawBreath(isKevinBlowing, now);
  if (!isKevinBlowing || now - lastPush < PUSH_MS) return;
  lastPush = now;
  kevinActs(now);
}

// Affiche l'avancement par pas de 10 %.
static void showProgress() {
  const int progress = std::min(greenMs, GREEN_GOAL_MS) * 10 / GREEN_GOAL_MS * 10;
  if (progress == shownProgress) return;
  shownProgress = progress;
  char text[24];
  snprintf(text, sizeof(text), "Dans le vert : %d %%", progress);
  setTrialStatus(text);
}

// ---- Déroulement -------------------------------------------------------------

// Reprend avec un ballon dégonflé.
static void startBlowing(uint32_t now) {
  pressure = shownPressure = 0;
  greenMs = 0;
  zone = Zone::Low;
  shownProgress = -1;
  lastUpdate = now;
  showFreshBalloon();
  showProgress();
  enterPhase(Phase::Blowing, now);
}

static void startBalloon(uint32_t now) {
  const gestures::SoundThreshold threshold =
      gestures::soundThreshold(roomNoise(), gestures::BLOW_FACTOR_PCT, gestures::BLOW_MARGIN);
  Serial.printf("TRIAL_BALLOON threshold %d%s\n", (int)threshold.level, threshold.tooNoisy ? " too noisy" : "");
  detector = gestures::BlowDetector(threshold.level);
  sneeze = Sneeze::Waiting;
  lastPush = now;
  startBlowing(now);
}

static void feedBalloon(const gestures::ControllerSample &sample, uint32_t now) {
  detector.update(sample, now);
  lastSampleTime = now;
}

// Faux si la manette ne répond plus : le détecteur garderait alors son dernier état.
static bool isBlowing(uint32_t now) { return detector.blowing() && now - lastSampleTime < SAMPLE_TIMEOUT_MS; }

static Zone zoneOf(float value) {
  if (value < GREEN_LOW) return Zone::Low;
  return value <= GREEN_HIGH ? Zone::Green : Zone::High;
}

// Petit mot à chaque changement de zone, sauf quand le clown va éternuer.
static void updateZone() {
  const Zone previous = zone;
  zone = zoneOf(pressure);
  if (zone == previous || sneeze == Sneeze::Coming) return;
  if (zone == Zone::Green) showTrialMessage("TIENS BON !", COLOR_GREEN);
  if (zone == Zone::High) showTrialMessage("DOUCEMENT !", COLOR_RED);
  if (zone == Zone::Low) showTrialMessage("ÇA RAMOLLIT...", COLOR_RED);
}

static void sneezeNow(uint32_t now) {
  Serial.println("TRIAL_BALLOON sneeze");
  sneeze = Sneeze::Done;
  pressure = std::max(0.0f, pressure - SNEEZE_LOSS);
  zone = zoneOf(pressure);
  showTrialMessage("ATCHOUM !", COLOR_RED);
  showSneeze();
  guardianSuffers(now);
}

// Surprise : le clown éternue une fois et dégonfle un peu le ballon.
static void updateSneeze(uint32_t now) {
  if (sneeze == Sneeze::Waiting && zone == Zone::Green && greenMs >= SNEEZE_AFTER_MS) {
    sneeze = Sneeze::Coming;
    sneezeStart = now;
    showTrialMessage("Ah... ah...", COLOR_BLACK);
  }
  if (sneeze == Sneeze::Coming && now - sneezeStart >= SNEEZE_WARNING_MS) sneezeNow(now);
}

static void popBalloon(uint32_t now) {
  Serial.println("TRIAL_BALLOON pop");
  if (sneeze == Sneeze::Coming) sneeze = Sneeze::Waiting;
  loseTrialTime(POP_PENALTY_MS);
  showTrialMessage("PAF ! -3 s", COLOR_RED);
  showPoppedBalloon();
  guardianLaughs(now);
  enterPhase(Phase::Popped, now);
}

static void startTwisting(uint32_t now) {
  Serial.println("TRIAL_BALLOON inflated");
  showTrialMessage("COUIC COUIC", COLOR_BLACK);
  enterPhase(Phase::Twisting, now);
}

static void showSword(uint32_t now) {
  showTrialMessage("EN GARDE !", COLOR_GREEN);
  showBalloonSword();
  guardianSuffers(now);
  enterPhase(Phase::Sword, now);
}

static void updateBlowing(uint32_t now) {
  const uint32_t elapsed = now - lastUpdate;
  lastUpdate = now;
  const float change = (isBlowing(now) ? RISE_PER_S : -FALL_PER_S) * elapsed / 1000;
  pressure = std::max(0.0f, pressure + change);
  if (pressure > 100) {
    popBalloon(now);
    return;
  }
  updateZone();
  updateSneeze(now);
  drawPressure(now, elapsed);
  if (zone != Zone::Green) return;
  greenMs += elapsed;
  showProgress();
  if (greenMs >= GREEN_GOAL_MS) startTwisting(now);
}

static TrialStatus updateBalloon(uint32_t now) {
  updateActors(now);
  drawKevin(phase == Phase::Blowing && isBlowing(now), now);

  const uint32_t elapsed = now - phaseStart;
  switch (phase) {
    case Phase::Blowing:
      updateBlowing(now);
      break;
    case Phase::Popped:
      if (elapsed >= POP_MS) startBlowing(now);
      break;
    case Phase::Twisting:
      placeBalloon(shownPressure, TWIST_SHAKE, now);
      if (elapsed >= TWIST_MS) showSword(now);
      break;
    case Phase::Sword:
      if (elapsed >= SWORD_MS) return TrialStatus::Won;
      break;
  }
  const bool isSculpting = phase == Phase::Twisting || phase == Phase::Sword;
  return isSculpting ? TrialStatus::Winning : TrialStatus::Playing;
}

const Trial BALLOON_TRIAL = {
  .name = "BALLOON",
  .background = "clown",
  .instructions = narration("Souffle dans la banane pour gonfler le ballon.\n"
                            "Reste dans le vert... ne pars pas trop tôt ! (clavier : C)"),
  .failure = dialogue(CLOWN, "Laisse... Avec moi, ça finit toujours par retomber."),
  .durationMs = TRIAL_MS,
  .timeoutWins = false,
  .show = createBalloonScene,
  .start = startBalloon,
  .feed = feedBalloon,
  .update = updateBalloon,
};
