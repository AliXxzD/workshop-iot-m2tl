// Informations du haut de l'écran : visages de Kevin et du gardien, cœurs des vies, petits mots.
#pragma once

#include <lvgl.h>

const int MAX_LIVES = 3;

// Cœurs, pleins ou vides, dans un calque à cacher ou déplacer.
lv_obj_t *createHearts(lv_obj_t *parent, int x, int y, int lives);
// lastIsHalf : le dernier cœur plein n'est plus qu'à moitié plein.
void showHearts(lv_obj_t *hearts, int lives, bool lastIsHalf);

// Boîte des petits mots de showTrialMessage() (voir trial.h), cachée au bout d'une seconde.
void createMessage(lv_obj_t *parent);
void updateMessage(uint32_t now);
void hideMessage();

// Le médaillon de Kevin ivre sursaute.
void showKevinHiccup();

// Médaillons dans les coins du haut. guardian : nom du gardien, nullptr s'il n'est pas là.
void createAvatars(lv_obj_t *parent, const char *guardian, bool isDrunk);
void updateAvatars(uint32_t now);

// Expressions : Kevin a réussi (il sourit, le gardien souffre) ou raté (il tremble, le gardien rit).
void showKevinScored(uint32_t now);
void showKevinMissed();
