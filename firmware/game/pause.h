// Pause automatique quand la banane ne répond plus : l'horloge du jeu s'arrête.
#pragma once

#include <cstdint>

// Heure du jeu, en ms : celle de la carte, moins les pauses. À utiliser pour tout ce qui est joué.
uint32_t gameTime();

// Crée le panneau « BANANE DÉCONNECTÉE », caché.
void createPausePanel();

void setPaused(bool paused);
bool isPaused();
