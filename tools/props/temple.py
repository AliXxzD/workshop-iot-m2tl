# Entrée du temple : grande pagode à 6 étages (un par gardien), escalier et portes ouvertes - cartoon HD
# Kevin la voit après la cour, puis entre pour commencer les défis. contenu généré à l'aide de l'IA
import math, random
from ink import Ink, P
import cheminee  # palette (tuiles, bois, enduit)

U = 3
CW, CH = 1560, 1500
OX, OY = 780, 1480

def T(x, y):
    return (OX + x * U, OY + y * U)

def TT(pts):
    return [T(x, y) for x, y in pts]

def curved_roof(v, ye, yt, hwe, hwt, lift=12, ow=9, tiles=True, studs=True):
    """Toit à avant-toit relevé : bas de l'avant-toit ye (demi-largeur hwe), haut yt (hwt), pointes relevées"""
    n = 14
    low = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        low.append((t * hwe, ye - lift * abs(t) ** 2.6))
    top = [(hwt, yt), (-hwt, yt)]
    tipL, tipR = (-hwe - 6, ye - lift - 8), (hwe + 6, ye - lift - 8)
    pts = [tipL] + low + [tipR] + top
    v.shape(TT(pts), "tile1", ow)
    if tiles:
        for i in range(-int(hwe / 9), int(hwe / 9) + 1):
            xb = i * 9; xt = xb * hwt / hwe
            yb = ye - lift * abs(xb / hwe) ** 2.6 - 3
            v.stroke(TT([(xt, yt + 2), (xb, yb)]), 1.6, "tile0")
    # pan droit à l'ombre, reflet à gauche
    v.fill(TT([(hwt * 0.4, yt + 1), (hwt, yt + 1), (hwe, ye - lift - 2), (hwe * 0.55, ye - 4)]), "tile0", 0)
    v.fill(TT([(-hwt, yt + 1), (-hwt * 0.5, yt + 1), (-hwe * 0.6, ye - 5), (-hwe + 4, ye - lift * 0.6 - 4)]), "tile2", 0)
    # bord épais de l'avant-toit
    v.stroke(TT(low), 5 * U * 0.5 + 8, "ink")
    v.stroke(TT(low), 5 * U * 0.5, "tile2")
    v.stroke(TT([(x, y - 1.2) for x, y in low[1:-1]]), 2, "tile3")
    if studs:
        for x, y in low[1:-1:2]:
            v.ell(*T(x - 2.4, y - 1), *T(x + 2.4, y + 3.8), "gold1", 4)
    # pointes dorées
    for tx, ty in (tipL, tipR):
        v.ell(*T(tx - 4, ty - 4), *T(tx + 4, ty + 4), "gold1", 5)
    # faîtage
    v.shape(TT([(-hwt - 4, yt + 2), (-hwt - 2, yt - 5), (hwt + 2, yt - 5), (hwt + 4, yt + 2)]), "tile2", 7)

def pillar(v, x, y0, y1, w=7):
    v.shape(TT([(x - w, y0), (x - w, y1), (x + w, y1), (x + w, y0)]), "red1", 7)
    v.fill(TT([(x + w * 0.3, y1 + 2), (x + w - 1.5, y1 + 2), (x + w - 1.5, y0 - 2), (x + w * 0.3, y0 - 2)]), "red0", 0)
    v.stroke(TT([(x - w * 0.5, y1 + 6), (x - w * 0.5, y0 - 6)]), 2, "red3")

def lattice_window(v, x0, x1, y0, y1, lit=True):
    v.shape(TT([(x0, y1), (x1, y1), (x1, y0), (x0, y0)]), "wood0", 6)
    v.fill(TT([(x0 + 2, y0 - 2), (x1 - 2, y0 - 2), (x1 - 2, y1 + 2), (x0 + 2, y1 + 2)]), (255, 188, 100) if lit else (60, 40, 60), 0)
    if lit:
        v.fill(TT([(x0 + 2, y1 + 2), (x1 - 2, y1 + 2), (x1 - 2, y1 + (y0 - y1) * 0.35), (x0 + 2, y1 + (y0 - y1) * 0.55)]), (255, 226, 160), 0)
    n = max(2, int((x1 - x0) / 6))
    for k in range(1, n):
        x = x0 + (x1 - x0) * k / n
        v.stroke(TT([(x, y0 - 1), (x, y1 + 1)]), 1.8, "wood1")
    for k in (1, 2):
        y = y1 + (y0 - y1) * k / 3
        v.stroke(TT([(x0 + 1, y), (x1 - 1, y)]), 1.8, "wood1")

