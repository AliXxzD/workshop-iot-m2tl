# Project Brief

**Project:** Workshop M2 Tech Lead - Jeu et contrôleur alternatif (IoT)
**Updated:** 2026-12-09

## Overview
Workshop de 3 jours (mer. 9 au ven. 11 déc. 2026) : concevoir un jeu vidéo 2D très simple affiché sur un écran tactile 7" piloté par un ESP32-S3, et un contrôleur alternatif (appuyer, tourner, orienter, joystick, LED RGB) dans un boîtier imprimé en 3D. Option : mode écran connecté alimenté par des API (météo, calendrier...). Encadrant : Romaric.

## Stack
- **Carte écran :** Waveshare ESP32-S3-Touch-LCD-7-U (ESP32-S3N16R8, 16 MB flash, 8 MB PSRAM, IPS 800x480 RGB 16 bits, tactile GT911, expandeur IO CH422G, antenne externe à visser)
- **Environnement :** Arduino IDE 2, core "esp32 by Espressif Systems" verrouillé en 3.0.7 (exigence Waveshare)
- **Bibliothèques :** celles du dossier `examples/Arduino/libraries` du dépôt Waveshare, pas celles du Library Manager
  - ESP32_Display_Panel - init écran, tactile, rétroéclairage
  - ESP32_IO_Expander - pilotage du CH422G
  - LVGL 9.5.0 (base : exemple `10_lvgl_v9_demo`), repli LVGL 8.4.0 (`09_lvgl_v8_demo`)
- **Contrôleur :** à décider (voir systemPatterns.md)
- **Mode connecté (option) :** HTTPClient (core), ArduinoJson 7.x, Open-Meteo (gratuit, sans clé, attribution CC BY 4.0)

## Structure
```
context/     memory bank du projet
AI_LOG.md    traçabilité de l'usage de l'IA (exigée par le sujet)
```
(Structure du code à définir après l'idéation.)

## Commands
- **Install / run :** compilation et téléversement depuis Arduino IDE 2 (réglages du menu Outils : voir "Arduino Project Settings" de la doc Waveshare)
- **Lint / typecheck / test :** aucun pour l'instant

## Constraints
- 3 jours : un jeu simple qui fonctionne plutôt qu'un projet ambitieux inachevé
- 1 kit par groupe, l'objet reste à l'école ; pas d'achat de matériel ni de PCB
- 3 imprimantes 3D pour 4 groupes : réserver les créneaux tôt
- Usage de l'IA à justifier : IA utilisée, étape, raison, prompts clés, mention « contenu généré à l'aide de l'IA »

## Livrables
- Prototype jouable piloté par le contrôleur
- Schéma d'architecture (matériel + fonctionnement du jeu)
- Concept 2D et modèle 3D du contrôleur
- Repo Git, vidéo courte et photos, support de présentation
- Bonus au choix : retour joueur (LED, son, vibration), actions combinées, fonctions connectées

## Resources
- **Repo :** https://github.com/AliXxzD/workshop-iot-m2tl
- **Doc carte :** https://docs.waveshare.com/ESP32-S3-Touch-LCD-7
- **Exemples et libs :** https://github.com/waveshareteam/ESP32-S3-Touch-LCD-7
- **Schéma :** https://files.waveshare.com/wiki/ESP32-S3-Touch-LCD-7/ESP32-S3-Touch-LCD-7-Sch.pdf
- **FAQ LCD Espressif (dérive d'image) :** https://docs.espressif.com/projects/esp-faq/en/latest/software-framework/peripherals/lcd.html
- **Maker Space :** salle 4.4 (imprimantes 3D, fers à souder, multimètres)
