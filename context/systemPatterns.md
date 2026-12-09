# System Patterns

**Updated:** 2026-12-09

## Architecture
- Carte écran : le jeu tourne en Arduino + LVGL ; chaque sprite est un objet image LVGL déplacé, LVGL ne redessine que les zones modifiées.
- Contrôleur (option A retenue, le kit contient un 2e ESP32) : le 2e ESP32 lit les capteurs (MPU6050, joystick, micro, entrées ajoutées), pilote la LED RGB et envoie un paquet d'état ~50 fois/s en ESP-NOW à la carte écran. Le format du paquet est le contrat entre la partie jeu et la partie contrôleur.

## Assets (pipeline proposé, à valider)
- Style : cartoon à aplats et gros contour noir, palette limitée (pas de dégradés : banding en RGB565, et meilleure compression). Aucun texte dans les images : tout le texte est en labels LVGL.
- Cohérence : une fiche de référence par personnage, passée en image de référence à chaque génération (Codex `$imagegen -i`, Nano Banana).
- Animation : 2 à 4 frames pré-rendues par action (`lv_animimg`, durée = cycle complet) ; déplacements par `lv_anim` ; états pré-rendus (arbre, lanterne) plutôt que `lv_image_set_scale` (pas de GPU sur S3, coût CPU).
- Formats : fonds 800x480 RGB565 (768 000 o) en `.bin` LZ4 sur la partition FATFS ; sprites RGB565A8 en tableaux C. Conversion par `scripts/LVGLImage.py` (dépôt lvgl). Pas de PNG/JPEG décodé en jeu.
- Partition Arduino : "16M Flash (3MB APP/9.9MB FATFS)".

## Conventions
- **Files and naming :** identifiants et commits en anglais, commentaires en français
- **State and data flow :** à définir après l'idéation (boucle de jeu, machine d'états menu / partie / fin)
- **API patterns :** mode connecté dans un écran séparé, hors partie
- **Errors and logging :** traces sur le port série
- **UI / styling :** LVGL 9.5 ; EEZ Studio possible pour les menus seulement

## Testing
- Mesure des FPS dès le jour 1 (`LV_USE_PERF_MONITOR` dans `lv_conf.h`) avec fond fixe + 10 sprites
- Contrôleur testé seul sur le port série avant intégration

## Security
- Identifiants Wi-Fi hors du dépôt (fichier ignoré par Git)

## Gotchas
- Arduino vs ESP-IDF - Waveshare mesure 26 FPS (benchmark LVGL, ESP-IDF 5.3, PSRAM 120 MHz) ; Arduino ne permet pas ces réglages, écart non mesuré. Rester sur Arduino, alléger le rendu avant d'envisager ESP-IDF.
- Rendu - pas de redessin plein écran à 60 FPS : fond fixe, sprites petits ou moyens, pas de transparence ni de rotation continue sur grandes images, zone de jeu réduite si besoin.
- Versions - core 3.0.7 obligatoire ; ESP32_Display_Panel 2.0.0 exige core >= 3.2 donc incompatible ; core 4.0.0 non testé avec la carte.
- GPIO - presque tous pris par l'écran ; libres : GPIO6 (header Sensor, analogique), I2C GPIO8/9 (header, 3,3 ou 5 V, partagé avec tactile et CH422G), UART2 GPIO43/44 (non vérifié, voir schéma).
- Adresses I2C occupées - 0x20-0x27, 0x30-0x3F, 0x5D : exclut MCP23017, PCF8574/A, encodeurs seesaw (0x36-0x3D), OLED SSD1306 (0x3C). Compatibles : MPU6050 (0x68), ADS1115 (0x48), à vérifier par module.
- LED RGB - aucun GPIO libre pour une WS2812 sur la carte écran : la placer côté contrôleur.
- Dérive d'image - écrire en flash (Wi-Fi, OTA, BLE) coupe la PSRAM et fait glisser l'image : pas de Wi-Fi classique pendant la partie.
- ADC2 et radio - sur ESP32, l'ADC2 n'est pas utilisable quand le Wi-Fi/ESP-NOW est actif : brancher joystick et micro analogique sur des broches ADC1 du contrôleur.
- MPU6050 - pas de magnétomètre, le lacet (yaw) dérive : utiliser tangage/roulis (inclinaison) et pics d'accélération (gestes brusques).
- Micro - détecter un souffle ou un cri par seuil d'amplitude calibré au démarrage ; la salle de démo sera bruyante.
- Antenne - version -U : visser l'antenne externe avant tout test Wi-Fi/BLE/ESP-NOW.
