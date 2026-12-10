// Tests des détecteurs de gestes, sans framework.
// mkdir -p build && clang++ -std=c++17 -Wall -Wextra -Werror tests/gestures_test.cpp -o build/gestures_test && ./build/gestures_test

#include <cstdio>

#include "../firmware/game/gestures.h"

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

static const int LATERAL = static_cast<int>(LATERAL_AXIS);
static const int VERTICAL = static_cast<int>(VERTICAL_AXIS);

// Oscillation latérale carrée : 5 échantillons à +amplitude, 5 à -amplitude.
static uint16_t rub(SwingDetector& lamp, int32_t amplitude, int halfSwings, SwingStrength& last) {
  uint32_t now = 0;
  ControllerSample s = resting();
  for (int i = 0; i < 10; i++, now += SAMPLE_PERIOD_MS) lamp.update(s, now);
  last = SwingStrength::None;
  for (int i = 0; i < halfSwings * 5; i++, now += SAMPLE_PERIOD_MS) {
    s.accel[LATERAL] = static_cast<int16_t>((i / 5) % 2 == 0 ? amplitude : -amplitude);
    SwingStrength strength = lamp.update(s, now);
    if (strength != SwingStrength::None) last = strength;
  }
  return lamp.swings();
}

static void test_rub_judges_strength() {
  SwingStrength last;
  SwingDetector good;
  CHECK(rub(good, 15000, 8, last) == 7);   // 8 mouvements, le premier sert de départ
  CHECK(last == SwingStrength::Good);
  SwingDetector soft;
  rub(soft, 3700, 8, last);
  CHECK(last == SwingStrength::TooSoft);
  SwingDetector hard;
  rub(hard, 31000, 8, last);
  CHECK(last == SwingStrength::TooHard);
}

static void test_rub_rejects_tiny_moves_and_tilt() {
  SwingStrength last;
  SwingDetector tiny;
  CHECK(rub(tiny, 2000, 8, last) == 0);

  // Banane penchée et immobile : la gravité sur l'axe latéral ne compte pas comme un frottement.
  SwingDetector tilted;
  ControllerSample s = resting();
  s.accel[LATERAL] = -3900;
  for (uint32_t now = 0; now < 2000; now += SAMPLE_PERIOD_MS) tilted.update(s, now);
  CHECK(tilted.swings() == 0);
}

static void test_rub_ignores_earlier_timestamp() {
  SwingStrength last;
  SwingDetector lamp;
  CHECK(rub(lamp, 6000, 4, last) == 3);   // dernier échantillon de rub() : 580 ms, côté négatif
  ControllerSample late = resting();
  late.accel[LATERAL] = 6000;
  lamp.update(late, 480);   // côté opposé, daté 100 ms avant : ignoré
  CHECK(lamp.swings() == 3);
}

// ---- 6. Cri -----------------------------------------------------------------

static void test_noise_level_is_high_but_ignores_peaks() {
  NoiseMeter noise;
  CHECK(noise.level() == 0);   // rien mesuré
  for (int i = 0; i < NOISE_SAMPLES; i++) {
    uint16_t sound = i % 20 == 0 ? 1860 : i % 4 == 0 ? 900 : 300;   // 5 % de pics, 20 % de voix
    noise.update(withSound(sound));
  }
  CHECK(noise.done());
  CHECK(noise.level() == 900);   // la moyenne serait ~500
}

static void test_voice_level_is_best_passage() {
  VoiceMeter voice;
  for (int i = 0; i < 50; i++) voice.update(withSound(500));
  for (int i = 0; i < 5; i++) voice.update(withSound(1860));    // bruit bref : ignoré
  CHECK(voice.level() == 500);
  for (int i = 0; i < 20; i++) voice.update(withSound(1800));   // cri
  for (int i = 0; i < 50; i++) voice.update(withSound(500));
  CHECK(voice.level() == 1800);
}

static void test_sound_threshold_between_noise_and_voice() {
  CHECK(soundThreshold(600, 1200) == 1320);    // bruit + 60 % de l'écart
  CHECK(soundThreshold(900, 500) == 1288);     // joueur moyen : 92 % de son niveau, 1400
  CHECK(soundThreshold(900, 0) == 1400);       // joueur inconnu : bruit + 500
  CHECK(soundThreshold(300, 0) == THRESHOLD_MIN);
  CHECK(soundThreshold(1400, 450) == THRESHOLD_MAX);
}

static const int32_t THRESHOLD = 1000;

static void test_blow_tolerates_short_gaps() {
  BlowDetector blow(THRESHOLD);
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) {
    uint16_t sound = i % 10 == 5 || i == 26 ? 300 : 1500;   // creux de 20 ms, et un de 40 ms
    blow.update(withSound(sound), now);
    if (i >= BLOW_WINDOW) CHECK(blow.blowing());
  }
  for (int i = 0; i < 10; i++, now += SAMPLE_PERIOD_MS) blow.update(withSound(300), now);
  CHECK(!blow.blowing());
}

static void test_blow_ignores_brief_noise() {
  BlowDetector blow(THRESHOLD);
  uint32_t now = 0;
  for (int i = 0; i < 100; i++, now += SAMPLE_PERIOD_MS) {   // bruits de 180 ms, un par seconde
    CHECK(!blow.update(withSound(i % 50 < 9 ? 1860 : 300), now));
  }
}

static void test_blow_ignores_speech_peaks() {
  BlowDetector blow(THRESHOLD);
  uint32_t now = 0;
  for (int i = 0; i < 20; i++, now += SAMPLE_PERIOD_MS) blow.update(withSound(1860), now);
  CHECK(blow.blowing());
  for (int i = 0; i < 100; i++, now += SAMPLE_PERIOD_MS) {   // parole : un pic toutes les 60 ms
    bool isBlowing = blow.update(withSound(i % 3 == 0 ? 1400 : 800), now);
    if (i >= BLOW_WINDOW) CHECK(!isBlowing);   // elle ne prolonge pas le souffle
  }
}

