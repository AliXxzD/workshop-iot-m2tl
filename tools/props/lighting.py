# Passe d'éclairage globale (coucher de soleil) appliquée au panorama entier, donc continue aux raccords d'écrans.
# Ombres portées des props, lueur des tōrō, eau qui reflète le ciel + scintillements, étalonnage chaud/froid.
# contenu généré à l'aide de l'IA
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SHADOW = (46, 22, 70)
WARM = (255, 150, 90)

def _arr(im):
    return np.asarray(im.convert("RGBA")).astype(np.float32) / 255.0

def _img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")

def _screen(rgb, col, a):
    c = np.array(col, dtype=np.float32) / 255.0
    return 1.0 - (1.0 - rgb) * (1.0 - c * a[..., None])

def cast_shadow(strip, sprite, ox, oy, sun, ground_top=372, strength=0.62):
    """Ombre portée au sol : silhouette du sprite renversée, écrasée et cisaillée à l'opposé du soleil.
    Soleil bas derrière la scène -> l'ombre tombe vers l'avant (bas de l'écran) et s'éloigne du soleil."""
    a = sprite.split()[3]
    bb = a.getbbox()
    if not bb:
        return
    a = a.crop(bb)
    w, h = a.size
    base_x, base_y = ox + bb[0], oy + bb[3]
    cx = base_x + w / 2
    sh_h = max(6, int(h * 0.15))
    flat = a.transpose(Image.FLIP_TOP_BOTTOM).resize((w, sh_h), Image.LANCZOS)
    away = -1 if cx < sun[0] else 1
    lean = away * min(1.6, abs(cx - sun[0]) / 260 + 0.3)     # plus on est loin du soleil, plus l'ombre s'allonge
    pad = int(abs(lean) * sh_h) + 4
    W2 = w + 2 * pad
    # cisaillement horizontal proportionnel à la distance au pied
    sheared = flat.transform((W2, sh_h), Image.AFFINE, (1, -lean, -pad, 0, 1, 0), Image.BILINEAR)
    m = Image.new("L", strip.size, 0)
    m.paste(sheared, (int(base_x - pad), int(base_y - 2)))
    # ombre de contact, plus dense, au pied
    ImageDraw.Draw(m).ellipse((cx - w * 0.42, base_y - 4, cx + w * 0.42, base_y + 5), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(2.2))
    ma = np.asarray(m).astype(np.float32) / 255.0 * strength
    ma[: ground_top] = 0
    s = _arr(strip)
    sc = np.array(SHADOW, dtype=np.float32) / 255.0
    s[..., :3] = s[..., :3] * (1 - ma[..., None]) + s[..., :3] * sc * 2.2 * ma[..., None]
    strip.paste(_img(s))

def lantern_glow(strip, sprite, ox, oy, radius=26):
    """Lueur chaude autour de la flamme d'un tōrō (repère les pixels de flamme dans le sprite) + flaque de lumière au sol"""
    a = np.asarray(sprite.convert("RGBA")).astype(np.int32)
    hot = (a[..., 0] > 235) & (a[..., 1] > 170) & (a[..., 2] < 190) & (a[..., 3] > 200)
    ys, xs = np.nonzero(hot)
    if len(xs) < 4:
        return
    fx, fy = ox + xs.mean(), oy + ys.mean()
    bb = sprite.getbbox()
    gy = oy + bb[3]
    s = _arr(strip)
    H, W = s.shape[:2]
    y0, y1 = int(max(0, fy - radius * 2.5)), int(min(H, gy + 30))
    x0, x1 = int(max(0, fx - radius * 2.5)), int(min(W, fx + radius * 2.5))
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.hypot(xx - fx, yy - fy)
    sub = s[y0:y1, x0:x1, :3]
    sub = _screen(sub, (255, 140, 50), 0.38 * np.exp(-(d / radius) ** 2))
    sub = _screen(sub, (255, 210, 120), 0.45 * np.exp(-(d / (radius * 0.35)) ** 2))
    # flaque de lumière ovale au sol devant la lanterne
    dg = np.hypot((xx - fx) / (radius * 1.3), (yy - (gy + 10)) / (radius * 0.28))
    sub = _screen(sub, (255, 180, 100), 0.3 * np.exp(-dg ** 2) * (yy > gy - 6))
    s[y0:y1, x0:x1, :3] = sub
    strip.paste(_img(s))
    return fx, fy

