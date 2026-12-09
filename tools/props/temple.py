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

# ---------- rez-de-chaussée détaillé ----------
def plinth(v, r, hw, y0, y1):
    """Socle en gros blocs de pierre appareillés : arêtes claires, fissures, éclats, mousse et herbes"""
    v.shape(TT([(-hw, y0), (-hw + 3, y1), (hw - 3, y1), (hw, y0)]), "st2", 9)
    v.shape(TT([(-hw - 2, y1 + 4), (-hw - 2, y1 - 2), (hw + 2, y1 - 2), (hw + 2, y1 + 4)]), "st3", 7)   # margelle
    v.stroke(TT([(-hw, y1 - 0.5), (hw * 0.3, y1 - 0.5)]), 3, "st4")
    rows = 3
    for k in range(rows):
        ya = y1 + 4 + (y0 - y1 - 4) * k / rows; yb = y1 + 4 + (y0 - y1 - 4) * (k + 1) / rows
        x = -hw + 2 + (k % 2) * 12
        while x < hw - 3:
            w = r.uniform(20, 32); xb = min(x + w, hw - 2)
            col = r.choice(("st2", "st2", "st3", "st1"))
            v.fill(TT([(x + 0.8, ya + 0.8), (xb - 0.8, ya + 0.8), (xb - 0.8, yb - 0.8), (x + 0.8, yb - 0.8)]), col, 0)
            v.stroke(TT([(x + 1.5, ya + 1.2), (xb - 2, ya + 1.2)]), 2.5, "st4" if col != "st1" else "st2")
            v.stroke(TT([(xb - 1.2, ya + 1.5), (xb - 1.2, yb - 1)]), 2.5, "st0")
            if r.random() < 0.35:     # fissure
                cx = r.uniform(x + 4, xb - 4)
                v.stroke(TT([(cx, ya + 1), (cx + r.uniform(-2, 2), ya + (yb - ya) * 0.5), (cx + r.uniform(-3, 3), yb - 1)]), 2.5, "st0")
            if r.random() < 0.3:      # éclat
                ex = r.uniform(x + 3, xb - 6)
                v.fill(TT([(ex, ya + 1), (ex + 4, ya + 1), (ex + 2, ya + 3.5)]), "st0", 0)
            x = xb
        v.stroke(TT([(-hw + 1, yb), (hw - 1, yb)]), 3, "st0")
    v.overlay(TT([(hw - 34, y1 + 4), (hw - 2, y1 + 4), (hw, y0), (hw - 34, y0)]), (40, 24, 60, 70))
    for k in range(9):            # mousse qui coule de la margelle
        x = r.uniform(-hw + 8, hw - 20)
        v.blob(*T(x, y1 + 3), r.uniform(4, 9) * U, 2 * U, r.choice(("moss1", "moss2")), 6, n=5)
        if r.random() < 0.6:
            v.stroke(TT([(x, y1 + 4), (x + r.uniform(-1, 1), y1 + 4 + r.uniform(3, 8))]), 4, "moss1")
    for k in range(7):            # touffes d'herbe au pied
        x = r.uniform(-hw, hw)
        for j in range(4):
            v.stroke(TT([(x + j * 1.4, y0), (x + j * 1.4 + r.uniform(-2, 2), y0 - r.uniform(3, 6))]), 3, "moss2")

