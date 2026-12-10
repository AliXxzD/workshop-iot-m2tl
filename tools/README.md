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

## Images du jeu

Le pack `build/images.bin` contient toutes les images de `firmware/game/` : les fonds 800 x 480,
et les sprites, chargés en mémoire écran par écran. Pour en ajouter une, compléter
les listes en tête de `make_image_pack.py` ; le jeu la retrouve par son nom.
Le pack est flashé à part, une seule fois, puis après chaque modification des images :
```
.venv/bin/python -I tools/make_image_pack.py
~/Library/Arduino15/packages/esp32/tools/esptool_py/5.3.1/esptool --chip esp32s3 \
  --port /dev/cu.usbmodem5CF70424381 --baud 921600 write-flash 0x610000 build/images.bin
```
0x610000 est le début de la partition `ffat` du schéma « 16M Flash (3MB APP/9.9MB FATFS) ».
Téléverser le sketch n'efface pas les images. Fermer le moniteur série et la manette avant de flasher.

## Manette clavier

Ouvrir `tools/keyboard_controller.html` dans Chrome, cliquer sur Connecter et choisir le port de
la carte (elle peut redémarrer) : flèches = joystick, Entrée = Start, Espace = coup sec ou lancer,
C = cri ou souffle, F / G = secousse à gauche / à droite, V / B = secousse vers le haut / le bas,
T = gourde inclinée. Raccourcis de test : 1 à 6 = face au gardien de l'étage, 7 = champagne,
Maj + 1 à 6 = niveau d'action de l'étage, 0 = course du début (sur le port série : `g 1` à `g 7`,
`k 0` à `k 6`).