WATER = [(34, 56, 128), (52, 92, 172), (96, 150, 214), (170, 214, 246), (236, 248, 255)]

def water_mask(s, spans, top=404):
    rgb = s[..., :3] * 255
    m = np.zeros(rgb.shape[:2], bool)
    for c in WATER:
        m |= (np.abs(rgb - np.array(c)).sum(-1) < 18)
    zone = np.zeros_like(m)
    for a, b in spans:
        zone[top:, int(max(0, a)):int(b)] = True
    return m & zone

def water_light(strip, spans, sun, seed=1):
    """L'eau reflète le ciel du couchant (teinte rose-violet, dorée sous le soleil) + traînée de reflet et scintillements"""
    s = _arr(strip)
    m = water_mask(s, spans)
    H, W = m.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    near = np.exp(-np.abs(xx - sun[0]) / 260)
    rgb = s[..., :3]
    lum = rgb.mean(-1, keepdims=True)
    sky = np.array((150, 86, 150), np.float32) / 255
    gold = np.array((255, 170, 110), np.float32) / 255
    refl = sky * (0.55 + lum) + (gold - sky) * near[..., None] * 0.6
    mixed = rgb * 0.45 + np.clip(refl, 0, 1) * 0.55
    rgb[m] = mixed[m]
    # traînée de reflet du soleil + éclats
    r = random.Random(seed)
    L = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(L)
    for a, b in spans:
        for _ in range(int((b - a) * 2.2)):
            x = r.uniform(a, b); y = r.uniform(410, 478)
            col_w = math.exp(-abs(x - sun[0]) / 70)          # colonne sous le soleil
            if r.random() > 0.08 + 0.9 * col_w:
                continue
            ln = r.uniform(4, 14) * (0.6 + col_w) * (0.6 + (y - 404) / 80)
            d.line((x - ln / 2, y, x + ln / 2, y), fill=int(160 + 95 * col_w), width=2 if r.random() < 0.7 else 3)
    g = np.asarray(L.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255 * m
    rgb[:] = _screen(rgb, (255, 220, 160), np.clip(g * 1.3, 0, 1))
    strip.paste(_img(s))

def grade(strip, sun, seed=3, horizon=372):
    """Étalonnage du couchant : halo chaud autour du soleil qui baigne aussi le décor, ombre froide
    qui monte du premier plan, côtés éloignés du soleil légèrement plus froids. Tramage anti-bandes RGB565."""
    s = _arr(strip)
    rgb = s[..., :3]
    H, W = rgb.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx - sun[0], (yy - sun[1]) * 1.4)
    rgb = _screen(rgb, WARM, 0.22 * np.exp(-d / 420))
    # lumière rasante : les plans hauts (crêtes, cimes) reçoivent plus de doré que le bas
    rgb = _screen(rgb, (255, 196, 130), 0.08 * np.clip((horizon - yy) / 200, 0, 1) * np.exp(-np.abs(xx - sun[0]) / 900))
    # ombre froide du premier plan (bas de l'écran)
    t = np.clip((yy - 392) / 88, 0, 1) ** 1.2
    cool = np.array((0.80, 0.74, 0.92), np.float32)
    rgb = rgb * (1 - t[..., None] * (1 - cool) * 0.8)
    # loin du soleil : légère désaturation froide
    far = np.clip((np.abs(xx - sun[0]) - 300) / 900, 0, 1) * 0.35
    lum = rgb.mean(-1, keepdims=True)
    rgb = rgb * (1 - far[..., None]) + (lum * np.array((0.92, 0.9, 1.06), np.float32)) * far[..., None]
    rng = np.random.default_rng(seed)
    rgb += rng.uniform(-1.2, 1.2, rgb.shape).astype(np.float32) / 255
    s[..., :3] = np.clip(rgb, 0, 1)
    strip.paste(_img(s))
