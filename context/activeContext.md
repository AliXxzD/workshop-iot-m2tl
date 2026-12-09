# Active Context

**Updated:** 2026-12-09

## Status: IN_PROGRESS
**Current task:** "Vengeance of the Goon" : parodie de kung-fu à mini-jeux à double sens, validée par le prof. Temple de 6 étages (5 gardiens + boss Maître Goon, puis champagne du Goon King), 6 mini-jeux répartis entre les gardiens, déplacement de plateforme. Animations de déplacement de Kevin terminées ; en cours : choix des mini-jeux.

## Completed last session
- Stack alignée sur le TP 2 du cours ; style cartoon retenu (pixel art écarté)
- Kevin : fiche face v2, profil, profil neutre, 3 portraits (neutre par défaut, énervé en épreuve, bourré après le saké)
- Marche neutre et marche ivre, 8 frames x 2 sens (`assets/sprites/kevin/walk*/`), par vidéo Seedance 2.0 (Higgsfield MCP, `opencode.json`) ; chaîne outillée dans `tools/`
- Saut : 4 poses x 2 sens (`assets/sprites/kevin/jump/`), pose en l'air de face gardée volontairement
- Escalade corde et échelle de dos, 8 frames chacune (`assets/sprites/kevin/climb_rope/`, `climb_ladder/`) : accessoire effacé par Seedance 2.5 `video_edit` ; motifs répétables corde/échelle par Codex (`assets/source/props/`)
- Crédits Higgsfield : 90 restants

- Escalade de corde gardée telle quelle (jambes quasi immobiles, défaut connu accepté pour économiser les crédits ; piste si besoin : effacer la corde de la 1re vidéo, job Higgsfield `1c562c55-142f-4541-b09b-2443b49464a9`, jambes plus vivantes, 15 crédits)

## Mini-jeux (état)
- Validés (6 épreuves) : vacher (traire au joystick haut-bas en rythme), enfoncer des clous (coup sec au bon moment), mouton au micro (crier seulement ; abandonné si trop peu fiable), ramoneur (rotation joystick), lampe magique (frotter gauche-droite), ballon (souffle long au micro)
- Écarté : protéine. Champagne : pas un étage, geste de victoire après Maître Goon (Kevin devient le Goon King)
- Boss Maître Goon : combat en plusieurs phases alternées (lancer d'artifices sur lui, interruptions avec d'autres gestes, ex. "polir"), climax = bouquet final, gestes de lancer de plus en plus rapides
- 5 gardiens + Maître Goon (6 personnages) ; plus on monte, plus un gardien enchaîne de mini-jeux. Proposition à valider : 1 charpentier (clous), 2 ramoneur, 3 clown dépressif (gonfler le ballon en soufflant ; réussite = il tord le ballon, secousse LVGL + "couic", puis une image de sculpture finie apparaît avec rebond ; forme : sabre en ballon, lame + 2 boules à la garde, double sens assumé), 4 fermier (part "faire du goon" et confie sa ferme : crier pour tenir les moutons à distance, puis traire les vaches), 5 génie (lampe, puis fleur = agiter le joystick le plus vite possible pour l'arroser de saké et la faire éclore avant la fin du chrono ; plus de 3 voeux), 6 Maître Goon ; détail complet pour les profs : `docs/mini_jeux.md`

- Scénario BD d'intro (7 cases) et fin écrits : `docs/scenario.md` (prophétie, mèche coupée par Goon, bannissement, assassin qui avoue, comète = échéance)
- Coupure passagère vers chatgpt.com vers 14h (`codex exec` échoue avec "workspace routing discovery failed") : revenue seule, relancer simplement

## Next action (do this first)
Fiches + portraits des 5 gardiens et de Maître Goon, et fiches BD (Kevin jeune, assassin, moine) générés (`assets/source/characters/`), validés (nez rouge copié de Kevin gardé volontairement) ; gendarme remplacé par le clown. Fiche PDF pour le groupe : `docs/gardiens.pdf` (générée depuis un HTML du scratchpad par Chrome headless). 7 cases de BD (`assets/source/comic/`, case 6 = aveu de l'assassin, 1536x1024, à recadrer en 800x480 en retirant surtout le haut). Document de conception des épreuves. Détail fiches (fiche + visages confiant/déçu, repos par `lv_anim`). Sketch de test Kevin sur l'écran + FPS. Trame de la BD d'intro après les mini-jeux.

## En cours
- Sketch de test Kevin + FPS : sous-agent `codeur` (session `ses_da4d4f844ffeFhh7SyV13q7kdS`), worktree `../Workshop-codex-kevin-walk-test`, branche `codex/kevin-walk-test`, base 3b06525. Pas de compilateur Arduino sur ce Mac : compilation et mesure par l'équipe dans l'IDE.
- Firmware contrôleur + paquet ESP-NOW (29 o, broadcast canal 1) : relu, validé, fusionné dans main (`firmware/controller/`). À compiler et câbler par l'équipe.
- Outils Arduino sur ce Mac : arduino-cli 1.6.0 (brew), core esp32 3.3.13, lvgl 9.5.0, lv_conf.h du TP 2 dans ~/Documents/Arduino/libraries. Compilation : `arduino-cli compile -b "esp32:esp32:esp32s3:PSRAM=opi,FlashSize=16M,FlashMode=qio,PartitionScheme=app3M_fat9M_16MB,CDCOnBoot=default" <sketch>` (contrôleur : `-b esp32:esp32:XIAO_ESP32C6`). TP 2, test Kevin (2,05 Mo / 3 Mo) et contrôleur compilent. Aucune carte branchée sur ce Mac.
- Détection des gestes (en-tête C++ pur + tests clang++ sur Mac) : `developpeur` Opus (session `ses_da4d0d28fffeXjy0fquI9TIfjd`), worktree `../Workshop-codex-gestures`, branche `codex/gestures`.
- Chaque épreuve : préparation (défi + calibration du micro), Start au bouton du joystick (remise à zéro des détecteurs), 3-2-1, chrono (`docs/mini_jeux.md`).
- Claude code à la place de Codex (quota ChatGPT bientôt atteint) ; relecture par un `relecteur` neuf. LED RGB abandonnée (décision équipe).

## Open questions / blockers
- 2e carte = Seeed XIAO ESP32C6 : broches adaptées (joystick D0/D1, bouton D3, micro D2, I2C D4/D5), compile ; micro = Grove Sound Sensor v1.7 analogique (5 V : pont diviseur ou test en 3,3 V, broche ADC1)
- FPS mesurés sur la carte : 61 / 30 / 9 avec 1 / 3 / 10 Kevin (voir systemPatterns) ; boîtier en impression
- L'écran d'accueil de l'équipe a été écrasé par le test : son code doit être ajouté au dépôt

## Key files for this task
- `tools/README.md` - chaîne image -> vidéo -> sprites
- `assets/source/characters/kevin_side_neutral.png` - image de départ des animations