def brackets(v, x0, x1, y, n):
    """Consoles en bois (tokyō) sous l'avant-toit"""
    v.shape(TT([(x0, y), (x1, y), (x1, y - 6), (x0, y - 6)]), "wood2", 6)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        v.shape(TT([(x - 5, y - 6), (x + 5, y - 6), (x + 3, y - 11), (x - 3, y - 11)]), "red1", 4)
        v.ell(*T(x - 2, y - 4.5), *T(x + 2, y - 1.5), "gold1", 0)

def balcony(v, hw, y):
    v.shape(TT([(-hw, y), (hw, y), (hw, y - 3), (-hw, y - 3)]), "wood1", 5)
    v.stroke(TT([(-hw, y - 9), (hw, y - 9)]), 3 * U * 0.5 + 6, "ink")
    v.stroke(TT([(-hw, y - 9), (hw, y - 9)]), 3 * U * 0.5, "red1")
    for k in range(int(2 * hw / 8) + 1):
        x = -hw + k * 8
        v.stroke(TT([(x, y - 3), (x, y - 9)]), 2.2, "red0")

def chochin(v, x, y, s=7):
    """Lanterne en papier rouge suspendue"""
    v.stroke(TT([(x, y - s * 1.6), (x, y - s)]), 2, "ink")
    v.ell(*T(x - s * 0.8, y - s), *T(x + s * 0.8, y + s), "red1", 5)
    v.fill(TT([(x + s * 0.15, y - s * 0.9), (x + s * 0.7, y - s * 0.5), (x + s * 0.7, y + s * 0.5), (x + s * 0.15, y + s * 0.9)]), "red0", 0)
    for k in (-0.45, 0, 0.45):
        v.stroke(TT([(x - s * 0.75, y + k * s * 1.4), (x + s * 0.75, y + k * s * 1.4)]), 1.2, "red0")
    v.ell(*T(x - s * 0.5, y - s * 0.6), *T(x - s * 0.1, y + s * 0.1), "red3", 0)
    for yy in (y - s, y + s):
        v.shape(TT([(x - s * 0.45, yy - 1.5), (x + s * 0.45, yy - 1.5), (x + s * 0.45, yy + 1.5), (x - s * 0.45, yy + 1.5)]), "blk1", 3)
    v.stroke(TT([(x, y + s + 1.5), (x, y + s + 5)]), 2, "gold1")

def stones(v, r, x0, x1, y0, y1):
    """Socle de pierre en blocs appareillés"""
    v.shape(TT([(x0, y0), (x0 + 4, y1), (x1 - 4, y1), (x1, y0)]), "st2", 9)
    rows = 2
    for k in range(rows):
        ya, yb = y1 + (y0 - y1) * k / rows, y1 + (y0 - y1) * (k + 1) / rows
        x = x0 + 4 + (k % 2) * 14
        while x < x1 - 6:
            w = r.uniform(22, 34)
            xb = min(x + w, x1 - 5)
            v.fill(TT([(x + 1, ya + 1.5), (xb - 1, ya + 1.5), (xb - 1, yb - 1.5), (x + 1, yb - 1.5)]), r.choice(("st2", "st3", "st2")), 0)
            v.stroke(TT([(xb, ya), (xb, yb)]), 2, "st0")
            x = xb
        v.stroke(TT([(x0 + 2, yb), (x1 - 2, yb)]), 2, "st0")
    v.fill(TT([(x1 - 30, y1 + 2), (x1 - 4, y1 + 2), (x1 - 1, y0 - 2), (x1 - 30, y0 - 2)]), "st1", 0)
    for k in range(5):
        x = r.uniform(x0 + 10, x1 - 40)
        v.blob(*T(x, y1 + 1), r.uniform(5, 9) * U, 2.2 * U, "moss1", 5, n=5)

