// Tests des détecteurs de gestes, sans framework.
// mkdir -p build && clang++ -std=c++17 -Wall -Wextra -Werror tests/gestures_test.cpp -o build/gestures_test && ./build/gestures_test

#include <cstdio>

#include "../firmware/gestures/gestures.h"

using namespace gestures;

static int failures = 0;

// Affiche le test et la condition en échec, sans arrêter les autres tests.
#define CHECK(cond)                                                    \
  do {                                                                 \
    if (!(cond)) {                                                     \
      std::printf("ECHEC %s (ligne %d) : %s\n", __func__, __LINE__, #cond); \
      failures++;                                                      \
    }                                                                  \
  } while (0)

constexpr uint32_t SAMPLE_PERIOD_MS = 20;   // 50 échantillons par seconde

// Gourde debout et immobile, joystick relâché, silence.
static ControllerSample resting() {
  ControllerSample s{};
  s.accel[2] = ONE_G;
  s.joy_x = JOY_CENTER;
  s.joy_y = JOY_CENTER;
  return s;
}

static ControllerSample joystick(int32_t dx, int32_t dy) {
  ControllerSample s = resting();
  s.joy_x = static_cast<uint16_t>(JOY_CENTER + dx);
  s.joy_y = static_cast<uint16_t>(JOY_CENTER + dy);
  return s;
}

static ControllerSample withSound(uint16_t sound) {
  ControllerSample s = resting();
  s.sound = sound;
  return s;
}

// ---- 1. Coup sec ------------------------------------------------------------

static void test_strike_detected_once_with_refractory() {
  StrikeDetector strike;
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) CHECK(!strike.update(resting(), now));
  ControllerSample hit = resting();
  hit.accel[0] = 14000;
  CHECK(strike.update(hit, now));
  CHECK(!strike.update(hit, now + 50));    // second pic 50 ms après : ignoré
  CHECK(strike.update(hit, now + 400));    // après la période réfractaire : compté
  CHECK(strike.strikes() == 2);
}

static void test_strike_rejects_weak_peak() {
  StrikeDetector strike;
  ControllerSample bump = resting();
  bump.accel[0] = 6000;
  CHECK(!strike.update(bump, 0));
  bump.accel[0] = -6000;
  CHECK(!strike.update(bump, 1000));
  CHECK(strike.strikes() == 0);
}

static void test_strike_ignores_earlier_timestamp() {
  StrikeDetector strike;
  ControllerSample hit = resting();
  hit.accel[0] = 14000;
  CHECK(strike.update(hit, 1000));
  CHECK(!strike.update(hit, 990));   // horodatage qui recule : échantillon ignoré
  CHECK(strike.strikes() == 1);
}

static void test_throw_only_on_forward_axis() {
  StrikeDetector throwing(FORWARD_AXIS);
  ControllerSample sideways = resting();
  sideways.accel[0] = 14000;
  CHECK(!throwing.update(sideways, 0));
  ControllerSample forward = resting();
  forward.accel[1] = 14000;
  CHECK(throwing.update(forward, 1000));
}

// ---- 2. Cercle --------------------------------------------------------------

// Fait passer le joystick par les 4 quadrants, dans le sens donné (+1 trigonométrique, -1 horaire).
static uint16_t spinTurns(CircleDetector& circle, int turns, int direction, uint32_t& now) {
  const int32_t r = 1500;
  const int32_t xs[4] = {r, -r, -r, r};   // quadrants 0, 1, 2, 3
  const int32_t ys[4] = {r, r, -r, -r};
  for (int step = 0; step <= turns * 4; step++) {
    int q = ((step * direction) % 4 + 4) % 4;
    circle.update(joystick(xs[q], ys[q]), now);
    now += SAMPLE_PERIOD_MS;
  }
  return circle.turns();
}

