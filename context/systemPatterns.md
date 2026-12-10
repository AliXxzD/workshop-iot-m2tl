# System Patterns

**Updated:** 2026-12-09

## Architecture
- Carte écran : le jeu tourne en Arduino + LVGL ; chaque sprite est un objet image LVGL déplacé, LVGL ne redessine que les zones modifiées.
- Contrôleur (option A retenue, le kit contient un 2e ESP32) : le 2e ESP32 lit les capteurs (MPU6050, joystick, micro, entrées ajoutées) et envoie un paquet d'état ~50 fois/s en ESP-NOW à la carte écran. Le format du paquet est le contrat entre la partie jeu et la partie contrôleur.

## Assets (pipeline proposé, à valider)
- Test du 2026-12-09 sur la fiche de Kevin (160 px de haut, rendu RGB565) : cartoon lisible ; pixel art par filtre illisible (facteur 4) ou baveux (facteur 2), les contours noirs disparaissent. Le filtre de pixelisation est écarté.
- Kevin (validé) : fiche `kevin_ref_v2.png` (face), `kevin_side.png` (profil vers la droite, miroir à la conversion pour la gauche). Portraits `characters/portraits/` : `kevin_neutral` = visage par défaut, `kevin_angry` = pendant les épreuves/combats, `kevin_drunk` = après une gorgée de saké (regain de vie, écran qui tangue).
- Déplacement (décidé) : façon plateforme d'arcade : gauche/droite (marche, miroir pour la gauche), saut, grimper à une corde, monter à une échelle. Animations : marche neutre, marche ivre (après trop de saké), saut, corde, échelle.
- Méthode d'animation (validée) : image de départ sur fond vert -> vidéo Seedance 2.0 mode fast (Higgsfield MCP) -> frames ffmpeg -> détourage vert + recherche de boucle (`extract_loop.py`) -> 8 frames, miroir pour la gauche. Accessoires (corde, échelle) : Seedance 2.0 les dessine toujours (même demandés en vert ou interdits) ; les effacer ensuite avec Seedance 2.5 `video_edit` (15 crédits), le jeu dessine les motifs de `assets/source/props/`. Sprites dans `assets/sprites/kevin/<anim>/right_N.png` et `left_N.png`.
- Détail : en 16:9 480p, Kevin ne fait que ~350 px dans la vidéo (flou, contours fins). Accentuation + palette forcée testées : pire. Solution : format portrait 9:16 en 720p (~1 050 px, 10 crédits).
- Échecs de marche par génération d'image (3 tentatives, planches v1-v3) : jambes qui n'alternent pas, silhouettes de contact identiques (robe qui cache les cuisses), gourde qui change de main, "jambe plus sombre" rendue en peau noire. Ne pas redemander une marche frame par frame à un modèle d'image sans nouvelle méthode.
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
- FPS mesurés le 2026-12-09 (sketch `kevin_walk_test`, fond 800x480 RGB565 en flash, Kevin 90x160 RGB565A8, sprites qui se chevauchent) : 1 sprite 61 FPS (plafond du test), 3 sprites 30 FPS, 10 sprites 9 FPS. Règle : au plus 2-3 grands sprites animés à la fois, éviter les chevauchements, éléments fixes dans le décor.
- Pistes mesurées (FPS 3 / 5 / 10 sprites) : base 28/17/9 ; fond uni 34/23/12 ; fond recopié en PSRAM 32/20/10 (retenu) ; tampons 60 lignes 28/18/9 (sans effet, 80 lignes : RAM interne insuffisante) ; 2 cœurs (LV_USE_OS FreeRTOS + 2 draw units) 26/15/7 (plus lent, écarté) ; Kevin 120 px + fond PSRAM 49/28/14 ; Kevin 140 px + fond PSRAM 36/21/11. Retenu (décision équipe, révisée) : Kevin 112 px, taille des niveaux de la branche maps du collègue (`claude/project-thread-fbc5ak`, `assets/maps/levels/*.json`, sol y=400), + fond en PSRAM. Objectif : 30 FPS avec 3 personnages animés.
- Détection des gestes : `firmware/gestures/gestures.h`, tests sur Mac `clang++ -std=c++17 -Wall -Wextra -Werror tests/gestures_test.cpp -o build/gestures_test && ./build/gestures_test`. Tous les détecteurs ignorent un échantillon daté avant le précédent ; le jeu passe son propre millis() à la réception ; seuil micro plafonné à 3500 (`tooNoisy` au-delà).
- Contrôleur testé seul sur le port série avant intégration

