#!/usr/bin/env python3
"""Produit build/images.bin : les grandes images du jeu, lues par firmware/game/image_pack.cpp.

Format (little-endian) : en-tête (magic, version, nombre d'images), une entrée par image
(nom, offset depuis le début du fichier, taille), puis les images RGB565 compressées en zlib.
"""
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/source"
PORTRAITS = ASSETS / "characters/portraits"
OUTPUT = ROOT / "build/images.bin"

WIDTH, HEIGHT = 800, 480
PARTITION_SIZE = 0x9E0000  # partition « ffat » du schéma app3M_fat9M_16MB

HEADER = struct.Struct("<4sHH")
ENTRY = struct.Struct("<16sII")
MAGIC = b"GOON"
VERSION = 1

SOURCES = {
    "home": "screens/home_3.png",
    **{f"comic_{i}": f"comic/panel_{i}.png" for i in range(1, 8)},
    "courtyard": "props/floor1_scene_hd.png",
    "entrance": "props/temple_entree_hd.png",
    "hall": "props/hall_stairs_right.png",
    "workshop": "props/etage1_charpentier_hd.png",
    "nails": "fights/nails.png",
    "game_over": "screens/home_1.png",
}

# Gardiens : chacun donne les images vs_<nom> et win_<nom>, face à Kevin.
GUARDIANS = [
    "carpenter",
]
PORTRAIT_HEIGHT = 330
PORTRAIT_MARGIN = 20


def load_background(source):
    """Met l'image en 800x480, en coupant le haut si elle est trop haute."""
    with Image.open(ASSETS / source) as image:
        top = image.height - image.width * HEIGHT / WIDTH
        return image.convert("RGB").resize(
            (WIDTH, HEIGHT), Image.Resampling.LANCZOS, box=(0, top, image.width, image.height)
        )


def load_portrait(name):
    with Image.open(PORTRAITS / f"{name}.png") as image:
        portrait = image.convert("RGBA")
    portrait = portrait.crop(portrait.getbbox())
    width = round(portrait.width * PORTRAIT_HEIGHT / portrait.height)
    return portrait.resize((width, PORTRAIT_HEIGHT), Image.Resampling.LANCZOS)


def compose_versus(kevin_name, guardian_name):
    """Kevin à gauche et le gardien à droite, tourné vers lui."""
    image = load_background("fights/versus.png")
    kevin = load_portrait(kevin_name)
    guardian = ImageOps.mirror(load_portrait(guardian_name))
    y = HEIGHT - PORTRAIT_HEIGHT
    image.paste(kevin, (PORTRAIT_MARGIN, y), kevin)
    image.paste(guardian, (WIDTH - PORTRAIT_MARGIN - guardian.width, y), guardian)
    return image


def make_images():
    images = {name: load_background(source) for name, source in SOURCES.items()}
    for guardian in GUARDIANS:
        images[f"vs_{guardian}"] = compose_versus("kevin_angry", f"{guardian}_confident")
        images[f"win_{guardian}"] = compose_versus("kevin_neutral", f"{guardian}_defeated")
    return images


def to_rgb565(image):
    red, green, blue = np.moveaxis(np.asarray(image, dtype=np.uint16), 2, 0)
    pixels = (red >> 3) << 11 | (green >> 2) << 5 | blue >> 3
    return pixels.astype("<u2").tobytes()


def main():
    images = {name: zlib.compress(to_rgb565(image), 9) for name, image in make_images().items()}

    table = HEADER.pack(MAGIC, VERSION, len(images))
    offset = HEADER.size + ENTRY.size * len(images)
    for name, data in images.items():
        table += ENTRY.pack(name.encode(), offset, len(data))
        offset += len(data)
        print(f"{name:<14} {len(data):>8} octets")

    pack = table + b"".join(images.values())
    if len(pack) > PARTITION_SIZE:
        raise SystemExit(f"Pack trop gros : {len(pack)} octets pour {PARTITION_SIZE}")
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_bytes(pack)
    print(f"{OUTPUT} : {len(pack)} octets")


if __name__ == "__main__":
    main()
