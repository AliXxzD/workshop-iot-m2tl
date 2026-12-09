# Active Context

**Updated:** 2026-12-09

## Status: IN_PROGRESS
**Current task:** "Vengeance of the Goon" : parodie de kung-fu à mini-jeux à double sens, validée par le prof. Temple de 6 étages (5 mini-jeux + boss Maître Goon), déplacement de plateforme. En cours : animations de Kevin.

## Completed last session
- Stack alignée sur le TP 2 du cours ; style cartoon retenu (pixel art écarté)
- Kevin : fiche face v2, profil, profil neutre, 3 portraits (neutre par défaut, énervé en épreuve, bourré après le saké)
- Marche neutre et marche ivre, 8 frames x 2 sens (`assets/sprites/kevin/walk*/`), par vidéo Seedance 2.0 (Higgsfield MCP, `opencode.json`) ; chaîne outillée dans `tools/`

## Next action (do this first)
Saut, puis corde, puis échelle : `tools/make_green_start.py` sur `kevin_side_neutral.png`, vidéo Seedance 2.0 fast 9:16 480p (4 crédits), `tools/extract_loop.py`. Échelle et corde vues de dos, accessoire en vert pur. Le saut n'est pas une boucle : choisir accroupi / envol / réception à la main.

## Open questions / blockers
- Mini-jeux : 6 questions en suspens (pis de vache, protéine, clous, mouton, artificier, idées "Claude" encore en lice ?)
- Modèle exact du 2e ESP32 et du micro (analogique ou I2S)
- Créneau d'impression 3D à réserver ; FPS réels à mesurer sur la carte
- Crédits Higgsfield : ~140 restants (plan lite)

## Key files for this task
- `tools/README.md` - chaîne image -> vidéo -> sprites
- `assets/source/characters/kevin_side_neutral.png` - image de départ des animations
