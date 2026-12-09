"""Build the start image of a sprite video: the character on a flat pure green background.

Usage: make_green_start.py character.png out.png
Portrait 9:16 canvas so the character uses as many video pixels as possible.
"""
import sys
from PIL import Image

CANVAS = (1080, 1920)
CHARACTER_HEIGHT = 0.80  # share of the canvas height
FLOOR_MARGIN = 150


def main():
    character = Image.open(sys.argv[1]).convert("RGBA")
    # Ignore near-transparent stray pixels when cropping
    character = character.crop(character.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox())
    height = int(CANVAS[1] * CHARACTER_HEIGHT)
    width = round(character.width * height / character.height)
    character = character.resize((width, height), Image.LANCZOS)

    canvas = Image.new("RGBA", CANVAS, (0, 255, 0, 255))
    canvas.alpha_composite(character, ((CANVAS[0] - width) // 2, CANVAS[1] - height - FLOOR_MARGIN))
    canvas.convert("RGB").save(sys.argv[2])
    print(f"character {width}x{height} -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
