# Décors détaillés (style cartoon) pour les étages finalisés - contenu généré à l'aide de l'IA
# Unités 400x240 (x2 à l'écran), dessinées sur la toile x4 de gen_maps.Canvas.
import math, random

EXTRA = dict(
    rock0=(58, 44, 82), rock1=(84, 66, 110), rock2=(112, 92, 136), rock3=(144, 122, 160),
    moss0=(70, 110, 50), moss1=(110, 150, 56), moss2=(160, 190, 70),
    foam=(236, 246, 255), haze0=(120, 80, 150), haze1=(150, 100, 170),
    tile0=(44, 40, 66), tile1=(70, 64, 96), tile2=(98, 92, 124),
    paper2=(255, 232, 170), steam=(250, 220, 236),
)

def install(C):
    C.update(EXTRA)

def cloud_big(cv, x, y, w, h, seed):
    r = random.Random(seed)
    lobes = []
    n = max(4, w // 10)
    for i in range(n):
        t = i / (n - 1)
        lx = x + t * w
        lr = h * (0.45 + 0.45 * math.sin(t * math.pi)) + r.uniform(-1, 2)
        lobes.append((lx, y + h - lr * 0.9, lr))
    base = (x - 4, y + h - 6, x + w + 4, y + h + 4)
    cv.ell(base[0] - 1, base[1] - 1, base[2] + 1, base[3] + 1, "out")
    for lx, ly, lr in lobes:
        cv.ell(lx - lr - 1, ly - lr - 1, lx + lr + 1, ly + lr + 1, "out")
    cv.ell(*base, "cloud0")
    for lx, ly, lr in lobes:
        cv.ell(lx - lr, ly - lr, lx + lr, ly + lr, "cloud1")
    for lx, ly, lr in lobes:
        cv.ell(lx - lr * 0.7, ly - lr * 0.95, lx + lr * 0.5, ly + lr * 0.1, "cloud2")
    cv.rect(x - 2, y + h - 2, x + w + 2, y + h + 2, "cloud0")

def mountain_range(cv, base, pts, col, shade):
    poly = [(0, base)] + pts + [(400, base)]
    cv.poly(poly, col, "out")
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y1 > y0:  # versant descendant : ombré
            cv.poly([(x0, y0), (x1, y1), (x1, base), (x0 + (x1 - x0) * 0.4, base)], shade)

def fuji(cv, cx, base, h, hw):
    cv.poly([(cx - hw, base), (cx - 7, base - h), (cx + 7, base - h), (cx + hw, base)], "mt1", "out")
    cv.poly([(cx + 3, base - h), (cx + 7, base - h), (cx + hw, base), (cx + hw * 0.25, base)], "mt0")
    cv.line([(cx - hw * 0.45, base - h * 0.35), (cx - hw * 0.2, base - h * 0.55)], "mt2", 1)
    cap = [(cx - 7, base - h), (cx + 7, base - h)]
    sh = h * 0.34; sx = hw * sh / h
    cap += [(cx + 7 + sx, base - h + sh)]
    for i in range(1, 8):
        t = i / 8
        cap.append((cx + 7 + sx - t * (2 * sx + 14), base - h + sh + (6 if i % 2 else -1) + (3 if i == 3 else 0)))
    cap.append((cx - 7 - sx, base - h + sh))
    cv.poly(cap, "snow1", "out")
    cv.poly([(cx + 3, base - h + 1), (cx + 7, base - h), (cx + 7 + sx, base - h + sh), (cx + 8, base - h + sh + 4)], "snow0")

def cliff(cv, x0, x1, top, bottom, seed, waterfall_x=None):
    r = random.Random(seed)
    pts = [(x0, bottom), (x0 + 3, top + 6), (x0 + 8, top)]
    x = x0 + 8
    while x < x1 - 8:
        x += r.uniform(6, 12); pts.append((min(x, x1 - 8), top + r.uniform(-2, 2)))
    pts += [(x1 - 3, top + 6), (x1, bottom)]
    cv.poly(pts, "rock1", "out")
    # faces ombrées verticales
    for i in range(int((x1 - x0) / 14)):
        fx = x0 + 6 + i * 14 + r.uniform(0, 5)
        cv.poly([(fx, top + 8), (fx + 6, top + 10), (fx + 4, bottom), (fx - 2, bottom)], "rock0")
        cv.line([(fx + 7, top + 12), (fx + 9, top + 22)], "rock2", 1)
    # mousse sur le dessus avec coulures
    cv.poly([(p[0], p[1] - 1) for p in pts[1:-1]] + [(x1 - 3, top + 9), (x0 + 3, top + 9)], "moss1", "out")
    for i in range(int((x1 - x0) / 7)):
        mx = x0 + 4 + i * 7 + r.uniform(0, 3)
        cv.ell(mx - 3, top + 5, mx + 3, top + 10 + r.uniform(0, 8), "moss0")
        cv.ell(mx - 2, top - 3, mx + 3, top + 2, "moss2")

def waterfall2(cv, x, top, bottom, w, seed=1):
    r = random.Random(seed)
    cv.rect(x, top, x + w, bottom, "water1", "out")
    cv.rect(x + 1, top + 1, x + 2, bottom - 1, "water3")
    for i in range(int(w * (bottom - top) / 18)):
        sx = x + 2 + r.uniform(0, w - 3); sy = top + r.uniform(0, bottom - top - 6)
        cv.rect(sx, sy, sx + 0.6, sy + r.uniform(3, 7), "water2" if r.random() < .6 else "water3")
    for k in range(5):
        fx = x - 4 + k * (w + 8) / 4
        cv.ell(fx - 3, bottom - 3, fx + 4, bottom + 3, "foam", "out")
    cv.ell(x - 1, top - 2, x + w + 1, top + 2, "water2", "out")

def castle(cv, cx, base, s=1.0):
    w = 34 * s
    cv.rect(cx - w / 2 - 4, base - 6 * s, cx + w / 2 + 4, base, "stone2", "out")
    for k in range(2):
        hw = w / 2 - k * 7 * s; y1 = base - 6 * s - k * 16 * s; y0 = y1 - 11 * s
        cv.rect(cx - hw, y0, cx + hw, y1, "wood2", "out")
        for wx in range(int(cx - hw + 3), int(cx + hw - 3), max(4, int(6 * s))):
            cv.rect(wx, y0 + 3 * s, wx + 2.5 * s, y1 - 2 * s, "glow1")
        cv.poly([(cx - hw - 7 * s, y0 + 1), (cx - hw + 2, y0 - 5 * s), (cx + hw - 2, y0 - 5 * s), (cx + hw + 7 * s, y0 + 1), (cx + hw + 9 * s, y0 - 2 * s), (cx - hw - 9 * s, y0 - 2 * s)], "tile1", "out")
    cv.rect(cx - 1, base - 6 * s - 32 * s - 4, cx + 1, base - 6 * s - 32 * s + 1, "gold1")

def bridge_arch(cv, x0, x1, y, h):
    n = 40
    top = [(x0 + (x1 - x0) * i / n, y - h * math.sin(math.pi * i / n)) for i in range(n + 1)]
    deck = top + [(p[0], p[1] + 6) for p in reversed(top)]
    cv.poly(deck, "red1", "out")
    for i in range(0, n + 1, 8):
        px, py = top[i]
        cv.rect(px - 0.8, py - 7, px + 0.8, py, "red1", "out")
        cv.ell(px - 1.4, py - 9, px + 1.4, py - 6.5, "red2", "out")
    cv.line([(p[0], p[1] - 6) for p in top], "red1", 1)
    cv.line([(p[0], p[1] + 2) for p in top], "red2", 1)

def bamboo_tall(cv, x, top, base, seed):
    r = random.Random(seed)
    cv.rect(x, top, x + 3, base, "moss1", "out")
    cv.rect(x + 0.6, top + 1, x + 1.2, base - 1, "moss2")
    for y in range(int(top) + 9, int(base), 13):
        cv.rect(x - 0.5, y, x + 3.5, y + 1, "moss0")
    for y in range(int(top), int(base) - 40, 16):
        side = 1 if r.random() < .5 else -1
        bx = x + (3 if side > 0 else 0)
        for k in range(3):
            pts = [(bx, y + 2 + k * 2), (bx + side * (14 - k * 2), y - 2 + k * 5), (bx + side * 4, y + 5 + k * 2)]
            cv.poly([(px + 0.6, py + 0.8) for px, py in pts], "moss0")
            cv.poly(pts, "moss2" if k % 2 else "moss1")

def torii_big(cv, x, base, w, h):
    # pieds de pierre et escalier
    for k in range(3):
        cv.rect(x - 6 + k * 3, base - 4 - k * 4, x + w + 6 - k * 3, base - k * 4, "stone2", "out")
    for px in (x + 6, x + w - 14):
        cv.rect(px, base - h, px + 8, base - 12, "red1", "out")
        cv.rect(px + 1.5, base - h + 2, px + 3, base - 14, "red2")
        cv.rect(px - 1, base - 18, px + 9, base - 12, "out")
    cv.rect(x + 2, base - h + 12, x + w - 2, base - h + 17, "red1", "out")
    cv.poly([(x - 8, base - h - 6), (x - 2, base - h + 1), (x + w + 2, base - h + 1), (x + w + 8, base - h - 6), (x + w + 4, base - h - 1), (x - 4, base - h - 1)], "roof0", "out")
    cv.rect(x - 2, base - h + 1, x + w + 2, base - h + 5, "red1", "out")
    cv.rect(x + w / 2 - 4, base - h + 3, x + w / 2 + 4, base - h + 14, "gold0", "out")
    # corde shimenawa
    cv.line([(x + 8, base - h + 20), (x + w / 2, base - h + 24), (x + w - 8, base - h + 20)], "paper1", 2)
    # bannière du Maître Goon
    bx0, bx1, by0, by1 = x + 18, x + w - 18, base - h + 22, base - 26
    cv.rect(bx0, by0, bx1, by1, "red1", "out")
    cv.rect(bx0 + 2, by0 + 2, bx1 - 2, by1 - 2, "red0")
    cv.rect(bx0 + 3, by0 + 3, bx1 - 3, by0 + 4, "gold1"); cv.rect(bx0 + 3, by1 - 4, bx1 - 3, by1 - 3, "gold1")
    cx = (bx0 + bx1) / 2; cy = (by0 + by1) / 2 + 2
    cv.ell(cx - 4, cy - 14, cx + 4, cy - 6, "dark1")
    cv.ell(cx - 9, cy - 8, cx + 9, cy + 10, "dark1")
    cv.poly([(cx + 7, cy - 4), (cx + 15, cy - 12), (cx + 17, cy - 10), (cx + 9, cy)], "dark1")
    cv.poly([(cx - 7, cy - 2), (cx - 14, cy + 4), (cx - 12, cy + 6), (cx - 5, cy + 2)], "dark1")
    cv.rect(cx - 7, cy + 9, cx - 3, cy + 15, "dark1"); cv.rect(cx + 3, cy + 9, cx + 7, cy + 15, "dark1")

def banana_bunch(cv, x, y, s=1.0):
    cv.line([(x, y - 10 * s), (x, y)], "wood0", 1)
    for k in range(4):
        a = -0.8 + k * 0.5
        bx = x + math.sin(a) * 6 * s
        pts = [(x, y), (bx - 2 * s, y + 6 * s), (bx - 1 * s, y + 12 * s), (bx + 2.5 * s, y + 13 * s), (bx + 1.5 * s, y + 7 * s), (x + 1, y + 1)]
        cv.poly(pts, "ban1", "out")
        cv.line([(bx - 0.5 * s, y + 6 * s), (bx, y + 10 * s)], "ban2", 1)
    cv.ell(x - 2 * s, y - 2 * s, x + 2 * s, y + 2 * s, "moss1", "out")

def sake_jar_big(cv, x, base, s=1.0):
    w, h = 22 * s, 26 * s
    cv.ell(x - w / 2, base - h, x + w / 2, base, "clay1", "out")
    cv.ell(x - w / 2 + 3 * s, base - h + 4 * s, x - w / 2 + 8 * s, base - 6 * s, "clay2")
    cv.rect(x - w / 4, base - h - 4 * s, x + w / 4, base - h + 3 * s, "clay1", "out")
    cv.rect(x - w / 4 - 1, base - h - 6 * s, x + w / 4 + 1, base - h - 3 * s, "clay0", "out")
    cv.ell(x - 6 * s, base - h / 2 - 5 * s, x + 6 * s, base - h / 2 + 5 * s, "paper1", "out")
    cv.poly([(x - 3 * s, base - h / 2 - 2 * s), (x + 3 * s, base - h / 2 + 2 * s), (x + 1 * s, base - h / 2 + 3 * s), (x - 3.5 * s, base - h / 2)], "ban1", "out")

def crate2(cv, x, base, w, h):
    cv.rect(x, base - h, x + w, base, "wood2", "out")
    cv.rect(x + 1.5, base - h + 1.5, x + w - 1.5, base - 1.5, "wood3")
    cv.line([(x + 2, base - h + 2), (x + w - 2, base - 2)], "wood1", 2)
    cv.line([(x + 2, base - 2), (x + w - 2, base - h + 2)], "wood1", 2)
    cv.d.rectangle([x * 4, (base - h) * 4, (x + w) * 4, base * 4], outline=cv.col("out"), width=8)

def wing_chun(cv, x, base):
    cv.rect(x - 10, base - 4, x + 10, base, "wood1", "out")
    cv.rect(x - 5, base - 40, x + 5, base - 4, "wood2", "out")
    cv.rect(x - 3.5, base - 39, x - 2, base - 5, "wood3")
    for y in range(int(base - 36), int(base - 6), 6):
        cv.line([(x - 5, y), (x + 5, y)], "wood1", 1)
    cv.ell(x - 5, base - 43, x + 5, base - 37, "wood2", "out")
    for (dx, y, L) in ((1, base - 30, 9), (-1, base - 30, 9), (1, base - 20, 11)):
        x0 = x + 5 * dx; x1 = x0 + L * dx
        cv.rect(min(x0, x1), y - 2, max(x0, x1), y + 1.5, "wood2", "out")
        cv.ell(x1 - 2, y - 2.5, x1 + 2, y + 2, "wood3", "out")

def bag_frame(cv, x0, x1, top, base):
    """Portique du sac de frappe ; la poutre du haut sert de plateforme"""
    for px in (x0 + 2, x1 - 7):
        cv.rect(px, top + 4, px + 5, base, "wood2", "out")
        cv.rect(px + 1, top + 5, px + 2, base - 1, "wood3")
        cv.poly([(px - 4, base), (px + 9, base), (px + 7, base - 3), (px - 2, base - 3)], "wood1", "out")
    cv.poly([(x0 + 7, top + 6), (x0 + 14, top + 6), (x0 + 7, top + 13)], "wood1", "out")
    cv.poly([(x1 - 7, top + 6), (x1 - 14, top + 6), (x1 - 7, top + 13)], "wood1", "out")
    cv.rect(x0 - 3, top, x1 + 3, top + 6, "wood2", "out")
    cv.rect(x0 - 2, top + 1, x1 + 2, top + 1.5, "wood3")
    cx = (x0 + x1) / 2
    cv.line([(cx, top + 6), (cx, top + 12)], "stone2", 1)
    cv.rrect(cx - 7, top + 12, cx + 7, top + 40, 5, "red1", "out")
    cv.rect(cx - 7, top + 15, cx + 7, top + 17, "red0")
    cv.rect(cx - 5, top + 14, cx - 3.5, top + 36, "red2")
    for k in range(3):  # symbole vapeur
        sx = cx - 3 + k * 3
        cv.line([(sx, top + 30), (sx - 1, top + 26), (sx + 1, top + 23)], "gold1", 1)
    cv.ell(cx - 5, top + 31, cx + 5, top + 34, "gold1")

def target(cv, x, base):
    cv.line([(x - 8, base), (x, base - 14)], "wood1", 2)
    cv.line([(x + 8, base), (x, base - 14)], "wood1", 2)
    cv.ell(x - 12, base - 36, x + 12, base - 12, "wood3", "out")
    cv.ell(x - 9, base - 33, x + 9, base - 15, "paper1", "out")
    cv.ell(x - 6, base - 30, x + 6, base - 18, "wood2")
    cv.ell(x - 3, base - 27, x + 3, base - 21, "red1", "out")

def stool(cv, x, base):
    cv.rect(x - 7, base - 12, x + 7, base - 9, "wood2", "out")
    for lx in (x - 6, x + 4):
        cv.rect(lx, base - 9, lx + 2, base, "wood1", "out")

def bath_tub(cv, x, base, w=34):
    cv.poly([(x, base - 18), (x + w, base - 18), (x + w - 3, base), (x + 3, base)], "wood2", "out")
    for k in range(1, 6):
        cv.line([(x + k * w / 6, base - 17), (x + k * w / 6, base - 1)], "wood1", 1)
    cv.rect(x - 1, base - 13, x + w + 1, base - 11, "stone1", "out")
    cv.rect(x - 1, base - 6, x + w + 1, base - 4, "stone1", "out")
    for k in range(6):
        cv.ell(x + 2 + k * 5, base - 22, x + 9 + k * 5, base - 16, "white", "out")
    # vapeur en coeur
    cx = x + w / 2
    cv.ell(cx - 7, base - 44, cx + 1, base - 36, "steam")
    cv.ell(cx - 1, base - 44, cx + 7, base - 36, "steam")
    cv.poly([(cx - 7, base - 40), (cx + 7, base - 40), (cx, base - 31)], "steam")
    cv.line([(cx, base - 31), (cx - 2, base - 27), (cx + 1, base - 23)], "steam", 2)

def ladder_bamboo(cv, x, top, bottom, w=12):
    for rx in (x, x + w - 3):
        cv.rect(rx, top - 12, rx + 3, bottom, "moss1", "out")
        cv.rect(rx + 0.6, top - 11, rx + 1.2, bottom - 1, "moss2")
        for y in range(int(top) - 4, int(bottom), 15):
            cv.rect(rx - 0.4, y, rx + 3.4, y + 1, "moss0")
    y = top - 2
    while y < bottom - 2:
        cv.rect(x + 2, y, x + w - 2, y + 2, "wood3", "out")
        cv.line([(x + 0.5, y - 1), (x + 3, y + 3)], "paper0", 1)
        cv.line([(x + w - 3, y - 1), (x + w - 0.5, y + 3)], "paper0", 1)
        y += 9

def fan_window(cv, cx, cy, r):
    cv.poly([(cx - r, cy)] + [(cx + r * math.cos(math.pi - a * math.pi / 12), cy - r * math.sin(math.pi - a * math.pi / 12)) for a in range(13)], "paper1", "out")
    for a in range(1, 12):
        ang = math.pi - a * math.pi / 12
        cv.line([(cx, cy), (cx + r * math.cos(ang), cy - r * math.sin(ang))], "wood1", 1)
    cv.ell(cx - 2, cy - 2, cx + 2, cy + 2, "wood1", "out")

def tiled_roof(cv, x0, x1, y, h, overhang=8):
    cv.poly([(x0 - overhang, y + h), (x0 + 4, y), (x1 + 6, y), (x1 + overhang, y + h), (x1 + overhang + 4, y + h - 4), (x0 - overhang - 4, y + h - 4)], "tile1", "out")
    for tx in range(int(x0), int(x1) + 6, 5):
        cv.line([(tx, y + 1), (tx - 3, y + h - 1)], "tile0", 1)
    cv.rect(x0 - overhang - 4, y + h - 4, x1 + overhang + 4, y + h, "tile2", "out")
    cv.rect(x0 + 2, y - 3, x1 + 6, y + 1, "tile0", "out")

def stone_blocks(cv, y0, y1, x0, x1, seed):
    r = random.Random(seed)
    cv.rect(x0, y0, x1, y1, "rock0")
    y = y0 + 3; row = 0
    while y < y1:
        bh = r.uniform(12, 17); x = x0 - row % 2 * 12
        while x < x1:
            bw = r.uniform(22, 34)
            cv.rrect(x + 1, y, x + bw - 1, min(y + bh - 1, y1 + 4), 4, "rock1", "out")
            cv.rrect(x + 3, y + 2, x + bw - 6, y + 5, 2, "rock2")
            if r.random() < .3:
                cv.ell(x + bw * 0.4, y + bh * 0.5, x + bw * 0.4 + 3, y + bh * 0.5 + 2, "pink1")
            x += bw
        y += bh; row += 1
    # mousse qui déborde du chemin
    for x in range(int(x0), int(x1), 4):
        hh = r.uniform(2, 7)
        cv.ell(x - 2, y0 - 2, x + 4, y0 + hh, "moss1")
        if r.random() < .4:
            cv.ell(x, y0 + hh - 2, x + 2, y0 + hh + 3, "moss0")

def path_top(cv, y0, y1, x0, x1, seed):
    r = random.Random(seed)
    cv.rect(x0, y0, x1, y1, "path0", "out")
    cv.rect(x0, y0 + 1, x1, y0 + 3, "path1")
    for _ in range(int((x1 - x0) * 0.6)):
        x = r.uniform(x0, x1); y = r.uniform(y0 + 4, y1 - 2)
        cv.rect(x, y, x + r.uniform(2, 6), y + 0.6, "path1" if r.random() < .6 else "stone2")

def water_strip(cv, x0, x1, y0, y1, seed):
    r = random.Random(seed)
    cv.rect(x0, y0, x1, y1, "water0", "out")
    for _ in range(40):
        x = r.uniform(x0, x1); y = r.uniform(y0 + 2, y1)
        cv.rect(x, y, x + r.uniform(4, 10), y + 0.7, "water2" if r.random() < .7 else "water3")
    for _ in range(3):
        x = r.uniform(x0 + 10, x1 - 10); y = r.uniform(y0 + 8, y1 - 4)
        cv.ell(x - 6, y - 2, x + 6, y + 2, "moss1", "out")
        cv.ell(x + 1, y - 3, x + 4, y - 0.5, "pink1", "out")

def pier(cv, x0, x1, top, bottom):
    for px in range(int(x0) + 4, int(x1), 18):
        cv.rect(px, top + 3, px + 4, bottom, "wood1", "out")
    cv.rect(x0, top, x1, top + 4, "wood2", "out")
    for px in range(int(x0) + 6, int(x1), 8):
        cv.line([(px, top + 0.5), (px, top + 3.5)], "wood1", 1)
    # garde-corps
    for px in range(int(x0) + 2, int(x1), 14):
        cv.rect(px, top - 14, px + 3, top, "wood2", "out")
    cv.rect(x0, top - 14, x1, top - 11, "wood2", "out")
    cv.rect(x0, top - 7, x1, top - 5, "wood2", "out")

def fern(cv, x, base, s, flip=1):
    for k in range(5):
        a = -1.2 + k * 0.6
        tx = x + flip * math.sin(a) * 22 * s; ty = base - math.cos(a) * 18 * s
        pts = [(x, base), (tx, ty), (x + flip * 4 * s, base - 2 * s)]
        cv.poly([(px + 1, py + 1) for px, py in pts], "moss0")
        cv.poly(pts, "moss2" if k % 2 else "moss1")
        cv.line([(x + flip * 1, base - 1), (tx, ty)], "moss0", 1)

def blossom_canopy(cv, x0, y0, x1, y1, seed):
    r = random.Random(seed)
    blobs = [(r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(5, 10)) for _ in range(int((x1 - x0) * (y1 - y0) / 45))]
    for bx, by, br in blobs:
        cv.ell(bx - br - 1, by - br - 1, bx + br + 1, by + br + 1, "out")
    for c, k in (("pink0", 0), ("pink1", 2), ("pink2", 4.5)):
        for bx, by, br in blobs:
            if br - k > 1:
                cv.ell(bx - br + k * 0.2, by - br + k * 0.2, bx + br - k, by + br - k, c)
    for _ in range(30):
        bx, by = r.uniform(x0, x1), r.uniform(y0, y1)
        cv.ell(bx, by, bx + 1.5, by + 1.5, "white")
