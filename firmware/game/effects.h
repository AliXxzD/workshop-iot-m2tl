// Effets communs aux épreuves : cercles, animations et projections de petits ronds.
#pragma once

#include <lvgl.h>

lv_obj_t *createCircle(lv_obj_t *parent, int x, int y, int size, uint32_t color, int border);

// Anime une valeur, en remplaçant l'animation en cours du même objet par la même fonction.
// Elle s'arrête d'elle-même si object est supprimé.
void animate(lv_obj_t *object, lv_anim_exec_xcb_t apply, int from, int to, uint32_t durationMs,
             lv_anim_path_cb_t path = lv_anim_path_linear, uint32_t delayMs = 0,
             lv_anim_completed_cb_t onEnd = nullptr);

// Petits ronds projetés en arc depuis (x, y), réutilisés à chaque projection.
struct Burst {
  static const int MAX_COUNT = 6;
  int count, x, y, size;
  uint32_t color;
  int fall;                  // chute ajoutée à la fin du trajet
  int path[MAX_COUNT][2];    // trajet de chaque rond en x et en y, sans la chute
  lv_obj_t *circles[MAX_COUNT];
};

// Crée les ronds, cachés. burst doit rester valable tant qu'ils existent.
void createBurst(lv_obj_t *parent, Burst &burst);

// Projette les ronds, qui disparaissent à la fin du trajet.
void throwBurst(const Burst &burst, uint32_t durationMs);
