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

// Crée les objets, cachés ; sheetName : planche des images de l'objet qui tourne.
void createRollingObjects(lv_obj_t *parent, const char *sheetName);

// Lance un objet sur une poutre ; false si tous sont déjà lancés.
bool throwObject(int level, float x);

// Fait rouler et tomber les objets lancés ; rollSpeed en pixels par seconde.
void moveRollingObjects(int rollSpeed, uint32_t elapsedMs);

// Retire les objets à moins de distance pixels de (x, y).
void removeObjectsNear(float x, float y, float distance);

// Vrai si un objet touche Kevin, dont les pieds sont en (x, feetY).
bool isKevinTouched(float x, float feetY);
