# Contrat des épreuves (développement en parallèle)

Le socle (`trial.cpp`, pack, étages) et les épreuves s'écrivent en même temps, sur des branches séparées. Interface : `firmware/game/trial.h`. Règles du jeu : `docs/mini_jeux.md`.

## Sprites du pack (noms et taille, boîte commune par groupe)

| Groupe | Noms | Taille |
|---|---|---|
| Clous | `nail` / `mallet` / `plank` | h 200 / l 150 / l 800 |
| Ramoneur | `sweep_brush` / `soot` | h 180 / l 90 |
| Ballon | `balloon_1..3`, `balloon_sword`, `balloon_pop` | h 260, h 300, l 220 |
| Clown en pied | `clown` | h 175 |
| Moutons, vers la gauche | `sheep_1`, `sheep_2`, `sheep_scared` | l 130 |
| Moutons, vers la droite | `sheep_right_1`, `sheep_right_2`, `sheep_right_scared` | l 130 |
| Vache | `cow_calm`, `cow_angry` | l 420 |
| Seau | `bucket_1..3` | l 110 |
| Lampe | `lamp`, `lamp_hot` | l 260 |
| Gourde de saké | `gourd` | l 155 |
| Fleur | `flower_1..3` | h 300 |
| Fusée, explosions | `rocket`, `firework_1`, `firework_2` | h 90, l 220 |
| Bâton | `staff_dull`, `staff_shiny` | l 500 |
| Champagne | `champagne_1..3` | h 380 |
| Gardiens en pied | `carpenter`, `sweep`, `farmer`, `genie`, `master_goon` | h 170 |
| Maître Goon, combat | `goon_big` | h 260 |
| Kevin | `kevin_right_1..8`, `kevin_left_1..8`, `kevin_right_idle`, `kevin_left_idle` | h 112 |

Un groupe « boîte commune » garde la même boîte pour toutes ses images : on change d'image sans que l'objet saute.
Les dimensions exactes se lisent dans `sprite("nom")->header`.

## Fonds du pack

`sweep`, `clown`, `sheep`, `cow`, `lamp`, `flower`, `boss`, `champagne`, `nails`, `goon_king`.

## Touches du clavier

Flèches = joystick, Entrée = Start, Espace = coup sec ou lancer (pic sur X et Y), C = son fort (3000, cri ou souffle), F / G = secousse à gauche / à droite, V / B = secousse vers le haut / le bas, T = gourde inclinée.
