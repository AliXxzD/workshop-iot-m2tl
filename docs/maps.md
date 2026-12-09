# Maps du temple (V2, style cartoon)

> Contenu généré à l'aide de l'IA (voir `AI_LOG.md`). Les mini-jeux associés aux étages sont des **hypothèses** à valider avec l'équipe.

Maquette animée (écran de lancement, carte, 6 étages) : https://claude.ai/artifact/86XbJb8ogjZ2hDk9rCBCrR

## Les 8 écrans

| Fichier | Écran | Mini-jeu supposé | Zone de jeu (px écran) |
|---|---|---|---|
| `title_screen` | Accueil + chargement : rivière, pont, torii dans l'eau, cerisiers, tōrō | - | barre de chargement x 220-580, y 392-444 |
| `map_temple` | Carte de progression (tour à 6 étages) | - | étage i : y = 384 - 58·i, h = 44 |
| `floor1_courtyard` | Étage 1 · Cour d'entraînement (niveau tutoriel) | à confirmer | `assets/maps/levels/floor1_courtyard.json` |
| `floor2_bridge` | Étage 2 · Pont des bambous | Équilibre sur le pont (inclinaison) | `assets/maps/levels/floor2_bridge.json` |
| `floor3_banana_storage` | Étage 3 · Réserve à bananes | Attraper les bananes (joystick) | `assets/maps/levels/floor3_banana_storage.json` |
| `floor4_candle_hall` | Étage 4 · Salle des mille bougies | Souffler les bougies (micro) | `assets/maps/levels/floor4_candle_hall.json` |
| `floor5_sake_cellar` | Étage 5 · Cave à saké | Remplir sans renverser (inclinaison) | `assets/maps/levels/floor5_sake_cellar.json` |
| `floor6_goon_roof` | Étage 6 · Toit du Maître Goon | Boss | `assets/maps/levels/floor6_goon_roof.json` |

Style : cartoon comme les persos de l'équipe (aplats, gros contours noirs 4 px, pas de dégradé ni de texte). Règles communes : bande HUD en haut (0-48 px, tramée sombre pour les labels LVGL), ligne des pieds des personnages à **y = 400**, aucun texte dans les images.

## Niveaux jouables (plateforme d'arcade)

