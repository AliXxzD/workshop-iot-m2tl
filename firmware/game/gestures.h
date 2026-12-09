// Détection des gestes du contrôleur en forme de gourde.
// Le jeu appelle update() du détecteur de l'épreuve à chaque échantillon reçu (~50 par seconde).
// C++17 standard, sans Arduino ni allocation dynamique : testé sur Mac par tests/gestures_test.cpp.
//
// Depuis un ControllerPacket p reçu : recopier accel, gyro, joy_x, joy_y, button et sound champ à
// champ dans un ControllerSample, et passer à update() le millis() de la carte écran à la réception
// (p.ms repart de 0 si la gourde redémarre).
#pragma once

#include <cmath>
#include <cstdint>

namespace gestures {

// Échantillon du contrôleur : mêmes noms et types que ControllerPacket (firmware/controller).
struct ControllerSample {
  int16_t accel[3];   // x, y, z bruts du MPU6050, ±8 g : 4096 = 1 g
  int16_t gyro[3];    // x, y, z bruts du gyroscope (non utilisés par les détecteurs)
  uint16_t joy_x;     // 0-4095, ~2048 au repos
  uint16_t joy_y;     // 0-4095, ~2048 au repos
  uint8_t button;     // 1 = bouton du joystick enfoncé
  uint16_t sound;     // amplitude du micro sur 20 ms (0-4095)
};

// Axe de l'accéléromètre surveillé (indice dans accel). Strongest : l'axe dont la valeur absolue
// est la plus grande.
enum class Axis : uint8_t { X = 0, Y = 1, Z = 2, Strongest };

// ---- Seuils provisoires, à ajuster après mesure sur la gourde ---------------
// Unités : accélération en LSB bruts (4096 = 1 g), joystick et son en pas de l'ADC (0-4095),
// durées en ms.

constexpr int32_t ONE_G = 4096;        // gravité au repos
constexpr int32_t ADC_MAX = 4095;      // valeur maximale du joystick et du son
constexpr int32_t JOY_CENTER = 2048;   // joystick relâché

// Montage du MPU6050 dans la gourde (à vérifier) : gourde debout, la gravité est sur Z.
constexpr Axis VERTICAL_AXIS = Axis::Z;
constexpr Axis LATERAL_AXIS = Axis::X;   // gauche-droite
constexpr Axis FORWARD_AXIS = Axis::Y;   // vers l'avant (lancer du boss)

// 1. Coup sec (clous) et lancer (boss)
constexpr int32_t STRIKE_THRESHOLD = 12000;      // pic minimal sur l'axe surveillé (~2,9 g)
constexpr uint32_t STRIKE_REFRACTORY_MS = 300;   // pics ignorés après un coup

// 2. Cercle au joystick (ramoneur)
constexpr int32_t CIRCLE_DEADZONE = 800;   // rayon autour du centre : y revenir annule le tour en cours

// 3. Traire en rythme (vaches)
constexpr int32_t MILK_THRESHOLD = 1200;          // écart vertical au centre pour être "en haut" ou "en bas"
constexpr uint32_t MILK_TARGET_PERIOD_MS = 600;   // durée d'un aller-retour dans le rythme
constexpr uint32_t MILK_TOLERANCE_PCT = 25;       // écart accepté autour de la période cible, en %

// 4. Agitation du joystick (fleur)
constexpr int32_t AGITATE_DEADZONE = 1000;      // rayon autour du centre ignoré
constexpr uint32_t AGITATE_WINDOW_MS = 1000;    // fenêtre du rythme, bornée par le tampon (static_assert)

// 5. Frotter la lampe (oscillation latérale)
constexpr int32_t RUB_DEADBAND = 1200;   // amplitude minimale pour compter un frottement (~0,3 g)
constexpr int32_t RUB_GOOD_MIN = 3300;   // en dessous : trop mou (~0,8 g)
constexpr int32_t RUB_GOOD_MAX = 10000;  // au-dessus : trop fort (~2,4 g)

// 6 et 7. Micro : bruit de fond mesuré au début de l'épreuve, seuil = max(base x facteur, base + marge)
constexpr uint16_t NOISE_CALIBRATION_SAMPLES = 50;   // ~1 s de mesure du bruit de fond
constexpr int32_t SHOUT_FACTOR_PCT = 250;            // cri : base x 2,5 (salle bruyante)
constexpr int32_t SHOUT_MARGIN = 600;                // cri : base + 600 (salle calme)
constexpr uint32_t SHOUT_REFRACTORY_MS = 400;        // cris ignorés après un cri
constexpr int32_t BLOW_FACTOR_PCT = 180;             // souffle : base x 1,8
constexpr int32_t BLOW_MARGIN = 400;                 // souffle : base + 400
constexpr uint32_t BLOW_GAP_MS = 120;                // creux toléré sans couper le souffle
// Plafond du seuil, ~600 sous ADC_MAX : au-delà, seul un son qui sature le micro le dépasserait,
// la salle est donc signalée trop bruyante (tooNoisy).
constexpr int32_t SOUND_THRESHOLD_MAX = 3500;

// 8. Champagne (victoire)
constexpr int32_t SHAKE_DEADBAND = 2048;          // écart vertical minimal pour compter une secousse (0,5 g)
constexpr uint16_t CHAMPAGNE_SHAKES = 10;         // demi-secousses (vers le haut ou vers le bas) avant le bouchon
constexpr float CHAMPAGNE_TILT_DEG = 60.0f;       // inclinaison minimale par rapport à la verticale
constexpr uint32_t CHAMPAGNE_TILT_HOLD_MS = 200;  // durée minimale de l'inclinaison

// ---- Outils communs ----------------------------------------------------------

inline int32_t absValue(int32_t v) { return v < 0 ? -v : v; }

inline int32_t maxValue(int32_t a, int32_t b) { return a > b ? a : b; }

// Valeur signée de l'accéléromètre sur un axe.
inline int32_t axisValue(const ControllerSample& s, Axis axis) {
  if (axis != Axis::Strongest) return s.accel[static_cast<uint8_t>(axis)];
  int32_t strongest = s.accel[0];
  if (absValue(s.accel[1]) > absValue(strongest)) strongest = s.accel[1];
  if (absValue(s.accel[2]) > absValue(strongest)) strongest = s.accel[2];
  return strongest;
}

// Écart du joystick au centre, valeur bornée à 0-4095 (paquet corrompu).
inline int32_t joyOffset(uint16_t raw) {
  int32_t value = raw > ADC_MAX ? ADC_MAX : raw;
  return value - JOY_CENTER;
}

// Vrai si le point (dx, dy) est à moins de radius du centre.
inline bool isNearCenter(int32_t dx, int32_t dy, int32_t radius) {
  return dx * dx + dy * dy < radius * radius;
}

// Refuse un horodatage antérieur au précédent (échantillon en retard), y compris au retour à 0
// de millis() après 49 jours.
class SampleClock {
 public:
  bool accept(uint32_t nowMs) {
    if (hasTime_ && static_cast<int32_t>(nowMs - lastMs_) < 0) return false;
    hasTime_ = true;
    lastMs_ = nowMs;
    return true;
  }

