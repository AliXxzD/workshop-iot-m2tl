#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
WALK_DIR = ROOT / "assets/sprites/kevin/walk"
PANEL = ROOT / "assets/source/comic/panel_7.png"
CONVERTER = ROOT / "tools/LVGLImage.py"
SKETCH_DIR = ROOT / "firmware/kevin_walk_test"


def convert(source, output, color_format):
    subprocess.run(
        [sys.executable, str(CONVERTER), "--ofmt", "C", "--cf", color_format,
         "-o", str(output), str(source)],
        check=True,
    )


def main():
    with TemporaryDirectory(dir=SKETCH_DIR) as directory:
        work = Path(directory)
        walk = work / "walk"
        walk.mkdir()
        for direction in ("right", "left"):
            for frame in range(1, 9):
                name = f"{direction}_{frame}.png"
                with Image.open(WALK_DIR / name) as image:
                    image.convert("RGBA").resize((79, 140), Image.Resampling.LANCZOS).save(
                        walk / f"kevin_walk_{name}"
                    )

        background = work / "temple_background.png"
        with Image.open(PANEL) as image:
            top = image.height - image.width * 480 / 800
            image.convert("RGB").resize(
                (800, 480), Image.Resampling.LANCZOS, box=(0, top, image.width, image.height)
            ).save(background)

        convert(walk, work, "RGB565A8")
        convert(background, work, "RGB565")

        # Arduino trouve lvgl.h directement dans le dossier src de la bibliothèque.
        include = b"#ifndef LV_LVGL_H_INCLUDE_SIMPLE\n#define LV_LVGL_H_INCLUDE_SIMPLE\n#endif\n"
        for output in work.glob("*.c"):
            output.write_bytes(include + output.read_bytes())
            output.replace(SKETCH_DIR / output.name)


if __name__ == "__main__":
    main()
