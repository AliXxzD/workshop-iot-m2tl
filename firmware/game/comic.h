// BD d'introduction : cases et répliques de docs/scenario.md. Numéros à partir de 0.
#pragma once

#include "dialogue.h"

const int COMIC_PANEL_COUNT = 7;

// Nom de l'image de la case dans le pack.
const char *comicImage(int panel);

int comicLineCount(int panel);
const Line &comicLine(int panel, int index);

// Place de la boîte de texte, pour ne pas cacher un personnage important.
BoxPlace comicBoxPlace(int panel);
