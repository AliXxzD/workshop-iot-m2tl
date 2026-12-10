// Étage 5 : Kevin, sur un tapis volant, esquive les vases et les chauves-souris.
#include <Arduino.h>
#include "hiccup.h"
#include "level.h"
#include "trial.h"   // sprite(), createSprite(), showTrialMessage()
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t DURATION_MS = 22000;
static const uint32_t FIRST_WAVE_MS = 1000;
static const uint32_t LAST_WAVE_MS = 20000;    // plus de vague après : l'écran se vide avant la fin
static const float START_SPEED = 180;          // vitesse des obstacles, en pixels par seconde
static const float END_SPEED = 320;
static const float START_INTERVAL_MS = 1900;   // temps entre deux vagues
static const float END_INTERVAL_MS = 1350;

static const float CARPET_SPEED = 330;         // montée et descente, en pixels par seconde
static const float INERTIA_MS = 130;           // temps pour prendre sa vitesse
static const float HIT_RATIO = 0.55f;          // part des images qui compte dans un choc
static const uint32_t INVULNERABLE_MS = 1500;
static const uint32_t BLINK_MS = 100;

// Commande : joystick, ou inclinaison de la manette par rapport à sa position de départ.
static const int JOY_DEADZONE = 800;
static const int JOY_FULL = 2000;
static const gestures::Axis TILT_AXIS = gestures::Axis::X;   // augmente quand le bout de la banane monte
static const int TILT_DEADZONE = 500;
static const int TILT_FULL = 2000;
static const uint32_t TILT_REST_MS = 1000;     // mesure de la position de départ
static const uint32_t SILENCE_MS = 500;        // sans échantillon : commande au repos
static const uint32_t MAX_STEP_MS = 50;        // après une pause, rien ne fait de bond

// Vagues d'obstacles, de plus en plus serrées : un bit par couloir, il en reste toujours un libre.
static const int LANE_COUNT = 4;
static const uint8_t WAVES[] = {0b0010, 0b0100, 0b1001, 0b0011, 0b0110, 0b1100, 0b0101,
                                0b1011, 0b0110, 0b0111, 0b1101, 0b1001, 0b1110, 0b1011};
static const int WAVE_COUNT = sizeof(WAVES) / sizeof(WAVES[0]);

static const uint32_t GAG_MS = 6500;   // « Il n'a pas le permis ! »

// ---- Placement (pixels) ------------------------------------------------------
static const int CARPET_X = 170;       // milieu
static const int SKY_TOP = 40;         // le tapis reste entre ces deux hauteurs
static const int SKY_BOTTOM = 476;
static const int BAT_SWAY = 12;        // les chauves-souris ondulent
static const float BAT_SWAY_MS = 180;
static const uint32_t FLAP_MS = 250;   // durée de chaque image du tapis
static const int WIND_COUNT = 3;
static const int WIND_W = 34, WIND_H = 3;
static const float WIND_SPEED_RATIO = 1.7f;

// ---- État --------------------------------------------------------------------
struct Obstacle {
  lv_obj_t *object;
  const lv_image_dsc_t *image;   // batImage ou vaseImage
  bool active;
  float x, y;                    // milieu
};

static Obstacle obstacles[6];
static lv_obj_t *winds[WIND_COUNT];   // traits de vent
static float windX[WIND_COUNT];
static lv_obj_t *carpet;
static const lv_image_dsc_t *carpetImages[2], *batImage, *vaseImage;

static bool started;        // premier update() passé
static uint32_t startTime;
static uint32_t lastUpdate;
static uint32_t hitTime;
static float nextWave;      // temps de la prochaine vague, depuis le départ
static int waveIndex;
static bool gagShown;
static float carpetY;       // milieu
static float carpetSpeed;   // positive vers le bas
static int joyY;            // écart au centre, positif vers le haut
static int tilt;            // écart à la position de départ
static int32_t restSum;
static int restCount;
static uint32_t firstSample;
static uint32_t lastSample;

// ---- Commandes ---------------------------------------------------------------

// Mesure la position de départ pendant la première seconde, puis l'écart à cette position.
static void readTilt(int32_t value, uint32_t now) {
  if (restCount == 0) firstSample = now;
  if (now - firstSample < TILT_REST_MS) {
    restSum += value;
    restCount++;
    return;
  }
  tilt = value - restSum / restCount;
  if (isHiccupingInLevel(now)) tilt = -tilt;
}

