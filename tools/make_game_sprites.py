#!/usr/bin/env python3
"""Génère les sprites de firmware/game/ (sprite_*.c) à partir des PNG sources."""
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
WALK = ROOT / "assets/sprites/kevin/walk"
CHARACTERS = ROOT / "assets/source/characters"
PROPS = ROOT / "assets/source/props"
CONVERTER = ROOT / "tools/LVGLImage.py"
SKETCH_DIR = ROOT / "firmware/game"

KEVIN_HEIGHT = 112
CARPENTER_HEIGHT = 170
NAIL_HEIGHT = 200
MALLET_WIDTH = 150
PLANK_WIDTH = 800

# Arduino trouve lvgl.h directement dans le dossier src de la bibliothèque.
INCLUDE = b"#ifndef LV_LVGL_H_INCLUDE_SIMPLE\n#define LV_LVGL_H_INCLUDE_SIMPLE\n#endif\n"


def load(path):
    with Image.open(path) as image:
        return image.convert("RGBA")


def crop(image):
    """Recadre sur le contenu visible, sans les pixels presque transparents du bord."""
    return image.crop(image.getchannel("A").point(lambda alpha: 255 * (alpha > 128)).getbbox())


def scale(image, factor):
    size = (round(image.width * factor), round(image.height * factor))
    return image.resize(size, Image.Resampling.LANCZOS)


def make_sprites():
    """Sprites transparents, par nom."""
    sprites = {}
    for side in ("right", "left"):
        for frame in range(1, 9):
            kevin = load(WALK / f"{side}_{frame}.png")   # même boîte pour toutes : pas de recadrage
            sprites[f"kevin_{side}_{frame}"] = scale(kevin, KEVIN_HEIGHT / kevin.height)

    idle = crop(load(CHARACTERS / "kevin_side_neutral.png"))
    idle = scale(idle, KEVIN_HEIGHT / idle.height)
    sprites["kevin_right_idle"] = idle
    sprites["kevin_left_idle"] = ImageOps.mirror(idle)

    carpenter = ImageOps.mirror(crop(load(CHARACTERS / "carpenter_ref.png")))   # tourné vers Kevin
    sprites["carpenter"] = scale(carpenter, CARPENTER_HEIGHT / carpenter.height)
    nail = crop(load(PROPS / "nail.png"))
    sprites["nail"] = scale(nail, NAIL_HEIGHT / nail.height)
    mallet = crop(load(PROPS / "mallet.png"))
    sprites["mallet"] = scale(mallet, MALLET_WIDTH / mallet.width)
    return sprites


def make_plank():
    """Planche sans transparence, sur fond noir comme son contour : plus légère et plus rapide."""
    plank = crop(load(PROPS / "plank.png"))
    opaque = Image.new("RGB", plank.size)
    opaque.paste(plank, mask=plank)
    return scale(opaque, PLANK_WIDTH / plank.width)


def convert(image, name, color_format, work):
    source = work / f"sprite_{name}.png"
    image.save(source)
    subprocess.run(
        [sys.executable, "-I", str(CONVERTER), "--ofmt", "C", "--cf", color_format,
         "-o", str(work), str(source)],
        check=True,
    )
    output = source.with_suffix(".c")
    (SKETCH_DIR / output.name).write_bytes(INCLUDE + output.read_bytes())
    print(f"{output.name} : {image.width} x {image.height}")


def main():
    with TemporaryDirectory() as directory:
        work = Path(directory)
        for name, image in make_sprites().items():
            convert(image, name, "RGB565A8", work)
        convert(make_plank(), "plank", "RGB565", work)


if __name__ == "__main__":
    main()
