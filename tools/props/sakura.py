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
    # écorce : fissures en long et anneaux lenticelles (typiques du cerisier)
    rng = random.Random(int(a[0] * 7 + a[1] * 13))
    for k in range(int(n * 0.6)):
        i = rng.randint(1, n - 2)
        f = rng.uniform(-0.6, 0.6)
        x0 = pts[i][0] + (left[i][0] - pts[i][0]) * f; y0 = pts[i][1] + (left[i][1] - pts[i][1]) * f
        j = min(n, i + 2)
        x1 = pts[j][0] + (left[j][0] - pts[j][0]) * f; y1 = pts[j][1] + (left[j][1] - pts[j][1]) * f
        v.stroke([(x0, y0), (x1, y1)], 1.5, BARK["b0"])
    for k in range(int(n * 0.4)):
        i = rng.randint(1, n - 1)
        v.stroke([(left[i][0] * 0.7 + right[i][0] * 0.3, left[i][1] * 0.7 + right[i][1] * 0.3), (left[i][0] * 0.3 + right[i][0] * 0.7, left[i][1] * 0.3 + right[i][1] * 0.7)], 1.2, BARK["b2"])
    if w0 > 20:
        i = n // 3
        kx, ky = pts[i]
        v.ell(kx - w0 * 0.16, ky - w0 * 0.1, kx + w0 * 0.16, ky + w0 * 0.1, BARK["b0"], 2)
        v.ell(kx - w0 * 0.08, ky - w0 * 0.05, kx + w0 * 0.04, ky + w0 * 0.03, BARK["b2"], 0)
    return pts

def flower(v, x, y, s, rot, col, edge):
    """Fleur à 5 pétales échancrés : liseré plus foncé, cœur rouge, étamines claires"""
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        px, py = x + math.cos(a) * s * 0.5, y + math.sin(a) * s * 0.5
        v.ell(px - s * 0.46, py - s * 0.46, px + s * 0.46, py + s * 0.46, edge, 0)
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        px, py = x + math.cos(a) * s * 0.5, y + math.sin(a) * s * 0.5
        v.ell(px - s * 0.36, py - s * 0.36, px + s * 0.36, py + s * 0.36, col, 0)
        ex, ey = x + math.cos(a) * s * 0.86, y + math.sin(a) * s * 0.86     # échancrure
        v.ell(ex - s * 0.08, ey - s * 0.08, ex + s * 0.08, ey + s * 0.08, edge, 0)
    v.ell(x - s * 0.18, y - s * 0.18, x + s * 0.18, y + s * 0.18, BLOS["core"], 0)
    v.ell(x - s * 0.07, y - s * 0.22, x + s * 0.07, y - s * 0.1, (255, 236, 150), 0)

def blossom_cluster(v, cx, cy, R, r, sun=(-0.7, -0.7)):
    """Masse de fleurs réaliste : centaines de fleurs, ombrées selon leur position (lumière en haut à gauche),
    masse sombre en dessous pour la profondeur, silhouette irrégulière"""
    n = int(R * R / 5.5)
    pts = []
    for _ in range(n):
        a = r.uniform(0, 6.28); d = abs(r.gauss(0, 0.45))
        pts.append((cx + math.cos(a) * d * R * 1.1, cy + math.sin(a) * d * R * 0.7))
    # masse d'ombre (profondeur) sous les fleurs
    for x, y in pts[::6]:
        rr = R * 0.18
        v.ell(x - rr, y - rr * 0.6, x + rr, y + rr, BLOS["p0"], 0)
    # fleurs triées de l'arrière (sombre, bas) vers l'avant (clair, haut-gauche)
    def light(p):
        return ((p[0] - cx) * sun[0] + (p[1] - cy) * sun[1]) / R
    pts.sort(key=light)
    pal = [BLOS["p0"], BLOS["p1"], BLOS["p2"], BLOS["p3"], BLOS["p4"]]
    edges = [(130, 24, 80), BLOS["p0"], BLOS["p1"], BLOS["p1"], BLOS["p2"]]
    for x, y in pts:
        L = light((x, y)) + r.uniform(-0.35, 0.35)
        k = max(0, min(4, int(round(1.9 + L * 2.2))))
        flower(v, x, y, r.uniform(4.2, 6.4), r.uniform(0, 6.28), pal[k], edges[k])
    # bourgeons et petits pétales épars en bordure
    for _ in range(int(R / 3)):
        a = r.uniform(0, 6.28)
        x, y = cx + math.cos(a) * R * 1.05, cy + math.sin(a) * R * 0.75
        v.ell(x - 1.8, y - 1.8, x + 1.8, y + 1.8, BLOS["p2"], 1)

def sakura(v, seed=5, falling=40, sun=(0.8, -0.45)):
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
    spots = [(240, -4, 34), (30, 30, 36), (70, 40, 44), (140, 28, 40), (210, 22, 44), (290, 36, 42), (370, 46, 40), (440, 72, 32), (320, 112, 32),
             (380, 132, 26), (20, 122, 34), (-4, 210, 32), (120, 132, 36), (200, 152, 40), (262, 174, 30)]
    for x, y, R in spots:
        blossom_cluster(v, x, y, R, r, sun)
    # pétales qui tombent
    for _ in range(falling):
        x, y = r.uniform(0, 620), r.uniform(60, 470)
        a = r.uniform(0, 6.28); s = r.uniform(0.9, 1.4)
        c, sn = math.cos(a), math.sin(a)
        pts = [(-5, 0), (0, -3.5), (6, -1), (3, 3), (-2, 3)]
        v.shape([(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts], BLOS["p3"] if r.random() < 0.5 else BLOS["p2"], 2, 0)