Chaque étage finalisé a un fichier `assets/maps/levels/<étage>.json` (coordonnées écran 800x480) généré avec le fond : `platforms` (x0, x1, y du dessus, traversables par dessous), `ladders` (x0, x1, y_top, y_bottom), `ropes` (x, y_top, y_bottom), `spawn`, `exit` (porte vers l'étage suivant), `guardian` (zone du gardien / mini-jeu), `ground_y` = 400. Kevin fait **112 px** de haut à l'écran (taille fixée pour tout le jeu, `KEVIN_H` dans `gen_maps.py`) : sol y=400, plateforme intermédiaire à portée de saut (~100 px), niveau haut vers y=220 (échelle ou corde).

**Étage 1 (tutoriel, version détaillée)** : décor en couches (ciel et nuages, chaîne de montagnes, mont enneigé, falaises moussues avec château et 3 cascades, pont arqué, bambous, cerisier), sol en chemin + mur de grosses pierres moussues, eau et ponton à droite. Parcours : départ sous le grand torii à bannière, mannequin de bois, poutre du portique du sac de frappe (y=300, à sauter), cible, tabouret, bain fumant, gardien au sol (x 400-540), échelle de bambou vers la véranda (y=220), sortie par la porte rouge (x 704-768). Décor dans `tools/maps/detail_props.py`.

Les étages 2 à 6 sont au même niveau de détail (zones en px écran, toutes dans les JSON) :

- **Étage 2, pont des bambous** : gouffre avec rivière, brume et 2 cascades, forêt de bambous, guirlandes de prières et de lanternes, mont enneigé au fond. Corniche à sauter à gauche (y=300), pont suspendu plat (y=400, x 160-640) où se tient le gardien (x 300-520), corde (x=640) vers la corniche du sanctuaire et la sortie (y=240).
- **Étage 3, réserve à bananes** : intérieur bois, 2 fenêtres sur le coucher de soleil et rayons de lumière, régimes suspendus aux poutres. Étagère (y=300), pile de caisses (y=328), échelle (x 548-572) vers la mezzanine et la sortie (y=220). Gardien x 240-520.
- **Étage 4, salle des mille bougies** : hall sombre, piliers rouges, autel avec statue dorée du Maître, bannière, encens, lanternes. Gradins de bougies : gauche (y=344), droite en escalier (y=344 puis 292), galerie de sortie (y=208). Gardien x 240-560.
- **Étage 5, cave à saké** : voûtes de pierre, tonneaux empilés, grande cuve, toiles d'araignée, flaques. Étagère à tonneaux (y=296), échelle (x 496-520) vers la passerelle et la sortie (y=220). Gardien x 240-480.
- **Étage 6, toit du Maître (boss)** : arène sur le faîte au-dessus d'une mer de nuages, grand soleil, gong, bannières. Deux toits de pavillons en hauteur (y=292) pour esquiver, pas de sortie. Boss x 300-660.

## Props d'Asie de l'Est

Inspirés d'un pack de référence (isométrique, pixel art) mais **redessinés** en cartoon vue de face, à l'échelle de Kevin. Code dans `tools/maps/detail_props.py`, sprites générés par `tools/maps/props_sheet.py` dans `assets/maps/props/` (PNG transparents + C RGB565A8, planche `props_sheet.png`) :

- `prop_stone_lantern` (tōrō de pierre), `prop_komainu_left/right` (lions-gardiens), `prop_taiko` (tambour sur support), `prop_hokora` (petit sanctuaire), `prop_torii_shimenawa` (torii à corde sacrée), `prop_pavilion` (pavillon à double toit).
- Déjà peints dans les fonds : pavillon au loin, lion et tōrō (étage 2), sanctuaire aux bananes (étage 3), lions de part et d'autre de l'autel (étage 4), sanctuaire (étage 5), taiko (étage 6). Les sprites séparés servent à en rajouter en jeu ou dans d'autres écrans.

## Calques

1. **Fond fixe** : 1 image 800x480 par étage (`assets/maps/bin/*.bin`). Jamais redessiné, sauf zones invalidées par les sprites.
2. **Décor animé** : petits objets LVGL par-dessus le fond, tous < 64x64 px pour rester légers :
   - lueur des lanternes, flammes des bougies : `lv_obj` rond + `lv_anim` sur l'opacité (ou `lv_animimg` 2-3 frames) ;
   - cascades : `lv_animimg` 3-4 frames d'une bande 16-36 px de large ;
   - pétales (étages 1, 2, 6) : 8 à 14 `lv_obj` 6x4 px déplacés par `lv_anim` (chute en diagonale) ;
   - nuages (étage 6) : bande déplacée en boucle par `lv_anim`, mouvement par pas de 4 px.
3. **Gameplay** : sprites des persos et objets du mini-jeu (équipe assets), dans la zone de jeu.
4. **HUD** : labels LVGL (étage, score, vies) dans la bande du haut.

## Écran d'accueil (animations)

- Rivière qui coule : bande de reflets clippée sur la forme de la rivière, décalée de 4 px par pas (en LVGL : `lv_animimg` de 4 frames de la zone rivière, ou petits traits clairs déplacés par `lv_anim`).
- Pétales qui flottent sur l'eau et pétales qui tombent des cerisiers.
- Feuillages des 2 grands cerisiers = sprites séparés (`assets/maps/sprites/sprite_sakura_*`, RGB565A8 200x140, ~84 Ko chacun en flash) qui oscillent de ±1,5° (en LVGL : décalage de 2 px gauche/droite plutôt qu'une rotation, pas de GPU).
- Cascade sous le temple, lueur des lanternes de pierre, reflets scintillants.
- Barre de chargement (5 messages : bananes, saké, Maître Goon...) puis « Touche pour commencer » qui clignote.

## Cinématique d'entrée

Enchaînement : accueil → cinématique → carte. 5 scènes qui réutilisent les fonds existants (pas de mémoire en plus), bandes noires haut (48 px, bouton Passer + points de progression) et bas (80 px, texte qui s'écrit lettre par lettre). Toucher l'écran termine le texte puis passe à la scène suivante, sinon avance auto après 2,5 s.

1. `map_temple` (zoom lent) : « Il y a bien longtemps, au sommet du temple du Goon... »
2. `floor1_courtyard` : Kevin à l'entraînement.
3. `floor5_sake_cellar` : la jarre de trop, Kevin titube, l'écran tremble, il est éjecté.
4. `title_screen` : dix ans plus tard, Kevin revient sur le pont.
5. `floor6_goon_roof` : Kevin face au toit du Maître, puis bouton « Monter au temple ».

Kevin = les sprites cartoon de l'équipe (`assets/sprites/kevin/` et portraits), juste réduits à 160 px de haut par `tools/maps/scale_kevin.py` (marche, marche ivre, debout, 3 portraits de dialogue 117x112). Le Maître Goon n'apparaît pas encore : l'équipe l'ajoutera avec son propre sprite. Les textes de l'histoire sont à valider.

## Mémoire

- Dessin vectoriel en 1600x960 réduit à 800x480 (bords lissés), aplats sans dégradé : pas de banding en RGB565.
- RGB565 brut : 768 000 o par fond. En LZ4 : **29 à 86 Ko** par fond (les étages détaillés sont plus lourds), **~405 Ko pour les 8**.
- En jeu : 1 seul fond décodé à la fois en PSRAM (768 Ko), libéré au changement d'étage (`lv_image_cache_drop`).
- Vu la taille, les `.bin` peuvent aller sur la partition FATFS ou directement en tableaux C dans le firmware.

## Régénérer

```
python3 tools/maps/gen_maps.py out/                  # PNG 800x480
python3 LVGLImage.py --ofmt BIN --cf RGB565 --compress LZ4 -o assets/maps/bin out/   # script du dépôt lvgl v9.5.0
```
