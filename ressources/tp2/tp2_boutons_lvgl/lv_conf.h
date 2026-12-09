// Configuration minimale de LVGL 9 pour la Waveshare ESP32-S3-Touch-LCD-7.
// À COPIER dans le dossier  Documents/Arduino/libraries/  (à côté du dossier "lvgl",
// pas dedans). Les réglages absents prennent leur valeur par défaut.
#if 1
#ifndef LV_CONF_H
#define LV_CONF_H

#define LV_COLOR_DEPTH 16                       // RGB565, comme l'écran

// Allocation mémoire : celle de l'ESP32 (utilise la PSRAM si besoin)
#define LV_USE_STDLIB_MALLOC  LV_STDLIB_CLIB
#define LV_USE_STDLIB_STRING  LV_STDLIB_CLIB
#define LV_USE_STDLIB_SPRINTF LV_STDLIB_CLIB

// Polices intégrées : seulement les caractères ASCII (pas d'accents)
#define LV_FONT_MONTSERRAT_14 1
#define LV_FONT_MONTSERRAT_20 1
#define LV_FONT_MONTSERRAT_28 1

#define LV_USE_LOG 0

#endif
#endif
