"""Build the start image of a sprite video: the character on a flat pure green background.

Usage: make_green_start.py character.png out.png [height_ratio]
Portrait 9:16 canvas so the character uses as many video pixels as possible.
height_ratio (default 0.80) is the character's share of the canvas height; lower it to
leave headroom for a jump.
"""
import sys
from PIL import Image

CANVAS = (1080, 1920)
FLOOR_MARGIN = 150


def main():
    character = Image.open(sys.argv[1]).convert("RGBA")
    # Ignore near-transparent stray pixels when cropping
    character = character.crop(character.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox())
    height_ratio = float(sys.argv[3]) if len(sys.argv) > 3 else 0.80
    height = int(CANVAS[1] * height_ratio)
    width = round(character.width * height / character.height)
    character = character.resize((width, height), Image.LANCZOS)

    canvas = Image.new("RGBA", CANVAS, (0, 255, 0, 255))
    canvas.alpha_composite(character, ((CANVAS[0] - width) // 2, CANVAS[1] - height - FLOOR_MARGIN))
    canvas.convert("RGB").save(sys.argv[2])
    print(f"character {width}x{height} -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