 private:
  bool hasTime_ = false;
  uint32_t lastMs_ = 0;
};

// Angle entre la gourde et la verticale, en degrés (0 = debout, 90 = couchée), d'après la gravité.
inline float tiltDegrees(const ControllerSample& s) {
  float x = s.accel[0];
  float y = s.accel[1];
  float z = s.accel[2];
  float vertical = static_cast<float>(axisValue(s, VERTICAL_AXIS));
  float horizontalSquared = x * x + y * y + z * z - vertical * vertical;
  float horizontal = std::sqrt(horizontalSquared > 0.0f ? horizontalSquared : 0.0f);
  constexpr float DEGREES_PER_RADIAN = 57.29578f;
  return std::atan2(horizontal, vertical) * DEGREES_PER_RADIAN;
}

// ---- 1. Coup sec (clous) et lancer vers l'avant (boss, axe FORWARD_AXIS) ----

class StrikeDetector {
 public:
  explicit StrikeDetector(Axis axis = Axis::Strongest) : axis_(axis) {}

  // Renvoie true au moment d'un coup.
  bool update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return false;
    if (hasStruck_ && nowMs - lastStrikeMs_ < STRIKE_REFRACTORY_MS) return false;
    if (absValue(axisValue(s, axis_)) < STRIKE_THRESHOLD) return false;
    hasStruck_ = true;
    lastStrikeMs_ = nowMs;
    strikes_++;
    return true;
  }

  uint16_t strikes() const { return strikes_; }

 private:
  Axis axis_;
  SampleClock clock_;
  bool hasStruck_ = false;
  uint32_t lastStrikeMs_ = 0;
  uint16_t strikes_ = 0;
};

// ---- 2. Cercle au joystick (ramoneur) ---------------------------------------
// Un tour = 4 changements de quadrant dans le même sens, sans repasser par le centre.

