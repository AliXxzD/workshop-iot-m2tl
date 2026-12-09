# Générateur procédural des fonds du temple (style cartoon) - contenu généré à l'aide de l'IA
# Dessine en unités 400x240 sur une toile 1600x960, puis réduit à 800x480 (bords lissés).
# Palette limitée, aplats + gros contours noirs : pas de dégradé (banding RGB565, meilleure compression LZ4).
import math, random, sys, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import detail_props as dp

W, H = 400, 240
SCALE = 2
KEVIN_H = 112        # taille de Kevin à l'écran, fixée par Nassim pour tout le jeu
GROUND = 200          # ligne des pieds des personnages (y=400 à l'écran)
HUD = 24              # bande HUD en haut (48 px à l'écran), à garder calme

C = dict(
    out=(26, 16, 38),
    sky0=(48, 26, 84), sky1=(72, 36, 112), sky2=(110, 50, 140), sky3=(160, 64, 150),
    sky4=(214, 90, 140), sky5=(242, 134, 110), sky6=(252, 182, 96),
    sun0=(252, 170, 60), sun1=(255, 214, 110), sun2=(255, 238, 170),
    cloud0=(150, 70, 150), cloud1=(222, 120, 160), cloud2=(250, 170, 170),
    mt0=(84, 56, 128), mt1=(110, 78, 152), mt2=(136, 104, 176), snow0=(200, 190, 232), snow1=(240, 234, 252),
    hill0=(48, 40, 78), hill1=(62, 54, 96),
    leaf0=(34, 62, 52), leaf1=(52, 96, 60), leaf2=(84, 132, 58), leaf3=(140, 170, 60),
    stone0=(66, 52, 76), stone1=(96, 80, 104), stone2=(128, 110, 128), stone3=(162, 144, 150),
    path0=(150, 120, 110), path1=(184, 152, 128),
    wood0=(70, 36, 24), wood1=(112, 60, 30), wood2=(156, 92, 42), wood3=(200, 134, 64),
    red0=(110, 24, 34), red1=(170, 38, 40), red2=(218, 70, 48),
    roof0=(36, 30, 56), roof1=(58, 50, 84), roof2=(86, 76, 112),
    glow0=(255, 150, 60), glow1=(255, 204, 96), glow2=(255, 240, 180),
    ban0=(190, 140, 30), ban1=(244, 206, 60), ban2=(255, 240, 130),
    water0=(36, 60, 130), water1=(56, 100, 170), water2=(110, 170, 220), water3=(200, 230, 250),
    pink0=(200, 70, 140), pink1=(240, 120, 180), pink2=(255, 180, 210),
    clay0=(90, 50, 40), clay1=(134, 80, 56), clay2=(176, 118, 80),
    paper0=(220, 170, 110), paper1=(250, 214, 150),
    dark0=(20, 14, 30), dark1=(34, 24, 48), dark2=(50, 36, 66),
    gold0=(170, 120, 30), gold1=(230, 180, 60),
    white=(250, 246, 240),
)

K = 4      # sur-échantillonnage : on dessine en 1600x960 (unités 400x240 x4), puis réduction /2 -> 800x480
OW = 8     # épaisseur des contours noirs à 1600 px (4 px à l'écran)

dp.install(C)