def stairs(v, hw0, hw1, y0, y1, n=4):
    h = (y0 - y1) / n
    for k in range(n):
        ya = y0 - k * h; yb = ya - h
        hw = hw0 + (hw1 - hw0) * k / (n - 1)
        v.shape(TT([(-hw, ya), (-hw, yb), (hw, yb), (hw, ya)]), "st3", 7)
        v.fill(TT([(-hw + 2, yb + 1), (hw - 2, yb + 1), (hw - 2, yb + 2.5), (-hw + 2, yb + 2.5)]), "st4", 0)
        v.fill(TT([(hw - 16, yb + 3), (hw - 2, yb + 3), (hw - 2, ya - 1.5), (hw - 16, ya - 1.5)]), "st1", 0)
    # rampes rouges
    for s in (-1, 1):
        v.shape(TT([(s * (hw0 + 2), y0), (s * (hw0 + 8), y0), (s * (hw1 + 8), y1 - 10), (s * (hw1 + 2), y1 - 10)]), "red1", 6)
        v.ell(*T(s * (hw0 + 5) - 4, y0 - 12), *T(s * (hw0 + 5) + 4, y0 - 4), "gold1", 5)

def doors(v, hw, y0, y1):
    """Grandes portes ouvertes : intérieur sombre réchauffé par la lueur, vantaux rabattus cloutés d'or"""
    v.shape(TT([(-hw, y0), (-hw, y1), (hw, y1), (hw, y0)]), (40, 26, 40), 8)
    v.fill(TT([(-hw + 3, y0 - 2), (hw - 3, y0 - 2), (hw * 0.6, y1 + 40), (-hw * 0.6, y1 + 40)]), (110, 54, 40), 0)
    v.fill(TT([(-hw * 0.7, y0 - 2), (hw * 0.7, y0 - 2), (hw * 0.35, y1 + 70), (-hw * 0.35, y1 + 70)]), (190, 100, 50), 0)
    v.fill(TT([(-hw * 0.35, y0 - 2), (hw * 0.35, y0 - 2), (hw * 0.15, y1 + 96), (-hw * 0.15, y1 + 96)]), (246, 170, 80), 0)
    # silhouette des marches intérieures (on devine le premier défi)
    for k in range(3):
        v.stroke(TT([(-hw * 0.5 + k * 4, y1 + 56 + k * 10), (hw * 0.5 - k * 4, y1 + 56 + k * 10)]), 2, (70, 36, 40))
    for s in (-1, 1):
        a, b = s * hw, s * (hw + 22)
        v.shape(TT([(a, y0), (a, y1), (b, y1 + 6), (b, y0 - 4)]), "red1" if s < 0 else "red0", 8)
        for yy in (y1 + 22, y1 + 50, y1 + 78, y1 + 104):
            for k in range(3):
                xx = a + (b - a) * (k + 1) / 4
                v.ell(*T(xx - 1.6, yy - 1.6 + k * 0.4), *T(xx + 1.6, yy + 1.6 + k * 0.4), "gold1", 0)
        v.stroke(TT([(a + (b - a) * 0.5, y1 + 8), (a + (b - a) * 0.5, y0 - 6)]), 1.6, "red3" if s < 0 else "red1")
    v.shape(TT([(-hw - 26, y1), (-hw - 26, y1 - 8), (hw + 26, y1 - 8), (hw + 26, y1)]), "wood1", 7)

def plaque(v, y):
    """Plaque au-dessus de l'entrée : emblème (gourde dorée sur soleil), pas de texte"""
    v.shape(TT([(-26, y), (-26, y - 26), (26, y - 26), (26, y)]), "blk1", 8)
    v.shape(TT([(-21, y - 4), (-21, y - 22), (21, y - 22), (21, y - 4)]), "blk0", 0)
    v.stroke(TT([(-21, y - 4), (-21, y - 22), (21, y - 22), (21, y - 4), (-21, y - 4)]), 2.4, "gold1")
    cy = y - 13
    for k in range(12):
        a = k * math.pi / 6
        v.stroke([T(math.cos(a) * 5, cy + math.sin(a) * 5), T(math.cos(a) * 8.5, cy + math.sin(a) * 8.5)], 2, "gold0")
    v.ell(*T(-2.6, cy - 6), *T(2.6, cy - 1), "gold1", 4)
    v.ell(*T(-4, cy - 2), *T(4, cy + 6), "gold1", 4)
    v.ell(*T(-2.4, cy - 0.5), *T(-0.6, cy + 3), "gold2", 0)