static void test_circle_counts_turns_both_directions() {
  uint32_t now = 0;
  CircleDetector counterClockwise;
  CHECK(spinTurns(counterClockwise, 2, 1, now) == 2);
  CircleDetector clockwise;
  CHECK(spinTurns(clockwise, 3, -1, now) == 3);
}

static void test_circle_rejects_up_down_and_back_and_forth() {
  CircleDetector circle;
  uint32_t now = 0;
  for (int i = 0; i < 10; i++, now += SAMPLE_PERIOD_MS) {
    circle.update(joystick(0, 1500), now);
    circle.update(joystick(0, 0), now);
    circle.update(joystick(0, -1500), now);
    circle.update(joystick(0, 0), now);
  }
  for (int i = 0; i < 10; i++, now += SAMPLE_PERIOD_MS) {
    circle.update(joystick(1500, 1500), now);
    circle.update(joystick(-1500, 1500), now);
  }
  CHECK(circle.turns() == 0);
}

static void test_circle_restarts_after_center() {
  CircleDetector circle;
  circle.update(joystick(1500, 1500), 0);
  circle.update(joystick(-1500, 1500), 20);
  circle.update(joystick(-1500, -1500), 40);
  circle.update(joystick(0, 0), 60);          // retour au centre : tour annulé
  circle.update(joystick(1500, -1500), 80);
  circle.update(joystick(1500, 1500), 100);
  CHECK(circle.turns() == 0);
}

static void test_circle_ignores_earlier_timestamp() {
  CircleDetector circle;
  circle.update(joystick(1500, 1500), 0);
  circle.update(joystick(-1500, 1500), 20);
  circle.update(joystick(-1500, -1500), 40);
  circle.update(joystick(-1500, 1500), 30);   // quadrant 1 en retard : ignoré
  circle.update(joystick(1500, -1500), 60);
  circle.update(joystick(1500, 1500), 80);
  CHECK(circle.turns() == 1);
}

// ---- 3. Traire en rythme ----------------------------------------------------

// Un aller-retour haut, bas en periodMs ; renvoie le dernier verdict non vide.
static Beat milkStroke(MilkingDetector& milking, uint32_t periodMs, int32_t amplitude, uint32_t& now) {
  Beat last = Beat::None;
  Beat b = milking.update(joystick(0, amplitude), now);
  if (b != Beat::None) last = b;
  b = milking.update(joystick(0, -amplitude), now + periodMs / 2);
  if (b != Beat::None) last = b;
  now += periodMs;
  return last;
}

static void test_milking_judges_rhythm() {
  uint32_t now = 0;
  MilkingDetector onBeat;   // rythme cible : 600 ms
  milkStroke(onBeat, 600, 1800, now);   // premier passage en haut : début de la mesure
  for (int i = 0; i < 3; i++) CHECK(milkStroke(onBeat, 600, 1800, now) == Beat::OnBeat);
  CHECK(onBeat.strokes() == 3);

  MilkingDetector slow;
  milkStroke(slow, 1000, 1800, now);
  CHECK(milkStroke(slow, 1000, 1800, now) == Beat::TooSlow);

  MilkingDetector fast;
  milkStroke(fast, 300, 1800, now);
  CHECK(milkStroke(fast, 300, 1800, now) == Beat::TooFast);
}

static void test_milking_rejects_small_moves() {
  MilkingDetector milking;
  uint32_t now = 0;
  for (int i = 0; i < 5; i++) CHECK(milkStroke(milking, 600, 800, now) == Beat::None);
  CHECK(milking.strokes() == 0);
}

static void test_milking_starting_down_waits_for_first_up() {
  MilkingDetector milking;
  uint32_t now = 120000;   // détecteur créé en cours de partie
  CHECK(milking.update(joystick(0, -1800), now) == Beat::None);
  CHECK(milking.update(joystick(0, 1800), now + 300) == Beat::None);   // premier passage en haut
  CHECK(milking.strokes() == 0);
  CHECK(milking.update(joystick(0, -1800), now + 600) == Beat::None);
  CHECK(milking.update(joystick(0, 1800), now + 900) == Beat::OnBeat);
}

