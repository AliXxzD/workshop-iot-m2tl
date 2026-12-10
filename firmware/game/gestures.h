// Détection des gestes du contrôleur en forme de gourde.
// Le jeu appelle update() du détecteur de l'épreuve à chaque échantillon reçu (~50 par seconde).
// C++17 standard, sans Arduino ni allocation dynamique : testé sur Mac par tests/gestures_test.cpp.
//
// Depuis un ControllerPacket p reçu : recopier accel, gyro, joy_x, joy_y, button et sound champ à
// champ dans un ControllerSample, et passer à update() le millis() de la carte écran à la réception
// (p.ms repart de 0 si la gourde redémarre).
#pragma once

#include <algorithm>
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

// ---- Seuils, d'après nos mesures sur la banane ------------------------------
// Unités : accélération en LSB bruts (4096 = 1 g), joystick et son en pas de l'ADC (0-4095),
// durées en ms.

constexpr int32_t ONE_G = 4096;        // gravité au repos
constexpr float CALM_TOLERANCE = 0.25f;   // écart à 1 g accepté d'une banane tenue sans secousse
constexpr int32_t ADC_MAX = 4095;      // valeur maximale du joystick et du son
constexpr int32_t JOY_CENTER = 2048;   // joystick relâché

// Montage du MPU6050 dans la banane, d'après nos mesures : les gestes se voient surtout sur Y, dans
// toutes les directions. La prise en main change beaucoup : aucun angle absolu n'est fiable.
constexpr Axis VERTICAL_AXIS = Axis::Y;
constexpr Axis LATERAL_AXIS = Axis::Y;   // gauche-droite
constexpr Axis FORWARD_AXIS = Axis::Y;   // vers l'avant (lancer du boss)

// 1. Coup sec (clous) et lancer (boss)
constexpr int32_t STRIKE_THRESHOLD = 12000;      // pic minimal sur l'axe surveillé (~2,9 g)
constexpr uint32_t STRIKE_REFRACTORY_MS = 300;   // pics ignorés après un coup

// 2. Cercle au joystick (ramoneur)
constexpr int32_t CIRCLE_DEADZONE = 800;   // rayon autour du centre : y revenir annule le tour en cours

// 4. Agitation du joystick (fleur)
constexpr int32_t AGITATE_DEADZONE = 1000;      // rayon autour du centre ignoré
constexpr uint32_t AGITATE_WINDOW_MS = 1000;    // fenêtre du rythme, bornée par le tampon (static_assert)

// 5. Frotter la lampe (oscillation latérale) ; pics mesurés vers 15000
constexpr int32_t RUB_DEADBAND = 3000;   // amplitude minimale pour compter un frottement
constexpr int32_t RUB_GOOD_MIN = 4500;   // en dessous : trop mou
constexpr int32_t RUB_GOOD_MAX = 26000;  // au-dessus : trop fort

// 6. Micro. Le seuil se place entre le bruit de la salle et le niveau du joueur ; l'écart
// entre les deux est mesuré par l'étalonnage.
constexpr int NOISE_SAMPLES = 100;             // ~2 s de mesure du bruit
constexpr int NOISE_PERCENTILE = 90;           // niveau haut du bruit : 90 % des échantillons sont dessous
constexpr int VOICE_SAMPLES = 15;              // ~300 ms : passage où le joueur est le plus fort
constexpr int32_t SOUND_MAX = 1865;            // le micro sature là, d'après nos mesures
constexpr int32_t VOICE_MIN_GAP = 300;         // écart plus petit : le joueur n'est pas assez fort
constexpr int32_t THRESHOLD_GAP_PCT = 60;      // seuil = bruit + 60 % de l'écart...
constexpr int32_t THRESHOLD_MARGIN = 500;      // ... mais au moins bruit + 500
constexpr int32_t THRESHOLD_VOICE_PCT = 92;    // ... et au plus 92 % du niveau du joueur
constexpr int32_t THRESHOLD_MIN = 1100;        // une conversation reste presque toujours dessous
constexpr int32_t THRESHOLD_MAX = 1650;        // un souffle franc passe toujours dessus