class CircleDetector {
 public:
  // Renvoie true à chaque tour complet.
  bool update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return false;
    int32_t dx = joyOffset(s.joy_x);
    int32_t dy = joyOffset(s.joy_y);
    if (isNearCenter(dx, dy, CIRCLE_DEADZONE)) {
      restart();
      return false;
    }
    int8_t q = quadrant(dx, dy);
    if (q == lastQuadrant_) return false;
    int8_t step = stepBetween(lastQuadrant_, q);
    lastQuadrant_ = q;
    if (step == 0) {
      restartFrom(q);
      return false;
    }
    if (step != direction_) {
      direction_ = step;
      steps_ = 0;
    }
    steps_++;
    if (steps_ < 4) return false;
    steps_ = 0;
    turns_++;
    return true;
  }

  uint16_t turns() const { return turns_; }

 private:
  // Quadrants numérotés 0 à 3 dans le sens trigonométrique.
  static int8_t quadrant(int32_t dx, int32_t dy) {
    if (dx >= 0 && dy >= 0) return 0;
    if (dx < 0 && dy >= 0) return 1;
    if (dx < 0) return 2;
    return 3;
  }

  // +1 ou -1 pour un quadrant voisin, 0 sinon (départ, ou quadrant opposé sauté).
  static int8_t stepBetween(int8_t from, int8_t to) {
    if (from < 0) return 0;
    int8_t diff = static_cast<int8_t>((to - from + 4) % 4);
    if (diff == 1) return 1;
    if (diff == 3) return -1;
    return 0;
  }

  void restart() { restartFrom(-1); }

  void restartFrom(int8_t q) {
    lastQuadrant_ = q;
    direction_ = 0;
    steps_ = 0;
  }

  SampleClock clock_;
  int8_t lastQuadrant_ = -1;
  int8_t direction_ = 0;
  uint8_t steps_ = 0;
  uint16_t turns_ = 0;
};

// ---- 3. Traire en rythme (vaches) -------------------------------------------
// Un aller-retour = haut, bas, haut ; sa période est comparée au rythme cible.

enum class Beat : uint8_t { None, TooSlow, OnBeat, TooFast };

class MilkingDetector {
 public:
  // Renvoie le verdict à chaque aller-retour complet, Beat::None sinon.
  Beat update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return Beat::None;
    int32_t dy = joyOffset(s.joy_y);
    if (dy < -MILK_THRESHOLD) {
      side_ = Side::Down;
      return Beat::None;
    }
    if (dy <= MILK_THRESHOLD || side_ == Side::Up) return Beat::None;

    // Arrivée en haut
    bool completesStroke = side_ == Side::Down && hasBeenUp_;
    uint32_t periodMs = nowMs - lastUpMs_;
    side_ = Side::Up;
    hasBeenUp_ = true;
    lastUpMs_ = nowMs;
    if (!completesStroke) return Beat::None;   // premier passage en haut : début de la mesure
    strokes_++;
    return judge(periodMs);
  }

  uint16_t strokes() const { return strokes_; }

 private:
  enum class Side : uint8_t { Unknown, Up, Down };

  static Beat judge(uint32_t periodMs) {
    constexpr uint32_t tolerance = MILK_TARGET_PERIOD_MS * MILK_TOLERANCE_PCT / 100;
    if (periodMs > MILK_TARGET_PERIOD_MS + tolerance) return Beat::TooSlow;
    if (periodMs + tolerance < MILK_TARGET_PERIOD_MS) return Beat::TooFast;
    return Beat::OnBeat;
  }

  SampleClock clock_;
  Side side_ = Side::Unknown;
  bool hasBeenUp_ = false;
  uint32_t lastUpMs_ = 0;
  uint16_t strokes_ = 0;
};

// ---- 4. Agitation du joystick (fleur) ---------------------------------------
// Un changement de sens = le joystick passe du côté opposé à sa dernière direction.

