# Active Context

**Updated:** 2026-12-09

## Status: IN_PROGRESS
**Current task:** "Vengeance of the Goon" : parodie de kung-fu à mini-jeux à double sens, validée par le prof. Temple de 6 étages (5 mini-jeux + boss Maître Goon), déplacement de plateforme. En cours : animations de Kevin.

## Completed last session
- Stack alignée sur le TP 2 du cours ; style cartoon retenu (pixel art écarté)
- Kevin : fiche face v2, profil, profil neutre, 3 portraits (neutre par défaut, énervé en épreuve, bourré après le saké)
- Marche neutre et marche ivre, 8 frames x 2 sens (`assets/sprites/kevin/walk*/`), par vidéo Seedance 2.0 (Higgsfield MCP, `opencode.json`) ; chaîne outillée dans `tools/`
- Saut : 4 poses x 2 sens (`assets/sprites/kevin/jump/`), pose en l'air de face gardée volontairement
- Escalade corde et échelle de dos, 8 frames chacune (`assets/sprites/kevin/climb_rope/`, `climb_ladder/`) : accessoire effacé par Seedance 2.5 `video_edit` ; motifs répétables corde/échelle par Codex (`assets/source/props/`)
- Crédits Higgsfield : 90 restants

- Escalade de corde gardée telle quelle (jambes quasi immobiles, défaut connu accepté pour économiser les crédits ; piste si besoin : effacer la corde de la 1re vidéo, job Higgsfield `1c562c55-142f-4541-b09b-2443b49464a9`, jambes plus vivantes, 15 crédits)

## Next action (do this first)
Choix des 5 mini-jeux (questions en suspens) et document de conception, puis fiches de Maître Goon et des gardiens. En parallèle côté équipe : flasher le TP 2 et mesurer les FPS, lire les capteurs du contrôleur.

## Open questions / blockers
- Mini-jeux : 6 questions en suspens (pis de vache, protéine, clous, mouton, artificier, idées "Claude" encore en lice ?)
- Modèle exact du 2e ESP32 et du micro (analogique ou I2S)
- Créneau d'impression 3D à réserver ; FPS réels à mesurer sur la carte

## Key files for this task
- `tools/README.md` - chaîne image -> vidéo -> sprites
- `assets/source/characters/kevin_side_neutral.png` - image de départ des animations
