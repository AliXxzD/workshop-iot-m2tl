// Kevin et le gardien, visibles pendant une épreuve.
#pragma once

#include <lvgl.h>

// Ajoute Kevin (sprites act_<action>_1 au repos et act_<action>_2 pendant le geste), les pieds en (x, groundY).
void createKevin(lv_obj_t *parent, const char *action, int x, int groundY);

// Ajoute le gardien (sprites <guardian>, <guardian>_laugh, <guardian>_hurt), les pieds en (x, groundY).
void createGuardian(lv_obj_t *parent, const char *guardian, int x, int groundY);

// À appeler à chaque tour d'update : ramène les personnages à leur pose de repos.
void updateActors(uint32_t now);

// Kevin fait son geste, ~180 ms : le joueur a donc réussi le sien (voir noteGesture() dans hint.h).
void kevinActs(uint32_t now);

// Le gardien se moque, ~800 ms (avec un petit sautillement).
void guardianLaughs(uint32_t now);

// Le gardien souffre, ~500 ms (avec un tremblement).
void guardianSuffers(uint32_t now);