class Canvas:
    """Style cartoon : aplats, gros contours noirs, bords lissés (dessin x4 puis réduction)."""
    def __init__(s, seed):
        s.im = Image.new("RGB", (W * K, H * K), C["sky0"])
        s.d = ImageDraw.Draw(s.im)
        s.rnd = random.Random(seed)
    @staticmethod
    def col(c):
        return C[c] if isinstance(c, str) else c
    def _o(s, outline):
        return dict(outline=s.col(outline), width=OW) if outline else {}
    def p(s, x, y, c):
        s.d.ellipse([x * K, y * K, x * K + K + 1, y * K + K - 1], fill=s.col(c))
    def rect(s, x0, y0, x1, y1, c, outline=None):
        s.d.rectangle([x0 * K, y0 * K, (x1 + 1) * K - 1, (y1 + 1) * K - 1], fill=s.col(c), **s._o(outline))
    def rrect(s, x0, y0, x1, y1, r, c, outline=None):
        s.d.rounded_rectangle([x0 * K, y0 * K, (x1 + 1) * K - 1, (y1 + 1) * K - 1], radius=r * K, fill=s.col(c), **s._o(outline))
    def poly(s, pts, c, outline=None):
        s.d.polygon([(x * K, y * K) for x, y in pts], fill=s.col(c), **s._o(outline))
    def ell(s, x0, y0, x1, y1, c, outline=None):
        s.d.ellipse([x0 * K, y0 * K, (x1 + 1) * K - 1, (y1 + 1) * K - 1], fill=s.col(c), **s._o(outline))
    def line(s, pts, c, w=1):
        s.d.line([(x * K + K // 2, y * K + K // 2) for x, y in pts], fill=s.col(c), width=int(max(K, w * K)), joint="curve")
    def dither_band(s, y0, y1, ca, cb, x0=0, x1=W - 1):
        pass  # pas de tramage en cartoon : transitions franches entre aplats
    def shade(s, x0, y0, x1, y1, c, alpha):
        # voile uni semi-transparent (lisibilité du HUD, ombres)
        box = (x0 * K, y0 * K, (x1 + 1) * K, (y1 + 1) * K)
        reg = s.im.crop(box)
        s.im.paste(Image.blend(reg, Image.new("RGB", reg.size, s.col(c)), alpha), box)
    def save(s, path):
        s.im.reduce(K // SCALE).save(path)

# ---------- éléments de décor ----------

def sky(cv, bands=("sky0", "sky1", "sky2", "sky3", "sky4", "sky5", "sky6"), top=0, bottom=150):
    n = len(bands)
    h = (bottom - top) / n
    for i, b in enumerate(bands):
        y0, y1 = int(top + i * h), int(top + (i + 1) * h)
        cv.rect(0, y0, W - 1, y1, b)
        if i > 0:
            cv.dither_band(y0, y0 + 2, bands[i - 1], b)

def stars(cv, n, ymax):
    for _ in range(n):
        cv.p(cv.rnd.randrange(W), cv.rnd.randrange(HUD, ymax), "snow0")

def sun(cv, cx, cy, r):
    cv.ell(cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3, "sky5")
    cv.ell(cx - r, cy - r, cx + r, cy + r, "sun0")
    cv.ell(cx - r + 2, cy - r + 2, cx + r - 4, cy + r - 4, "sun1")
    cv.ell(cx - r + 5, cy - r + 4, cx + r - 10, cy + r - 10, "sun2")
    # rayures de coucher de soleil
    for k, yy in enumerate(range(cy + 3, cy + r, 4)):
        cv.rect(cx - r, yy, cx + r, yy + 1 + k // 2, "sky5")

def cloud(cv, x, y, w):
    for i in range(0, w, 6):
        hh = 3 + int(3 * math.sin(i / w * math.pi))
        cv.ell(x + i - 4, y - hh, x + i + 8, y + 3, "cloud1")
    cv.rect(x - 4, y, x + w + 6, y + 2, "cloud0")
    for i in range(2, w - 4, 7):
        cv.p(x + i, y - 2, "cloud2"); cv.p(x + i + 1, y - 2, "cloud2")

def mountain(cv, cx, base, h, hw):
    cv.poly([(cx - hw, base), (cx - 6, base - h), (cx + 6, base - h), (cx + hw, base)], "mt1")
    cv.poly([(cx + 2, base - h), (cx + 6, base - h), (cx + hw, base), (cx + hw // 3, base)], "mt0")
    sh = h // 3
    sx = int(hw * sh / h)
    pts = [(cx - 6 - sx, base - h + sh), (cx - 6, base - h), (cx + 6, base - h), (cx + 6 + sx, base - h + sh)]
    zig = []
    for i in range(7):
        t = i / 6
        zig.append((int(cx + 6 + sx - t * (2 * sx + 12)), base - h + sh + (4 if i % 2 else 0)))
    cv.poly(pts + zig, "snow1")
    cv.poly([(cx + 2, base - h), (cx + 6, base - h), (cx + 6 + sx, base - h + sh), (cx + 4, base - h + sh + 2)], "snow0")

def hills(cv, base, amp, c, seed, period=40):
    r = random.Random(seed)
    ph = r.random() * 6
    pts = [(0, H)]
    for x in range(0, W + 4, 4):
        y = base - amp * (0.5 + 0.5 * math.sin(x / period + ph)) - r.randrange(3)
        pts.append((x, int(y)))
    pts.append((W, H))
    cv.poly(pts, c)

def foliage(cv, x0, x1, ytop, seed, cols=("leaf0", "leaf1", "leaf2")):
    r = random.Random(seed)
    for c in cols:
        for _ in range((x1 - x0) // 5):
            x = r.randrange(x0, x1); y = ytop + r.randrange(0, 10) + cols.index(c) * 3
            rr = r.randrange(3, 7)
            cv.ell(x - rr, y - rr, x + rr, y + rr, c)

def roof(cv, cx, y, hw, h, col="roof1"):
    # toit courbé façon pagode, bords relevés
    cv.poly([(cx - hw - 6, y + h - 3), (cx - hw + 4, y), (cx + hw - 4, y), (cx + hw + 6, y + h - 3),
             (cx + hw + 2, y + h), (cx - hw - 2, y + h)], col, "out")
    cv.line([(cx - hw - 6, y + h - 3), (cx - hw - 8, y + h - 6)], "out", 2)
    cv.line([(cx + hw + 6, y + h - 3), (cx + hw + 8, y + h - 6)], "out", 2)
    cv.line([(cx - hw + 2, y + 2), (cx + hw - 2, y + 2)], "roof2")
    for xx in range(cx - hw, cx + hw, 4):
        cv.p(xx, y + h - 1, "roof0")

def pagoda(cv, cx, base, tiers, w, th, lit=True):
    y = base
    for i in range(tiers):
        hw = w // 2 - i * (w // (tiers * 3))
        cv.rect(cx - hw + 4, y - th, cx + hw - 4, y, "red1", "out")
        if lit:
            for wx in range(cx - hw + 7, cx + hw - 8, 5):
                cv.rect(wx, y - th + 3, wx + 2, y - 3, "glow1")
        roof(cv, cx, y - th - 5, hw, 6)
        y -= th + 5
    cv.line([(cx, y), (cx, y - 6)], "out", 1)
    cv.p(cx, y - 7, "gold1")

def torii(cv, x, base, w, h):
    cv.rect(x + 6, base - h, x + 10, base, "red1", "out")
    cv.rect(x + w - 10, base - h, x + w - 6, base, "red1", "out")
    cv.rect(x + 7, base - h, x + 7, base, "red2")
    cv.rect(x + w - 9, base - h, x + w - 9, base, "red2")
    cv.rect(x + 2, base - h + 8, x + w - 2, base - h + 11, "red1", "out")
    cv.poly([(x - 3, base - h - 3), (x, base - h), (x + w, base - h), (x + w + 3, base - h - 3),
             (x + w, base - h + 2), (x, base - h + 2)], "roof0", "out")
    cv.rect(x + 4, base - 4, x + 12, base, "stone1", "out")
    cv.rect(x + w - 12, base - 4, x + w - 4, base, "stone1", "out")

def lantern(cv, x, y, big=False):
    s = 2 if big else 1
    cv.line([(x, y - 6 * s), (x, y)], "out")
    cv.ell(x - 4 * s, y, x + 4 * s, y + 8 * s, "glow0", "out")
    cv.rect(x - 2 * s, y + 2 * s, x + 1 * s, y + 6 * s, "glow1")
    cv.rect(x - 3 * s, y - 1, x + 3 * s, y, "out")
    cv.rect(x - 3 * s, y + 8 * s, x + 3 * s, y + 8 * s + 1, "out")

def bananas(cv, x, y, n=4):
    cv.line([(x, y - 6), (x, y)], "wood0")
    for i in range(n):
        ox = x - 6 + i * 4
        cv.poly([(x, y), (ox - 1, y + 8), (ox + 1, y + 13), (ox + 3, y + 12), (ox + 2, y + 6), (x + 1, y + 1)], "ban1", "ban0")
        cv.p(ox + 1, y + 8, "ban2"); cv.p(ox + 1, y + 9, "ban2")
    cv.rect(x - 1, y - 1, x + 1, y + 1, "ban0")

def sake_jar(cv, x, base, s=1.0):
    w, h = int(14 * s), int(18 * s)
    cv.ell(x - w // 2, base - h, x + w // 2, base, "clay1", "out")
    cv.rect(x - w // 4, base - h - 3, x + w // 4, base - h + 2, "clay1", "out")
    cv.rect(x - w // 4 - 1, base - h - 4, x + w // 4 + 1, base - h - 3, "out")
    cv.ell(x - w // 2 + 2, base - h + 3, x - w // 2 + 5, base - 6, "clay2")
    cv.rect(x - w // 4, base - h // 2 - 3, x + w // 4, base - h // 2 + 3, "paper1", "out")
    cv.p(x, base - h // 2, "red1"); cv.p(x, base - h // 2 - 1, "red1")

def crate(cv, x, base, s=12):
    cv.rect(x, base - s, x + s, base, "wood2", "out")
    cv.line([(x + 1, base - s + 1), (x + s - 1, base - 1)], "wood1")
    cv.line([(x + 1, base - 1), (x + s - 1, base - s + 1)], "wood1")

def bamboo(cv, x, top, base, c0="leaf1", c1="leaf2"):
    cv.rect(x, top, x + 3, base, c0, None)
    cv.rect(x + 1, top, x + 1, base, c1)
    for y in range(top + 8, base, 14):
        cv.rect(x - 1, y, x + 4, y, "leaf0")
    for y in range(top, base - 30, 22):
        cv.poly([(x + 3, y + 4), (x + 14, y), (x + 5, y + 6)], c1)
        cv.poly([(x, y + 12), (x - 11, y + 8), (x - 2, y + 14)], c0)

def stone_wall(cv, y0, y1, x0=0, x1=W - 1, moss=True, seed=1):
    r = random.Random(seed)
    cv.rect(x0, y0, x1, y1, "stone0")
    row = 0
    y = y0 + 2
    while y < y1:
        bh = r.randrange(9, 14)
        x = x0 - (row % 2) * 10
        while x < x1:
            bw = r.randrange(16, 28)
            cv.rrect(x + 1, y, x + bw - 1, min(y + bh - 1, y1), 3, "stone1", "out")
            cv.line([(x + 3, y + 1), (x + bw - 4, y + 1)], "stone2")
            x += bw
        y += bh
        row += 1
    if moss:
        for x in range(x0, x1, 2):
            hh = r.randrange(1, 5)
            cv.rect(x, y0, x + 1, y0 + hh, "leaf2" if r.random() < .7 else "leaf3")

def floor_path(cv, y0, y1, c0="path0", c1="path1", seed=2):
    r = random.Random(seed)
    cv.rect(0, y0, W - 1, y1, c0)
    cv.rect(0, y0, W - 1, y0, "out")
    for _ in range(120):
        x, y = r.randrange(W), r.randrange(y0 + 2, y1)
        cv.rect(x, y, x + r.randrange(2, 6), y, c1)

def plank_floor(cv, y0, y1, seed=3):
    r = random.Random(seed)
    cv.rect(0, y0, W - 1, y1, "wood2")
    cv.rect(0, y0, W - 1, y0 + 1, "out")
    y = y0 + 2
    while y < y1:
        cv.rect(0, y + 5, W - 1, y + 5, "wood1")
        x = r.randrange(-30, 0)
        while x < W:
            x += r.randrange(30, 60)
            cv.rect(x, y, x, y + 5, "wood1")
        for _ in range(10):
            xx = r.randrange(W); cv.rect(xx, y + 2, xx + 4, y + 2, "wood3")
        y += 6

def wood_wall(cv, y0, y1, x0=0, x1=W - 1):
    cv.rect(x0, y0, x1, y1, "wood1")
    for x in range(x0, x1, 8):
        cv.rect(x, y0, x, y1, "wood0")
        cv.rect(x + 2, y0, x + 2, y1, "wood2")

def pillar(cv, x, y0, y1, c="red1"):
    cv.rect(x, y0, x + 9, y1, c, "out")
    cv.rect(x + 2, y0 + 1, x + 3, y1 - 1, "red2" if c == "red1" else "wood3")
    cv.rect(x - 2, y1 - 4, x + 11, y1, "stone1", "out")

def shoji(cv, x, y, w, h, lit=True):
    cv.rect(x, y, x + w, y + h, "paper1" if lit else "paper0", "wood0")
    for xx in range(x, x + w, 8):
        cv.rect(xx, y, xx, y + h, "wood0")
    for yy in range(y, y + h, 10):
        cv.rect(x, yy, x + w, yy, "wood0")

def candle(cv, x, base, h):
    cv.rect(x - 2, base - h, x + 1, base, "white", "out")
    cv.p(x - 1, base - h + 1, "paper1")
    cv.ell(x - 2, base - h - 6, x + 1, base - h - 1, "glow1")
    cv.p(x - 1, base - h - 3, "glow2"); cv.p(x - 1, base - h - 2, "glow2")

def candle_glow(cv, x, y, r):
    cv.ell(x - r, y - r, x + r, y + r, "dark2")

def barrel(cv, x, base, w=22, h=26):
    cv.rrect(x, base - h, x + w, base, 5, "wood2", "out")
    for yy in (base - h + 5, base - 6):
        cv.rect(x + 1, yy, x + w - 1, yy + 1, "stone0")
    cv.rect(x + 3, base - h + 2, x + 4, base - 3, "wood3")
    cv.rect(x + w // 2 - 4, base - h // 2 - 3, x + w // 2 + 4, base - h // 2 + 3, "paper1", "out")

def barrel_end(cv, cx, cy, r):
    cv.ell(cx - r, cy - r, cx + r, cy + r, "wood2", "out")
    cv.ell(cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3, "wood1")
    cv.ell(cx - 3, cy - 3, cx + 3, cy + 3, "red1", "out")

def petals(cv, n, seed, ymin=HUD, ymax=H):
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(W), r.randrange(ymin, ymax)
        cv.p(x, y, "pink1"); cv.p(x + 1, y, "pink2")

def cherry_tree(cv, x, base, seed):
    cv.poly([(x - 4, base), (x + 4, base), (x + 2, base - 50), (x + 12, base - 80), (x + 6, base - 82), (x - 2, base - 55), (x - 14, base - 76), (x - 18, base - 74), (x - 3, base - 48)], "wood1", "out")
    r = random.Random(seed)
    for c in ("pink0", "pink1", "pink2"):
        for _ in range(30):
            xx = x + r.randrange(-40, 40); yy = base - 80 + r.randrange(-22, 14)
            rr = r.randrange(4, 9)
            cv.ell(xx - rr, yy - rr, xx + rr, yy + rr, c)

def waterfall(cv, x, y0, y1, w):
    cv.rect(x, y0, x + w, y1, "water1")
    r = random.Random(x)
    for xx in range(x, x + w, 2):
        for yy in range(y0, y1, 6):
            o = r.randrange(6)
            cv.rect(xx, yy + o, xx, yy + o + 3, "water2" if r.random() < .6 else "water3")
    cv.ell(x - 6, y1 - 3, x + w + 6, y1 + 5, "water3")

def gong(cv, cx, cy, r):
    cv.rect(cx - r - 8, cy - r - 10, cx - r - 5, GROUND, "wood1", "out")
    cv.rect(cx + r + 5, cy - r - 10, cx + r + 8, GROUND, "wood1", "out")
    cv.rect(cx - r - 10, cy - r - 13, cx + r + 10, cy - r - 9, "red1", "out")
    cv.line([(cx - 4, cy - r - 9), (cx - 2, cy - r)], "out")
    cv.line([(cx + 4, cy - r - 9), (cx + 2, cy - r)], "out")
    cv.ell(cx - r, cy - r, cx + r, cy + r, "gold0", "out")
    cv.ell(cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3, "gold1")
    cv.ell(cx - 5, cy - 5, cx + 5, cy + 5, "gold0", "out")

def banner_goon(cv, x, y, w, h):
    # bannière avec silhouette du Maître Goon (ventre rond, poing levé)
    cv.rect(x, y, x + w, y + h, "red1", "out")
    cv.rect(x - 2, y - 2, x + w + 2, y + 1, "wood1", "out")
    cv.rect(x + 2, y + 2, x + w - 2, y + h - 2, "red0")
    cx = x + w // 2
    cv.ell(cx - 5, y + 6, cx + 5, y + 15, "dark1")
    cv.ell(cx - 11, y + 13, cx + 11, y + h - 8, "dark1")
    cv.poly([(cx + 8, y + 18), (cx + 16, y + 8), (cx + 19, y + 10), (cx + 11, y + 22)], "dark1")
    cv.poly([(cx - 8, y + 20), (cx - 16, y + 26), (cx - 14, y + 29), (cx - 6, y + 25)], "dark1")
    cv.rect(x + 3, y + h - 5, x + w - 3, y + h - 4, "gold1")

def vignette_hud(cv):
    # bande HUD : voile sombre uni pour la lisibilité des labels LVGL
    cv.shade(0, 0, W - 1, HUD - 1, "dark0", 0.55)


# ---------- éléments jouables (plateforme d'arcade) ----------
# Chaque élément jouable s'enregistre dans LEVEL (coordonnées écran 800x480) pour le code du jeu.
LEVEL = {}

def level_reset(name):
    LEVEL.clear()
    LEVEL.update(name=name, kevin_height=160, ground_y=GROUND * SCALE, platforms=[], ladders=[], ropes=[], spawn=None, exit=None, guardian=None)

def _sc(*v):
    return [int(round(a * SCALE)) for a in v]

def platform_wood(cv, x0, x1, top, posts=True):
    """Plateforme en planches (traversable par dessous), pieds de Kevin à y = top"""
    if posts:
        for px in (x0 + 4, x1 - 8):
            cv.rect(px, top + 4, px + 4, GROUND, "wood1", "out")
        cv.line([(x0 + 6, top + 6), (x1 - 6, GROUND - 30)], "wood0", 1)
    cv.rect(x0, top, x1, top + 5, "wood2", "out")
    cv.rect(x0 + 2, top + 1, x1 - 2, top + 1, "wood3")
    for xx in range(x0 + 10, x1, 12):
        cv.rect(xx, top + 1, xx, top + 4, "wood1")
    LEVEL["platforms"].append(dict(zip(("x0", "x1", "y"), _sc(x0, x1, top)), oneway=True))

def veranda(cv, x0, x1, top):
    """Véranda du temple sur pilotis rouges, garde-corps, plateforme haute"""
    for px in range(x0 + 6, x1, 34):
        cv.rect(px, top + 6, px + 5, GROUND, "red1", "out")
        cv.rect(px + 1, top + 8, px + 1, GROUND - 2, "red2")
    cv.rect(x0, top, x1, top + 7, "wood2", "out")
    cv.rect(x0 + 2, top + 1, x1 - 2, top + 2, "wood3")
    cv.rect(x0, top - 14, x1, top - 12, "red1", "out")
    for px in range(x0 + 2, x1, 10):
        cv.rect(px, top - 12, px + 1, top, "red1")
    LEVEL["platforms"].append(dict(zip(("x0", "x1", "y"), _sc(x0, x1, top)), oneway=True))

def ladder(cv, x, top, bottom, w=14):
    """Échelle en bambou, de bottom (sol) à top (plateforme)"""
    cv.rect(x, top - 10, x + 2, bottom, "leaf1", "out")
    cv.rect(x + w - 2, top - 10, x + w, bottom, "leaf1", "out")
    for yy in range(top - 4, bottom, 9):
        cv.rect(x + 2, yy, x + w - 2, yy + 2, "wood3", "out")
    LEVEL["ladders"].append(dict(zip(("x0", "x1", "y_top", "y_bottom"), _sc(x, x + w, top, bottom))))

def rope(cv, x, top, bottom):
    """Corde suspendue (attache en haut), à grimper"""
    cv.rect(x - 1, top, x + 2, bottom, "wood3", "out")
    for yy in range(top + 3, bottom - 2, 5):
        cv.line([(x - 1, yy), (x + 2, yy + 2)], "wood1", 1)
    cv.ell(x - 3, bottom - 3, x + 4, bottom + 3, "wood3", "out")
    LEVEL["ropes"].append(dict(zip(("x", "y_top", "y_bottom"), _sc(x, top, bottom))))

def exit_door(cv, x, bottom, w=40, h=80):
    """Porte vers l'étage suivant (ouverture sombre + linteau + lanternes)"""
    cv.rect(x - 4, bottom - h - 6, x + w + 4, bottom, "red1", "out")
    cv.rect(x, bottom - h, x + w, bottom, "dark0", "out")
    cv.rect(x + 2, bottom - h + 2, x + w - 2, bottom - h + 8, "dark2")
    cv.rect(x - 8, bottom - h - 10, x + w + 8, bottom - h - 6, "roof1", "out")
    lantern(cv, x - 10, bottom - h + 14); lantern(cv, x + w + 10, bottom - h + 14)
    LEVEL["exit"] = dict(zip(("x0", "x1", "y"), _sc(x, x + w, bottom)))

def write_level(path):
    import json
    with open(path, "w") as f:
        json.dump(LEVEL, f, indent=1, ensure_ascii=False)

# ---------- étages ----------

def floor1(cv):
    """Étage 1 : Cour d'entraînement (finalisé). Tutoriel : marcher, sauter sur la poutre du portique, monter à l'échelle, sortir par la véranda."""
    level_reset("floor1_courtyard")
    LEVEL["kevin_height"] = KEVIN_H
    # ciel et lointain
    sky(cv, top=0, bottom=160)
    stars(cv, 20, 50)
    sun(cv, 256, 76, 30)
    dp.cloud_big(cv, 120, 30, 54, 10, 11); dp.cloud_big(cv, 216, 40, 44, 9, 12); dp.cloud_big(cv, 300, 52, 30, 7, 13)
    dp.mountain_range(cv, 150, [(100, 120), (140, 106), (180, 122), (220, 110), (300, 124), (340, 112), (380, 126)], "haze1", "haze0")
    dp.fuji(cv, 262, 150, 74, 96)
    dp.cliff(cv, 96, 196, 84, 175, 21)
    dp.castle(cv, 144, 84, 1.25)
    dp.castle(cv, 184, 100, 0.8)
    dp.cliff(cv, 178, 226, 116, 175, 22)
    dp.cliff(cv, 270, 320, 122, 175, 23)
    dp.waterfall2(cv, 164, 92, 150, 9, 1)
    dp.waterfall2(cv, 206, 122, 165, 8, 2)
    dp.bridge_arch(cv, 222, 276, 130, 10)
    dp.waterfall2(cv, 246, 138, 172, 7, 3)
    foliage(cv, 0, W, 162, 6, ("leaf0", "leaf1", "leaf2"))
    for bx, s_ in ((4, 31), (90, 32), (268, 33)):
        dp.bamboo_tall(cv, bx, 40, 186, s_)
    # cerisier en haut à gauche
    cv.poly([(6, 200), (16, 200), (14, 120), (30, 70), (22, 66), (8, 110)], "wood1", "out")
    cv.line([(18, 96), (52, 70)], "wood1", 3)
    dp.blossom_canopy(cv, -10, 18, 96, 72, 41)
    # temple à droite : rez-de-chaussée éclairé, véranda (plateforme haute), étage avec la sortie
    cv.rect(306, 30, W - 1, 200, "wood1", "out")
    for x in range(310, 400, 10):
        cv.rect(x, 30, x + 1, 200, "wood0")
    dp.tiled_roof(cv, 300, 404, 12, 14)
    dp.tiled_roof(cv, 296, 404, 96, 10, 10)
    cv.rect(316, 136, 396, 194, "paper2", "out")
    for x in range(316, 396, 13):
        cv.rect(x, 136, x + 1, 194, "wood1")
    cv.rect(316, 164, 396, 165, "wood1")
    cv.ell(340, 150, 364, 190, "clay1"); cv.ell(346, 142, 358, 156, "clay1")  # ombre du Maître derrière le shoji
    dp.fan_window(cv, 330, 70, 14)
    LEVEL_TOP = 110
    # sortie
    exit_door(cv, 352, LEVEL_TOP, 32, 62)
    dp.banana_bunch(cv, 312, 34, 1.0); dp.banana_bunch(cv, 397, 104, 0.9)
    lantern(cv, 318, 112)
    # sol : chemin + murs de pierres moussus + eau et ponton à droite
    dp.stone_blocks(cv, 204, H, 0, 300, 51)
    dp.water_strip(cv, 300, W, 210, H, 52)
    dp.path_top(cv, 186, 204, 0, 300, 53)
    dp.pier(cv, 296, W - 1, 200, H)
    # gameplay
    dp.torii_big(cv, 30, 200, 76, 92)
    dp.banana_bunch(cv, 28, 128, 1.1); dp.banana_bunch(cv, 108, 128, 1.1)
    lantern(cv, 28, 150); lantern(cv, 108, 150)
    dp.sake_jar_big(cv, 14, 200, 0.8); dp.crate2(cv, 0, 200, 10, 10)
    dp.wing_chun(cv, 128, 200)
    dp.bag_frame(cv, 152, 196, 150, 200)
    LEVEL["platforms"].append(dict(zip(("x0", "x1", "y"), _sc(149, 199, 150)), oneway=True))
    dp.target(cv, 214, 200)
    dp.stool(cv, 234, 200)
    dp.bath_tub(cv, 248, 200, 30)
    # véranda (plateforme haute) + échelle de bambou
    cv.rect(290, LEVEL_TOP, W - 1, LEVEL_TOP + 5, "wood2", "out")
    cv.rect(292, LEVEL_TOP + 1, W - 2, LEVEL_TOP + 1.5, "wood3")
    for px in (300, 340, 380):
        cv.rect(px, LEVEL_TOP + 5, px + 4, 200, "red1", "out")
    cv.rect(292, LEVEL_TOP - 12, 344, LEVEL_TOP - 9, "red1", "out")
    for px in range(294, 344, 8):
        cv.rect(px, LEVEL_TOP - 9, px + 1.5, LEVEL_TOP, "red1")
    LEVEL["platforms"].append(dict(zip(("x0", "x1", "y"), _sc(286, 399, LEVEL_TOP)), oneway=True))
    dp.ladder_bamboo(cv, 282, LEVEL_TOP, 200)
    LEVEL["ladders"].append(dict(zip(("x0", "x1", "y_top", "y_bottom"), _sc(282, 294, LEVEL_TOP, 200))))
    # premier plan
    dp.fern(cv, 8, 240, 1.2); dp.fern(cv, 120, 240, 0.9, -1); dp.fern(cv, 220, 240, 1.0)
    LEVEL["spawn"] = dict(zip(("x", "y"), _sc(16, 200)))
    LEVEL["guardian"] = dict(zip(("x0", "x1", "y"), _sc(200, 270, 200)))
    petals(cv, 50, 9)
    vignette_hud(cv)

def _plat(x0, x1, y):
    LEVEL["platforms"].append(dict(zip(("x0", "x1", "y"), _sc(x0, x1, y)), oneway=True))

def _ladder(cv, x, top, bottom, w=12):
    dp.ladder_bamboo(cv, x, top, bottom, w)
    LEVEL["ladders"].append(dict(zip(("x0", "x1", "y_top", "y_bottom"), _sc(x, x + w, top, bottom))))

def _sunset_far(cv, sun_xy, seed):
    sky(cv, top=0, bottom=160)
    stars(cv, 24, 56)
    sun(cv, *sun_xy)
    dp.cloud_big(cv, 40, 36, 48, 9, seed); dp.cloud_big(cv, 250, 38, 56, 10, seed + 1); dp.cloud_big(cv, 150, 56, 30, 7, seed + 2)

def floor2(cv):
    """Étage 2 : Pont des bambous. Traverser le pont suspendu au-dessus du gouffre (équilibre), grimper à la corde jusqu'au sanctuaire."""
    level_reset("floor2_bridge")
    LEVEL["kevin_height"] = KEVIN_H
    _sunset_far(cv, (200, 82, 26), 61)
    dp.mountain_range(cv, 150, [(40, 118), (90, 100), (130, 120), (170, 108), (240, 116), (290, 98), (350, 114), (390, 104)], "haze1", "haze0")
    dp.fuji(cv, 196, 150, 60, 80)
    # parois du gouffre au loin (plus sombres)
    dp.chasm_cliff(cv, [(80, 240), (86, 120), (110, 110), (134, 122), (150, 240)], 62)
    dp.chasm_cliff(cv, [(250, 240), (262, 126), (290, 112), (316, 118), (322, 240)], 63)
    dp.pavilion(cv, 291, 114, 0.42)
    dp.waterfall2(cv, 120, 124, 226, 8, 4)
    dp.waterfall2(cv, 280, 118, 226, 10, 5)
    # rivière au fond du gouffre + brume
    dp.water_strip(cv, 80, 322, 224, H, 64)
    dp.mist(cv, 84, 318, 222, 12, "haze1")
    dp.mist(cv, 100, 300, 212, 8, "haze0")
    # falaises de premier plan (sol de jeu à gauche et à droite)
    dp.cliff(cv, -6, 100, 186, H + 4, 65)
    dp.cliff(cv, 300, 406, 186, H + 4, 66)
    # haute corniche à droite (sortie)
    dp.cliff(cv, 326, 406, 120, 188, 67)
    # forêt de bambous sur les deux rives
    for bx, s_ in ((6, 71), (22, 72), (44, 73), (380, 74), (394, 75)):
        dp.bamboo_tall(cv, bx, 30 + (s_ % 3) * 8, 192, s_)
    # guirlandes de prières et lanternes au-dessus du gouffre
    dp.prayer_flags(cv, 60, 70, 340, 64, 18)
    dp.hanging_lantern_string(cv, 58, 96, 330, 92, 6, 14)
    # sanctuaire de sortie sur la corniche
    dp.shrine_gate(cv, 344, 120, 46, 54)
    exit_door(cv, 356, 120, 22, 40)
    dp.stone_lantern(cv, 334, 120, 0.8)
    # pont suspendu (zone d'équilibre) : tablier plat, mains courantes en corde qui pendent
    posts = (92, 310)
    for px in posts:
        cv.rect(px - 2, 166, px + 2, 202, "wood1", "out")
        cv.ell(px - 3, 162, px + 3, 168, "wood2", "out")
    for yy, sag in ((170, 14), (180, 10)):
        pts = [(92 + 218 * t / 30, yy + sag * math.sin(math.pi * t / 30)) for t in range(31)]
        cv.line(pts, "wood0", 1)
        if yy == 180:
            for i in range(2, 30, 3):
                cv.line([pts[i], (pts[i][0], 200)], "wood0", 1)
    cv.rect(92, 200, 310, 204, "wood2", "out")
    for x in range(94, 308, 7):
        cv.rect(x, 200.5, x + 5, 203.5, "wood3" if (x // 7) % 3 else "wood1", "out")
    _plat(80, 320, 200)
    # corniche rocheuse à gauche (plateforme de saut) avec drapeau
    cv.poly([(26, 152), (78, 152), (72, 160), (32, 160)], "rock1", "out")
    cv.rect(28, 149, 76, 153, "moss1", "out")
    _plat(26, 78, 150)
    dp.banner_pole(cv, 66, 150, 34, "red1")
    dp.sake_jar_big(cv, 36, 150, 0.6)
    # corde vers la corniche de sortie
    rope(cv, 320, 120, 194)
    cv.rect(316, 116, 332, 121, "wood1", "out")
    _plat(326, 399, 120)
    # premier plan
    dp.banana_hand(cv, 52, 176, 0.8)
    lantern(cv, 86, 160, True); lantern(cv, 316, 160, True)
    dp.komainu(cv, 368, 200, 1.0, -1)
    dp.fern(cv, 6, 240, 1.1); dp.fern(cv, 360, 240, 1.0, -1)
    LEVEL["spawn"] = dict(zip(("x", "y"), _sc(14, 200)))
    LEVEL["guardian"] = dict(zip(("x0", "x1", "y"), _sc(150, 260, 200)))
    petals(cv, 40, 12)
    vignette_hud(cv)

def floor3(cv):
    """Étage 3 : Réserve à bananes. Intérieur bois au soleil couchant : étagères et caisses en plateformes, échelle vers la mezzanine."""
    level_reset("floor3_banana_storage")
    LEVEL["kevin_height"] = KEVIN_H
    wood_wall(cv, 0, GROUND)
    for x in range(0, W, 16):
        cv.rect(x, 24, x + 1, GROUND, "wood0")
    cv.rect(0, 120, W - 1, 122, "wood0")
    dp.big_window(cv, 150, 44, 250, 112)
    dp.big_window(cv, 34, 50, 90, 100)
    # rayons de lumière sur le mur et le plancher
    dp.light_beam(cv, 152, 248, 116, 30, 200, "wood2")
    dp.light_beam(cv, 36, 88, 104, 18, 160, "wood2")
    dp.ceiling_beams(cv, 18, 6)
    # bananes suspendues aux poutres
    for bx, by in ((60, 34), (128, 40), (272, 36), (300, 46)):
        cv.line([(bx, 25), (bx, by)], "wood0", 1)
        dp.banana_hand(cv, bx, by, 1.0)
    for x in (110, 290):
        lantern(cv, x, 30, True)
    # étagère haute à gauche (plateforme) : régimes et sacs
    dp.shelf(cv, 10, 100, 150, 200)
    dp.shelf(cv, 10, 100, 176)
    for x in (24, 50, 76):
        dp.banana_hand(cv, x, 156, 0.8)
    _plat(10, 100, 150)
    dp.sack(cv, 30, 150, 1.0); dp.sack(cv, 50, 150, 0.85)
    # pile de caisses au centre (plateforme)
    dp.crate2(cv, 186, 200, 22, 18); dp.crate2(cv, 208, 200, 22, 18); dp.crate2(cv, 196, 182, 22, 18)
    _plat(194, 220, 164)
    dp.banana_hand(cv, 236, 184, 0.9)
    # mezzanine à droite + sortie
    veranda(cv, 288, 399, 110)
    exit_door(cv, 344, 110, 30, 58)
    for x in (300, 316):
        dp.crate2(cv, x, 110, 14, 12)
    dp.banana_hand(cv, 388, 92, 0.8)
    _ladder(cv, 274, 110, 200)
    # rez-de-chaussée : tonneaux, sacs, jarres
    dp.barrel_side(cv, 300, 200, 22, 28)
    dp.barrel_side(cv, 326, 200, 22, 28)
    dp.sack(cv, 360, 200, 1.1); dp.sack(cv, 378, 200, 0.9)
    dp.hokora(cv, 140, 200, 1.0)
    dp.banana_hand(cv, 140, 186, 0.45)
    dp.sack(cv, 112, 200, 0.8)
    plank_floor(cv, GROUND, H - 1)
    cv.shade(0, GROUND, W - 1, H - 1, "wood0", 0.15)
    LEVEL["spawn"] = dict(zip(("x", "y"), _sc(14, 200)))
    LEVEL["guardian"] = dict(zip(("x0", "x1", "y"), _sc(120, 260, 200)))
    vignette_hud(cv)

def floor4(cv):
    """Étage 4 : Salle des mille bougies. Hall sombre, autel du Maître ; gradins de bougies en escalier vers la galerie de sortie."""
    level_reset("floor4_candle_hall")
    LEVEL["kevin_height"] = KEVIN_H
    cv.rect(0, 0, W - 1, GROUND, "dark0")
    # panneaux muraux et frise
    for x in range(0, W, 50):
        cv.rect(x + 4, 40, x + 46, 196, "dark1", "out")
        cv.rect(x + 10, 50, x + 40, 90, "dark2")
    cv.rect(0, 24, W - 1, 34, "red0", "out")
    for x in range(4, W, 12):
        cv.rect(x, 27, x + 6, 31, "gold0")
    # autel central
    candle_glow(cv, 200, 110, 46)
    banner_goon(cv, 176, 40, 48, 62)
    cv.rect(146, 150, 254, GROUND, "red0", "out")
    cv.rect(138, 144, 262, 150, "wood1", "out")
    cv.rect(150, 160, 250, 166, "gold0", "out")
    dp.statue_goon(cv, 200, 144, 1.0)
    dp.incense(cv, 160, 144); dp.incense(cv, 240, 144)
    dp.komainu(cv, 132, 200, 0.85, 1); dp.komainu(cv, 268, 200, 0.85, -1)
    # piliers rouges
    for x in (106, 284):
        dp.red_pillar(cv, x, 34, 200, 12)
    dp.red_pillar(cv, 0, 34, 200, 8)
    # lanternes suspendues
    dp.hanging_lantern_string(cv, 0, 40, 110, 44, 3, 10)
    dp.hanging_lantern_string(cv, 290, 44, 400, 40, 3, 10)
    # gradins de bougies (plateformes) : gauche décor jouable, droite escalier vers la galerie
    dp.candle_tier(cv, 12, 100, 172, 200, 8, 81)
    _plat(12, 100, 172)
    dp.candle_tier(cv, 296, 392, 172, 200, 8, 82)
    dp.candle_tier(cv, 320, 392, 146, 172, 6, 83)
    _plat(296, 392, 172); _plat(320, 392, 146)
    # galerie haute à droite (sortie)
    cv.rect(300, 104, W - 1, 110, "wood1", "out")
    cv.rect(300, 92, W - 1, 94, "red1", "out")
    for px in range(302, W, 9):
        cv.rect(px, 94, px + 1.5, 104, "red1")
    _plat(300, 399, 104)
    exit_door(cv, 350, 104, 28, 50)
    # sol : parquet sombre + tapis rouge vers l'autel
    plank_floor(cv, GROUND, H - 1, 5)
    cv.shade(0, GROUND, W - 1, H - 1, "dark0", 0.4)
    cv.poly([(170, GROUND), (230, GROUND), (250, H), (150, H)], "red1", "out")
    cv.poly([(176, GROUND + 2), (224, GROUND + 2), (240, H), (160, H)], "red0")
    for x in (130, 270):
        candle(cv, x, 200, 10); candle_glow(cv, x, 182, 6); candle(cv, x, 200, 10)
    LEVEL["spawn"] = dict(zip(("x", "y"), _sc(14, 200)))
    LEVEL["guardian"] = dict(zip(("x0", "x1", "y"), _sc(120, 280, 200)))
    vignette_hud(cv)

def floor5(cv):
    """Étage 5 : Cave à saké. Voûtes de pierre, étagères à tonneaux en plateforme, échelle vers la passerelle de sortie."""
    level_reset("floor5_sake_cellar")
    LEVEL["kevin_height"] = KEVIN_H
    dp.stone_arch_wall(cv, 40, GROUND, [(16, 112), (150, 250), (288, 384)], 91)
    cv.shade(0, 0, W - 1, GROUND, "dark1", 0.25)
    # tonneaux empilés au fond des voûtes
    for vx in (16, 288):
        for i in range(4):
            dp.barrel_front(cv, vx + 18 + i * 20, 186, 10)
        for i in range(3):
            dp.barrel_front(cv, vx + 28 + i * 20, 166, 10)
    # cuve centrale
    dp.vat(cv, 200, 200, 70, 64)
    cv.line([(226, 136), (246, 110), (246, 80)], "gold1", 2)
    # étagère à tonneaux à gauche (plateforme)
    dp.rack(cv, 20, 108, 148, 200)
    for i in range(4):
        dp.barrel_side(cv, 24 + i * 21, 148, 18, 22, i % 2 == 0)
    _plat(18, 110, 148)
    # passerelle haute à droite + sortie
    veranda(cv, 262, 399, 110)
    exit_door(cv, 340, 110, 30, 58)
    _ladder(cv, 248, 110, 200)
    for i in range(3):
        dp.barrel_side(cv, 300 + i * 30, 200, 24, 30, True)
    dp.hokora(cv, 278, 200, 0.9)
    # lanternes, toiles d'araignée, flaques
    lantern(cv, 64, 52, True); lantern(cv, 200, 48, True); lantern(cv, 336, 52, True)
    dp.cobweb(cv, 2, 26, 18); dp.cobweb(cv, 398, 26, 18, -1); dp.cobweb(cv, 150, 40, 10)
    # sol de pierre
    dp.stone_blocks(cv, GROUND, H, 0, W, 92)
    cv.rect(0, GROUND, W - 1, GROUND + 1, "out")
    dp.puddle(cv, 120, 214, 18); dp.puddle(cv, 280, 226, 24)
    dp.sake_jar_big(cv, 134, 200, 0.7); dp.sake_jar_big(cv, 4, 200, 0.6)
    LEVEL["spawn"] = dict(zip(("x", "y"), _sc(14, 200)))
    LEVEL["guardian"] = dict(zip(("x0", "x1", "y"), _sc(120, 240, 200)))
    vignette_hud(cv)

def floor6(cv):
    """Étage 6 : Toit du Maître Goon (boss). Arène sur le faîte au-dessus d'une mer de nuages, deux toits latéraux en hauteur."""
    level_reset("floor6_goon_roof")
    LEVEL["kevin_height"] = KEVIN_H
    sky(cv, ("sky0", "sky1", "sky2", "sky3", "sky4", "sky5", "sky6"), 0, 180)
    stars(cv, 50, 70)
    sun(cv, 200, 118, 50)
    dp.cloud_big(cv, 20, 40, 60, 11, 101); dp.cloud_big(cv, 300, 34, 70, 12, 102); dp.cloud_big(cv, 120, 70, 36, 8, 103)
    dp.mountain_range(cv, 172, [(20, 140), (60, 120), (100, 150), (300, 150), (340, 116), (380, 136)], "haze1", "haze0")
    # mer de nuages
    for i, y in enumerate((160, 170, 180)):
        dp.mist(cv, -20 + i * 9, W + 20, y, 18, ("cloud0", "cloud1", "cloud2")[i])
    # pagodes lointaines dans les nuages
    dp.castle(cv, 60, 162, 0.7); dp.castle(cv, 344, 164, 0.6)
    # toit-arène (sol du combat)
    dp.roof_arena(cv, 200, 30, 370)
    dp.shachihoko(cv, 34, 197, 1); dp.shachihoko(cv, 366, 197, -1)
    # pavillons latéraux : leur toit est une plateforme haute
    for x0, x1, fl in ((6, 86, 1), (314, 394, -1)):
        cv.rect(x0 + 8, 156, x1 - 8, 200, "wood1", "out")
        cv.rect(x0 + 14, 164, x1 - 14, 192, "paper2", "out")
        cv.rect((x0 + x1) / 2 - 1, 164, (x0 + x1) / 2 + 1, 192, "wood1")
        cv.rect(x0 + 14, 177, x1 - 14, 178, "wood1")
        cv.poly([(x0 - 8, 158), (x0 - 4, 162), (x1 + 4, 162), (x1 + 8, 158), (x1 + 2, 150), (x0 - 2, 150)], "tile1", "out")
        for tx in range(int(x0), int(x1), 6):
            cv.line([(tx, 151), (tx - 1, 160)], "tile0", 1)
        cv.rect(x0 - 2, 146, x1 + 2, 151, "tile0", "out")
        cv.rect(x0, 147, x1, 147.6, "tile2")
        dp.shachihoko(cv, x0 + 2, 146, 1); dp.shachihoko(cv, x1 - 2, 146, -1)
        lantern(cv, x0 + 4, 166); lantern(cv, x1 - 4, 166)
        _plat(x0 - 2, x1 + 2, 146)
    gong(cv, 200, 156, 16)
    for x in (100, 290):
        dp.banner_pole(cv, x, 200, 62, "red1")
    dp.hanging_lantern_string(cv, 102, 140, 176, 136, 2, 8)
    dp.taiko(cv, 132, 200, 1.1)
    dp.hanging_lantern_string(cv, 224, 136, 292, 140, 2, 8)
    LEVEL["spawn"] = dict(zip(("x", "y"), _sc(60, 200)))
    LEVEL["guardian"] = dict(zip(("x0", "x1", "y"), _sc(150, 330, 200)))
    petals(cv, 30, 31, HUD, 150)
    vignette_hud(cv)

def temple_map(cv):
    """Carte du temple : la tour à 6 étages, sert d'écran de progression"""
    sky(cv); stars(cv, 50, 80)
    sun(cv, 330, 150, 30)
    cloud(cv, 30, 60, 60); cloud(cv, 290, 70, 70)
    mountain(cv, 330, 200, 60, 100)
    hills(cv, 200, 20, "hill1", 41)
    cx = 200
    base = 214
    th = 22
    y = base
    for i in range(6):
        hw = 64 - i * 8
        cv.rect(cx - hw + 6, y - th, cx + hw - 6, y, "red1", "out")
        cv.rect(cx - hw + 8, y - th + 1, cx - hw + 9, y - 1, "red2")
        # fenêtres de l'étage (le jeu allume/éteint via un overlay LVGL)
        for wx in range(cx - hw + 14, cx + hw - 16, 8):
            cv.rect(wx, y - th + 5, wx + 4, y - 5, "dark1", "out")
        roof(cv, cx, y - th - 7, hw, 8)
        y -= th + 7
    cv.line([(cx, y), (cx, y - 14)], "gold1", 2)
    for k in range(3): cv.ell(cx - 3, y - 6 - k * 4, cx + 3, y - 2 - k * 4, "gold1", "out")
    stone_wall(cv, base, H - 1, seed=42)
    cv.rect(cx - 30, base - 2, cx + 30, base + 1, "stone2", "out")
    torii(cv, 40, base, 60, 56)
    cherry_tree(cv, 350, base, 43)
    foliage(cv, 0, 120, base - 12, 44); foliage(cv, 280, W, base - 12, 45)
    lantern(cv, 50, 170); lantern(cv, 90, 170)
    petals(cv, 50, 46)
    vignette_hud(cv)


def river_banks(t):
    # bords gauche/droit de la rivière à la hauteur t (0 = horizon y150, 1 = bas y240)
    cx = 200 + 30 * math.sin(t * 3.2) - 20 * t
    hw = 6 + 90 * t * t + 20 * t
    return cx - hw, cx + hw

def river_poly():
    left, right = [], []
    for i in range(0, 31):
        t = i / 30
        y = 150 + 90 * t
        a, b = river_banks(t)
        left.append((a, y)); right.append((b, y))
    return left + right[::-1]

def toro(cv, x, base):
    # lanterne de pierre (tōrō)
    cv.rect(x - 2, base - 10, x + 2, base, "stone2", "out")
    cv.rect(x - 6, base - 2, x + 6, base, "stone1", "out")
    cv.rect(x - 5, base - 18, x + 5, base - 10, "stone2", "out")
    cv.rect(x - 2, base - 16, x + 2, base - 12, "glow1")
    cv.poly([(x - 9, base - 18), (x, base - 25), (x + 9, base - 18)], "stone1", "out")
    cv.rect(x - 1, base - 28, x + 1, base - 25, "stone2", "out")

def sakura_trunk(cv, x, base, h, lean):
    cv.poly([(x - 5, base), (x + 5, base), (x + 3 + lean // 2, base - h // 2), (x + lean + 2, base - h),
             (x + lean - 2, base - h), (x - 2 + lean // 2, base - h // 2)], "wood1", "out")
    cv.line([(x + lean // 2, base - h // 2), (x + lean // 2 - 18, base - h + 6)], "wood1", 3)
    cv.line([(x + lean // 2 + 1, base - h // 2 - 6), (x + lean // 2 + 20, base - h + 4)], "wood1", 3)
    cv.p(x - 1, base - 6, "wood2"); cv.p(x - 1, base - 7, "wood2")

def title_screen(cv):
    """Écran d'accueil : rivière, cerisiers, temple (les feuillages des grands cerisiers sont des sprites séparés)"""
    sky(cv); stars(cv, 40, 70)
    cloud(cv, 250, 46, 60); cloud(cv, 20, 70, 44)
    sun(cv, 108, 100, 24)
    mountain(cv, 80, 152, 58, 86)
    hills(cv, 152, 10, "hill1", 51, 26)
    # falaise + temple à droite
    cv.poly([(300, 152), (312, 128), (330, 120), (384, 120), (400, 126), (400, 160), (300, 160)], "stone1", "out")
    foliage(cv, 300, 400, 116, 52, ("leaf0", "leaf1"))
    pagoda(cv, 352, 122, 4, 46, 9)
    waterfall(cv, 318, 132, 160, 8)
    hills(cv, 158, 6, "leaf0", 53, 18)
    foliage(cv, 0, 400, 152, 54, ("leaf0", "leaf1", "leaf2"))
    # berges herbeuses
    cv.rect(0, 160, W - 1, H - 1, "leaf1")
    r = random.Random(55)
    for _ in range(260):
        x, y = r.randrange(W), r.randrange(162, H)
        cv.rect(x, y, x + 1, y, "leaf2" if r.random() < .7 else "leaf3")
    # rivière
    cv.poly(river_poly(), "water1", "out")
    for i in range(0, 30):
        t = i / 30
        a, b = river_banks(t)
        y = int(150 + 90 * t)
        cv.rect(int(a) + 1, y, int(b) - 1, y, "water0" if i % 3 == 0 else "water1")
        cv.p(int(a) + 1, y, "stone2"); cv.p(int(b) - 1, y, "stone2")
    # cailloux de berge
    for i in range(3, 30, 3):
        t = i / 30
        a, b = river_banks(t); y = int(150 + 90 * t); s = 2 + i // 8
        cv.ell(a - s - 1, y - s, a + s - 1, y + s, "stone2", "out")
        cv.ell(b - s + 1, y - s, b + s + 1, y + s, "stone2", "out")
    # torii dans l'eau
    a, b = river_banks(0.25)
    torii(cv, int((a + b) / 2) - 13, 172, 26, 22)
    # pont rouge
    t = 0.45; a, b = river_banks(t); yb = int(150 + 90 * t)
    for x in range(int(a) - 14, int(b) + 15):
        u = (x - (a + b) / 2) / ((b - a) / 2 + 14)
        y = int(yb - 10 * (1 - u * u))
        cv.rect(x, y, x, y + 4, "red1"); cv.p(x, y, "out"); cv.p(x, y + 4, "out"); cv.p(x, y + 1, "red2")
        cv.p(x, y - 7, "red1"); cv.p(x, y - 8, "out")
        if (x - int(a)) % 12 == 0:
            cv.rect(x - 1, y - 9, x + 1, y, "red1", "out")
    # nénuphars
    for (tt, off) in ((0.75, -0.5), (0.85, 0.4), (0.95, -0.2), (0.65, 0.3)):
        a, b = river_banks(tt); y = int(150 + 90 * tt); x = int((a + b) / 2 + off * (b - a) / 2)
        cv.ell(x - 5, y - 2, x + 5, y + 2, "leaf2", "out"); cv.p(x + 1, y - 1, "pink1"); cv.p(x + 2, y - 1, "pink2")
    # petits cerisiers au loin
    for x, base in ((150, 160), (258, 158)):
        cv.rect(x - 1, base - 12, x + 1, base, "wood1")
        for c in ("pink0", "pink1", "pink2"):
            for _ in range(8):
                xx = x + r.randrange(-12, 12); yy = base - 16 + r.randrange(-6, 5); rr = r.randrange(3, 6)
                cv.ell(xx - rr, yy - rr, xx + rr, yy + rr, c)
    # décor de berge
    toro(cv, 96, 206); toro(cv, 316, 206)
    sake_jar(cv, 340, 226, 1.1); crate(cv, 352, 226, 12); bananas(cv, 356, 200, 4)
    sake_jar(cv, 64, 226, 0.9)
    # troncs des grands cerisiers (feuillages = sprites animés)
    sakura_trunk(cv, 30, 238, 80, 10)
    sakura_trunk(cv, 378, 238, 76, -10)
    petals(cv, 30, 56, 160, H)
    vignette_hud(cv)

def sakura_canopy(path, w, h, seed):
    """Feuillage de cerisier en sprite transparent (cartoon), animé en jeu par lv_anim"""
    F = 8
    im = Image.new("RGBA", (w * F, h * F), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    blobs = [(r.randrange(12, w - 12), r.randrange(12, h - 12), r.randrange(7, 12)) for _ in range(22)]
    for (x, y, rr) in blobs:
        d.ellipse([(x - rr) * F - OW * 2, (y - rr) * F - OW * 2, (x + rr) * F + OW * 2, (y + rr) * F + OW * 2], fill=C["out"] + (255,))
    for col, k in (("pink0", 0), ("pink1", 2.5), ("pink2", 6)):
        for (x, y, rr) in blobs:
            rr2 = rr - k
            if rr2 > 1:
                d.ellipse([(x - rr2 - k / 3) * F, (y - rr2 - k / 3) * F, (x + rr2 - k / 3) * F, (y + rr2 - k / 3) * F], fill=C[col] + (255,))
    for _ in range(18):
        x, y = r.randrange(6, w - 6), r.randrange(6, h - 6)
        if im.getpixel((x * F, y * F))[3]:
            d.ellipse([x * F - 6, y * F - 6, x * F + 6, y * F + 6], fill=C["white"] + (255,))
    im.resize((w * SCALE, h * SCALE), Image.LANCZOS).save(path)


FLOORS = [
    ("title_screen", title_screen),
    ("map_temple", temple_map), ("floor1_courtyard", floor1), ("floor2_bridge", floor2),
    ("floor3_banana_storage", floor3), ("floor4_candle_hall", floor4),
    ("floor5_sake_cellar", floor5), ("floor6_goon_roof", floor6),
]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name, fn in FLOORS:
        cv = Canvas(hash(name) & 0xffff)
        LEVEL.clear()
        fn(cv)
        cv.save(os.path.join(out, name + ".png"))
        if LEVEL:
            write_level(os.path.join(out, name + ".json"))
        print(name)
    sakura_canopy(os.path.join(out, "sprite_sakura_left.png"), 100, 70, 61)
    sakura_canopy(os.path.join(out, "sprite_sakura_right.png"), 96, 68, 62)


