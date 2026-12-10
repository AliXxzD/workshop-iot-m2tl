#include "boss_goon.h"

#include <Arduino.h>
#include "actors.h"
#include "boss_scene.h"
#include "trial.h"

// ---- Réglages ----------------------------------------------------------------
static const uint32_t STEP_MS = 260;      // durée d'un pas, ou d'un éclat de rire
static const int STEP_HOP = 8;            // rebond à chaque pas
static const int RECOIL = 12;             // touché : recule vers le fond
static const int TREMBLE = 5;
static const uint32_t TREMBLE_MS = 50;
static const float GLIDE_MS = 220;        // plus c'est long, plus il rejoint sa place lentement
static const int FEET_BOTTOM = 128;       // distance entre ses pieds et le bas de l'écran

static const uint32_t LAUGH_MS = 900;     // durée des poses
static const uint32_t THROW_MS = 500;
static const uint32_t HURT_MS = 600;

// Dans l'ordre de l'énumération GoonPose.
static const char *const POSE_SPRITES[] = {"goon_big_1",     "goon_big_2",     "goon_big_laugh", "goon_big_hurt",
                                           "goon_big_throw", "goon_big_shield", "goon_big_beard"};

// ---- État --------------------------------------------------------------------
static lv_obj_t *goon;
static float x;
static GoonPose shownPose;

static bool strutting;
static uint32_t crossingMs;
static int targetX;            // quand il ne se pavane pas
static GoonPose waitingPose;

// Horloge de sa marche : arrêtée jusqu'à resumeTime, elle repart ensuite de walked.
static uint32_t walked;
static uint32_t resumeTime;
static GoonPose pausePose;
static uint32_t lastUpdate;

void createGoon(lv_obj_t *parent) {
  for (const char *name : POSE_SPRITES) sprite(name);   // charge d'avance
  x = GOON_RANGE;
  shownPose = GoonPose::Step1;
  goon = createSprite(parent, "goon_big_1", GOON_RANGE, -FEET_BOTTOM);
  lv_obj_set_align(goon, LV_ALIGN_BOTTOM_MID);
}

// ---- Marche ------------------------------------------------------------------

static uint32_t walkTime(uint32_t time) {
  const int32_t sinceResume = time - resumeTime;
  return sinceResume > 0 ? walked + sinceResume : walked;
}

// Place pendant sa marche. Le cosinus le fait accélérer au milieu et ralentir aux bords.
static int strutX(uint32_t time) { return GOON_RANGE * cosf(PI * walkTime(time) / crossingMs); }

int goonX() { return x; }

void startStrut(uint32_t newCrossingMs, uint32_t now) {
  strutting = true;
  crossingMs = newCrossingMs;
  walked = 0;
  resumeTime = now;
  lastUpdate = now;
}

void sendGoonTo(int newX, GoonPose pose) {
  strutting = false;
  targetX = newX;
  waitingPose = pose;
}

bool hasGoonArrived() { return !strutting && fabsf(targetX - x) < 4; }

static void pauseWith(GoonPose pose, uint32_t durationMs, uint32_t now) {
  walked = walkTime(now);
  resumeTime = now + durationMs;
  pausePose = pose;
}

void makeGoonLaugh(uint32_t now) {
  pauseWith(GoonPose::Laugh, LAUGH_MS, now);
  guardianLaughs(now);
}

void hurtGoon(uint32_t now) {
  pauseWith(GoonPose::Hurt, HURT_MS, now);
  guardianSuffers(now);
}

void makeGoonThrow(uint32_t now) { pauseWith(GoonPose::Throw, THROW_MS, now); }

bool isGoonPosing(uint32_t now) { return (int32_t)(resumeTime - now) > 0; }

static void move(uint32_t elapsed, uint32_t now) {
  if (strutting) x = strutX(now);
  else x += (targetX - x) * fminf(1, elapsed / GLIDE_MS);
}

// ---- Dessin ------------------------------------------------------------------

static GoonPose currentPose(uint32_t now) {
  if (isGoonPosing(now)) return pausePose;
  if (hasGoonArrived()) return waitingPose;
  return now / STEP_MS % 2 ? GoonPose::Step2 : GoonPose::Step1;
}

static void draw(GoonPose pose, uint32_t now) {
  if (pose != shownPose) {
    shownPose = pose;
    lv_image_set_src(goon, sprite(POSE_SPRITES[(int)pose]));
  }
  int dx = 0;
  int lift = 0;
  if (pose == GoonPose::Hurt) {
    dx = now / TREMBLE_MS % 2 ? TREMBLE : -TREMBLE;
    lift = RECOIL;
  } else if (pose != GoonPose::Throw && pose != GoonPose::Shield) {
    lift = hopHeight(STEP_HOP, STEP_MS, now);
  }
  lv_obj_set_pos(goon, (int)x + dx, -FEET_BOTTOM - lift);
}

void updateGoon(uint32_t now) {
  move(now - lastUpdate, now);
  lastUpdate = now;
  draw(currentPose(now), now);
}
