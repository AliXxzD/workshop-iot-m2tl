// Conseils : petits dessins animés qui montrent le geste à faire avec la banane.
#pragma once

#include <lvgl.h>

enum class Hint {
  Strike,           // coup sec
  AimThenStrike,    // joystick, puis coup sec
  UpDown,           // secouer de haut en bas
  UpDownThenTilt,   // secouer de haut en bas, puis incliner
  LeftRight,        // secouer de gauche à droite
  Tilt,             // lever et baisser le bout
  Blow,             // souffler
  ShakeJoystick,    // joystick d'un côté à l'autre, vite
  RunAndJump,       // joystick à gauche et à droite, et bouton
  Climb,            // joystick à gauche, à droite et vers le haut
  SpinJoystick,     // joystick en rond
};

// Côté du cadre d'un conseil.
const int LARGE_HINT_SIZE = 176;
const int SMALL_HINT_SIZE = 120;

// Ajoute un conseil dans son cadre, coin haut gauche en (x, y).
lv_obj_t *createLargeHint(lv_obj_t *parent, Hint hint, int x, int y);
lv_obj_t *createSmallHint(lv_obj_t *parent, Hint hint, int x, int y);

// ---- Rappel pendant une épreuve ----------------------------------------------
// Petit conseil caché, qui réapparaît quand le joueur ne fait plus rien d'utile.

void createReminder(lv_obj_t *parent, Hint hint);

// Le joueur vient de faire un geste utile ; à appeler aussi au début du jeu.
void noteGesture(uint32_t now);

// À appeler à chaque tour pendant le jeu.
void updateReminder(uint32_t now);