constexpr int BLOW_WINDOW = 12;                // un souffle dure : sur ces ~250 ms...
constexpr int BLOW_START_LOUD = 10;            // ... il commence si presque tous les échantillons sont forts
constexpr int BLOW_STOP_LOUD = 6;              // ... et s'arrête s'il en reste moins de la moitié

// 8. Champagne (victoire)
constexpr int32_t SHAKE_DEADBAND = 5000;          // écart minimal pour compter une secousse
constexpr uint16_t CHAMPAGNE_SHAKES = 10;         // demi-secousses (vers le haut ou vers le bas) avant le bouchon
constexpr float CHAMPAGNE_TILT_DEG = 60.0f;       // inclinaison minimale par rapport à la pose de départ
constexpr uint32_t CHAMPAGNE_TILT_HOLD_MS = 200;  // durée minimale de l'inclinaison
constexpr int CHAMPAGNE_POSE_SAMPLES = 25;        // ~0,5 s de mesure de la pose de départ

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

// Accélération sur les trois axes.
struct Vector {
  float x, y, z;
};

// Gravité : moyenne glissante de l'accélération, où les secousses s'annulent.
class GravityFilter {
 public:
  void update(const ControllerSample& s) {
    if (!hasValue_) value_ = {float(s.accel[0]), float(s.accel[1]), float(s.accel[2])};
    hasValue_ = true;
    value_.x += (s.accel[0] - value_.x) / SMOOTHING;
    value_.y += (s.accel[1] - value_.y) / SMOOTHING;
    value_.z += (s.accel[2] - value_.z) / SMOOTHING;
  }

  const Vector& value() const { return value_; }

 private:
  static constexpr float SMOOTHING = 16;   // échantillons (~0,3 s)

  bool hasValue_ = false;
  Vector value_ = {0, 0, float(ONE_G)};
};

// Vrai si l'accélération est proche de 1 g : la banane n'est pas secouée.
inline bool isCalm(const ControllerSample& s) {
  float norm = std::hypot(float(s.accel[0]), float(s.accel[1]), float(s.accel[2]));
  return std::fabs(norm - ONE_G) <= ONE_G * CALM_TOLERANCE;
}