static void test_blow_rejects_background_noise() {
  BlowDetector blow(THRESHOLD);
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) CHECK(!blow.update(withSound(900), now));
}

// ---- 8. Champagne -----------------------------------------------------------

// Banane immobile, gravité sur un seul axe.
static ControllerSample heldAlong(Axis axis, int16_t gravity) {
  ControllerSample s = resting();
  s.accel[2] = 0;
  s.accel[static_cast<int>(axis)] = gravity;
  return s;
}

static ControllerSample lyingDown() { return heldAlong(Axis::X, ONE_G); }

// Banane tenue comme pose pendant 10 échantillons, puis secouée (3 échantillons par mouvement).
static void shakeVertically(ChampagneDetector& champagne, const ControllerSample& pose, int halfShakes,
                            uint32_t& now) {
  for (int i = 0; i < 10; i++, now += SAMPLE_PERIOD_MS) champagne.update(pose, now);
  ControllerSample s = pose;
  for (int i = 0; i < halfShakes * 3; i++, now += SAMPLE_PERIOD_MS) {
    int32_t jolt = (i / 3) % 2 == 0 ? 10000 : -10000;
    s.accel[VERTICAL] = static_cast<int16_t>(pose.accel[VERTICAL] + jolt);
    champagne.update(s, now);
  }
}

// Pas de bouchon sans changer de pose, quelle que soit la prise en main.
static void test_champagne_ignores_how_it_is_held() {
  for (ControllerSample pose : {heldAlong(Axis::Y, -3900), heldAlong(Axis::X, ONE_G), resting()}) {
    ChampagneDetector champagne;
    uint32_t now = 0;
    shakeVertically(champagne, pose, CHAMPAGNE_SHAKES + 2, now);
    ChampagneState state = ChampagneState::Shaking;
    for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) state = champagne.update(pose, now);
    CHECK(state == ChampagneState::Ready);
  }
}

// Des secousses plus fortes d'un côté, comme sur la vraie banane, tirent la moyenne loin de la
// gravité : le bouchon ne doit sauter ni pendant, ni juste après.
static void test_champagne_does_not_pop_while_shaken() {
  ChampagneDetector champagne;
  uint32_t now = 0;
  ControllerSample pose = heldAlong(Axis::Y, -3900);
  for (int i = 0; i < 30; i++, now += SAMPLE_PERIOD_MS) champagne.update(pose, now);
  ControllerSample s = pose;
  for (int i = 0; i < 200; i++, now += SAMPLE_PERIOD_MS) {
    s.accel[VERTICAL] = i % 6 < 3 ? 32767 : -12000;
    CHECK(champagne.update(s, now) != ChampagneState::Popped);
  }
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) {
    CHECK(champagne.update(pose, now) == ChampagneState::Ready);
  }
  // Penchée, mais secouée avant la fin de la tenue.
  for (int i = 0; i < 18; i++, now += SAMPLE_PERIOD_MS) champagne.update(lyingDown(), now);
  for (int i = 0; i < 20; i++, now += SAMPLE_PERIOD_MS) {
    CHECK(champagne.update(s, now) == ChampagneState::Ready);
  }
}

static void test_angle_between() {
  CHECK(angleBetween({0, 0, 4096}, {0, 0, 3000}) < 1.0f);
  float side = angleBetween({0, 0, 4096}, {-4096, 0, 0});
  CHECK(side > 89.0f && side < 91.0f);
}

static void test_champagne_shake_then_tilt() {
  ChampagneDetector champagne;
  uint32_t now = 0;
  shakeVertically(champagne, resting(), CHAMPAGNE_SHAKES + 2, now);
  CHECK(champagne.shakes() >= CHAMPAGNE_SHAKES);
  ChampagneState state = ChampagneState::Shaking;
  for (int i = 0; i < 40; i++, now += SAMPLE_PERIOD_MS) state = champagne.update(lyingDown(), now);
  CHECK(state == ChampagneState::Popped);
}

static void test_champagne_rejects_tilt_without_shakes_or_too_short() {
  ChampagneDetector noShake;
  uint32_t now = 0;
  for (int i = 0; i < 50; i++, now += SAMPLE_PERIOD_MS) noShake.update(lyingDown(), now);
  CHECK(noShake.update(lyingDown(), now) == ChampagneState::Shaking);

  ChampagneDetector shortTilt;
  shakeVertically(shortTilt, resting(), CHAMPAGNE_SHAKES + 2, now);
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
  test_joystick_offset_bounded();
  test_agitation_rate();
  test_agitation_rejects_still_or_small_moves();
  test_rub_judges_strength();
  test_rub_rejects_tiny_moves_and_tilt();
  test_rub_ignores_earlier_timestamp();
  test_noise_level_is_high_but_ignores_peaks();
  test_voice_level_is_best_passage();
  test_sound_threshold_between_noise_and_voice();
  test_blow_tolerates_short_gaps();
  test_blow_ignores_brief_noise();
  test_blow_ignores_speech_peaks();
  test_blow_rejects_background_noise();
  test_angle_between();
  test_champagne_ignores_how_it_is_held();
  test_champagne_does_not_pop_while_shaken();
  test_champagne_shake_then_tilt();
  test_champagne_rejects_tilt_without_shakes_or_too_short();

  if (failures > 0) {
    std::printf("%d verification(s) en echec\n", failures);
    return 1;
  }
  std::printf("Tous les tests passent\n");
  return 0;
}