// ---- Joystick ---------------------------------------------------------------

static void test_joystick_offset_bounded() {
  CHECK(joyOffset(JOY_CENTER) == 0);
  CHECK(joyOffset(65535) == ADC_MAX - JOY_CENTER);   // paquet corrompu
}

// ---- 4. Agitation -----------------------------------------------------------

static void test_agitation_rate() {
  AgitationDetector agitation;
  uint32_t now = 0;
  // Gauche-droite toutes les 2 échantillons pendant 2 s : 25 changements de sens par seconde.
  for (int i = 0; i < 100; i++, now += SAMPLE_PERIOD_MS) {
    int32_t dx = (i / 2) % 2 == 0 ? -1800 : 1800;
    agitation.update(joystick(dx, 0), now);
  }
  float rate = agitation.strokesPerSecond(now);
  CHECK(rate >= 12.0f && rate <= 13.0f);
  CHECK(agitation.strokesPerSecond(now + 1500) == 0.0f);   // agitation arrêtée
}

static void test_agitation_rejects_still_or_small_moves() {
  AgitationDetector agitation;
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) {
    agitation.update(joystick(1800, 0), now);                         // poussé d'un côté
    agitation.update(joystick(i % 2 == 0 ? -500 : 500, 0), now);      // tremblement au centre
  }
  CHECK(agitation.strokesPerSecond(now) == 0.0f);
}

// ---- 5. Frotter la lampe ----------------------------------------------------

// Oscillation latérale carrée : 5 échantillons à +amplitude, 5 à -amplitude.
static uint16_t rub(SwingDetector& lamp, int32_t amplitude, int halfSwings, SwingStrength& last) {
  uint32_t now = 0;
  ControllerSample s = resting();
  for (int i = 0; i < 10; i++, now += SAMPLE_PERIOD_MS) lamp.update(s, now);
  last = SwingStrength::None;
  for (int i = 0; i < halfSwings * 5; i++, now += SAMPLE_PERIOD_MS) {
    s.accel[0] = static_cast<int16_t>((i / 5) % 2 == 0 ? amplitude : -amplitude);
    SwingStrength strength = lamp.update(s, now);
    if (strength != SwingStrength::None) last = strength;
  }
  return lamp.swings();
}

static void test_rub_judges_strength() {
  SwingStrength last;
  SwingDetector good;
  CHECK(rub(good, 6000, 8, last) == 7);   // 8 mouvements, le premier sert de départ
  CHECK(last == SwingStrength::Good);
  SwingDetector soft;
  rub(soft, 2000, 8, last);
  CHECK(last == SwingStrength::TooSoft);
  SwingDetector hard;
  rub(hard, 14000, 8, last);
  CHECK(last == SwingStrength::TooHard);
}

static void test_rub_rejects_tiny_moves_and_tilt() {
  SwingStrength last;
  SwingDetector tiny;
  CHECK(rub(tiny, 800, 8, last) == 0);

  // Gourde penchée et immobile : la gravité sur l'axe latéral ne compte pas comme un frottement.
  SwingDetector tilted;
  ControllerSample s = resting();
  s.accel[0] = 2000;
  for (uint32_t now = 0; now < 2000; now += SAMPLE_PERIOD_MS) tilted.update(s, now);
  CHECK(tilted.swings() == 0);
}

static void test_rub_ignores_earlier_timestamp() {
  SwingStrength last;
  SwingDetector lamp;
  CHECK(rub(lamp, 6000, 4, last) == 3);   // dernier échantillon de rub() : 580 ms, côté négatif
  ControllerSample late = resting();
  late.accel[0] = 6000;
  lamp.update(late, 480);   // côté opposé, daté 100 ms avant : ignoré
  CHECK(lamp.swings() == 3);
}

