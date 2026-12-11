#include "boss_kevin.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_scene.h"
#include "gestures.h"
#include "pause.h"
#include "ui.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t RELOAD_MS = 1200;    // attente de la fusée suivante
static const uint32_t STUN_MS = 800;
static const float SPEED = 0.40f;          // pixels par ms, joystick à fond
static const int JOY_DEADZONE = 700;
static const uint32_t MAX_STEP_MS = 50;    // après une pause, Kevin ne fait pas de bond
static const float GLIDE_MS = 250;         // plus c'est long, plus il rejoint sa place lentement
static const uint32_t STEP_MS = 200;
static const int STEP_HOP = 7;
static const uint32_t WOBBLE_MS = 60;
static const int WOBBLE = 5;

// ---- Placement (pixels, à partir du centre de l'écran) -----------------------
static const int MIN_X = -280;
static const int MAX_X = 130;
static const int AIM_SIZE = 140;     // plus petit que la portée : un grand cercle ralentirait l'affichage
static const int START_X = -75;      // le viseur est alors au milieu de l'écran
static const int BOX_W = 240;        // Kevin est dans une boîte invisible, que l'on déplace
static const int BOX_H = 210;
static const int FEET_Y = 474;       // depuis le haut
static const int ROCKET_Y = 130;
static const int IMPACT_Y = -20;

static const int PUFF_COUNT = 3;     // fumée
static const uint32_t PUFF_MS = 300;
static const int ROCKET_TAIL = 55;

// ---- État --------------------------------------------------------------------
static lv_obj_t *box;
static lv_obj_t *aim;
static bool aimAligned;
static lv_obj_t *rocket;
static lv_obj_t *puffs[PUFF_COUNT];

static bool playing;           // déplacé par le joueur
static bool entering;          // revient seul au milieu
static int targetX;            // quand le joueur ne le déplace pas
static float x;
static int joystick;
static uint32_t stunStart;
static uint32_t lastUpdate;

static bool rocketFlying;
static uint32_t rocketStart;
static int launchX;
static int landingX;
static uint32_t reloadStart;

// ---- Création ----------------------------------------------------------------

static void createAim(lv_obj_t *parent) {
  aim = createBox(parent, 0, IMPACT_Y, AIM_SIZE, AIM_SIZE, COLOR_BLACK, 5);
  lv_obj_set_align(aim, LV_ALIGN_CENTER);
  lv_obj_set_style_radius(aim, LV_RADIUS_CIRCLE, 0);
  lv_obj_set_style_bg_opa(aim, LV_OPA_TRANSP, 0);
  lv_obj_set_style_border_color(aim, lv_color_hex(COLOR_RED), 0);
  aimAligned = false;
  setVisible(aim, false);
}

static void createPuffs(lv_obj_t *parent) {
  for (int i = 0; i < PUFF_COUNT; i++) {
    puffs[i] = createDot(parent, 22 - 4 * i, COLOR_CREAM);
    setVisible(puffs[i], false);
  }
}

void createBossKevin(lv_obj_t *parent) {
  x = KEVIN_LEFT_X;
  targetX = KEVIN_LEFT_X;
  joystick = 0;
  playing = false;
  rocketFlying = false;
  rocketStart = gameTime() - ROCKET_MS - PUFF_MS;   // aucune fumée en cours
  stunStart = gameTime() - STUN_MS;

  createAim(parent);
  box = createBox(parent, KEVIN_LEFT_X, FEET_Y - BOX_H, BOX_W, BOX_H, COLOR_BLACK, 0);
  lv_obj_set_align(box, LV_ALIGN_TOP_MID);
  lv_obj_set_style_bg_opa(box, LV_OPA_TRANSP, 0);
  createKevin(box, "throw", BOX_W / 2, BOX_H);

  createPuffs(parent);
  rocket = createCentered(parent, "rocket", 0, ROCKET_Y);
  setVisible(rocket, false);
}

// ---- Kevin -------------------------------------------------------------------

void startKevinRound(uint32_t now) {
  playing = true;
  entering = true;
  joystick = 0;
  rocketFlying = false;
  reloadStart = now - RELOAD_MS;
  setVisible(aim, true);
}

