# Active Context

**Updated:** 2026-12-11

## Status: jeu complet, restitution en cours
**Dernière action :** jeu complet fusionné dans `main` et flashé sur l'écran (tapis au joystick, champagne sans inclinaison).
**Prochaine action :** présentation et démo ; ensuite vidéo, photos et schéma d'architecture.

## À savoir
- La manette est une BANANE (XIAO ESP32C6, batterie, ESP-NOW canal 1). Le code dit encore `gourd_receiver` ; la gourde de saké est l'objet de Kevin dans l'histoire.
- Réglages retenus : gestes sur l'axe Y, écart à une moyenne glissante ; latence des clous 70 ms (`INPUT_LATENCY_MS`) ; le micro sature vers 1865.
- Compiler et téléverser l'écran : `arduino-cli compile -b "esp32:esp32:esp32s3:PSRAM=opi,FlashSize=16M,FlashMode=qio,PartitionScheme=app3M_fat9M_16MB,CDCOnBoot=default" firmware/game` (core 3.3.13, LVGL 9.5.0), port `/dev/cu.usbmodem5CF70424381`.
- Images : `tools/make_image_pack.py` fabrique `build/images.bin`, à écrire à 0x610000 avec esptool (460800 bauds, 10 354 688 octets au plus). Ne jamais flasher `game.ino.merged.bin`.
- Manette clavier pour tester sans la banane : `tools/keyboard_controller.html`, à ne pas connecter en même temps qu'elle.

## Open questions / blockers
- Déconnexions brèves de la banane observées le 10/12 (antenne, batterie ou faux contact ?).
- Ivresse, pause et tapis : contrôlés en simulation, peu essayés sur la carte.