def grand_stairs(v, r, hb, ht, y0, y1, n=6):
    """Escalier monumental : marches de pierre usées au centre, joues de pierre et bornes coiffées d'or"""
    h = (y0 - y1) / n
    for k in range(n):
        ya = y0 - k * h; yb = ya - h
        hw = hb + (ht - hb) * k / (n - 1)
        v.shape(TT([(-hw, ya), (-hw, yb), (hw, yb), (hw, ya)]), "st3", 7)
        v.fill(TT([(-hw + 2, yb + 0.8), (hw - 2, yb + 0.8), (hw - 2, yb + 1.8), (-hw + 2, yb + 1.8)]), "st4", 0)
        v.fill(TT([(-hw * 0.35, yb + 0.9), (hw * 0.35, yb + 0.9), (hw * 0.3, yb + 1.6), (-hw * 0.3, yb + 1.6)]), (240, 234, 236), 0)  # usure
        v.fill(TT([(hw - 18, yb + 2), (hw - 2, yb + 2), (hw - 2, ya - 1), (hw - 18, ya - 1)]), "st1", 0)
        jx = r.uniform(-hw * 0.6, hw * 0.4)
        for j in (jx, jx + hw * 0.7):
            v.stroke(TT([(j, yb + 2), (j, ya - 1)]), 2.5, "st1")
        if r.random() < 0.5:
            ex = r.uniform(-hw + 4, hw - 8)
            v.fill(TT([(ex, yb + 1), (ex + 5, yb + 1), (ex + 2.5, yb + 3)]), "st1", 0)
    # joues (sode-ishi) de chaque côté
    for s in (-1, 1):
        pts = [(s * hb, y0), (s * (hb + 14), y0), (s * (ht + 14), y1 - 6), (s * ht, y1 - 6)]
        v.shape(TT(pts), "st2" if s < 0 else "st1", 8)
        v.stroke(TT([(s * (hb + 2), y0 - 1.5), (s * (ht + 2), y1 - 4)]), 3, "st4" if s < 0 else "st2")
        v.stroke(TT([(s * (hb + 8), y0 - 8), (s * (hb + 10), y0 - 14)]), 2.5, "st0")
        # borne coiffée d'un giboshi doré
        bx = s * (hb + 7)
        v.shape(TT([(bx - 6, y0), (bx - 6, y0 - 20), (bx + 6, y0 - 20), (bx + 6, y0)]), "st3", 7)
        v.fill(TT([(bx + 2, y0 - 18), (bx + 5, y0 - 18), (bx + 5, y0 - 2), (bx + 2, y0 - 2)]), "st1", 0)
        v.shape(TT([(bx - 7.5, y0 - 20), (bx - 7.5, y0 - 23), (bx + 7.5, y0 - 23), (bx + 7.5, y0 - 20)]), "st2", 5)
        v.ell(*T(bx - 5, y0 - 31), *T(bx + 5, y0 - 22), "gold1", 6)
        v.shape(TT([(bx - 2, y0 - 30), (bx, y0 - 37), (bx + 2, y0 - 30)]), "gold1", 4)
        v.ell(*T(bx - 3.5, y0 - 29), *T(bx - 0.5, y0 - 25.5), "gold2", 0)
        v.stroke(TT([(bx - 5.5, y0 - 23.5), (bx + 5.5, y0 - 23.5)]), 3, "gold0")

def big_pillar(v, x, y0, y1, w=8):
    """Pilier laqué : grain du bois, manchon noir et bague dorée au pied, chapiteau doré"""
    v.shape(TT([(x - w, y0), (x - w, y1), (x + w, y1), (x + w, y0)]), "red1", 8)
    v.fill(TT([(x + w * 0.25, y1 + 1), (x + w - 1, y1 + 1), (x + w - 1, y0 - 1), (x + w * 0.25, y0 - 1)]), "red0", 0)
    v.stroke(TT([(x - w * 0.55, y1 + 8), (x - w * 0.55, y0 - 16)]), 4, "red2")
    v.stroke(TT([(x - w * 0.55, y1 + 14), (x - w * 0.55, y1 + 46)]), 2.5, "red3")
    for yy in (y1 + 40, y1 + 90):
        v.curve(T(x - w * 0.1, yy), T(x + w * 0.2, yy + 10), T(x - w * 0.05, yy + 22), 2.5, "red0")
    # manchon + bague
    v.shape(TT([(x - w - 1, y0), (x - w - 1, y0 - 14), (x + w + 1, y0 - 14), (x + w + 1, y0)]), "blk1", 7)
    v.fill(TT([(x + w * 0.3, y0 - 12), (x + w, y0 - 12), (x + w, y0 - 1), (x + w * 0.3, y0 - 1)]), "blk0", 0)
    v.shape(TT([(x - w - 2, y0 - 13), (x - w - 2, y0 - 17), (x + w + 2, y0 - 17), (x + w + 2, y0 - 13)]), "gold1", 5)
    v.stroke(TT([(x - w, y0 - 15.5), (x, y0 - 15.5)]), 2.5, "gold2")
    # chapiteau doré
    v.shape(TT([(x - w - 2, y1 + 10), (x - w - 2, y1 + 2), (x + w + 2, y1 + 2), (x + w + 2, y1 + 10)]), "gold1", 5)
    for k in range(3):
        v.ell(*T(x - w + 2 + k * w * 0.8 - 1.4, y1 + 4.5), *T(x - w + 2 + k * w * 0.8 + 1.4, y1 + 7.5), "gold0", 0)

