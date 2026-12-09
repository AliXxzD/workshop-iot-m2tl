"""Preview a sprite animation as it would look on the RGB565 screen (animated GIF).

Usage: anim_preview.py out.gif frame_ms height frame1.png [frame2.png ...]
The character crosses a 480 px wide strip, frames cycling. Frames must share the same box
(as written by extract_loop.py) so the floor line stays fixed.
"""
import sys
from PIL import Image

STRIP_W, PAD, BG = 480, 20, (40, 70, 80, 255)
STEPS = 24


def to_rgb565(img):
    """Simulate RGB565 color depth on an RGBA image."""
    r, g, b, a = img.split()
    r = r.point(lambda v: (v >> 3) << 3)
    g = g.point(lambda v: (v >> 2) << 2)
    b = b.point(lambda v: (v >> 3) << 3)
    return Image.merge("RGBA", (r, g, b, a))


def head_center_x(sprite):
    """Horizontal center of the head (top 20 % of rows), used to anchor frames."""
    alpha = sprite.getchannel("A").point(lambda v: 255 if v > 16 else 0)
    head = alpha.crop((0, 0, sprite.width, sprite.height // 5)).getbbox()
    return (head[0] + head[2]) // 2


def main():
    out, frame_ms, height = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    sources = [Image.open(p).convert("RGBA") for p in sys.argv[4:]]
    sprites = [to_rgb565(s.resize((round(s.width * height / s.height), height), Image.LANCZOS)) for s in sources]
    width = max(s.width for s in sprites)
    frames = []
    for step in range(STEPS):
        sprite = sprites[step % len(sprites)]
        x = PAD + step * (STRIP_W - width - 2 * PAD) // (STEPS - 1) + width // 2 - head_center_x(sprite)
        canvas = Image.new("RGBA", (STRIP_W, height + 2 * PAD + 12), BG)
        canvas.alpha_composite(sprite, (x, PAD + 6))
        frames.append(canvas.convert("RGB").resize((canvas.width * 2, canvas.height * 2), Image.NEAREST))
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=frame_ms, loop=0)
    print(f"{len(frames)} frames -> {out}")


if __name__ == "__main__":
    main()
