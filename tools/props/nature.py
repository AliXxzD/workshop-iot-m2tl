# Nuages et arbres "réalistes" en style cartoon - contenu généré à l'aide de l'IA
import math, random

# ---------- nuages ----------
CLOUD = dict(sh=(150, 78, 140), mid=(214, 118, 156), lit=(246, 164, 160), rim=(255, 214, 170), deep=(118, 60, 120))

def cumulus(v, cx, base, w, h, seed, sun_dir=-1, ow=3):
    """Cumulus : amas de bulles de tailles variées en dôme, base coupée et légèrement ondulée,
    ventre ombré, volumes internes au trait, bord éclairé côté soleil. sun_dir = -1 : soleil à gauche."""
    from ink import Ink
    r = random.Random(seed)
    L = Ink(v.w, v.h, seed)
    bubbles = []
    for _ in range(int(w / 7)):
        t = r.uniform(-1, 1)
        dome = math.sqrt(max(0.0, 1 - t * t))
        rr = (h * 0.16 + h * 0.34 * dome) * r.uniform(0.55, 1.1)
        bx = cx + t * w / 2
        by = base - rr * 0.3 - dome * h * r.uniform(0.2, 0.6)
        bubbles.append((bx, by, rr))
    bubbles.sort(key=lambda b: b[1], reverse=True)
    def flat(bs, col, grow=0):
        for bx, by, rr in bs:
            L.ell(bx - rr - grow, by - rr - grow, bx + rr + grow, by + rr + grow, col, 0)
    flat(bubbles, "ink", ow)
    flat(bubbles, CLOUD["sh"])
    mid = [(bx + sun_dir * rr * 0.14, by - rr * 0.2, rr * 0.82) for bx, by, rr in bubbles]
    flat(mid, CLOUD["mid"])
    # volumes internes : arcs d'ombre sous les bulles hautes
    for bx, by, rr in sorted(bubbles, key=lambda b: b[1])[:10]:
        pts = [(bx + math.cos(math.radians(a_)) * rr * 0.8, by + math.sin(math.radians(a_)) * rr * 0.8) for a_ in range(20, 161, 20)]
        L.stroke(pts, 3, CLOUD["sh"])
    lit = [(bx + sun_dir * rr * 0.3, by - rr * 0.34, rr * 0.5) for bx, by, rr in bubbles if by < base - h * 0.3]
    flat(lit, CLOUD["lit"])
    for bx, by, rr in sorted(bubbles, key=lambda b: b[1])[:7]:      # liseré doré
        a0 = math.radians(195 if sun_dir < 0 else 300)
        pts = [(bx + math.cos(a0 + k * 0.17) * rr * 0.9, by + math.sin(a0 + k * 0.17) * rr * 0.9) for k in range(8)]
        L.stroke(pts, 3, CLOUD["rim"])
    # base : on coupe sous une ligne ondulée, puis ventre sombre + trait
    wave = [(x, base + 3 * math.sin(x / 11 + seed) + 2 * math.sin(x / 5)) for x in range(int(cx - w), int(cx + w) + 1, 4)]
    S = L.SS
    L.d.polygon([(x * S, y * S) for x, y in wave] + [(wave[-1][0] * S, v.h * S), (wave[0][0] * S, v.h * S)], fill=(0, 0, 0, 0))
    band = [(x, y - 7) for x, y in wave] + list(reversed(wave))
    lay = L.im.copy()
    L.fill(band, CLOUD["deep"], 0)
    # ne garder le ventre que là où il y a du nuage
    from PIL import ImageChops
    a_old = lay.split()[3]
    L.im.putalpha(ImageChops.lighter(a_old, a_old))
    xs = [bx for bx, by, rr in bubbles if by + rr > base - 2]
    if xs:
        x0 = min(bx - rr * 0.6 for bx, by, rr in bubbles if by + rr > base - 2); x1 = max(bx + rr * 0.6 for bx, by, rr in bubbles if by + rr > base - 2)
        L.stroke([p for p in wave if x0 <= p[0] <= x1], ow, "ink")
    v.im.alpha_composite(L.im)

def stratus(v, x0, x1, y, th, seed, col=None):
    """Longue bande effilée près de l'horizon"""
    r = random.Random(seed)
    col = col or CLOUD["mid"]
    top = [(x0, y)]
    x = x0
    while x < x1:
        x += r.uniform(20, 40); top.append((min(x, x1), y - th * r.uniform(0.3, 1)))
    bot = [(x1 + 20, y + 1), (x0 - 20, y + 1)]
    v.shape(top + bot, col, 3, 0)
    v.stroke([(x0 + 10, y - 2), (x1 - 10, y - 2)], 2, CLOUD["lit"])

# ---------- arbres ----------
PINE = [(28, 62, 52), (40, 86, 62), (60, 116, 70), (94, 146, 80)]
LEAF = [(42, 82, 50), (64, 114, 58), (96, 150, 66), (150, 192, 86)]
BARK = [(64, 40, 34), (96, 62, 44), (130, 88, 58)]