## Security
- Identifiants Wi-Fi hors du dépôt (fichier ignoré par Git)

## Gotchas
- Réglages Outils (cours) - ESP32S3 Dev Module, PSRAM "OPI PSRAM" (QSPI = plantage), Flash 16MB, Flash Mode QIO 80MHz, Partition "16M Flash (3MB APP/9.9MB FATFS)", USB CDC On Boot Disabled, CPU 240MHz. Téléverser par le port USB-C "UART1", interrupteur sur UART1, 115200 bauds.
- Écran (TP) - PCLK 16 MHz, 1 framebuffer en PSRAM, bounce buffer W*10 ; LVGL en mode PARTIAL avec 2 tampons de 40 lignes en RAM interne. Image décalée ou scintillante : PCLK à 14 MHz. Teinte rouge : inverser `pclk_active_neg`.
- CH422G - registres aux adresses I2C 0x24 (mode) et 0x38 (sorties) ; EXIO1 reset tactile, EXIO2 rétroéclairage, EXIO3 reset écran, EXIO4 CS carte SD. Allumer le rétroéclairage après le premier dessin.
- Polices - les polices intégrées LVGL n'ont pas d'accents : générer une police avec accents pour les dialogues en français (ou écrire sans accents).
- LVGL - appelé depuis une seule tâche (`loop()`). GPIO0 (BOOT) est une ligne de l'écran : jamais comme bouton.
- Arduino vs ESP-IDF - Waveshare mesure 26 FPS (benchmark LVGL, ESP-IDF 5.3, PSRAM 120 MHz) ; Arduino ne permet pas ces réglages, écart non mesuré. Rester sur Arduino, alléger le rendu avant d'envisager ESP-IDF.
- Rendu - pas de redessin plein écran à 60 FPS : fond fixe, sprites petits ou moyens, pas de transparence ni de rotation continue sur grandes images, zone de jeu réduite si besoin.
- Versions - on suit le cours (core 3.x, LVGL 9.5.0, sans bibliothèque Waveshare) ; core 4.0.0 non testé avec la carte.
- GPIO - presque tous pris par l'écran ; libres : GPIO6 (header Sensor, analogique), I2C GPIO8/9 (header, 3,3 ou 5 V, partagé avec tactile et CH422G), UART2 GPIO43/44 (non vérifié, voir schéma).
- Adresses I2C occupées - 0x20-0x27, 0x30-0x3F, 0x5D : exclut MCP23017, PCF8574/A, encodeurs seesaw (0x36-0x3D), OLED SSD1306 (0x3C). Compatibles : MPU6050 (0x68), ADS1115 (0x48), à vérifier par module.
- LED RGB - abandonnée (2026-12-09, priorité à l'essentiel) : tout le retour au joueur passe par l'écran.
- Dérive d'image - écrire en flash (Wi-Fi, OTA, BLE) coupe la PSRAM et fait glisser l'image : pas de Wi-Fi classique pendant la partie.
- ADC2 et radio - sur ESP32, l'ADC2 n'est pas utilisable quand le Wi-Fi/ESP-NOW est actif : brancher joystick et micro analogique sur des broches ADC1 du contrôleur.
- MPU6050 - pas de magnétomètre, le lacet (yaw) dérive : utiliser tangage/roulis (inclinaison) et pics d'accélération (gestes brusques).
- Micro - détecter un souffle ou un cri par seuil d'amplitude calibré au démarrage ; la salle de démo sera bruyante.
- Antenne - version -U : visser l'antenne externe avant tout test Wi-Fi/BLE/ESP-NOW.
