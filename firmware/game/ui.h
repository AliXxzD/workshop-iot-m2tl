// Briques d'interface communes : polices, couleurs, rectangles et textes.
#pragma once

#include <lvgl.h>

LV_FONT_DECLARE(font_game_20);
LV_FONT_DECLARE(font_game_28);
LV_FONT_DECLARE(font_game_48);

#define FONT_TEXT  (&font_game_20)
#define FONT_BOLD  (&font_game_28)
#define FONT_TITLE (&font_game_48)

#define COLOR_BLACK 0x000000
#define COLOR_WHITE 0xFFFFFF
#define COLOR_CREAM 0xFFF3D6
#define COLOR_YELLOW 0xFFD24A
#define COLOR_ORANGE 0xF08A1C
#define COLOR_RED   0xD81E1E
#define COLOR_GREEN 0x2E9E3E

// Rectangle plein à bord noir, insensible au toucher.
lv_obj_t *createBox(lv_obj_t *parent, int x, int y, int w, int h, uint32_t color, int border);

// Boîte de texte : crème, bord noir, coins arrondis.
lv_obj_t *createPanel(lv_obj_t *parent, int x, int y, int w, int h);

// Case de bande dessinée : gros contour noir et ombre dure en bas à droite.
lv_obj_t *createComicBox(lv_obj_t *parent, int x, int y, int w, int h, uint32_t color, int radius);

// Calque invisible de la taille de l'écran.
lv_obj_t *createLayer(lv_obj_t *parent);

// Fait tomber un objet à sa place depuis height pixels au-dessus, avec un rebond.
void dropIn(lv_obj_t *obj, int height, uint32_t durationMs = 300);

// Fait monter et descendre un objet de height pixels, sans fin.
void bob(lv_obj_t *obj, int height, uint32_t halfPeriodMs);

// Affiche ou cache un objet ; sans effet s'il est déjà dans cet état.
void setVisible(lv_obj_t *obj, bool visible);

// Texte centré dans son parent, à agrandir ou déplacer par l'appelant.
lv_obj_t *createLabel(lv_obj_t *parent, const char *text, const lv_font_t *font, uint32_t color);

// Jauge vide ; x, y, w et h délimitent l'intérieur, la bordure s'ajoute autour.
lv_obj_t *createGauge(lv_obj_t *parent, int x, int y, int w, int h);

// Remplissage d'une jauge, plein, calé en bas à gauche : régler sa largeur ou sa hauteur avec
// lv_pct(). Redonner la même valeur ne redessine rien.
lv_obj_t *createGaugeFill(lv_obj_t *gauge, uint32_t color);

// Titre en haut de l'écran : le sprite qui a pour nom le texte du titre.
void createTitle(lv_obj_t *parent, const char *text);

// Pastille « Start » qui rebondit, à droite de l'écran par défaut.
const int START_HINT_W = 108;
const int START_HINT_H = 46;
void createStartHint(lv_obj_t *parent, int y, int x = 672);
