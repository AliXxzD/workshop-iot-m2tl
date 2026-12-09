// BD d'introduction : cases et répliques de docs/scenario.md. Numéros à partir de 0.
#pragma once

#include <lvgl.h>

const int COMIC_PANEL_COUNT = 7;

// Nom de l'image de la case dans le pack.
const char *comicImage(int panel);

int comicLineCount(int panel);

// Affiche une réplique par-dessus l'image de la case.
void showComicLine(lv_obj_t *parent, int panel, int line);