// Angle entre deux directions, en degrés.
inline float angleBetween(const Vector& a, const Vector& b) {
  Vector cross = {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
  float dot = a.x * b.x + a.y * b.y + a.z * b.z;
  constexpr float DEGREES_PER_RADIAN = 57.29578f;
  return std::atan2(std::hypot(cross.x, cross.y, cross.z), dot) * DEGREES_PER_RADIAN;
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
  // Plus la valeur est grande, plus la moyenne suit lentement (50 échantillons = 1 s).
  static constexpr int32_t BASELINE_SMOOTHING = 50;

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

// ---- 6. Micro : étalonnage --------------------------------------------------

// Valeur qui a pct % des autres en dessous d'elle.
template <int MAX_COUNT>
int32_t percentile(const uint16_t (&values)[MAX_COUNT], int count, int pct) {
  uint16_t sorted[MAX_COUNT];
  std::copy(values, values + count, sorted);
  std::sort(sorted, sorted + count);
  return sorted[(count - 1) * pct / 100];
}

// Bruit de la salle : niveau haut des premiers échantillons.
class NoiseMeter {
 public:
  void update(const ControllerSample& s) {
    if (!done()) sounds_[count_++] = s.sound;
  }

  bool done() const { return count_ >= NOISE_SAMPLES; }

  int32_t level() const { return count_ == 0 ? 0 : percentile(sounds_, count_, NOISE_PERCENTILE); }

 private:
  uint16_t sounds_[NOISE_SAMPLES] = {};
  int count_ = 0;
};

// Niveau du joueur : médiane de son passage le plus fort. Un bruit plus bref ne compte pas.
class VoiceMeter {
 public:
  void update(const ControllerSample& s) {
    lastSounds_[count_++ % VOICE_SAMPLES] = s.sound;
    if (count_ >= VOICE_SAMPLES) best_ = maxValue(best_, percentile(lastSounds_, VOICE_SAMPLES, 50));
  }

  int32_t level() const { return best_; }

 private:
  uint16_t lastSounds_[VOICE_SAMPLES] = {};
  int count_ = 0;
  int32_t best_ = 0;
};

// Seuil de détection du son ; voiceGap : écart entre le joueur et le bruit, 0 s'il est inconnu.
inline int32_t soundThreshold(int32_t noise, int32_t voiceGap) {
  int32_t level = noise + maxValue(THRESHOLD_MARGIN, voiceGap * THRESHOLD_GAP_PCT / 100);
  if (voiceGap > 0) level = std::min(level, (noise + voiceGap) * THRESHOLD_VOICE_PCT / 100);
  return std::clamp(level, THRESHOLD_MIN, THRESHOLD_MAX);
}

// ---- 6. Souffle long (ballon) -----------------------------------------------
// Un souffle commence quand presque tous les derniers échantillons dépassent le seuil.

class BlowDetector {
 public:
  explicit BlowDetector(int32_t threshold) : threshold_(threshold) {}

  // Renvoie true tant que le joueur souffle.
  bool update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return blowing_;
    wasLoud_[next_] = s.sound > threshold_;
    next_ = (next_ + 1) % BLOW_WINDOW;
    const int loudCount = std::count(wasLoud_, wasLoud_ + BLOW_WINDOW, true);
    if (loudCount >= BLOW_START_LOUD) blowing_ = true;
    if (loudCount < BLOW_STOP_LOUD) blowing_ = false;
    return blowing_;
  }

  bool blowing() const { return blowing_; }

 private:
  int32_t threshold_;
  SampleClock clock_;
  bool wasLoud_[BLOW_WINDOW] = {};   // derniers échantillons
  int next_ = 0;
  bool blowing_ = false;
};

// ---- 8. Champagne (victoire) ------------------------------------------------
// Secousses verticales jusqu'au nombre demandé, puis inclinaison tenue : le bouchon saute.
// Une demi-secousse = un mouvement vers le haut ou vers le bas. L'inclinaison se mesure depuis la
// pose de départ : créer le détecteur au début de l'épreuve.

enum class ChampagneState : uint8_t { Shaking, Ready, Popped };

class ChampagneDetector {
 public:
  ChampagneState update(const ControllerSample& s, uint32_t nowMs) {
    if (!clock_.accept(nowMs)) return state_;
    bool calm = isCalm(s);
    if (calm) updateGravity(s);   // une secousse fausserait la gravité
    if (state_ == ChampagneState::Shaking) {
      shakes_.update(s, nowMs);
      if (shakes_.swings() >= CHAMPAGNE_SHAKES) state_ = ChampagneState::Ready;
      return state_;
    }
    if (state_ == ChampagneState::Popped) return state_;
    if (!calm || angleBetween(startGravity_, gravity_.value()) < CHAMPAGNE_TILT_DEG) {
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
  void updateGravity(const ControllerSample& s) {
    gravity_.update(s);
    if (state_ != ChampagneState::Shaking || poseSamples_ >= CHAMPAGNE_POSE_SAMPLES) return;
    poseSamples_++;
    startGravity_ = gravity_.value();
  }

  // Seule compte la secousse, pas sa force : plage "bonne" sans limite.
  SwingDetector shakes_{VERTICAL_AXIS, SHAKE_DEADBAND, 0, INT32_MAX};
  SampleClock clock_;
  GravityFilter gravity_;
  Vector startGravity_ = {0, 0, float(ONE_G)};
  int poseSamples_ = 0;
  ChampagneState state_ = ChampagneState::Shaking;
  bool tilting_ = false;
  uint32_t tiltStartMs_ = 0;
};

}  // namespace gestures