void sendKevinTo(int newX) {
  playing = false;
  targetX = newX;
  setVisible(aim, false);
}

void steerKevin(int joyX) { joystick = abs(joyX) < JOY_DEADZONE ? 0 : joyX; }

static bool isStunned(uint32_t now) { return now - stunStart < STUN_MS; }

void stunKevin(uint32_t now) { stunStart = now; }

static void move(uint32_t elapsed, uint32_t now) {
  if (!playing) {
    x += (targetX - x) * fminf(1, elapsed / GLIDE_MS);
  } else if (isStunned(now)) {
    return;
  } else if (entering) {
    x += SPEED * elapsed;
    entering = x < START_X;
  } else {
    x = constrain(x + SPEED * elapsed * joystick / gestures::JOY_CENTER, (float)MIN_X, (float)MAX_X);
  }
}

static bool isWalking(uint32_t now) {
  if (!playing) return fabsf(x - targetX) > 2;
  if (isStunned(now)) return false;
  return entering || (joystick > 0 && x < MAX_X) || (joystick < 0 && x > MIN_X);
}

// Kevin sautille en marchant et vacille quand il est sonné.
static void drawKevin(uint32_t now) {
  const int lift = isWalking(now) ? hopHeight(STEP_HOP, STEP_MS, now) : 0;
  const int wobble = isStunned(now) ? (now / WOBBLE_MS % 2 ? WOBBLE : -WOBBLE) : 0;
  lv_obj_set_pos(box, (int)x + wobble, FEET_Y - BOX_H - lift);
}

int kevinX() { return x; }
int aimX() { return (int)x + ROCKET_DX; }
int rocketX() { return landingX; }

void showAim(bool aligned) {
  if (aligned == aimAligned) return;
  aimAligned = aligned;
  lv_obj_set_style_border_color(aim, lv_color_hex(aligned ? COLOR_GREEN : COLOR_RED), 0);
}

// ---- Fusée -------------------------------------------------------------------

bool isRocketReady(uint32_t now) {
  return playing && !rocketFlying && !isStunned(now) && now - reloadStart >= RELOAD_MS;
}

void fireRocket(uint32_t now) {
  rocketFlying = true;
  rocketStart = now;
  launchX = landingX = aimX();
}

void guideRocketTo(int x) { landingX = x; }

bool isRocketFlying() { return rocketFlying; }

bool hasRocketLanded(uint32_t now) {
  if (!rocketFlying || now - rocketStart < ROCKET_MS) return false;
  rocketFlying = false;
  reloadStart = now;
  return true;
}

// Place un objet sur le trajet de la fusée, qui accélère.
static void placeOnPath(lv_obj_t *object, uint32_t elapsed, int dy) {
  const float progress = fminf(1, (float)elapsed / ROCKET_MS);
  lv_obj_set_pos(object, launchX + (landingX - launchX) * progress,
                 ROCKET_Y + (IMPACT_Y - ROCKET_Y) * progress * progress + dy);
}

// Chaque bouffée apparaît derrière la fusée, reste sur place, puis disparaît.
static void drawPuffs(uint32_t now) {
  const uint32_t elapsed = now - rocketStart;
  for (int i = 0; i < PUFF_COUNT; i++) {
    const uint32_t birth = ROCKET_MS * (i + 1) / (PUFF_COUNT + 1);
    const bool visible = elapsed >= birth && elapsed < birth + PUFF_MS;
    if (visible) placeOnPath(puffs[i], birth, ROCKET_TAIL);
    setVisible(puffs[i], visible);
  }
}

static void drawRocket(uint32_t now) {
  if (rocketFlying) placeOnPath(rocket, now - rocketStart, 0);
  setVisible(rocket, rocketFlying);
}

void updateBossKevin(uint32_t now) {
  move(LV_MIN(now - lastUpdate, MAX_STEP_MS), now);
  lastUpdate = now;
  drawKevin(now);
  lv_obj_set_x(aim, aimX());
  drawRocket(now);
  drawPuffs(now);
}