def shimenawa(v, hw, y):
    pts = [(x, y + 4 * math.cos(x / hw * math.pi / 2) ) for x in range(-int(hw), int(hw) + 1, 4)]
    v.stroke(TT(pts), 7 * U * 0.5 + 7, "ink")
    v.stroke(TT(pts), 7 * U * 0.5, "rope1")
    for k in range(0, len(pts) - 1, 2):
        x, yy = pts[k]
        v.stroke(TT([(x - 1.5, yy - 2.6), (x + 1.5, yy + 2.6)]), 1.6, "rope0")
    for x in (-hw * 0.6, -hw * 0.2, hw * 0.2, hw * 0.6):
        yy = y + 4 * math.cos(x / hw * math.pi / 2) + 3
        z = [(x - 3, yy), (x + 3, yy), (x + 3, yy + 5), (x - 1, yy + 5), (x - 1, yy + 10), (x + 3, yy + 10), (x + 3, yy + 15), (x - 3, yy + 15)]
        v.shape(TT(z), "paper", 4)

def finial(v, y):
    """Flèche dorée (sōrin) au sommet"""
    v.shape(TT([(-6, y), (-4, y - 50), (4, y - 50), (6, y)]), "gold0", 6)
    for k in range(6):  # anneaux
        yy = y - 6 - k * 7
        v.shape(TT([(-9 + k * 0.6, yy), (9 - k * 0.6, yy), (8 - k * 0.6, yy - 3), (-8 + k * 0.6, yy - 3)]), "gold1", 4)
    v.ell(*T(-6, y - 62), *T(6, y - 50), "gold1", 5)
    v.ell(*T(-3.5, y - 60), *T(-0.5, y - 56), "gold2", 0)
    v.stroke(TT([(-2, y - 8), (-2, y - 46)]), 1.5, "gold2")

def pagoda(seed=4):
    v = Ink(CW, CH, seed)
    r = random.Random(seed)
    # socle et escalier
    stones(v, r, -214, 214, 0, -26)
    # rez-de-chaussée
    y0, y1 = -26, -168
    v.shape(TT([(-184, y0), (-184, y1), (184, y1), (184, y0)]), "wall1", 9)
    v.fill(TT([(120, y0 - 2), (182, y0 - 2), (182, y1 + 2), (120, y1 + 2)]), "wall0", 0)
    v.shape(TT([(-184, y0), (-184, y0 - 26), (184, y0 - 26), (184, y0)]), "wood1", 8)
    for x in range(-180, 182, 10):
        v.stroke(TT([(x, y0 - 24), (x, y0 - 2)]), 1.5, "wood0")
    for x0 in (-170, -110, 66, 126):
        lattice_window(v, x0, x0 + 44, y0 - 40, y0 - 104)
    doors(v, 34, y0, y0 - 128)
    plaque(v, y1 + 36)
    for x in (-184, -124, -60, 60, 124, 184):
        pillar(v, x, y0, y1)
    brackets(v, -190, 190, y1, 16)
    shimenawa(v, 70, y1 + 2)
    stairs(v, 64, 46, 0, -26, 3)
    curved_roof(v, y1 - 4, y1 - 36, 236, 160, lift=24)
    for x in (-226, 226):
        chochin(v, x, y1 + 10, 7)
    # étages 2 à 6, de plus en plus étroits
    y = y1 - 36
    hw = 150
    for k in range(5):
        h = 15 - k * 0.6
        balcony(v, hw + 10, y)
        v.shape(TT([(-hw, y - 3), (-hw, y - 3 - h), (hw, y - 3 - h), (hw, y - 3)]), "wall1", 8)
        v.fill(TT([(hw * 0.66, y - 4), (hw - 2, y - 4), (hw - 2, y - 2 - h), (hw * 0.66, y - 2 - h)]), "wall0", 0)
        nwin = 3 if k < 3 else 1
        for i in range(nwin):
            cx = (i - (nwin - 1) / 2) * hw * 0.6
            lattice_window(v, cx - 10, cx + 10, y - 5, y - h + 1, lit=(k + i) % 2 == 0 or nwin == 1)
        for x in (-hw, hw):
            pillar(v, x, y - 3, y - 3 - h, 5)
        top = y - 3 - h
        brackets(v, -hw - 4, hw + 4, top, max(6, int(hw / 14)))
        curved_roof(v, top - 3, top - 15 + k * 0.4, hw + 42 - k * 3, hw * 0.68, lift=17 - k)
        if k in (0, 2):
            for x in (-(hw + 36 - k * 3), hw + 36 - k * 3):
                chochin(v, x, top + 8, 5.5)
        y = top - 15 + k * 0.4
        hw -= 21
    finial(v, y - 3)
    return v

if __name__ == "__main__":
    import sys
    pagoda().hd().save(sys.argv[1] if len(sys.argv) > 1 else "pagoda_hd.png")
