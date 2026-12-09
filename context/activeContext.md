# Active Context

**Updated:** 2026-12-09

## Status: IN_PROGRESS
**Current task:** Idéation : "Vengeance/Return of the Goon", parodie de film de kung-fu à mini-jeux à double sens (disciple déchu et alcoolique qui se venge de son maître). Concept validé par le prof (le ton tendancieux est un plus). Temple de 6 étages : 5 mini-jeux + boss Maître Goon. En cours : recherche du pipeline d'assets animés (BD, sprites, LVGL) et choix des mini-jeux.

## Completed last session
- Analyse de la carte (specs, GPIO libres, adresses I2C occupées, performances) et choix de stack : Arduino + core 3.0.7 + LVGL 9.5
- Décision : rester sur Arduino plutôt qu'ESP-IDF (délai de 3 jours, gain non garanti pour un jeu simple)
- Création du memory bank

## Next action (do this first)
Test de style : générer la fiche de Kevin avec Codex (`$imagegen`), vérifier transparence et rendu après conversion RGB565. Prompts dans la réponse du 2026-12-09 (charte de style + fiches Kevin et Maître Goon).

## Open questions / blockers
- Kit connu : 2e ESP32, micro, joystick, MPU6050 (+ entrées ajoutables) -> option A retenue. Reste à connaître le modèle exact du 2e ESP32 et du micro (analogique ou I2S)
- Équipe : 2 personnes + Claude
- Créneau d'impression 3D à réserver
- FPS réels sous Arduino à mesurer le jour 1

## Key files for this task
- `context/systemPatterns.md` - contraintes matérielles à respecter pendant l'idéation