class AgitationDetector {
 public:
  // Renvoie true à chaque changement de sens.
  bool update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return false;
    int32_t dx = joyOffset(s.joy_x);
    int32_t dy = joyOffset(s.joy_y);
    if (isNearCenter(dx, dy, AGITATE_DEADZONE)) return false;
    if (!hasDirection_) {
      rememberDirection(dx, dy);
      return false;
    }
    if (dx * lastDx_ + dy * lastDy_ >= 0) return false;   // même côté
    rememberDirection(dx, dy);
    reversalTimes_[nextSlot_] = nowMs;
    nextSlot_ = (nextSlot_ + 1) % MAX_REVERSALS;
    if (storedReversals_ < MAX_REVERSALS) storedReversals_++;
    return true;
  }

  // Allers-retours par seconde sur la dernière fenêtre (2 changements de sens = 1 aller-retour).
  float strokesPerSecond(uint32_t nowMs) const {
    uint8_t recent = 0;
    for (uint8_t i = 0; i < storedReversals_; i++) {
      if (nowMs - reversalTimes_[i] < AGITATE_WINDOW_MS) recent++;
    }
    return recent / 2.0f * 1000.0f / static_cast<float>(AGITATE_WINDOW_MS);
  }

 private:
  // Un changement de sens au plus par échantillon, un échantillon toutes les 20 ms (50 par seconde) :
  // le tampon doit contenir tous les changements de sens d'une fenêtre.
  static constexpr uint32_t SAMPLE_INTERVAL_MS = 20;
  static constexpr uint8_t MAX_REVERSALS = 64;
  static_assert(AGITATE_WINDOW_MS <= MAX_REVERSALS * SAMPLE_INTERVAL_MS,
                "AGITATE_WINDOW_MS trop longue pour le tampon reversalTimes_");

  void rememberDirection(int32_t dx, int32_t dy) {
    hasDirection_ = true;
    lastDx_ = dx;
    lastDy_ = dy;
  }

  SampleClock clock_;
  bool hasDirection_ = false;
  int32_t lastDx_ = 0;
  int32_t lastDy_ = 0;
  uint32_t reversalTimes_[MAX_REVERSALS] = {};
  uint8_t nextSlot_ = 0;
  uint8_t storedReversals_ = 0;
};

// ---- 5. Frotter la lampe ; sert aussi aux secousses du champagne ------------
// Oscillation sur un axe, mesurée autour de sa moyenne lente (la gourde peut être penchée).
// La moyenne part du premier échantillon : créer le détecteur gourde immobile.
// Un mouvement est compté à chaque changement de sens, avec sa force (pic du mouvement).

enum class SwingStrength : uint8_t { None, TooSoft, Good, TooHard };

class SwingDetector {
 public:
  explicit SwingDetector(Axis axis = LATERAL_AXIS, int32_t deadband = RUB_DEADBAND,
                         int32_t goodMin = RUB_GOOD_MIN, int32_t goodMax = RUB_GOOD_MAX)
      : axis_(axis), deadband_(deadband), goodMin_(goodMin), goodMax_(goodMax) {}

  // Renvoie la force du mouvement qui vient de finir, SwingStrength::None sinon.
  SwingStrength update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return SwingStrength::None;
    int32_t a = removeBaseline(axisValue(s, axis_));
    int8_t side = sideOf(a);
    if (side == 0 || side == side_) {
      peak_ = maxValue(peak_, absValue(a));
      return SwingStrength::None;
    }
    SwingStrength result = side_ == 0 ? SwingStrength::None : classify(peak_);
    side_ = side;
    peak_ = absValue(a);
    if (result != SwingStrength::None) swings_++;
    return result;
  }

  uint16_t swings() const { return swings_; }

 private:
  // Plus la valeur est grande, plus la moyenne suit lentement (64 échantillons ~ 1,3 s).
  static constexpr int32_t BASELINE_SMOOTHING = 64;

  int32_t removeBaseline(int32_t raw) {
    if (!hasBaseline_) {
      baseline_ = raw;
      hasBaseline_ = true;
    }
    baseline_ += (raw - baseline_) / BASELINE_SMOOTHING;
    return raw - baseline_;
  }

  int8_t sideOf(int32_t a) const {
    if (a > deadband_) return 1;
    if (a < -deadband_) return -1;
    return 0;
  }

  SwingStrength classify(int32_t peak) const {
    if (peak < goodMin_) return SwingStrength::TooSoft;
    if (peak > goodMax_) return SwingStrength::TooHard;
    return SwingStrength::Good;
  }

  Axis axis_;
  int32_t deadband_;
  int32_t goodMin_;
  int32_t goodMax_;
  SampleClock clock_;
  bool hasBaseline_ = false;
  int32_t baseline_ = 0;
  int8_t side_ = 0;
  int32_t peak_ = 0;
  uint16_t swings_ = 0;
};

// ---- 6 et 7. Micro : bruit de fond ------------------------------------------

// Moyenne du son sur les premiers échantillons de l'épreuve.
class NoiseCalibration {
 public:
  // Renvoie true quand la calibration est terminée.
  bool update(const ControllerSample& s) {
    if (done()) return true;
    sum_ += s.sound;
    count_++;
    return done();
  }

  bool done() const { return count_ >= NOISE_CALIBRATION_SAMPLES; }

