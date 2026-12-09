# Bande de sol de premier plan (chemin, murs de pierres moussus, eau, ponton) - cartoon HD - contenu généré à l'aide de l'IA
import math, random
from ink import P

P.update(
    rk0=(66, 42, 76), rk1=(98, 64, 106), rk2=(132, 90, 130), rk3=(166, 122, 154), rk4=(198, 156, 178),
    pa0=(160, 112, 104), pa1=(196, 148, 128), pa2=(224, 182, 150), pa3=(244, 214, 176),
    wa0=(34, 56, 128), wa1=(52, 92, 172), wa2=(96, 150, 214), wa3=(170, 214, 246), wa4=(236, 248, 255),
    wd0=(78, 42, 28), wd1=(120, 66, 34), wd2=(164, 98, 48), wd3=(204, 140, 72),
    pink=(244, 120, 170), pink2=(255, 186, 214),
)

def boulder(v, x0, y0, x1, y1, seed, moss=True, ow=4):
    """Pierre arrondie : volume éclairé en haut à gauche, ombre en bas à droite, grain, mousse sur le dessus"""
    r = random.Random(seed)
    w, h = x1 - x0, y1 - y0
    rr = min(w, h) * 0.38
    v.ell(x0, y0, x1, y1 + h * 0.2, "rk2", ow) if False else None
    v.shape([(x0 + rr, y0), (x1 - rr, y0 + r.uniform(-2, 2)), (x1 - rr * 0.3, y0 + rr * 0.3), (x1, y0 + rr), (x1 + r.uniform(-2, 1), y1 - rr * 0.5),
             (x1 - rr * 0.4, y1), (x0 + rr * 0.4, y1), (x0, y1 - rr * 0.5), (x0, y0 + rr), (x0 + rr * 0.3, y0 + rr * 0.3)], "rk2", ow, 0.5)
    v.fill([(x1 - w * 0.3, y0 + h * 0.15), (x1 - rr * 0.3, y0 + rr * 0.4), (x1 - 2, y0 + rr), (x1 - 2, y1 - rr * 0.5), (x1 - rr * 0.4, y1 - 2),
            (x0 + w * 0.3, y1 - 2), (x0 + w * 0.5, y1 - h * 0.25)], "rk1", 0.5)
    v.fill([(x0 + rr * 0.5, y0 + 3), (x0 + w * 0.55, y0 + 3), (x0 + w * 0.4, y0 + h * 0.3), (x0 + 4, y0 + h * 0.45), (x0 + 3, y0 + rr)], "rk3", 0.5)
    v.curve((x0 + 6, y0 + h * 0.5), (x0 + 6, y0 + 6), (x0 + w * 0.35, y0 + 4), 3, "rk4")
    for _ in range(int(w * h / 260)):                      # grain
        gx, gy = r.uniform(x0 + 6, x1 - 6), r.uniform(y0 + 6, y1 - 6)
        v.ell(gx, gy, gx + 2.5, gy + 2, "rk0" if r.random() < 0.6 else "rk3", 0)
    if r.random() < 0.6:                                     # fissure
        cx = r.uniform(x0 + w * 0.3, x1 - w * 0.3)
        v.stroke([(cx, y1 - 2), (cx + r.uniform(-6, 6), y1 - h * 0.35), (cx + r.uniform(-4, 8), y1 - h * 0.5)], 2.5)
    if moss:
        mw = w * r.uniform(0.45, 0.85); mx = x0 + r.uniform(rr * 0.4, max(rr * 0.4 + 1, w - mw - rr * 0.4))
        moss_cap(v, mx, mx + mw, y0 + 1, r)

def moss_cap(v, x0, x1, y, r, drip_max=14):
    """Coussin de mousse bosselé, extrémités effilées, coulures irrégulières plus longues au centre"""
    n = max(4, int((x1 - x0) / 7))
    top = []
    for i in range(n + 1):
        t = i / n
        bump = math.sin(t * math.pi)
        top.append((x0 + (x1 - x0) * t, y - 2 - 3 * bump + r.uniform(-1.5, 1)))
    bot = []
    for i in range(n, -1, -1):
        t = i / n
        taper = math.sin(t * math.pi) ** 0.7
        dl = (2 + r.uniform(0, 5) + (r.uniform(4, drip_max) if r.random() < 0.35 else 0)) * taper
        bot.append((x0 + (x1 - x0) * t + r.uniform(-1, 1), y + 1 + dl))
    v.shape(top + bot, "moss1", 3, 0)
    v.fill([(p[0], p[1] + 1.5) for p in top[1:-1]] + [(x1 - (x1 - x0) * 0.2, y + 1), (x0 + (x1 - x0) * 0.2, y + 1)], "moss2", 0)
    for i in range(1, n, 2):
        px, py = top[i]
        v.ell(px - 2.5, py + 0.5, px + 2.5, py + 3, "moss3", 0)