def nageshi(v, x0, x1, y, h=6):
    """Poutre horizontale apparente"""
    v.shape(TT([(x0, y), (x1, y), (x1, y - h), (x0, y - h)]), "wood2", 7)
    v.stroke(TT([(x0 + 2, y - h + 1.5), (x1 - 2, y - h + 1.5)]), 2.5, "wood3")
    v.fill(TT([(x0 + 1, y - 1.5), (x1 - 1, y - 1.5), (x1 - 1, y - 0.5), (x0 + 1, y - 0.5)]), "wood1", 0)

def kugi(v, x, y):
    """Cache-clou doré en fleur (kugikakushi) sur les poutres"""
    v.ell(*T(x - 4, y - 4), *T(x + 4, y + 4), "gold1", 5)
    for k in range(6):
        a = k * math.pi / 3
        v.ell(*T(x + math.cos(a) * 2.4 - 0.9, y + math.sin(a) * 2.4 - 0.9), *T(x + math.cos(a) * 2.4 + 0.9, y + math.sin(a) * 2.4 + 0.9), "gold0", 0)
    v.ell(*T(x - 1.2, y - 1.2), *T(x + 1.2, y + 1.2), "gold2", 0)

def ranma(v, r, x0, x1, y0, y1):
    """Imposte sculptée : nuages en volutes ajourés"""
    v.shape(TT([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), "wood1", 6)
    v.fill(TT([(x0 + 2, y0 - 2), (x1 - 2, y0 - 2), (x1 - 2, y1 + 2), (x0 + 2, y1 + 2)]), (60, 30, 40), 0)
    cy = (y0 + y1) / 2; hh = (y0 - y1) / 2 - 2.5
    n = max(2, int((x1 - x0) / 16))
    for k in range(n):
        cx = x0 + (x1 - x0) * (k + 0.5) / n
        rr = min(hh, (x1 - x0) / n / 2 - 1.5)
        v.ell(*T(cx - rr, cy - rr * 0.8), *T(cx + rr, cy + rr * 0.8), "wood3", 4)
        v.ell(*T(cx - rr * 0.55, cy - rr * 0.45), *T(cx + rr * 0.55, cy + rr * 0.45), (60, 30, 40), 0)
        v.ell(*T(cx - rr * 0.25, cy - rr * 0.2), *T(cx + rr * 0.25, cy + rr * 0.2), "wood2", 0)
        v.stroke(TT([(cx + rr, cy), (cx + rr * 1.5, cy - rr * 0.5)]), 3, "wood3")

def shoji(v, x0, x1, y0, y1):
    """Fenêtre : chambranle épais, papier éclairé de l'intérieur, croisillons kumiko, appui"""
    v.shape(TT([(x0 - 3, y0 + 3), (x0 - 3, y1 - 3), (x1 + 3, y1 - 3), (x1 + 3, y0 + 3)]), "wood2", 7)
    v.fill(TT([(x1 - 1, y1 - 1), (x1 + 2, y1 - 1), (x1 + 2, y0 + 2), (x1 - 1, y0 + 2)]), "wood1", 0)
    v.fill(TT([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), (255, 196, 112), 0)
    v.fill(TT([(x0, y1), (x1, y1), (x1, y1 + (y0 - y1) * 0.3), (x0, y1 + (y0 - y1) * 0.5)]), (255, 228, 168), 0)
    v.fill(TT([(x0, y1), (x0 + 4, y1), (x0 + 4, y0), (x0, y0)]), (222, 150, 84), 0)   # ombre intérieure
    v.fill(TT([(x0, y1), (x1, y1), (x1, y1 + 3), (x0, y1 + 3)]), (222, 150, 84), 0)
    nx, ny = 4, 5
    for k in range(1, nx):
        x = x0 + (x1 - x0) * k / nx
        v.stroke(TT([(x, y0), (x, y1)]), 3, "wood1")
    for k in range(1, ny):
        y = y1 + (y0 - y1) * k / ny
        v.stroke(TT([(x0, y), (x1, y)]), 3, "wood1")
    # appui
    v.shape(TT([(x0 - 6, y0 + 3), (x1 + 6, y0 + 3), (x1 + 6, y0 + 8), (x0 - 6, y0 + 8)]), "wood2", 6)
    v.stroke(TT([(x0 - 4, y0 + 4.5), (x0 + (x1 - x0) * 0.5, y0 + 4.5)]), 2.5, "wood3")

def grand_doors(v, hw, y0, y1):
    """Portail : intérieur en perspective (tapis rouge, piliers, lanternes), vantaux ouverts cloutés d'or, pentures, anneaux"""
    v.shape(TT([(-hw, y0), (-hw, y1), (hw, y1), (hw, y0)]), (36, 22, 36), 8)
    interior(v, hw, y0, y1)
    # chambranle
    for s in (-1, 1):
        v.shape(TT([(s * hw, y0), (s * hw, y1), (s * (hw + 7), y1), (s * (hw + 7), y0)]), "wood2", 7)
    v.shape(TT([(-hw - 10, y1 + 1), (-hw - 10, y1 - 9), (hw + 10, y1 - 9), (hw + 10, y1 + 1)]), "wood2", 7)
    v.stroke(TT([(-hw - 8, y1 - 7), (hw * 0.4, y1 - 7)]), 2.5, "wood3")
    for x in (-hw - 4, hw + 4):
        kugi(v, x, y1 - 4)
    # vantaux ouverts (rabattus vers l'extérieur, en perspective)
    for s in (-1, 1):
        a, b = s * (hw + 7), s * (hw + 30)
        col = "red1" if s < 0 else "red0"
        v.shape(TT([(a, y0), (a, y1 + 2), (b, y1 + 10), (b, y0 - 6)]), col, 8)
        # panneaux en creux
        for (ya, yb_) in ((y1 + 14, y1 + 58), (y1 + 66, y1 + 110), (y1 + 118, y0 - 14)):
            f0, f1 = 0.18, 0.82
            pts = [(a + (b - a) * f0, yb_ - (yb_ - ya) * 0 - 2 * f0), (a + (b - a) * f0, ya + 8 * f0),
                   (a + (b - a) * f1, ya + 8 * f1), (a + (b - a) * f1, yb_ - 6 * f1)]
            v.fill(TT(pts), "red0" if s < 0 else (100, 20, 28), 0)
            v.stroke(TT([pts[1], pts[2]]), 2.5, "red2" if s < 0 else "red1")
        # clous dorés
        for yy in range(int(y1 + 8), int(y0 - 4), 12):
            for k in range(3):
                f = (k + 1) / 4
                xx = a + (b - a) * f
                ys = yy + 8 * f - (yy - y1) * 0.06 * f
                v.ell(*T(xx - 1.5, ys - 1.5), *T(xx + 1.5, ys + 1.5), "gold1", 3)
        # pentures dorées + anneau
        for yy in (y1 + 22, y0 - 26):
            v.shape(TT([(a, yy), (a + (b - a) * 0.55, yy + 4), (a + (b - a) * 0.55, yy + 8), (a, yy + 4)]), "gold1", 4)
        rx, ry = a + (b - a) * 0.28, y1 + (y0 - y1) * 0.52
        v.ell(*T(rx - 3, ry - 3), *T(rx + 3, ry + 3), "gold0", 4)
        ring = [T(rx + math.cos(a_ / 12 * 2 * math.pi) * 3.6, ry + 6 + math.sin(a_ / 12 * 2 * math.pi) * 4.2) for a_ in range(13)]
        v.stroke(ring, 6, "ink"); v.stroke(ring, 3, "gold1")

def interior(v, hw, y0, y1):
    """Salle vue par le portail, en perspective centrale : parquet, murs lambrissés, plafond à caissons,
    piliers, lanternes, et grand escalier de bois qui monte vers la lumière de l'étage 1"""
    X0, X1 = -hw + 2, hw - 2
    fb, cb, wb = y0 - 22, y1 + 34, 17          # fond : sol, plafond, demi-largeur
    vy = y0 - 62                                # ligne d'horizon (hauteur des yeux)
    lerp = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    # plafond à caissons
    v.fill(TT([(X0, y1 + 1), (X1, y1 + 1), (wb, cb), (-wb, cb)]), (58, 30, 38), 0)
    for t in (0.3, 0.55, 0.75, 0.9):
        p = lerp((X0, y1 + 1), (-wb, cb), t); q = lerp((X1, y1 + 1), (wb, cb), t)
        v.stroke(TT([p, q]), 3, (96, 52, 46))
    for k in range(-2, 3):
        v.stroke(TT([(k * hw * 0.42, y1 + 1), (k * wb * 0.42, cb)]), 3, (96, 52, 46))
    # murs latéraux lambrissés
    v.fill(TT([(X0, y0), (-wb, fb), (-wb, cb), (X0, y1 + 1)]), (128, 56, 44), 0)
    v.fill(TT([(X1, y0), (wb, fb), (wb, cb), (X1, y1 + 1)]), (92, 38, 36), 0)
    for s_, col in ((-1, (104, 44, 38)), (1, (74, 30, 32))):
        for t in (0.2, 0.45, 0.65, 0.82):
            p = lerp((s_ * (hw - 2), y0), (s_ * wb, fb), t); q = lerp((s_ * (hw - 2), y1 + 1), (s_ * wb, cb), t)
            v.stroke(TT([p, q]), 2.5, col)
        p = lerp((s_ * (hw - 2), y0 - 30), (s_ * wb, fb - 14), 0); q = (s_ * wb, fb - 14)
        v.stroke(TT([p, q]), 3, "gold0")                     # cimaise dorée
    # mur du fond + ouverture lumineuse de l'étage supérieur
    v.fill(TT([(-wb, fb), (wb, fb), (wb, cb), (-wb, cb)]), (150, 70, 46), 0)
    top_y = cb + 8
    v.fill(TT([(-9, top_y + 22), (9, top_y + 22), (9, top_y - 2), (-9, top_y - 2)]), (255, 214, 140), 0)
    v.fill(TT([(-5, top_y + 22), (5, top_y + 22), (5, top_y + 2), (-5, top_y + 2)]), (255, 244, 210), 0)
    # parquet qui fuit vers le fond
    v.fill(TT([(X0, y0), (X1, y0), (wb, fb), (-wb, fb)]), (118, 66, 44), 0)
    for k in range(-6, 7):
        v.stroke(TT([(k * hw / 6.2, y0 - 0.5), (k * wb / 6.2, fb)]), 2.2, (90, 48, 36))
    for t in (0.25, 0.5, 0.7):
        p = lerp((X0, y0), (-wb, fb), t); q = lerp((X1, y0), (wb, fb), t)
        v.stroke(TT([p, q]), 1.8, (96, 52, 38))
    # reflet chaud sur le sol
    v.overlay(TT([(-hw * 0.5, y0), (hw * 0.5, y0), (wb * 0.6, fb), (-wb * 0.6, fb)]), (255, 170, 90, 60))
    # grand escalier : marches en perspective (contremarche sombre, giron clair), tapis rouge au centre
    n = 9
    sb, st = fb + 6, top_y + 22            # bas et haut de l'escalier
    wbot, wtop = 24, 9.5
    prev = None
    steps = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        ya = sb + (st - sb) * t0; yb = sb + (st - sb) * t1
        wa = wbot + (wtop - wbot) * t0; wb_ = wbot + (wtop - wbot) * t1
        ym = ya + (yb - ya) * 0.55
        steps.append((ya, ym, yb, wa, wb_))
    for ya, ym, yb, wa, wb_ in steps:
        v.fill(TT([(-wa, ya), (wa, ya), (wa, ym), (-wa, ym)]), (96, 52, 38), 0)          # contremarche
        v.fill(TT([(-wa, ym), (wa, ym), (wb_, yb), (-wb_, yb)]), (184, 118, 70), 0)       # giron
        v.stroke(TT([(-wb_, yb), (wb_, yb)]), 2.4, (226, 162, 96))                          # nez de marche éclairé
        v.stroke(TT([(-wa, ya), (wa, ya)]), 2, (60, 30, 30))
        cw0, cw1 = wa * 0.42, wb_ * 0.42
        v.fill(TT([(-cw0, ya), (cw0, ya), (cw0, ym), (-cw0, ym)]), "red0", 0)
        v.fill(TT([(-cw0, ym), (cw0, ym), (cw1, yb), (-cw1, yb)]), "red1", 0)
        v.stroke(TT([(-cw1, yb), (cw1, yb)]), 2, "gold1")                                  # barre de tapis dorée
    # limons + rampes rouges avec balustres et boules dorées
    for s_ in (-1, 1):
        base = (s_ * (wbot + 2), sb); top = (s_ * (wtop + 1.5), st)
        v.fill(TT([(s_ * (wbot + 4), sb), (s_ * wbot, sb), (s_ * wtop, st), (s_ * (wtop + 2.5), st)]), (70, 34, 32), 0)
        rail_b = (base[0], sb - 16); rail_t = (top[0], st - 7)
        for k in range(0, n + 1, 2):
            t = k / n
            p = lerp(base, top, t); q = lerp(rail_b, rail_t, t)
            v.stroke(TT([p, q]), 2.2 if k else 3.5, "red1" if s_ < 0 else "red0")
        v.stroke(TT([rail_b, rail_t]), 4.5, "ink")
        v.stroke(TT([rail_b, rail_t]), 2.8, "red2" if s_ < 0 else "red1")
        v.ell(*T(rail_b[0] - 2.2, rail_b[1] - 2.6), *T(rail_b[0] + 2.2, rail_b[1] + 1.4), "gold1", 3)
    # lumière qui descend l'escalier
    v.overlay(TT([(-9, top_y + 22), (9, top_y + 22), (wbot * 0.7, sb), (-wbot * 0.7, sb)]), (255, 220, 150, 55))
    # piliers de la salle en perspective (deux rangées), lanternes
    for s_ in (-1, 1):
        for t, pw in ((0.58, 2.6), (0.22, 4.4)):
            pb = lerp((s_ * (hw - 2), y0), (s_ * wb, fb), t); pt = lerp((s_ * (hw - 2), y1 + 1), (s_ * wb, cb), t)
            x = pb[0] - s_ * pw * 1.2
            v.fill(TT([(x - pw, pb[1]), (x - pw, pt[1]), (x + pw, pt[1]), (x + pw, pb[1])]), "red1" if s_ < 0 else (150, 32, 34), 0)
            v.fill(TT([(x + pw * 0.2, pb[1]), (x + pw * 0.2, pt[1]), (x + pw, pt[1]), (x + pw, pb[1])]), "red0" if s_ < 0 else (110, 22, 28), 0)
            v.fill(TT([(x - pw - 0.5, pb[1]), (x - pw - 0.5, pb[1] - pw * 1.6), (x + pw + 0.5, pb[1] - pw * 1.6), (x + pw + 0.5, pb[1])]), "blk1", 0)
            v.fill(TT([(x - pw - 0.5, pb[1] - pw * 1.6), (x + pw + 0.5, pb[1] - pw * 1.6), (x + pw + 0.5, pb[1] - pw * 2), (x - pw - 0.5, pb[1] - pw * 2)]), "gold1", 0)
            chochin(v, x - s_ * pw * 2.6, pt[1] + 18 + (1 - t) * 6, 2.2 + pw * 0.55)

def rafters(v, x0, x1, y, n):
    """Bouts de chevrons (taruki) sous l'avant-toit, coiffés d'or"""
    v.shape(TT([(x0, y), (x1, y), (x1, y - 7), (x0, y - 7)]), "wood1", 6)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        v.shape(TT([(x - 2.6, y - 1), (x + 2.6, y - 1), (x + 2.6, y - 6), (x - 2.6, y - 6)]), "wood3", 4)
        v.fill(TT([(x - 2.2, y - 5.5), (x + 2.2, y - 5.5), (x + 2.2, y - 4), (x - 2.2, y - 4)]), "gold1", 0)

def furin(v, x, y):
    """Clochette à vent en bronze suspendue au coin du toit"""
    v.stroke(TT([(x, y), (x, y + 8)]), 2.5, "ink")
    v.shape(TT([(x - 4, y + 16), (x - 3, y + 9), (x, y + 7.5), (x + 3, y + 9), (x + 4, y + 16)]), "gold0", 5)
    v.stroke(TT([(x - 2.4, y + 10), (x - 2.6, y + 14)]), 2.5, "gold2")
    v.stroke(TT([(x, y + 16), (x, y + 21)]), 2, "ink")
    v.shape(TT([(x - 2, y + 21), (x + 2, y + 21), (x + 2, y + 27), (x - 2, y + 27)]), "paper", 3)

def nobori(v, x, y0, y1, flip=False):
    """Bannière verticale sur hampe (emblème, sans texte)"""
    v.shape(TT([(x - 2, y0), (x - 2, y1 - 6), (x + 2, y1 - 6), (x + 2, y0)]), "blk1", 5)
    v.ell(*T(x - 3.5, y1 - 12), *T(x + 3.5, y1 - 5), "gold1", 4)
    bx0, bx1 = (x - 22, x - 2) if flip else (x + 2, x + 22)
    v.shape(TT([(bx0, y1), (bx1, y1), (bx1, y1 + 92), (bx0, y1 + 96)]), "red1", 7)
    v.fill(TT([(bx1 - 6, y1 + 2), (bx1 - 1, y1 + 2), (bx1 - 1, y1 + 91), (bx1 - 6, y1 + 93)]), "red0", 0)
    v.stroke(TT([(bx0, y1 + 1), (bx1 + 2, y1 + 1)]), 4, "blk1")
    for k in range(4):
        v.ell(*T(bx0 - 1.5, y1 + 8 + k * 24), *T(bx0 + 1.5, y1 + 11 + k * 24), "paper", 2)
    cx, cy = (bx0 + bx1) / 2, y1 + 30
    v.ell(*T(cx - 7, cy - 7), *T(cx + 7, cy + 7), "gold1", 4)
    v.ell(*T(cx - 2.2, cy - 4.5), *T(cx + 2.2, cy - 0.5), "red1", 0)
    v.ell(*T(cx - 3.2, cy - 1), *T(cx + 3.2, cy + 5), "red1", 0)
    for k in range(3):
        v.stroke(TT([(bx0 + 3, y1 + 52 + k * 12), (bx1 - 3, y1 + 52 + k * 12)]), 3, "gold1")

def great_plaque(v, y_bot, y_top, hw):
    """Grande plaque d'entrée : cadre doré sculpté, fond noir laqué, emblème soleil + gourde"""
    v.shape(TT([(-hw, y_bot), (-hw, y_top), (hw, y_top), (hw, y_bot)]), "gold1", 8)
    v.fill(TT([(-hw + 3, y_bot - 3), (-hw + 3, y_top + 3), (hw - 3, y_top + 3), (hw - 3, y_bot - 3)]), "blk1", 0)
    v.fill(TT([(hw - 10, y_bot - 3), (hw - 3, y_bot - 3), (hw - 3, y_top + 3), (hw - 10, y_top + 3)]), "blk0", 0)
    for k in range(int(hw * 2 / 6)):
        x = -hw + 3 + k * 6
        v.ell(*T(x - 1, y_top + 0.5), *T(x + 1, y_top + 2.5), "gold0", 0)
        v.ell(*T(x - 1, y_bot - 2.5), *T(x + 1, y_bot - 0.5), "gold0", 0)
    cy = (y_bot + y_top) / 2
    for k in range(16):
        a = k * math.pi / 8
        v.stroke([T(math.cos(a) * 6, cy + math.sin(a) * 6), T(math.cos(a) * (9.5 if k % 2 else 8), cy + math.sin(a) * (9.5 if k % 2 else 8))], 3, "gold0")
    v.ell(*T(-3, cy - 7), *T(3, cy - 1.5), "gold1", 4)
    v.ell(*T(-4.6, cy - 2.5), *T(4.6, cy + 6.5), "gold1", 4)
    v.ell(*T(-2.8, cy - 1), *T(-0.6, cy + 2.8), "gold2", 0)
    v.stroke(TT([(-1.5, cy - 7.5), (1.5, cy - 9)]), 2.5, "rope1")
    for s in (-1, 1):            # volutes dorées aux coins
        v.curve(T(s * (hw - 4), y_top + 4), T(s * (hw - 12), y_top + 4), T(s * (hw - 10), cy), 3, "gold0")

def big_shimenawa(v, hw, y):
    """Grosse corde tressée avec glands et shide"""
    pts = [(x, y + 7 * math.cos(x / hw * math.pi / 2)) for x in range(-int(hw), int(hw) + 1, 3)]
    v.stroke(TT(pts), 9 * U * 0.5 + 8, "ink")
    v.stroke(TT(pts), 9 * U * 0.5, "rope1")
    v.stroke(TT([(x, yy + 2) for x, yy in pts]), 3 * U * 0.5, "rope0")
    for k in range(0, len(pts) - 1, 2):
        x, yy = pts[k]
        v.stroke(TT([(x - 2, yy - 3.5), (x + 2, yy + 3.5)]), 2.5, "rope0")
        v.stroke(TT([(x - 1.5, yy - 3.2), (x - 0.5, yy - 1)]), 2, "rope2")
    for x in (-hw * 0.5, 0, hw * 0.5):       # glands
        yy = y + 7 * math.cos(x / hw * math.pi / 2) + 3
        v.shape(TT([(x - 3, yy), (x + 3, yy), (x + 5, yy + 16), (x - 5, yy + 16)]), "rope1", 5)
        for j in range(-2, 3):
            v.stroke(TT([(x + j * 1.8, yy + 4), (x + j * 2.2, yy + 15)]), 1.8, "rope0")
        v.stroke(TT([(x - 4, yy + 3), (x + 4, yy + 3)]), 3, "red1")
    for x in (-hw * 0.75, -hw * 0.25, hw * 0.25, hw * 0.75):
        yy = y + 7 * math.cos(x / hw * math.pi / 2) + 4
        z = [(x - 3.5, yy), (x + 3.5, yy), (x + 3.5, yy + 6), (x - 1, yy + 6), (x - 1, yy + 12), (x + 3.5, yy + 12), (x + 3.5, yy + 18), (x - 3.5, yy + 18)]
        v.shape(TT(z), "paper", 4)
        v.stroke(TT([(x + 1, yy + 1), (x + 1, yy + 5)]), 2, "paper1")

def ground_floor(v, r, y0, y1, hw=184):
    v.shape(TT([(-hw, y0), (-hw, y1), (hw, y1), (hw, y0)]), "wall1", 9)
    # enduit : patine, taches, fissures fines
    v.fill(TT([(hw - 58, y0 - 2), (hw - 2, y0 - 2), (hw - 2, y1 + 2), (hw - 58, y1 + 2)]), "wall0", 0)
    for _ in range(26):
        x = r.uniform(-hw + 6, hw - 6); y = r.uniform(y1 + 30, y0 - 30)
        v.ell(*T(x - 1.2, y - 0.8), *T(x + 1.2, y + 0.8), "wall0", 0)
    for _ in range(5):
        x = r.uniform(-hw + 20, hw - 20); y = r.uniform(y1 + 40, y0 - 40)
        v.stroke(TT([(x, y), (x + 3, y + 5), (x + 1, y + 10), (x + 4, y + 14)]), 2.5, "wall0")
    # soubassement en planches
    hb = 28
    v.shape(TT([(-hw, y0), (-hw, y0 - hb), (hw, y0 - hb), (hw, y0)]), "wood1", 8)
    for x in range(-hw + 4, hw, 9):
        v.stroke(TT([(x, y0 - hb + 2), (x + 0.4, y0 - 2)]), 2.5, "wood0")
        if (x // 9) % 3 == 0:
            v.curve(T(x + 3, y0 - hb + 6), T(x + 5.5, y0 - hb / 2), T(x + 3, y0 - 6), 2, "wood2")
    v.fill(TT([(hw - 58, y0 - hb + 2), (hw - 2, y0 - hb + 2), (hw - 2, y0 - 2), (hw - 58, y0 - 2)]), "wood0", 0)
    nageshi(v, -hw, hw, y0 - hb, 7)
    nageshi(v, -hw, hw, y1 + 34, 7)
    # baies
    bays = [(-hw, -124), (-124, -64), (64, 124), (124, hw)]
    for a, b in bays:
        shoji(v, a + 12, b - 12, y0 - hb - 16, y1 + 48)
        ranma(v, r, a + 8, b - 8, y1 + 26, y1 + 6)
    ranma(v, r, -56, -44, y1 + 26, y1 + 6)
    ranma(v, r, 44, 56, y1 + 26, y1 + 6)
    grand_doors(v, 40, y0, y0 - 134)
    for x in (-hw, -124, -64, 64, 124, hw):
        big_pillar(v, x, y0, y1)
        kugi(v, x, y0 - hb - 3.5)
        kugi(v, x, y1 + 30.5)
    great_plaque(v, y1 + 28, y1 + 2, 30)
    rafters(v, -hw - 34, hw + 34, y1, 44)
    brackets(v, -hw - 6, hw + 6, y1 - 7, 18)

def pagoda(seed=4):
    v = Ink(CW, CH, seed)
    r = random.Random(seed)
    y0, y1 = -30, -194
    plinth(v, r, 216, 0, y0)
    ground_floor(v, r, y0, y1)
    grand_stairs(v, r, 92, 60, 0, y0, 6)
    big_shimenawa(v, 62, y1 + 30)
    for x in (-150, 150):
        chochin(v, x, y1 + 44, 8)
    for s in (-1, 1):
        nobori(v, s * 205, y0, y1 + 38, flip=s > 0)
    curved_roof(v, y1 - 18, y1 - 50, 246, 170, lift=26)
    for x in (-250, 250):
        furin(v, x, y1 - 44)
        chochin(v, x * 0.9, y1 - 6, 7)
    # étages 2 à 6, de plus en plus étroits
    y = y1 - 50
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
