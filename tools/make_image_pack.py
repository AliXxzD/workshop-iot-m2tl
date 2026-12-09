#!/usr/bin/env python3
"""Produit build/images.bin : les grandes images du jeu, lues par firmware/game/image_pack.cpp.

Format (little-endian) : en-tête (magic, version, nombre d'images), une entrée par image
(nom, offset depuis le début du fichier, taille), puis les images RGB565 compressées en zlib.
"""
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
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
    "hall": "props/etage1_hall_hd.png",
    "workshop": "props/etage1_charpentier_hd.png",
}


def to_rgb565(path):
    """Met l'image en 800x480, en coupant le haut si elle est trop haute."""
    with Image.open(path) as image:
        top = image.height - image.width * HEIGHT / WIDTH
        fitted = image.convert("RGB").resize(
            (WIDTH, HEIGHT), Image.Resampling.LANCZOS, box=(0, top, image.width, image.height)
        )
    red, green, blue = np.moveaxis(np.asarray(fitted, dtype=np.uint16), 2, 0)
    pixels = (red >> 3) << 11 | (green >> 2) << 5 | blue >> 3
    return pixels.astype("<u2").tobytes()


def main():
    images = {
        name: zlib.compress(to_rgb565(ROOT / "assets/source" / source), 9)
        for name, source in SOURCES.items()
    }

    table = HEADER.pack(MAGIC, VERSION, len(images))
    offset = HEADER.size + ENTRY.size * len(images)
    for name, data in images.items():
        table += ENTRY.pack(name.encode(), offset, len(data))
        offset += len(data)
        print(f"{name:<12} {len(data):>8} octets")

    pack = table + b"".join(images.values())
    if len(pack) > PARTITION_SIZE:
        raise SystemExit(f"Pack trop gros : {len(pack)} octets pour {PARTITION_SIZE}")
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_bytes(pack)
    print(f"{OUTPUT} : {len(pack)} octets")


if __name__ == "__main__":
    main()
