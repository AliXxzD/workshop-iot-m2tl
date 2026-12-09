"""Extract a looping sprite animation from green-screen video frames.

Usage: extract_loop.py frames_dir out_dir frames_out fps
frames_dir holds the video frames as PNG (extracted with ffmpeg at `fps`).
Steps: key out the green background, find the best loop period, keep frames_out evenly
spaced frames of one cycle, crop them all to a shared box (common floor line), then save
right_N.png and its mirror left_N.png.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

MIN_PERIOD_S, MAX_PERIOD_S = 0.6, 2.0
SKIP_START_S = 0.4  # ignore the start-up from the still first frame


def key_green(rgb):
    """Return RGBA with the green background made transparent and green spill removed."""
    r, g, b = (rgb[..., i].astype(int) for i in range(3))
    bg = (g > 120) & (g > r + 50) & (g > b + 50)
    edge = (g > r + 20) & (g > b + 20) & ~bg
    out = np.dstack([rgb, np.where(bg, 0, 255)]).astype(np.uint8)
    out[..., 1] = np.where(edge, np.maximum(r, b), out[..., 1])  # despill
    return out


def signature(rgba):
    """Small grayscale thumbnail used to compare poses."""
    img = Image.fromarray(rgba).convert("LA").resize((48, 80))
    return np.asarray(img, dtype=float)


def best_loop(sigs, fps):
    """Pick (error, start, period) whose first and last frames match best."""
    best = None
    lo, hi = int(MIN_PERIOD_S * fps), int(MAX_PERIOD_S * fps)
    for start in range(int(SKIP_START_S * fps), len(sigs) - lo):
        for period in range(lo, min(hi, len(sigs) - 1 - start) + 1):
            err = np.abs(sigs[start] - sigs[start + period]).mean()
            if best is None or err < best[0]:
                best = (err, start, period)
    return best


def main():
    frames_dir, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    frames_out, fps = int(sys.argv[3]), int(sys.argv[4])
    out_dir.mkdir(parents=True, exist_ok=True)

    frames = [key_green(np.asarray(Image.open(p).convert("RGB"))) for p in sorted(frames_dir.glob("*.png"))]
    err, start, period = best_loop([signature(f) for f in frames], fps)
    print(f"{len(frames)} frames, loop start {start}, period {period} ({period / fps:.2f}s), error {err:.1f}")

    picks = [frames[start + round(i * period / frames_out)] for i in range(frames_out)]
    boxes = [Image.fromarray(p).getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox() for p in picks]
    box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    for i, p in enumerate(picks, start=1):
        sprite = Image.fromarray(p).crop(box)
        sprite.save(out_dir / f"right_{i}.png")
        ImageOps.mirror(sprite).save(out_dir / f"left_{i}.png")
    print(f"saved {frames_out} frames per direction, box {box}")


if __name__ == "__main__":
    main()
