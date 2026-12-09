// Écran et tactile de la Waveshare ESP32-S3-Touch-LCD-7, reliés à LVGL.
#pragma once

// Démarre l'écran, le tactile et LVGL ; le rétroéclairage reste éteint.
void initDisplay();

// Allume l'écran, une fois la première image dessinée.
void turnOnBacklight();