def conifer(v, x, base, h, seed, ow=3, tint=None, light=-1):
    """Sapin : tronc visible, étages de branches irréguliers qui tombent, côté soleil éclairé (light -1 gauche, +1 droite)"""
    r = random.Random(seed)
    M = lambda pts: [(2 * x - px if light > 0 else px, py) for px, py in pts]
    T = lambda c: tuple(int(a * (1 - tint[3]) + b * tint[3]) for a, b in zip(c, tint[:3])) if tint else c
    w = h * 0.36
    v.shape([(x - w * 0.06, base), (x - w * 0.04, base - h * 0.25), (x + w * 0.04, base - h * 0.25), (x + w * 0.06, base)], T(BARK[1]), ow, 0)
    tiers = 6 if h > 60 else 4
    for k in range(tiers):
        t0 = k / tiers
        yb = base - h * 0.14 - (h * 0.82) * t0
        hw = w * (1 - t0 * 0.85) * r.uniform(0.9, 1.1)
        yt = yb - h * 0.82 / tiers * 1.7
        pts = [(x - hw, yb + r.uniform(-1, 3))]
        n = 5
        for i in range(1, n):                       # bord inférieur dentelé
            xx = x - hw + 2 * hw * i / n
            pts.append((xx, yb + (4 if i % 2 else -1) + r.uniform(-1, 2)))
        pts += [(x + hw, yb + r.uniform(-1, 3)), (x + hw * 0.25, yt + (yb - yt) * 0.45), (x + 1, yt), (x - 1, yt), (x - hw * 0.25, yt + (yb - yt) * 0.45)]
        v.shape(pts, T(PINE[1]), ow, 0)
        v.fill(M([(x + 1, yt + 2), (x + hw * 0.25, yt + (yb - yt) * 0.45), (x + hw - 2, yb - 1), (x + hw * 0.1, yb + 1)]), T(PINE[0]), 0)
        v.fill(M([(x - 2, yt + 4), (x - hw * 0.22, yt + (yb - yt) * 0.5), (x - hw * 0.7, yb - 2), (x - hw * 0.35, yb - 3)]), T(PINE[2]), 0)
        v.stroke(M([(x - hw * 0.5, yb - 4), (x - hw * 0.2, yt + (yb - yt) * 0.55)]), 2, T(PINE[3]))

def broadleaf(v, x, base, h, seed, ow=3, tint=None, light=-1):
    """Feuillu : tronc et branches, couronne en grappes de touffes (ombre, moyen, lumière)"""
    r = random.Random(seed)
    T = lambda c: tuple(int(a * (1 - tint[3]) + b * tint[3]) for a, b in zip(c, tint[:3])) if tint else c
    tw = h * 0.07
    v.shape([(x - tw * 1.6, base), (x - tw, base - h * 0.3), (x - tw * 2.6, base - h * 0.5), (x - tw * 2, base - h * 0.52),
             (x, base - h * 0.4), (x + tw * 2, base - h * 0.54), (x + tw * 2.6, base - h * 0.51), (x + tw, base - h * 0.3), (x + tw * 1.6, base)], T(BARK[1]), ow, 0)
    v.fill([(x - light * (tw * 0.2), base - 2), (x - light * tw, base - h * 0.3), (x - light * tw * 1.4, base - 2)], T(BARK[0]), 0)
    cy = base - h * 0.62; R = h * 0.5
    clumps = []
    for _ in range(16):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(0, 0.62)
        rr = R * r.uniform(0.32, 0.5)
        clumps.append((x + math.cos(a) * R * d * 1.15, cy + math.sin(a) * R * d * 0.85, rr))
    clumps.sort(key=lambda c: c[1], reverse=True)
    def E(bx, by, rr, a0, b0, a1, b1, col):      # ellipse décalée vers le soleil (miroir si light > 0)
        if light > 0:
            a0, a1 = -a1, -a0
        v.ell(bx + rr * a0, by + rr * b0, bx + rr * a1, by + rr * b1, col, 0)
    for bx, by, rr in clumps:
        v.ell(bx - rr - ow, by - rr - ow, bx + rr + ow, by + rr + ow, "ink", 0)
    for bx, by, rr in clumps:
        v.ell(bx - rr, by - rr, bx + rr, by + rr, T(LEAF[0]), 0)
    for bx, by, rr in clumps:
        E(bx, by, rr, -0.97, -0.95, 0.7, 0.55, T(LEAF[1]))
    for bx, by, rr in clumps:
        if by < cy + R * 0.2:
            E(bx, by, rr, -0.7, -0.8, 0.15, -0.05, T(LEAF[2]))
    for bx, by, rr in clumps[-4:]:
        E(bx, by, rr, -0.55, -0.62, -0.2, -0.3, T(LEAF[3]))
    for bx, by, rr in clumps[:5]:                    # trous / feuilles au trait
        v.curve((bx - rr * 0.3, by + rr * 0.3), (bx, by + rr * 0.5), (bx + rr * 0.3, by + rr * 0.3), 2, T(LEAF[0]))


def backlit_wisp(v, x0, x1, y, th, seed):
    """Nuage fin à contre-jour devant le soleil : silhouette violette, bord supérieur doré"""
    r = random.Random(seed)
    n = max(5, int((x1 - x0) / 14))
    top = [(x0 + (x1 - x0) * i / n, y - th * (0.3 + 0.7 * math.sin(math.pi * i / n)) * r.uniform(0.6, 1.1)) for i in range(n + 1)]
    bot = [(x0 + (x1 - x0) * i / n + r.uniform(-3, 3), y + th * 0.25 * math.sin(math.pi * i / n)) for i in range(n, -1, -1)]
    v.shape(top + bot, (170, 84, 132), 2, 0)
    v.fill([(p[0], p[1] + th * 0.35) for p in top[1:-1]] + [(x1 - 6, y), (x0 + 6, y)], (196, 104, 140), 0)
    v.stroke(top[1:-1], 3, (255, 206, 140))
    v.stroke([(p[0], p[1] - 1) for p in top[2:-2]], 1.5, (255, 244, 210))