def petal(v, x, y, s=1.0, a=0):
    c, sn = math.cos(a), math.sin(a)
    pts = [(-5, 0), (0, -4), (6, -1), (3, 3), (-2, 3)]
    v.shape([(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts], "pink", 2.5, 0)

def fern(v, x, base, h, flip=1, seed=1):
    r = random.Random(seed)
    for k in range(5):
        ang = math.radians(-150 + k * 28) if flip > 0 else math.radians(-30 - k * 28)
        L = h * r.uniform(0.7, 1.0)
        ex, ey = x + math.cos(ang) * L, base + math.sin(ang) * L
        mx, my = x + math.cos(ang) * L * 0.5 - 6 * flip, base + math.sin(ang) * L * 0.5 - 8
        # feuille : forme en amande + nervure + folioles
        nx, ny = -(ey - base) / L, (ex - x) / L
        wdt = L * 0.16
        leaf = [(x, base), (mx + nx * wdt, my + ny * wdt), (ex, ey), (mx - nx * wdt, my - ny * wdt)]
        v.shape(leaf, "moss1" if k % 2 else "moss2", 3, 0)
        v.curve((x, base), (mx, my), (ex, ey), 2, "moss0")
        for t in (0.3, 0.5, 0.7):
            px, py = x + (ex - x) * t, base + (ey - base) * t
            v.stroke([(px, py), (px + nx * wdt * 0.8, py + ny * wdt * 0.8)], 2, "moss0")

def lily(v, x, y, w, flower=False):
    v.shape([(x - w, y), (x - w * 0.7, y - w * 0.3), (x, y - w * 0.36), (x + w * 0.7, y - w * 0.3), (x + w, y), (x + w * 0.6, y + w * 0.3), (x + 4, y + w * 0.32), (x, y), (x - 4, y + w * 0.32), (x - w * 0.6, y + w * 0.3)], "moss1", 3, 0)
    v.fill([(x - w * 0.8, y - 2), (x - w * 0.3, y - w * 0.28), (x - 4, y - 2)], "moss2", 0)
    if flower:
        for a in range(5):
            ang = math.radians(-90 + a * 72)
            v.ell(x + math.cos(ang) * 5 - 4, y - 8 + math.sin(ang) * 3 - 4, x + math.cos(ang) * 5 + 4, y - 8 + math.sin(ang) * 3 + 4, "pink", 2)
        v.ell(x - 3, y - 11, x + 3, y - 5, "pink2", 2)

def _water(v, x0, x1, r, seed, path_top, feet, H, pier=True):
    v.fill([(x0 - 20, 404), (x1 + 20, 404), (x1 + 20, H), (x0 - 20, H)], "wa1", 0)
    v.fill([(x0 - 20, 404), (x1 + 20, 404), (x1 + 20, 416), (x0 - 20, 418)], "wa0", 0)
    for i in range(int((x1 - x0) / 15)):
        y = r.uniform(424, 474); x = r.uniform(x0, x1 - 30)
        v.stroke([(x, y), (x + r.uniform(16, 40), y)], 3, "wa2")
        if r.random() < 0.4:
            v.stroke([(x + 4, y + 4), (x + 14, y + 4)], 2, "wa3")
    posts = list(range(int(x0) + 40, int(x1), 110))
    for px in posts:
        v.shape([(px - 7, path_top + 12), (px + 7, path_top + 12), (px + 7, 466), (px - 7, 466)], "wd1", 4, 0)
        v.fill([(px + 2, path_top + 14), (px + 6, path_top + 14), (px + 6, 464), (px + 2, 464)], "wd0", 0)
        v.ell(px - 16, 460, px + 16, 472, "wa3", 3)
        v.ell(px - 10, 462, px + 10, 469, "wa1", 0)
    for pa, pb in zip(posts, posts[1:]):
        for (ax, ay, bx, by) in ((pa + 6, path_top + 24, pb - 6, path_top + 60), (pb - 6, path_top + 24, pa + 6, path_top + 60)):
            v.stroke([(ax, ay), (bx, by)], 9, "ink"); v.stroke([(ax, ay), (bx, by)], 4, "wd2")
    for i in range(int((x1 - x0) / 90)):
        bx = x0 + 60 + i * 90 + r.uniform(-20, 20); by = r.uniform(428, 442); bw = r.uniform(44, 62)
        v.ell(bx - bw * 0.65, by + bw * 0.42, bx + bw * 0.65, by + bw * 0.62, "wa3", 3)
        boulder(v, bx - bw / 2, by, bx + bw / 2, by + bw * 0.52, seed + 40 + i)
    for i in range(int((x1 - x0) / 60)):
        lily(v, r.uniform(x0 + 10, x1 - 10), r.uniform(458, 476), r.uniform(11, 20), r.random() < 0.4)
    # tablier
    v.shape([(x0 - 4, path_top + 2), (x1 + 4, path_top + 2), (x1 + 4, path_top + 16), (x0 - 4, path_top + 16)], "wd2", 4, 0)
    for px in range(int(x0) + 4, int(x1), 24):
        v.stroke([(px, path_top + 4), (px, path_top + 14)], 2.5, "wd0")
    v.fill([(x0, path_top + 4), (x1, path_top + 4), (x1, path_top + 6), (x0, path_top + 6)], "wd3", 0)

def _land(v, x0, x1, r, seed, path_top, feet, H):
    v.shape([(x0 - 6, feet + 6), (x0 - 6, path_top), (x1 + 6, path_top), (x1 + 6, feet + 6)], "pa1", 4, 0)
    v.fill([(x0 - 2, path_top + 3), (x1 + 2, path_top + 3), (x1 + 2, path_top + 9), (x0 - 2, path_top + 9)], "pa2", 0)
    x = x0
    while x < x1:
        w = r.uniform(44, 80); y0 = path_top + r.uniform(8, 14)
        v.stroke([(x, path_top + 4), (x + r.uniform(-4, 4), feet + 4)], 2.5, "pa0")
        v.stroke([(x + 4, y0 + 10), (min(x + w, x1) - 6, y0 + 10 + r.uniform(-3, 3))], 2.5, "pa0")
        v.ell(x + w * 0.3, y0 + 2, x + w * 0.3 + 5, y0 + 5, "pa3", 0)
        x += w
    for i in range(int((x1 - x0) / 30)):
        px = r.uniform(x0 + 4, x1 - 8); py = r.uniform(path_top + 12, feet - 6)
        v.ell(px, py, px + r.uniform(4, 7), py + r.uniform(3, 4), "pa3" if r.random() < 0.5 else "pa0", 2)
    for i in range(int((x1 - x0) / 60)):
        gx = r.uniform(x0 + 10, x1 - 20)
        for k, (dx, h) in enumerate(((-6, 9), (-1, 14), (4, 11), (8, 7))):
            v.shape([(gx + dx - 2.5, path_top + 3), (gx + dx + 2.5, path_top + 3), (gx + dx + (k - 1.5) * 2.5, path_top + 3 - h)], "moss1" if k % 2 else "moss2", 2.5, 0)
    x = x0 - 14; k = 0
    while x < x1 - 10:
        w = r.uniform(78, 112)
        boulder(v, x, feet + 6, min(x + w, x1 + 12), feet + 62 + r.uniform(-4, 6), seed + k, moss=False)
        x += w - 6; k += 1
    x = x0 - 10
    while x < x1:
        seg = r.uniform(50, 120)
        if r.random() < 0.7:
            moss_cap(v, x, min(x + seg, x1 + 4), feet + 1, r, 18)
        x += seg
    x = x0 - 20
    while x < x1 - 20:
        w = r.uniform(86, 120)
        if r.random() < 0.75:
            boulder(v, x, feet + 50 + r.uniform(-4, 4), min(x + w, x1 + 10), H + 14, seed + 30 + k, moss=True)
        x += w - 8; k += 1
    for i in range(int((x1 - x0) / 140)):
        fern(v, r.uniform(x0 + 10, x1 - 10), H - r.uniform(0, 8), r.uniform(40, 64), r.choice((-1, 1)), seed + 60 + i)

def ground(v, water=((560, 820),), seed=7, path_top=372, feet=400):
    """Sol continu sur toute la largeur de la toile : chemin + murs de pierres, sauf sur les spans d'eau (ponton)"""
    r = random.Random(seed)
    W, H = v.w, v.h
    for (x0, x1) in water:
        _water(v, x0, x1, r, seed, path_top, feet, H)
    land, x = [], -20
    for (x0, x1) in sorted(water):
        if x0 > x:
            land.append((x, x0))
        x = x1
    if x < W + 20:
        land.append((x, W + 20))
    for (x0, x1) in land:
        _land(v, x0, x1, r, seed, path_top, feet, H)
    for i in range(int(W / 80)):
        petal(v, r.uniform(10, W - 10), r.uniform(feet + 8, H - 6), 1.2, r.uniform(0, 3))