static void feed(const gestures::ControllerSample &sample, uint32_t now) {
  joyY = gestures::joyOffset(sample.joy_y);
  readTilt(gestures::axisValue(sample, TILT_AXIS), now);
  lastSample = now;
}

// Ramène un écart entre -1 et 1 ; 0 dans la zone morte.
static float scaleCommand(int offset, int deadzone, int full) {
  const float strength = (float)(abs(offset) - deadzone) / (full - deadzone);
  return constrain(strength, 0.0f, 1.0f) * (offset < 0 ? -1 : 1);
}

// De -1 (descendre) à 1 (monter) : la plus forte des deux commandes.
static float verticalCommand(uint32_t now) {
  if (now - lastSample >= SILENCE_MS) return 0;
  const float byJoystick = scaleCommand(joyY, JOY_DEADZONE, JOY_FULL);
  const float byTilt = scaleCommand(tilt, TILT_DEADZONE, TILT_FULL);
  return fabsf(byJoystick) >= fabsf(byTilt) ? byJoystick : byTilt;
}

// ---- Dessin ------------------------------------------------------------------

// Place une image d'après son milieu.
static void drawAt(lv_obj_t *object, const lv_image_dsc_t *image, float x, float y) {
  if (lv_image_get_src(object) != image) lv_image_set_src(object, image);
  lv_obj_set_pos(object, (int)x - image->header.w / 2, (int)y - image->header.h / 2);
}

static bool isInvulnerable(uint32_t now) { return now - hitTime < INVULNERABLE_MS; }

static void drawCarpet(uint32_t now) {
  drawAt(carpet, carpetImages[now / FLAP_MS % 2], CARPET_X, carpetY);
  setVisible(carpet, !isInvulnerable(now) || now / BLINK_MS % 2 == 1);
}

static void resetWind(int i, float x) {
  windX[i] = x;
  lv_obj_set_pos(winds[i], (int)x, random(SKY_TOP + 60, SKY_BOTTOM));
}

static void createWinds(lv_obj_t *parent) {
  for (int i = 0; i < WIND_COUNT; i++) {
    winds[i] = createBox(parent, 0, 0, WIND_W, WIND_H, COLOR_CREAM, 0);
    resetWind(i, random(0, 800));
  }
}

static float highestY() { return SKY_TOP + carpetImages[0]->header.h / 2.0f; }
static float lowestY() { return SKY_BOTTOM - carpetImages[0]->header.h / 2.0f; }

static void show(lv_obj_t *parent) {
  started = gagShown = false;
  joyY = tilt = restSum = restCount = 0;
  waveIndex = 0;
  carpetSpeed = 0;
  batImage = sprite("bat");
  vaseImage = sprite("vase");
  carpetImages[0] = sprite("carpet_1");
  carpetImages[1] = sprite("carpet_2");
  carpetY = (highestY() + lowestY()) / 2;

  createWinds(parent);
  for (Obstacle &obstacle : obstacles) {
    obstacle.active = false;
    obstacle.object = createSprite(parent, "vase", 0, 0);
    setVisible(obstacle.object, false);
  }
  carpet = lv_image_create(parent);
  drawAt(carpet, carpetImages[0], CARPET_X, carpetY);
}

// ---- Tapis et vent -----------------------------------------------------------

static void moveCarpet(uint32_t elapsed, uint32_t now) {
  const float target = -CARPET_SPEED * verticalCommand(now);
  carpetSpeed += (target - carpetSpeed) * min(1.0f, elapsed / INERTIA_MS);
  carpetY = constrain(carpetY + carpetSpeed * elapsed / 1000, highestY(), lowestY());
}

static void moveWinds(float distance) {
  for (int i = 0; i < WIND_COUNT; i++) {
    windX[i] -= distance * WIND_SPEED_RATIO;
    if (windX[i] < -WIND_W) resetWind(i, 800);
    else lv_obj_set_x(winds[i], (int)windX[i]);
  }
}

// ---- Obstacles ---------------------------------------------------------------

// Valeur qui passe de from à to pendant le niveau.
static float ramp(float from, float to, uint32_t age) {
  return from + (to - from) * min(1.0f, (float)age / DURATION_MS);
}

static float laneY(int lane) { return highestY() + lane * (lowestY() - highestY()) / (LANE_COUNT - 1); }

