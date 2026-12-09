# Outils de production des sprites

Chaîne validée pour les animations de Kevin (contenu généré à l'aide de l'IA, voir `AI_LOG.md`).

## Installation
```
python3 -m venv .venv
.venv/bin/pip install -r tools/requirements.txt
```
`imageio-ffmpeg` fournit un binaire ffmpeg : `.venv/bin/python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"`.

## Chaîne
1. `make_green_start.py personnage.png start.png` : personnage sur fond vert pur, format 9:16.
2. Vidéo Seedance 2.0 (Higgsfield, mode `fast`, 9:16, 480p, 4 s, sans audio) avec `start.png` en `start_image`. Prompt : mouvement sur place, caméra fixe, fond vert uni ; accessoires (corde, échelle) en vert pur.
3. `ffmpeg -i video.mp4 frames/%03d.png` (24 i/s).
4. `extract_loop.py frames/ assets/sprites/kevin/<anim>/ 8 24` : détourage, boucle, 8 frames `right_N.png` + miroir `left_N.png`.
5. `anim_preview.py apercu.gif 90 160 assets/sprites/kevin/<anim>/right_*.png` : aperçu RGB565 à la taille du jeu.

## Banc de test LVGL

Depuis la racine, avec l'environnement Python ci-dessus : `python -I tools/make_lvgl_assets.py`.
Le script appelle `LVGLImage.py` de LVGL v9.5.0 et génère dans `firmware/kevin_walk_test/`
les `.c` à compiler avec le sketch : 16 sprites de marche en RGB565A8 (90 × 160) et le
fond du temple en RGB565 (800 × 480). Rejouer la commande après une modification des PNG sources.
