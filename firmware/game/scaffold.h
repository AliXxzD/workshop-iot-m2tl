// Échafaudage de la montée : ses poutres, ses échelles et les objets qui y roulent.
#pragma once

#include <lvgl.h>

// Les poutres et les échelles sont dessinées dans l'image de fond : garder les mêmes coordonnées
// dans tools/make_image_pack.py.
struct Beam {
  int left;
  int right;
  int y;   // dessus de la poutre, sous les pieds
};

const int LEVEL_COUNT = 4;
const int TOP_LEVEL = LEVEL_COUNT - 1;

// De bas en haut.
const Beam BEAMS[LEVEL_COUNT] = {
  {  0, 800, 450},
  {  0, 700, 340},
  {100, 800, 230},
  {  0, 700, 120},
};

// Milieu de chaque échelle ; l'échelle i relie les poutres i et i + 1.
const int LADDERS[LEVEL_COUNT - 1] = {640, 160, 640};

// Crée les objets, cachés, avec le sprite donné.
void createRollingObjects(lv_obj_t *parent, const char *spriteName);

// Lance un objet sur la poutre du haut ; false si tous sont déjà lancés.
bool throwObject(float x);

// Fait rouler et tomber les objets lancés ; rollSpeed en pixels par seconde.
void moveRollingObjects(int rollSpeed, uint32_t elapsedMs);

// Retire tous les objets.
void clearRollingObjects();

// Vrai si un objet touche Kevin, dont les pieds sont en (x, feetY).
bool isKevinTouched(float x, float feetY);