// ---- 6. Cri -----------------------------------------------------------------

static int32_t calibrate(uint16_t noise) {
  NoiseCalibration calibration;
  while (!calibration.update(withSound(noise))) {
  }
  return calibration.baseline();
}

static void test_noise_threshold() {
  CHECK(calibrate(300) == 300);
  SoundThreshold quiet = soundThreshold(300, SHOUT_FACTOR_PCT, SHOUT_MARGIN);
  CHECK(quiet.level == 900 && !quiet.tooNoisy);       // salle calme : marge
  SoundThreshold noisy = soundThreshold(1000, SHOUT_FACTOR_PCT, SHOUT_MARGIN);
  CHECK(noisy.level == 2500 && !noisy.tooNoisy);      // salle bruyante : facteur
}

static void test_noise_threshold_capped_when_too_noisy() {
  SoundThreshold shout = soundThreshold(1700, SHOUT_FACTOR_PCT, SHOUT_MARGIN);   // 4250 sans plafond
  CHECK(shout.level == SOUND_THRESHOLD_MAX && shout.tooNoisy);
  SoundThreshold blow = soundThreshold(2300, BLOW_FACTOR_PCT, BLOW_MARGIN);      // 4140 sans plafond
  CHECK(blow.level == SOUND_THRESHOLD_MAX && blow.tooNoisy);
}

static void test_noise_threshold_flags_unreachable_level() {
  SoundThreshold limit = soundThreshold(1400, SHOUT_FACTOR_PCT, SHOUT_MARGIN);   // 3500
  CHECK(limit.level == 3500 && !limit.tooNoisy);
  SoundThreshold loud = soundThreshold(1500, SHOUT_FACTOR_PCT, SHOUT_MARGIN);    // 3750 : quasi saturé
  CHECK(loud.level == SOUND_THRESHOLD_MAX && loud.tooNoisy);
}

static void test_shout_detected_once_per_shout() {
  ShoutDetector shout(soundThreshold(calibrate(300), SHOUT_FACTOR_PCT, SHOUT_MARGIN).level);
  uint32_t now = 0;
  for (int i = 0; i < 25; i++, now += SAMPLE_PERIOD_MS) shout.update(withSound(2000), now);  // cri long
  CHECK(shout.shouts() == 1);
  shout.update(withSound(300), now);
  now += 1000;
  CHECK(shout.update(withSound(2000), now));
  CHECK(shout.shouts() == 2);
}

static void test_shout_rejects_noise_and_refractory() {
  ShoutDetector shout(soundThreshold(calibrate(300), SHOUT_FACTOR_PCT, SHOUT_MARGIN).level);
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) {
    CHECK(!shout.update(withSound(i % 2 == 0 ? 300 : 800), now));   // bruit de fond sous le seuil
  }
  CHECK(shout.update(withSound(2000), now));
  CHECK(!shout.update(withSound(300), now + 20));
  CHECK(!shout.update(withSound(2000), now + 100));   // dans la période réfractaire
  CHECK(shout.shouts() == 1);
}

// ---- 7. Souffle long --------------------------------------------------------

static void test_blow_duration_with_short_gaps() {
  BlowDetector blow(soundThreshold(calibrate(300), BLOW_FACTOR_PCT, BLOW_MARGIN).level);
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) {
    uint16_t sound = (i == 20 || i == 21) ? 300 : 1500;   // creux de 40 ms toléré
    CHECK(blow.update(withSound(sound), now));
  }
  CHECK(blow.durationMs() == 980);
  for (int i = 0; i < 10; i++, now += SAMPLE_PERIOD_MS) blow.update(withSound(300), now);
  CHECK(!blow.blowing());
  CHECK(blow.durationMs() == 980);   // durée du souffle terminé conservée
}