  int32_t baseline() const { return count_ == 0 ? 0 : static_cast<int32_t>(sum_ / count_); }

 private:
  uint32_t sum_ = 0;
  uint16_t count_ = 0;
};

// Seuil de détection du son ; tooNoisy : calibration inutilisable, le jeu peut l'afficher.
struct SoundThreshold {
  int32_t level;
  bool tooNoisy;
};

// Le plus haut de base x facteur (salle bruyante) et base + marge (salle calme),
// plafonné à SOUND_THRESHOLD_MAX pour rester atteignable.
inline SoundThreshold soundThreshold(int32_t baseline, int32_t factorPct, int32_t margin) {
  int32_t level = maxValue(baseline * factorPct / 100, baseline + margin);
  if (level > SOUND_THRESHOLD_MAX) return {SOUND_THRESHOLD_MAX, true};
  return {level, false};
}

// ---- 6. Cri (moutons) -------------------------------------------------------
// Un cri = le son dépasse le seuil ; il faut repasser sous le seuil avant le cri suivant.
// Un souffle long compte aussi comme un cri : accepté, il fait fuir les moutons de la même façon.

class ShoutDetector {
 public:
  explicit ShoutDetector(int32_t threshold) : threshold_(threshold) {}

  // Renvoie true au début d'un cri.
  bool update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return false;
    if (s.sound <= threshold_) {
      armed_ = true;
      return false;
    }
    bool wasArmed = armed_;
    armed_ = false;
    if (!wasArmed) return false;
    if (hasShouted_ && nowMs - lastShoutMs_ < SHOUT_REFRACTORY_MS) return false;
    hasShouted_ = true;
    lastShoutMs_ = nowMs;
    shouts_++;
    return true;
  }

  uint16_t shouts() const { return shouts_; }

 private:
  int32_t threshold_;
  SampleClock clock_;
  bool armed_ = true;
  bool hasShouted_ = false;
  uint32_t lastShoutMs_ = 0;
  uint16_t shouts_ = 0;
};

// ---- 7. Souffle long (ballon) -----------------------------------------------

class BlowDetector {
 public:
  explicit BlowDetector(int32_t threshold) : threshold_(threshold) {}

  // Renvoie true tant que le joueur souffle.
  bool update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return blowing_;
    if (s.sound > threshold_) {
      if (!blowing_) {
        blowing_ = true;
        startMs_ = nowMs;
      }
      lastLoudMs_ = nowMs;
    } else if (blowing_ && nowMs - lastLoudMs_ > BLOW_GAP_MS) {
      blowing_ = false;
    }
    return blowing_;
  }

  bool blowing() const { return blowing_; }

  // Durée du souffle en cours, ou du dernier souffle terminé, en ms.
  uint32_t durationMs() const { return lastLoudMs_ - startMs_; }

 private:
  int32_t threshold_;
  SampleClock clock_;
  bool blowing_ = false;
  uint32_t startMs_ = 0;
  uint32_t lastLoudMs_ = 0;
};

// ---- 8. Champagne (victoire) ------------------------------------------------
// Secousses verticales jusqu'au nombre demandé, puis inclinaison tenue : le bouchon saute.
// Une demi-secousse = un mouvement vers le haut ou vers le bas. Pencher la gourde change la
// gravité sur l'axe vertical et peut compter comme une demi-secousse.

enum class ChampagneState : uint8_t { Shaking, Ready, Popped };

class ChampagneDetector {
 public:
  ChampagneState update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return state_;
    if (state_ == ChampagneState::Shaking) {
      shakes_.update(s, nowMs);
      if (shakes_.swings() >= CHAMPAGNE_SHAKES) state_ = ChampagneState::Ready;
      return state_;
    }
    if (state_ == ChampagneState::Popped) return state_;
    if (tiltDegrees(s) < CHAMPAGNE_TILT_DEG) {
      tilting_ = false;
      return state_;
    }
    if (!tilting_) {
      tilting_ = true;
      tiltStartMs_ = nowMs;
    }
    if (nowMs - tiltStartMs_ >= CHAMPAGNE_TILT_HOLD_MS) state_ = ChampagneState::Popped;
    return state_;
  }

  uint16_t shakes() const { return shakes_.swings(); }

 private:
  // Seule compte la secousse, pas sa force : plage "bonne" sans limite.
  SwingDetector shakes_{VERTICAL_AXIS, SHAKE_DEADBAND, 0, INT32_MAX};
  SampleClock clock_;
  ChampagneState state_ = ChampagneState::Shaking;
  bool tilting_ = false;
  uint32_t tiltStartMs_ = 0;
};

}  // namespace gestures
