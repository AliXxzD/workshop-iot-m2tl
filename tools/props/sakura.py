# Cerisier en fleurs (sakura) qui encadre la scène - cartoon HD - contenu généré à l'aide de l'IA
import math, random

BARK = dict(b0=(44, 24, 30), b1=(76, 42, 40), b2=(112, 64, 50), rim=(236, 168, 90))
BLOS = dict(p0=(176, 40, 110), p1=(222, 76, 150), p2=(246, 124, 182), p3=(255, 184, 214), p4=(255, 228, 240), core=(200, 40, 90))

def limb(v, a, b, c, w0, w1, ow=4):
    """Branche courbe effilée (courbe de Bézier) : ombre dessous, lumière rasante dorée dessus"""
    n = 18
    pts = [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]) for t in (i / n for i in range(n + 1))]
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        x2, y2 = pts[min(i + 1, n)]; x1, y1 = pts[max(i - 1, 0)]
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = (w0 + (w1 - w0) * i / n) / 2
        left.append((x + nx * w, y + ny * w)); right.append((x - nx * w, y - ny * w))
    v.shape(left + list(reversed(right)), BARK["b1"], ow, 0)
    v.fill([((l[0] + p[0]) / 2, (l[1] + p[1]) / 2) for l, p in zip(left, pts)] + list(reversed(left)), BARK["b0"], 0)
    v.stroke([(p[0] + (r_[0] - p[0]) * 0.5, p[1] + (r_[1] - p[1]) * 0.5) for p, r_ in zip(pts[1:-2], right[1:-2])], max(1.5, w1 * 0.25), BARK["b2"])
    v.stroke([(r_[0] * 0.85 + p[0] * 0.15, r_[1] * 0.85 + p[1] * 0.15) for p, r_ in zip(pts[2:-3], right[2:-3])], max(1.5, w1 * 0.18), BARK["rim"])
    return pts

def flower(v, x, y, s, rot, col="p4"):
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        px, py = x + math.cos(a) * s * 0.55, y + math.sin(a) * s * 0.55
        v.ell(px - s * 0.42, py - s * 0.42, px + s * 0.42, py + s * 0.42, BLOS[col], 1.5)
    v.ell(x - s * 0.2, y - s * 0.2, x + s * 0.2, y + s * 0.2, BLOS["core"], 0)

def blossom_cluster(v, cx, cy, R, r):
    """Grappe de fleurs : masse ombrée, masse moyenne, lumière, puis fleurs individuelles"""
    lobes = [(cx + r.uniform(-R, R) * 0.95, cy + r.uniform(-R, R) * 0.6, R * r.uniform(0.2, 0.36)) for _ in range(18)]
    for x, y, rr in lobes:
        v.ell(x - rr - 3, y - rr - 3, x + rr + 3, y + rr + 3, "ink", 0)
    for x, y, rr in lobes:
        v.ell(x - rr, y - rr, x + rr, y + rr, BLOS["p1"], 0)
    for x, y, rr in lobes:
        v.ell(x - rr * 0.9, y - rr, x + rr * 0.6, y + rr * 0.5, BLOS["p2"], 0)
    for x, y, rr in lobes:
        v.ell(x - rr * 0.7, y - rr * 0.85, x + rr * 0.1, y - rr * 0.15, BLOS["p3"], 0)
    for x, y, rr in lobes[:7]:                                   # ombre sous la grappe
        v.ell(x - rr * 0.6, y + rr * 0.35, x + rr * 0.8, y + rr * 0.95, BLOS["p0"], 0)
    for _ in range(int(R / 2.2)):                                # fleurs à 5 pétales
        x, y = cx + r.uniform(-R, R) * 0.85, cy + r.uniform(-R, R) * 0.55
        flower(v, x, y, r.uniform(3.8, 6), r.uniform(0, 6.28), "p4" if r.random() < 0.6 else "p3")

def sakura(v, seed=5, falling=40):
    r = random.Random(seed)
    # tronc depuis le bord gauche, grosse branche qui traverse le haut
    limb(v, (-30, 300), (10, 170), (60, 80), 70, 46, 5)
    main = limb(v, (40, 96), (180, 50), (430, 70), 46, 12, 5)
    limb(v, (60, 110), (140, 150), (250, 150), 24, 8, 4)
    limb(v, (150, 66), (200, 20), (280, -10), 20, 8, 4)
    limb(v, (260, 60), (310, 100), (360, 120), 14, 5, 3)
    limb(v, (20, 160), (-10, 200), (-20, 240), 18, 8, 4)
    # rameaux fins
    for (a, b, c) in (((330, 66), (370, 40), (420, 30)), ((220, 150), (240, 180), (230, 205)), ((100, 60), (90, 30), (110, 0))):
        limb(v, a, b, c, 6, 2.5, 3)
    # raccords arrondis aux départs des branches (masque les coupes nettes)
    for (x, y, w) in ((40, 96, 40), (60, 110, 22), (150, 66, 18), (260, 60, 13), (20, 160, 16), (330, 66, 6), (220, 150, 6), (100, 60, 6)):
        v.ell(x - w / 2, y - w / 2, x + w / 2, y + w / 2, BARK["b1"], 0)
    # grappes de fleurs le long des branches
    spots = [(70, 40, 46), (140, 30, 40), (210, 20, 44), (290, 34, 42), (370, 44, 40), (440, 70, 34), (120, 130, 36), (200, 150, 40),
             (260, 172, 30), (320, 110, 32), (380, 130, 26), (20, 120, 34), (-4, 210, 34), (240, -4, 34), (30, 40, 34)]
    for x, y, R in spots:
        blossom_cluster(v, x, y, R, r)
    # pétales qui tombent
    for _ in range(falling):
        x, y = r.uniform(0, 620), r.uniform(60, 470)
        a = r.uniform(0, 6.28); s = r.uniform(0.9, 1.4)
        c, sn = math.cos(a), math.sin(a)
        pts = [(-5, 0), (0, -3.5), (6, -1), (3, 3), (-2, 3)]
        v.shape([(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts], BLOS["p3"] if r.random() < 0.5 else BLOS["p2"], 2, 0)
