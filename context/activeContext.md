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
10/12 : tous les étages en parallèle, contrat `firmware/game/trial.h` + `docs/trial_contract.md` (branche `codex/game`, 3775f93). 5 `developpeur` Opus : socle (`Workshop-codex-game`, ses_da0b5d630ffebbgCKeAxKVEIeL), ramoneur+ballon (`-sweep-clown`, ses_da0b5d62bffeeascpeZOgwiG0Z), fermier (`-farm`, ses_da0b5d627ffeY3EEZB4bvwmUvi), génie (`-genie`, ses_da0b5bd64ffeWTdGErLuO63rrk), boss+champagne (`-boss`, ses_da0b58bdaffegXwHZi0KvGgj6t). FAIT : tout intégré dans `codex/game`, relu, corrigé, compilé (25 % du programme, pack 8,1 Mo), jouable de bout en bout en simulation. PROCHAINE ACTION : flasher (pack `build/images.bin` à 0x610000 + sketch, Chrome déconnecté) et faire jouer l'utilisateur. Puis : lignes `AI_LOG.md` (jeu, images des épreuves, accueil, polices), fusion dans main, réception ESP-NOW (canal 1) quand la gourde est câblée, seuils des gestes, schéma d'architecture, vidéo, présentation (vendredi).

## Fait (session du 2026-12-09 après-midi)
- Dans main : firmware contrôleur XIAO ESP32C6 + paquet ESP-NOW (29 o, broadcast canal 1) ; détection des gestes + tests ; banc d'affichage `firmware/kevin_walk_test` (Kevin 79x140, fond en PSRAM, paliers 1/3/5/10 automatiques). Les retouches de Claude au banc (paliers, variantes -D, fond PSRAM) n'ont pas été relues.
- Outils Arduino sur ce Mac : arduino-cli 1.6.0 (brew), core esp32 3.3.13, lvgl 9.5.0, lv_conf.h du TP 2 dans ~/Documents/Arduino/libraries. Écran : `arduino-cli compile -b "esp32:esp32:esp32s3:PSRAM=opi,FlashSize=16M,FlashMode=qio,PartitionScheme=app3M_fat9M_16MB,CDCOnBoot=default" <sketch>`, port `/dev/cu.usbmodem5CF70424381` ; contrôleur : `-b esp32:esp32:XIAO_ESP32C6`. Ouvrir le moniteur série redémarre la carte.
- Worktrees `../Workshop-codex-{kevin-walk-test,controller,gestures}` fusionnés, à supprimer avec l'accord de l'utilisateur.
- Maps du collègue (branche `claude/project-thread-fbc5ak`) triées par l'utilisateur : accueil et carte du temple rejetés ; étages 2 à 6 rejetés ; cour HD (`assets/source/props/floor1_scene_hd.png`) gardée = scène où Kevin part vers le temple. Entrée du temple / bande monde HD : pas encore jugées. Décors des étages à refaire.
- Nouveaux décors du collègue (même branche, f3b3f37, à valider par l'utilisateur) : étage 1 hall + atelier du charpentier, étage 2 entrée + cuisine du ramoneur (`assets/source/props/etage*_hd.png`, calques animés dans `assets/maps/anim/`). Pas de GIF ni de JSON de niveau pour ces 4 écrans.
- Écran d'accueil retenu : `assets/source/screens/home_3.png` (coup de pied sauté, non commité) ; titre et bouton Start en LVGL.
- Jeu en cours : worktree `../Workshop-codex-game`, branche `codex/game` (`firmware/game/`). Étape 1 (relue, validée) : pack d'images zlib en flash à 0x610000 lu par mmap, accueil, BD, manette clavier Web Serial (`tools/keyboard_controller.html`). Étape 2 (df03f18, sur la carte, relecture en cours) : cour, hall, atelier, versus, épreuve des clous. Combats en vues séparées. Images de toutes les autres épreuves générées (`assets/source/fights/`, `props/`, non commitées dans le worktree ; fond du ramoneur trop sombre pour le hérisson noir). Les 4 décors d'étages 1-2 du collègue sont validés ; on écrit les zones de jeu, escaliers = fondu/rideau, vérifier les dégradés sur la carte.
- Collègue (branche maps, e7f28be) : décors des étages 3 à 6 arrivés (entrée + salle du gardien à chaque étage), à valider. Retouches du jeu en attente de flash : entrée du temple ajoutée, hall avec escalier à droite (`hall.py` relancé avec `STAIR_X0=640`), pose de repos de Kevin, synchro verticale de l'écran (curseur coupé).
- Chaque épreuve : préparation (défi + calibration du micro), Start au bouton du joystick (remise à zéro des détecteurs), 3-2-1, chrono (`docs/mini_jeux.md`).
- Claude code à la place de Codex (quota ChatGPT bientôt atteint) ; relecture par un `relecteur` neuf. LED RGB abandonnée (décision équipe).

## Open questions / blockers
- La manette est une BANANE (pas une gourde ; la gourde de saké reste l'objet de Kevin dans l'histoire ; le code dit encore `gourd_receiver`). Elle marche sur batterie, sans câble. Jeu complet avec Donkey Kong, saké et décors animés flashé le 10/12 (f3b0f5e), relu, validé.
- Manette : marche sans fil avec l'écran (ESP-NOW canal 1, `gourd_receiver.*` dans codex/game) ; joystick recentré au démarrage, axes X/Y échangés (tourné d'un quart de tour) ; coups secs mesurés à 12000-32000 (axes X et Z). Programme d'origine du collègue sauvegardé : `~/Documents/School/Workshop-sauvegarde-gourde/gourde_collegue.bin`. Collage en cours : mesurer ensuite les autres gestes (frotter, champagne, cri, souffle) et le sens du MPU. Micro alimenté par BAT+ (~4,2 V sur D2, conseillé : 3V3).
- 2e carte = Seeed XIAO ESP32C6 : broches adaptées (joystick D0/D1, bouton D3, micro D2, I2C D4/D5), compile ; micro = Grove Sound Sensor v1.7 analogique (5 V : pont diviseur ou test en 3,3 V, broche ADC1)
- FPS : 36 avec 3 personnages animés (Kevin 140 px, fond PSRAM), voir systemPatterns ; boîtier en impression
- L'écran d'accueil de l'équipe a été écrasé par le test : son code doit être ajouté au dépôt

## Key files for this task
- `tools/README.md` - chaîne image -> vidéo -> sprites
- `assets/source/characters/kevin_side_neutral.png` - image de départ des animations