static void test_blow_rejects_background_noise() {
  BlowDetector blow(soundThreshold(calibrate(300), BLOW_FACTOR_PCT, BLOW_MARGIN).level);
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) CHECK(!blow.update(withSound(600), now));
  CHECK(blow.durationMs() == 0);
}

// ---- 8. Champagne -----------------------------------------------------------

static ControllerSample lyingDown() {
  ControllerSample s = resting();
  s.accel[0] = ONE_G;
  s.accel[2] = 0;
  return s;
}

// Gourde immobile 10 échantillons, puis secousses verticales (3 échantillons par mouvement).
static void shakeVertically(ChampagneDetector& champagne, int halfShakes, uint32_t& now) {
  ControllerSample s = resting();
  for (int i = 0; i < 10; i++, now += SAMPLE_PERIOD_MS) champagne.update(s, now);
  for (int i = 0; i < halfShakes * 3; i++, now += SAMPLE_PERIOD_MS) {
    s.accel[2] = static_cast<int16_t>((i / 3) % 2 == 0 ? ONE_G + 6000 : ONE_G - 6000);
    champagne.update(s, now);
  }
}

static void test_tilt_angle() {
  CHECK(tiltDegrees(resting()) < 1.0f);
  float side = tiltDegrees(lyingDown());
  CHECK(side > 89.0f && side < 91.0f);
}

static void test_champagne_shake_then_tilt() {
  ChampagneDetector champagne;
  uint32_t now = 0;
  shakeVertically(champagne, CHAMPAGNE_SHAKES + 2, now);
  CHECK(champagne.shakes() >= CHAMPAGNE_SHAKES);
  ChampagneState state = ChampagneState::Shaking;
  for (int i = 0; i < 12; i++, now += SAMPLE_PERIOD_MS) state = champagne.update(lyingDown(), now);
  CHECK(state == ChampagneState::Popped);
}

static void test_champagne_rejects_tilt_without_shakes_or_too_short() {
  ChampagneDetector noShake;
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) noShake.update(lyingDown(), now);
  CHECK(noShake.update(lyingDown(), now) == ChampagneState::Shaking);

  ChampagneDetector shortTilt;
  shakeVertically(shortTilt, CHAMPAGNE_SHAKES + 2, now);
  ChampagneState state = ChampagneState::Shaking;
  for (int i = 0; i < 5; i++, now += SAMPLE_PERIOD_MS) state = shortTilt.update(lyingDown(), now);
  state = shortTilt.update(resting(), now);
  CHECK(state == ChampagneState::Ready);
}

int main() {
  test_strike_detected_once_with_refractory();
  test_strike_rejects_weak_peak();
  test_strike_ignores_earlier_timestamp();
  test_throw_only_on_forward_axis();
  test_circle_counts_turns_both_directions();
  test_circle_rejects_up_down_and_back_and_forth();
  test_circle_restarts_after_center();
  test_circle_ignores_earlier_timestamp();
  test_milking_judges_rhythm();
  test_milking_rejects_small_moves();
  test_milking_starting_down_waits_for_first_up();
  test_joystick_offset_bounded();
  test_agitation_rate();
  test_agitation_rejects_still_or_small_moves();
  test_rub_judges_strength();
  test_rub_rejects_tiny_moves_and_tilt();
  test_rub_ignores_earlier_timestamp();
  test_noise_threshold();
  test_noise_threshold_capped_when_too_noisy();
  test_noise_threshold_flags_unreachable_level();
  test_shout_detected_once_per_shout();
  test_shout_rejects_noise_and_refractory();
  test_blow_duration_with_short_gaps();
  test_blow_rejects_background_noise();
  test_tilt_angle();
  test_champagne_shake_then_tilt();
  test_champagne_rejects_tilt_without_shakes_or_too_short();

  if (failures > 0) {
    std::printf("%d verification(s) en echec\n", failures);
    return 1;
  }
  std::printf("Tous les tests passent\n");
  return 0;
}
