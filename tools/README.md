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

Conversion LVGL : `LVGLImage.py` du dépôt lvgl (branche `release/v9.5`, `scripts/LVGLImage.py`), format `RGB565A8`.