static void removeObstacle(Obstacle &obstacle) {
  obstacle.active = false;
  setVisible(obstacle.object, false);
}

static void drawObstacle(const Obstacle &obstacle, uint32_t now) {
  const float sway = obstacle.image == batImage ? BAT_SWAY * sinf(now / BAT_SWAY_MS) : 0;
  drawAt(obstacle.object, obstacle.image, obstacle.x, obstacle.y + sway);
}

// Lance un obstacle dans un couloir, s'il en reste un de libre.
static void launch(int lane, uint32_t now) {
  for (Obstacle &obstacle : obstacles) {
    if (obstacle.active) continue;
    obstacle.active = true;
    obstacle.image = random(0, 2) == 0 ? batImage : vaseImage;
    obstacle.x = 835;
    obstacle.y = laneY(lane);
    drawObstacle(obstacle, now);
    setVisible(obstacle.object, true);
    return;
  }
}

// Une vague sur deux environ est retournée, pour varier d'une partie à l'autre.
static void launchWave(uint32_t now) {
  const uint8_t wave = WAVES[waveIndex % WAVE_COUNT];
  const bool flipped = random(0, 2) == 0;
  for (int lane = 0; lane < LANE_COUNT; lane++) {
    if (wave & (1 << lane)) launch(flipped ? LANE_COUNT - 1 - lane : lane, now);
  }
  waveIndex++;
}

static void updateWaves(uint32_t age, uint32_t now) {
  if (age < nextWave || age > LAST_WAVE_MS) return;
  nextWave += ramp(START_INTERVAL_MS, END_INTERVAL_MS, age);
  launchWave(now);
}

static void moveObstacles(float distance, uint32_t now) {
  for (Obstacle &obstacle : obstacles) {
    if (!obstacle.active) continue;
    obstacle.x -= distance;
    if (obstacle.x < -40) removeObstacle(obstacle);
    else drawObstacle(obstacle, now);
  }
}

static bool touchesCarpet(const Obstacle &obstacle) {
  const lv_image_header_t &a = carpetImages[0]->header;
  const lv_image_header_t &b = obstacle.image->header;
  return fabsf(obstacle.x - CARPET_X) < HIT_RATIO * (a.w + b.w) / 2 &&
         fabsf(obstacle.y - carpetY) < HIT_RATIO * (a.h + b.h) / 2;
}

static LevelEvent checkHit(uint32_t now) {
  if (isInvulnerable(now)) return LevelEvent::None;
  for (Obstacle &obstacle : obstacles) {
    if (!obstacle.active || !touchesCarpet(obstacle)) continue;
    Serial.println("LEVEL_CARPET hit");
    showTrialMessage("PRIORITÉ À DROITE !", COLOR_RED);
    removeObstacle(obstacle);
    hitTime = now;
    return LevelEvent::Hit;
  }
  return LevelEvent::None;
}

// ---- Déroulement -------------------------------------------------------------

static void start(uint32_t now) {
  started = true;
  startTime = lastUpdate = now;
  hitTime = now - INVULNERABLE_MS;
  nextWave = FIRST_WAVE_MS;
}

static void updateGag(uint32_t age) {
  if (gagShown || age < GAG_MS) return;
  gagShown = true;
  showTrialMessage("IL N'A PAS LE PERMIS !", COLOR_BLACK);
}

static LevelEvent update(uint32_t now) {
  if (!started) start(now);
  const uint32_t elapsed = min(now - lastUpdate, MAX_STEP_MS);
  lastUpdate = now;
  const uint32_t age = now - startTime;
  const float distance = ramp(START_SPEED, END_SPEED, age) * elapsed / 1000;

  updateWaves(age, now);
  updateGag(age);
  moveWinds(distance);
  moveObstacles(distance, now);
  moveCarpet(elapsed, now);
  const LevelEvent event = checkHit(now);
  drawCarpet(now);
  return age >= DURATION_MS ? LevelEvent::Done : event;
}

const Level CARPET_LEVEL = {
  .name = "CARPET",
  .background = "carpet",
  .goal = "Vole pendant 22 secondes sur le tapis.",
  .gesture = "Lève ou baisse le bout de la banane : le tapis monte ou descend. Le joystick marche aussi.",
  .hint = Hint::Tilt,
  .warning = "Évite les vases et les chauves-souris.\n2 chocs = 1 cœur perdu.",
  .show = show,
  .feed = feed,
  .update = update,
};
