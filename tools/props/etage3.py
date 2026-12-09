# Étage 3 du temple : le clown dépressif. Partie 1 = le palier (affiches de cirque délavées, fanions, ballons collés
# au plafond, rideau de chapiteau vers la loge). Partie 2 = la loge-scène triste : rideaux rayés fanés, petite scène
# sous un projecteur, coiffeuse à ampoules, ballons dégonflés, hublot sous la pluie, escalier vers l'étage 4 condamné.
# Pas de personnage : le clown est fait par l'équipe. Cartoon HD 800x480. contenu généré à l'aide de l'IA
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import Ink, P
import cheminee, ambiance  # palettes bois / paille
import etage1 as E
from etage1 import W, H, FLOOR, WALL_TOP, ch, pillar
from wood import grain_seg, grain_rect, nail_heads, scratches
from shade import shade, cone

P.update(
    sr0=(140, 62, 70), sr1=(184, 96, 100), sr2=(212, 132, 128),      # rayures rouges fanées
    sc0=(196, 176, 150), sc1=(228, 212, 184), sc2=(246, 236, 214),   # rayures crème
    sb0=(48, 58, 96), sb1=(78, 96, 146), sb2=(120, 142, 190),        # bleu triste
    night0=(18, 22, 44), night1=(34, 42, 76), night2=(60, 72, 112),
)
BALLOON = [((214, 70, 70), (150, 40, 50)), ((236, 196, 70), (190, 140, 40)), ((80, 130, 200), (50, 84, 150)),
           ((110, 176, 96), (70, 120, 64)), ((170, 110, 190), (116, 70, 140)), ((240, 140, 170), (190, 90, 120))]
STAGE_X0, STAGE_X1, STAGE_H = 290, 550, 26
WIN = (420, 186, 54)            # hublot de la loge (cx, cy, r)
SPOT_APEX = (626, 104)

# ---------- petits props ----------
def balloon(v, cx, cy, rr, col, string=None, shine=True):
    """Ballon de baudruche : ovale, reflet, nœud, ficelle (liste de points) facultative"""
    c, d = col
    if string:
        v.stroke(string, 1.4, "ink")
    v.ell(cx - rr * 0.86, cy - rr, cx + rr * 0.86, cy + rr, c, 3)
    v.fill([(cx + rr * 0.1, cy - rr * 0.95), (cx + rr * 0.7, cy - rr * 0.5), (cx + rr * 0.8, cy + rr * 0.2), (cx + rr * 0.4, cy + rr * 0.9), (cx, cy + rr * 0.98)], d, 0)
    if shine:
        v.ell(cx - rr * 0.55, cy - rr * 0.65, cx - rr * 0.2, cy - rr * 0.15, (255, 250, 240), 0)
    v.shape([(cx - 3, cy + rr + 4), (cx, cy + rr - 1), (cx + 3, cy + rr + 4)], d, 2)

def deflated(v, r, cx, y, col, s=1.0):
    """Ballon dégonflé, fripé, à plat sur le sol"""
    c, d = col
    pts = [(cx - 14 * s, y), (cx - 12 * s, y - 6 * s), (cx - 4 * s, y - 9 * s), (cx + 6 * s, y - 7 * s), (cx + 12 * s, y - 3 * s), (cx + 14 * s, y)]
    v.shape(pts, c, 2.5)
    v.fill([(cx, y - 7 * s), (cx + 6 * s, y - 6 * s), (cx + 12 * s, y - 2 * s), (cx + 13 * s, y), (cx, y)], d, 0)
    for k in range(2):
        x = cx - 8 * s + k * 7 * s
        v.stroke([(x, y - 2), (x + 3 * s, y - 6 * s)], 1, d)
    v.shape([(cx + 13 * s, y - 1), (cx + 19 * s, y - 4), (cx + 19 * s, y + 1)], d, 1.5)
    v.curve((cx + 19 * s, y - 1), (cx + 30 * s, y - 6), (cx + 40 * s, y + 1), 1.2, "ink")

def confetti(v, r, x0, x1, y0, y1, n=60):
    cols = [c for c, _ in BALLOON] + [(255, 240, 200)]
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        a = r.uniform(0, math.pi); L = r.uniform(2, 3.6)
        v.stroke([(x - math.cos(a) * L, y - math.sin(a) * L * 0.4), (x + math.cos(a) * L, y + math.sin(a) * L * 0.4)], 2, r.choice(cols))

def bunting(v, r, a, b, sag=26, n=9, faded=1.0, drop=None):
    """Guirlande de fanions triangulaires sur une ficelle en chaînette ; drop = indices de fanions tombés"""
    pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2)
        pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)))
    v.stroke(pts, 1.6, "rope0")
    for i in range(n):
        if drop and i in drop:
            continue
        p, q = pts[2 * i], pts[2 * i + 2]
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        c, d = BALLOON[(i + r.randrange(2)) % len(BALLOON)]
        c = tuple(int(x * faded + 200 * (1 - faded)) for x in c)
        d = tuple(int(x * faded + 170 * (1 - faded)) for x in d)
        tip = (mx + r.uniform(-2, 2), my + 22)
        v.shape([(p[0] + 1, p[1]), (q[0] - 1, q[1]), tip], c, 2)
        v.fill([(mx, my), (q[0] - 1.5, q[1] + 0.5), tip], d, 0)

def poster(v, r, x0, y0, w, h, kind, tilt=0.0, torn=True):
    """Affiche de cirque délavée, uniquement des pictogrammes (pas de texte)"""
    cx, cy = x0 + w / 2, y0 + h / 2
    rot = lambda x, y: (cx + (x - cx) * math.cos(tilt) - (y - cy) * math.sin(tilt), cy + (x - cx) * math.sin(tilt) + (y - cy) * math.cos(tilt))
    R = lambda pts: [rot(x, y) for x, y in pts]
    corner = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h - (16 if torn else 0)), (x0 + w - (14 if torn else 0), y0 + h), (x0, y0 + h)]
    v.shape(R(corner), (234, 214, 176), 3)
    v.fill(R([(x0 + 5, y0 + 5), (x0 + w - 5, y0 + 5), (x0 + w - 5, y0 + h - 20), (x0 + w - 18, y0 + h - 5), (x0 + 5, y0 + h - 5)]), (214, 120, 100) if kind != "tent" else (90, 110, 160), 0)
    v.fill(R([(x0 + 9, y0 + 9), (x0 + w - 9, y0 + 9), (x0 + w - 9, y0 + h - 24), (x0 + w - 22, y0 + h - 9), (x0 + 9, y0 + h - 9)]), (240, 222, 186), 0)
    s = min(w, h) / 70
    if kind == "balloon":
        for k, (dx, dy, col) in enumerate(((-12, -6, BALLOON[0]), (8, -14, BALLOON[2]), (14, 6, BALLOON[1]))):
            bx, by = rot(cx + dx * s, cy + dy * s - 6 * s)
            v.stroke([(bx, by + 10 * s), rot(cx, cy + 30 * s)], 1.2, "ink")
            balloon(v, bx, by, 9 * s, col)
    elif kind == "star":
        for k in range(3):                                   # balles de jonglage en arc
            a = math.pi * (0.15 + k * 0.35)
            bx, by = rot(cx - math.cos(a) * 20 * s, cy - math.sin(a) * 20 * s)
            v.ell(bx - 5 * s, by - 5 * s, bx + 5 * s, by + 5 * s, BALLOON[k * 2][0], 2)
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; rr = (16 if k % 2 == 0 else 7) * s
            pts.append(rot(cx + math.cos(a) * rr, cy + 14 * s + math.sin(a) * rr))
        v.shape(pts, "gold1", 2.5)
    elif kind == "tent":
        tb = cy + 22 * s
        v.shape(R([(cx - 26 * s, tb), (cx - 22 * s, cy - 2 * s), (cx, cy - 22 * s), (cx + 22 * s, cy - 2 * s), (cx + 26 * s, tb)]), "sc2", 2.5)
        for k in (-1, 0, 1):
            v.fill(R([(cx + k * 15 * s - 4 * s, tb), (cx + k * 6 * s - 2 * s, cy - 14 * s), (cx + k * 6 * s + 2 * s, cy - 14 * s), (cx + k * 15 * s + 4 * s, tb)]), "sr1", 0)
        v.fill(R([(cx - 5 * s, tb), (cx, cy + 6 * s), (cx + 5 * s, tb)]), (60, 40, 60), 0)
        v.stroke(R([(cx, cy - 22 * s), (cx, cy - 34 * s)]), 1.6, "ink")
        v.shape(R([(cx, cy - 34 * s), (cx + 12 * s, cy - 30 * s), (cx, cy - 26 * s)]), "red1", 1.5)
    # délavé : voile clair et taches d'humidité, coin décollé
    v.overlay(R(corner), (250, 240, 220, 70))
    for k in range(3):
        x, y = r.uniform(x0 + 8, x0 + w - 8), r.uniform(y0 + 8, y0 + h - 8)
        v.overlay_ell(x - 8, y - 5, x + 8, y + 5, (150, 120, 90, 40))
    if torn:
        v.shape(R([(x0 + w, y0 + h - 16), (x0 + w - 14, y0 + h), (x0 + w - 4, y0 + h - 4)]), (200, 182, 150), 2)
    for (px, py) in ((x0 + 5, y0 + 5), (x0 + w - 5, y0 + 5)):
        qx, qy = rot(px, py)
        v.ell(qx - 2.5, qy - 2.5, qx + 2.5, qy + 2.5, "red2", 1.5)

def star(v, cx, cy, ro, ri, col, ow=2.5, a0=-math.pi / 2):
    v.shape([(cx + math.cos(a0 + k * math.pi / 5) * (ro if k % 2 == 0 else ri), cy + math.sin(a0 + k * math.pi / 5) * (ro if k % 2 == 0 else ri)) for k in range(10)], col, ow)

# ---------- loge : architecture ----------
def drapes(v, r, x0=0, x1=W, y0=WALL_TOP + 32, y1=312):
    """Tenture rayée fanée sur le mur du fond, plis ombrés, bas ondulé, festons en haut"""
    sw = 24
    x = x0
    i = 0
    while x < x1:
        c = ("sr1", "sr0", "sr2") if i % 2 == 0 else ("sc1", "sc0", "sc2")
        wob = 4 * math.sin(x / 37)
        v.fill([(x, y0), (x + sw, y0), (x + sw + 1, y1 + wob + 4), (x, y1 + wob)], c[0], 0)
        v.fill([(x + sw * 0.64, y0), (x + sw, y0), (x + sw + 1, y1 + wob + 4), (x + sw * 0.7, y1 + wob + 2)], c[1], 0)
        v.stroke([(x + 4, y0 + 6), (x + 5, y1 - 8)], 2, c[2])
        x += sw; i += 1
    for x in range(int(x0), int(x1), sw * 2):
        v.stroke([(x, y0), (x + 1, y1)], 1, (110, 60, 70))
    # usure : taches d'humidité, accroc recousu
    for k in range(7):
        ux, uy = r.uniform(x0, x1), r.uniform(y0 + 40, y1 - 20)
        v.overlay_ell(ux - 30, uy - 20, ux + 30, uy + 20, (60, 60, 90, 26))
    for (px, py) in ((214, 262), (606, 228)):
        v.shape([(px - 12, py - 8), (px + 12, py - 8), (px + 12, py + 8), (px - 12, py + 8)], (200, 170, 200), 2)
        for k in range(4):
            v.stroke([(px - 9 + k * 6, py - 10), (px - 9 + k * 6, py + 10)], 1, "ink")
    # festons (lambrequin) sous la poutre
    v.fill([(x0, WALL_TOP + 26), (x1, WALL_TOP + 26), (x1, y0 + 4), (x0, y0 + 4)], "sr0", 0)
    sx = x0
    k = 0
    while sx < x1:
        col = "sb1" if k % 2 == 0 else "sr1"
        pts = [(sx, y0)] + [(sx + 50 * t, y0 + 22 * math.sin(math.pi * t)) for t in (0.2, 0.4, 0.6, 0.8)] + [(sx + 50, y0)]
        v.shape([(sx, WALL_TOP + 26)] + pts + [(sx + 50, WALL_TOP + 26)], col, 3)
        v.curve((sx + 6, y0 + 4), (sx + 25, y0 + 20), (sx + 44, y0 + 4), 1.6, "gold1")
        v.shape([(sx - 3, y0 - 2), (sx + 3, y0 - 2), (sx + 4, y0 + 14), (sx, y0 + 18), (sx - 4, y0 + 14)], "gold1", 2)   # pompon
        sx += 50; k += 1
    v.shape([(-10, WALL_TOP + 22), (W + 10, WALL_TOP + 22), (W + 10, WALL_TOP + 30), (-10, WALL_TOP + 30)], "gold0", 2.5)

def porthole(v, r):
    """Hublot rond sur la nuit pluvieuse : nuages bas, toits mouillés, gouttes sur la vitre"""
    cx, cy, rr = WIN
    v.ell(cx - rr - 10, cy - rr - 10, cx + rr + 10, cy + rr + 10, "wood2", 4)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        v.ell(cx + math.cos(a) * (rr + 5) - 2, cy + math.sin(a) * (rr + 5) - 2, cx + math.cos(a) * (rr + 5) + 2, cy + math.sin(a) * (rr + 5) + 2, "gold1", 1.5)
    v.ell(cx - rr, cy - rr, cx + rr, cy + rr, "night1", 3)
    lay = Ink(W, H, 3)
    lay.fill([(cx - rr, cy - rr), (cx + rr, cy - rr), (cx + rr, cy - 10), (cx - rr, cy - 4)], "night0", 0)
    for k in range(4):                                       # nuages lourds
        lay.blob(cx - rr + 10 + k * 30, cy - rr + 16 + (k % 2) * 8, 24, 12, (52, 58, 90), 0, n=6, lumpy=0.3)
    lay.fill([(cx - rr, cy + 20), (cx - 20, cy + 6), (cx + 4, cy + 16), (cx + rr, cy + 2), (cx + rr, cy + rr), (cx - rr, cy + rr)], (28, 30, 56), 0)
    lay.fill([(cx - rr, cy + 30), (cx - 30, cy + 22), (cx - 12, cy + 30), (cx - 12, cy + rr), (cx - rr, cy + rr)], (20, 22, 42), 0)   # toit
    lay.fill([(cx + 8, cy + 28), (cx + 40, cy + 18), (cx + rr, cy + 26), (cx + rr, cy + rr), (cx + 8, cy + rr)], (20, 22, 42), 0)
    for (wx, wy) in ((cx - 36, cy + 40), (cx + 30, cy + 36)):
        lay.fill([(wx - 4, wy - 4), (wx + 4, wy - 4), (wx + 4, wy + 4), (wx - 4, wy + 4)], (255, 200, 110), 0)
    for k in range(26):                                      # pluie fixe (l'anim en ajoute)
        x, y = r.uniform(cx - rr, cx + rr), r.uniform(cy - rr, cy + rr)
        lay.stroke([(x, y), (x - 3, y + 12)], 1, (150, 170, 220))
    for k in range(14):                                      # gouttes sur la vitre
        x, y = r.uniform(cx - rr * 0.8, cx + rr * 0.8), r.uniform(cy - rr * 0.8, cy + rr * 0.8)
        lay.ell(x - 2, y - 2.5, x + 2, y + 2.5, (170, 190, 230), 0)
        lay.ell(x - 1, y - 1.5, x, y - 0.5, (240, 246, 255), 0)
    m = Image.new("L", lay.im.size, 0)
    S = v.SS
    ImageDraw.Draw(m).ellipse([(cx - rr + 1) * S, (cy - rr + 1) * S, (cx + rr - 1) * S, (cy + rr - 1) * S], fill=255)
    a = lay.im.split()[3]
    lay.im.putalpha(Image.fromarray((np.asarray(a).astype(np.float32) * np.asarray(m) / 255).astype(np.uint8)))
    v.im.alpha_composite(lay.im)
    v.stroke([(cx - rr, cy), (cx + rr, cy)], 3, "wood1")
    v.stroke([(cx, cy - rr), (cx, cy + rr)], 3, "wood1")
    v.overlay([(cx - rr * 0.6, cy - rr * 0.7), (cx - rr * 0.3, cy - rr * 0.85), (cx - rr * 0.75, cy - rr * 0.1), (cx - rr * 0.85, cy - rr * 0.3)], (255, 255, 255, 50))
    # fuite : traînée d'eau sous le hublot et seau
    v.overlay([(cx + 18, cy + rr + 8), (cx + 24, cy + rr + 8), (cx + 22, 312), (cx + 16, 312)], (60, 80, 130, 90))

def stage(v, r):
    """Petite scène en planches, jupe à festons et étoiles, rampe de feux"""
    x0, x1, top = STAGE_X0, STAGE_X1, FLOOR - STAGE_H
    v.shape([(x0, top - 4), (x1, top - 4), (x1 + 6, top + 4), (x0 - 6, top + 4)], "plank3", 3)
    grain_rect(v, r, x0 + 2, top - 3, x1 - 2, top + 2, "plank1", None, n=1, knot_p=0.3, w=1)
    for x in range(x0 + 30, x1, 44):
        v.stroke([(x, top - 3), (x, top + 3)], 1.4, "plank1")
    v.shape([(x0 - 6, top + 4), (x1 + 6, top + 4), (x1 + 6, FLOOR + 2), (x0 - 6, FLOOR + 2)], "sb1", 3)
    for x in range(x0 + 4, x1, 20):
        v.stroke([(x, top + 8), (x, FLOOR)], 1.4, "sb0")
    for x in range(x0 - 6, x1 + 6, 26):
        pts = [(x, top + 4)] + [(x + 26 * t, top + 4 + 10 * math.sin(math.pi * t)) for t in (0.25, 0.5, 0.75)] + [(x + 26, top + 4)]
        v.shape(pts, "sr1", 2)
    for k, x in enumerate(range(x0 + 40, x1 - 20, 60)):
        star(v, x, FLOOR - 6, 6, 2.6, "gold1" if k % 2 == 0 else "gold2", 1.8)
    # feux de rampe (capots) - un éteint
    feet = []
    for k, x in enumerate(range(x0 + 24, x1 - 10, 42)):
        lit = k != 3
        v.shape([(x - 9, top - 4), (x - 7, top - 12), (x + 7, top - 12), (x + 9, top - 4)], "iron0", 2)
        v.ell(x - 4, top - 11, x + 4, top - 5, (255, 236, 170) if lit else (90, 90, 100), 1.5)
        if lit:
            feet.append((x, top - 9))
    return feet

def spotlight_fixture(v):
    x, y = SPOT_APEX
    v.stroke([(x + 30, WALL_TOP - 4), (x + 10, y - 8)], 3, "iron0")
    v.shape([(x - 6, y - 18), (x + 22, y - 26), (x + 30, y - 6), (x + 2, y + 6)], "blk1", 3)
    v.fill([(x + 10, y - 22), (x + 22, y - 26), (x + 30, y - 6), (x + 18, y - 2)], "blk0", 0)
    v.shape([(x - 10, y - 16), (x - 2, y - 20), (x + 6, y + 8), (x - 2, y + 10)], "iron1", 2.5)
    v.ell(x - 8, y - 12, x + 2, y + 4, (255, 246, 210), 0)
    v.ell(x + 8, y - 4, x + 16, y + 4, "iron2", 2)

def vanity(v, r, x0=120, x1=262):
    """Coiffeuse : miroir à ampoules (une grillée), perruque frisée sur son support, nez rouge, fards, houppette"""
    top = FLOOR - 70
    cx = (x0 + x1) / 2
    # miroir
    mx0, mx1, my0, my1 = x0 + 18, x1 - 18, 150, top - 18
    v.shape([(mx0 - 12, my0 - 12), (mx1 + 12, my0 - 12), (mx1 + 12, my1 + 12), (mx0 - 12, my1 + 12)], "wood3", 3)
    grain_rect(v, r, mx0 - 9, my0 - 9, mx1 + 9, my0 - 3, "wood1", None, n=1, knot_p=0.5)
    v.fill([(mx0, my0), (mx1, my0), (mx1, my1), (mx0, my1)], "sb2", 0)
    v.fill([(mx0, my1 - 40), (mx1, my1 - 52), (mx1, my1), (mx0, my1)], "sb1", 0)
    v.overlay([(mx0 + 8, my0), (mx0 + 30, my0), (mx0 + 6, my1), (mx0, my1 - 10)], (255, 255, 255, 60))
    v.overlay([(mx0 + 38, my0), (mx0 + 46, my0), (mx0 + 22, my1), (mx0 + 14, my1)], (255, 255, 255, 40))
    v.curve((cx - 18, my0 + 50), (cx, my0 + 34), (cx + 18, my0 + 50), 3, (200, 50, 60))     # grimace triste au rouge à lèvres
    v.stroke([(mx1 - 20, my0 + 10), (mx1 - 8, my0 + 30)], 1.2, (230, 240, 255))             # fêlure
    v.stroke([(mx1 - 14, my0 + 18), (mx1 - 4, my0 + 16)], 1.2, (230, 240, 255))
    bulbs = []
    for k in range(6):
        y = my0 - 4 + k * (my1 - my0 + 8) / 5
        for x in (mx0 - 6, mx1 + 6):
            dead = (x > cx and k == 2)
            v.ell(x - 4.5, y - 4.5, x + 4.5, y + 4.5, (90, 90, 100) if dead else (255, 236, 160), 2)
            if not dead:
                bulbs.append((x, y))
    for k in range(5):
        x = mx0 + 4 + k * (mx1 - mx0 - 8) / 4
        dead = k == 1
        v.ell(x - 4.5, my0 - 16.5, x + 4.5, my0 - 7.5, (90, 90, 100) if dead else (255, 236, 160), 2)
        if not dead:
            bulbs.append((x, my0 - 12))
    # photo coincée dans le cadre (pictogramme ballon)
    v.shape([(mx1 - 4, my1 - 34), (mx1 + 14, my1 - 38), (mx1 + 18, my1 - 12), (mx1, my1 - 8)], (240, 236, 220), 2)
    balloon(v, mx1 + 9, my1 - 26, 5, BALLOON[0], shine=False)
    # table et tiroirs
    v.shape([(x0 - 4, top - 6), (x1 + 4, top - 6), (x1 + 4, top + 4), (x0 - 4, top + 4)], "wood2", 3)
    grain_rect(v, r, x0, top - 4, x1, top + 2, "wood1", "wood3", n=1, knot_p=0.6)
    for xx in (x0 + 2, x1 - 34):
        v.shape([(xx, top + 4), (xx + 32, top + 4), (xx + 32, FLOOR), (xx, FLOOR)], "wood2", 3)
        grain_rect(v, r, xx + 3, top + 7, xx + 29, FLOOR - 3, "wood1", None, vertical=True, n=2, knot_p=0.3)
        for yy in (top + 22, top + 48):
            v.stroke([(xx + 2, yy), (xx + 30, yy)], 2, "wood0")
            v.ell(xx + 13, yy - 12, xx + 19, yy - 6, "gold1", 1.5)
    # objets sur la table
    tb = top - 6
    v.shape([(cx - 40, tb), (cx - 38, tb - 10), (cx - 34, tb - 26), (cx - 26, tb - 32), (cx - 18, tb - 26), (cx - 14, tb - 10), (cx - 12, tb)], (224, 214, 200), 2.5)   # support perruque
    for k in range(14):                                     # perruque frisée
        a = k / 14 * math.pi * 1.3 - math.pi * 1.15
        x, y = cx - 26 + math.cos(a) * 16, tb - 24 + math.sin(a) * 12
        v.ell(x - 6, y - 6, x + 6, y + 6, (230, 110, 60) if k % 2 else (246, 140, 70), 1.8)
    v.ell(cx + 4, tb - 10, cx + 14, tb, (220, 40, 46), 2)   # nez rouge
    v.ell(cx + 6, tb - 8.5, cx + 8.5, tb - 6, (255, 200, 200), 0)
    for k, col in enumerate(((250, 250, 250), (220, 50, 60), (60, 90, 200))):   # pots de fard
        x = cx + 24 + k * 13
        v.shape([(x - 5, tb), (x - 5, tb - 8), (x + 5, tb - 8), (x + 5, tb)], (240, 230, 220), 1.8)
        v.ell(x - 5, tb - 11, x + 5, tb - 6, col, 1.8)
    v.ell(cx + 2, tb - 5, cx + 22, tb + 1, (250, 210, 220), 1.8)   # houppette
    v.shape([(cx - 54, tb), (cx - 56, tb - 18), (cx - 48, tb - 20), (cx - 46, tb)], (120, 150, 110), 2)   # verre à pinceaux
    for k in range(3):
        v.stroke([(cx - 51 + k * 2, tb - 18), (cx - 56 + k * 5, tb - 34)], 1.6, ("wood2", "red1", "gold1")[k])
    # tabouret
    v.shape([(cx - 22, FLOOR - 40), (cx + 22, FLOOR - 40), (cx + 22, FLOOR - 32), (cx - 22, FLOOR - 32)], "sr1", 3)
    for xx in (cx - 16, cx + 16):
        v.stroke([(xx, FLOOR - 32), (xx + (2 if xx > cx else -2), FLOOR)], 3, "wood1")
    return bulbs

def costume_rack(v, r, x0=560, x1=632):
    v.stroke([(x0, FLOOR), (x0, 196)], 4, "iron0"); v.stroke([(x1, FLOOR), (x1, 196)], 4, "iron0")
    v.stroke([(x0 - 4, 196), (x1 + 4, 196)], 4, "iron1")
    for x in (x0, x1):
        v.stroke([(x - 10, FLOOR), (x + 10, FLOOR)], 3, "iron0")
    # combinaison à pois trop large, collerette fripée, chapeau pointu
    cx = x0 + 26
    v.curve((cx - 6, 196), (cx, 190), (cx + 6, 196), 1.6, "iron2")
    v.shape([(cx - 22, 204), (cx + 22, 204), (cx + 28, 270), (cx + 10, 280), (cx + 2, 250), (cx - 6, 282), (cx - 26, 272)], (240, 216, 120), 3)
    for k in range(9):
        x, y = cx - 18 + (k % 3) * 16 + (k // 3) * 3, 214 + (k // 3) * 20
        v.ell(x - 3.5, y - 3.5, x + 3.5, y + 3.5, BALLOON[k % 5][0], 0)
    for k in range(7):
        a = math.pi * (k / 6)
        v.ell(cx - 26 + k * 8.6 - 6, 198 - 5, cx - 26 + k * 8.6 + 6, 198 + 7, "paper", 2)
    v.shape([(cx + 26, 196), (cx + 34, 160), (cx + 42, 196)], "sb1", 2.5)
    v.ell(cx + 31, 154, cx + 37, 160, "gold1", 1.5)
    # veste rayée
    hx = x1 - 12
    v.shape([(hx - 14, 204), (hx + 14, 204), (hx + 16, 262), (hx - 16, 262)], "sc1", 3)
    for k in range(-1, 2):
        v.stroke([(hx + k * 8, 206), (hx + k * 9, 260)], 3, "sr1")

def unicycle(v, x=650, lean=-0.22):
    """Monocycle appuyé contre la caisse, roue à rayons"""
    rr = 22
    cx, cy = x, FLOOR - rr
    v.ell(cx - rr, cy - rr, cx + rr, cy + rr, "blk1", 3)
    v.ell(cx - rr + 5, cy - rr + 5, cx + rr - 5, cy + rr - 5, "iron2", 1.5)
    for k in range(8):
        a = k / 8 * math.pi
        v.stroke([(cx - math.cos(a) * (rr - 6), cy - math.sin(a) * (rr - 6)), (cx + math.cos(a) * (rr - 6), cy + math.sin(a) * (rr - 6))], 1, "iron0")
    top = (cx + math.sin(lean) * -70, cy - 70)
    v.stroke([(cx, cy), top], 4, "ink"); v.stroke([(cx, cy), top], 2, "iron1")
    v.shape([(top[0] - 14, top[1]), (top[0] - 12, top[1] - 8), (top[0] + 12, top[1] - 8), (top[0] + 14, top[1])], "sr1", 2.5)

def juggling_pins(v, x, y):
    for k, (dx, a) in enumerate(((0, 0.0), (14, 0.4), (-12, -1.35))):
        cx, cy = x + dx, y
        L = 30
        ux, uy = math.sin(a), -math.cos(a)
        nx, ny = -uy, ux
        pts = []
        prof = [(0, 4), (0.15, 6), (0.4, 3.4), (0.65, 2.2), (0.95, 2.6), (1.0, 1.0)]
        if a < -1:
            cy = FLOOR - 4; ux, uy = 1, -0.05; nx, ny = 0.05, 1
        for t, wdt in prof:
            pts.append((cx + ux * L * t + nx * wdt, cy + uy * L * t + ny * wdt))
        for t, wdt in prof[::-1]:
            pts.append((cx + ux * L * t - nx * wdt, cy + uy * L * t - ny * wdt))
        v.shape(pts, "paper", 2)
        mx, my = cx + ux * L * 0.5, cy + uy * L * 0.5
        v.stroke([(mx + nx * 3, my + ny * 3), (mx - nx * 3, my - ny * 3)], 2.4, BALLOON[k * 2][0])

def pump(v, x=574):
    """Pompe à ballons - la poignée est levée, le tuyau traîne"""
    v.shape([(x - 8, FLOOR), (x - 8, FLOOR - 46), (x + 8, FLOOR - 46), (x + 8, FLOOR)], "sb1", 2.5)
    v.fill([(x + 2, FLOOR - 44), (x + 7, FLOOR - 44), (x + 7, FLOOR - 1), (x + 2, FLOOR - 1)], "sb0", 0)
    v.shape([(x - 16, FLOOR), (x - 16, FLOOR - 5), (x + 16, FLOOR - 5), (x + 16, FLOOR)], "iron0", 2)
    v.stroke([(x, FLOOR - 46), (x, FLOOR - 64)], 3, "iron1")
    v.shape([(x - 14, FLOOR - 68), (x + 14, FLOOR - 68), (x + 14, FLOOR - 62), (x - 14, FLOOR - 62)], "blk1", 2)
    v.curve((x + 8, FLOOR - 10), (x + 40, FLOOR + 6), (x + 60, FLOOR - 2), 2.4, "blk1")

def crates_block(v, r):
    """Escalier vers l'étage 4 condamné : caisses de tournée à étoiles, filet de trapèze tendu, ballons coincés"""
    xs = [(668, FLOOR, 56, 46), (722, FLOOR, 60, 50), (694, FLOOR - 46, 52, 40), (750, FLOOR - 50, 44, 34)]
    for k, (x, yb, w, h) in enumerate(xs):
        v.shape([(x - w / 2, yb), (x - w / 2, yb - h), (x + w / 2, yb - h), (x + w / 2, yb)], "plank2", 3)
        grain_rect(v, r, x - w / 2 + 3, yb - h + 3, x + w / 2 - 3, yb - 3, "plank1", None, n=3, knot_p=0.4)
        v.stroke([(x - w / 2 + 2, yb - h + 2), (x + w / 2 - 2, yb - 2)], 3, "plank1")
        for (a, b) in (((x - w / 2, yb - h + 4), (x + w / 2, yb - h + 4)), ((x - w / 2, yb - 4), (x + w / 2, yb - 4))):
            v.stroke([a, b], 3, "plank0")
        star(v, x, yb - h / 2, min(w, h) * 0.26, min(w, h) * 0.11, ("red1", "gold1", "sb2", "red2")[k], 2)
    # filet tendu en diagonale sur l'escalier
    a0, a1 = (640, 240), (790, 120)
    b0, b1 = (640, 330), (800, 210)
    for k in range(9):
        t = k / 8
        p = (a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t)
        q = (b0[0] + (b1[0] - b0[0]) * t, b0[1] + (b1[1] - b0[1]) * t + 8 * math.sin(t * math.pi))
        v.stroke([p, q], 1.4, "rope1")
    for k in range(6):
        t = k / 5
        p = (a0[0] + (b0[0] - a0[0]) * t, a0[1] + (b0[1] - a0[1]) * t)
        q = (a1[0] + (b1[0] - a1[0]) * t, a1[1] + (b1[1] - a1[1]) * t)
        v.curve(p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 10), q, 1.4, "rope1")
    for p in (a0, a1, b0, b1):
        v.ell(p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4, "iron1", 2)
    balloon(v, 700, 228, 11, BALLOON[1]); balloon(v, 742, 206, 10, BALLOON[2])
    # cadenas
    v.curve((772, FLOOR - 92), (780, FLOOR - 108), (788, FLOOR - 92), 3, "iron1")
    v.shape([(770, FLOOR - 92), (790, FLOOR - 92), (790, FLOOR - 76), (770, FLOOR - 76)], "gold0", 2.5)

def tent_door_left(v, r, x0=0, x1=92):
    """Entrée de la loge depuis le palier : rabats de chapiteau rayés relevés, lueur chaude du palier"""
    top = 150
    v.fill([(x0, top), (x1, top), (x1, FLOOR), (x0, FLOOR)], (214, 170, 120), 0)
    v.fill([(x0, top), (x1, top), (x1, top + 40), (x0, top + 40)], (184, 140, 100), 0)
    for side, flap in ((x1, 1),):
        pts = [(x0 - 6, top - 6), (x1 + 6, top - 6), (x1 + 10, FLOOR), (x1 - 8, FLOOR), (x1 - 20, top + 90), (x0 + 30, top + 30)]
        v.shape(pts, "sc1", 3)
        for k in range(3):
            v.fill([(x0 + 8 + k * 30, top - 4), (x0 + 20 + k * 30, top - 4), (x1 - 12 + k * 3, top + 80 + k * 30), (x1 - 18 + k * 3, top + 60 + k * 30)], "sr1", 0)
        v.stroke([(x1 - 22, top + 92), (x1 + 2, top + 84)], 3, "rope1")
    v.shape([(x0 - 10, top - 24), (x1 + 20, top - 24), (x1 + 20, top - 6), (x0 - 10, top - 6)], "sb1", 3)
    for x in range(int(x0) - 10, int(x1) + 20, 18):
        v.shape([(x, top - 6), (x + 9, top + 6), (x + 18, top - 6)], "sr1", 2)

def salle_clown(seed=53, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    drapes(v, r)
    porthole(v, r)
    for x in (24, 280, 560, 790):
        pillar(v, x)
    E.floor(v, r)
    tent_door_left(v, r)
    E.stairs_up(v, random.Random(seed + 1), barricade=False)
    crates_block(v, r)
    spotlight_fixture(v)
    bunting(v, r, (296, 150), (548, 150), sag=40, n=9, faded=0.6, drop=(3, 4, 7))
    feet = stage(v, r)
    bulbs = vanity(v, r)
    costume_rack(v, r)
    pump(v, 596)
    unicycle(v, 650)
    juggling_pins(v, 520, FLOOR - STAGE_H - 4)
    # ballons attachés aux coins de la scène (les vivants s'animent), ballons dégonflés au sol
    if not anim:
        for (bx, by, col) in ((302, 190, BALLOON[0]), (322, 214, BALLOON[2]), (534, 200, BALLOON[4])):
            ax = STAGE_X0 + 8 if bx < 420 else STAGE_X1 - 8
            balloon(v, bx, by, 13, col, string=[(bx, by + 17), (bx + (ax - bx) * 0.5 + 4, (by + FLOOR - STAGE_H) / 2), (ax, FLOOR - STAGE_H - 4)])
    for (dx, col, s) in ((380, BALLOON[1], 1.0), (466, BALLOON[3], 0.8), (220, BALLOON[5], 1.0), (140, BALLOON[2], 0.8)):
        deflated(v, r, dx, FLOOR - (STAGE_H if STAGE_X0 < dx < STAGE_X1 else 0) + 1, col, s)
    confetti(v, r, 100, 640, FLOOR - 2, 410, 70)
    confetti(v, r, STAGE_X0, STAGE_X1, FLOOR - STAGE_H - 4, FLOOR - STAGE_H + 1, 24)
    # seau sous la fuite du hublot
    bx = WIN[0] + 20
    v.shape([(bx - 12, FLOOR - STAGE_H - 4), (bx - 14, FLOOR - STAGE_H - 24), (bx + 14, FLOOR - STAGE_H - 24), (bx + 12, FLOOR - STAGE_H - 4)], "iron1", 2.5)
    v.ell(bx - 14, FLOOR - STAGE_H - 28, bx + 14, FLOOR - STAGE_H - 20, (70, 100, 150), 2)
    if not anim:
        for x in (150, 700):
            ch(v, x, 112, 11)
    return v, dict(feet=feet, bulbs=bulbs)

def LOGE_LIGHTS(info):
    return ([(x, y, 26, (255, 220, 150), 0.32) for x, y in info["feet"]] +
            [(191, 200, 90, (255, 214, 150), 0.55), (150, 112, 70, (255, 170, 90), 0.45), (700, 112, 70, (255, 170, 90), 0.4),
             (40, 300, 110, (255, 200, 140), 0.45), (WIN[0], WIN[1], 90, (110, 140, 220), 0.35)])

def light(im, info, seed=8):
    """Shader : ambiance bleue triste, projecteur chaud sur la scène, coiffeuse lumineuse"""
    Hh, Ww = im.size[1], im.size[0]
    sc = Ww / W
    ex = cone((Hh, Ww), (SPOT_APEX[0] * sc, SPOT_APEX[1] * sc), (420 * sc, (FLOOR - STAGE_H) * sc), 96 * sc, (255, 238, 200), 0.62, blur=12 * sc)
    lights = [(x * sc, y * sc, rad * sc, c, i) for x, y, rad, c, i in LOGE_LIGHTS(info)]
    out = shade(im, (0.36, 0.40, 0.58), lights, floor=FLOOR * sc, ceil=WALL_TOP * sc, haze=((70, 80, 120), 200 * sc, 0.12), bloom=0.5, seed=seed, extra=ex * 1.5)
    return beam(out, SPOT_APEX, (420, FLOOR - STAGE_H), 96, 0.16)

def beam(im, apex, target, half_w, a, col=(255, 240, 210)):
    """Faisceau visible dans la poussière (volumétrique) : trapèze flou ajouté en écran, plus dense près de la source"""
    sc = im.size[0] / W
    m = Image.new("L", im.size, 0)
    ax, ay = apex[0] * sc, apex[1] * sc; tx, ty = target[0] * sc, target[1] * sc
    ImageDraw.Draw(m).polygon([(ax - 5 * sc, ay), (ax + 5 * sc, ay), (tx + half_w * sc, ty), (tx - half_w * sc, ty)], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(8 * sc))).astype(np.float32) / 255
    yy = np.mgrid[0:im.size[1], 0:im.size[0]][0].astype(np.float32)
    m *= np.clip(1.15 - (yy - ay) / max(1, ty - ay) * 0.6, 0.4, 1.2) * a
    arr = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    c = np.array(col, np.float32) / 255
    arr = 1 - (1 - arr) * (1 - m[..., None] * c)
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))

# ================= Étage 3, partie 1 : le palier =================
def tent_entrance(v, r, x0=610, x1=764):
    """Grand rabat de chapiteau rayé vers la loge : intérieur bleu nuit, faisceau du projecteur au fond"""
    top = 140
    v.fill([(x0, top), (x1, top), (x1, FLOOR), (x0, FLOOR)], (26, 30, 58), 0)
    v.fill([(x0 + 10, FLOOR - 40), (x1 - 10, FLOOR - 40), (x1 - 10, FLOOR), (x0 + 10, FLOOR)], (44, 50, 90), 0)   # petite scène au fond
    v.overlay([((x0 + x1) / 2 + 30, top), ((x0 + x1) / 2 + 44, top), ((x0 + x1) / 2 + 40, FLOOR - 40), ((x0 + x1) / 2 - 40, FLOOR - 40)], (255, 236, 190, 60))
    v.overlay_ell((x0 + x1) / 2 - 44, FLOOR - 48, (x0 + x1) / 2 + 44, FLOOR - 34, (255, 236, 190, 70))
    # rabats relevés
    mid = (x0 + x1) / 2
    for s in (-1, 1):
        edge = x0 if s < 0 else x1
        pts = [(edge - s * 8, top - 6), (mid, top - 6), (mid - s * 2, top + 4), (edge + s * 24 * -1 + s * 0, top + 150), (edge - s * 8, FLOOR)]
        pts = [(edge - s * 8, top - 6), (mid, top - 6), (edge + (mid - edge) * 0.35, top + 120), (edge + (mid - edge) * 0.22, FLOOR), (edge - s * 8, FLOOR)]
        v.shape(pts, "sc1", 3)
        for k in range(4):
            t0, t1 = 0.08 + k * 0.24, 0.18 + k * 0.24
            a0 = (edge - s * 8 + (mid - edge + s * 8) * t0, top - 4)
            a1 = (edge - s * 8 + (mid - edge + s * 8) * t1, top - 4)
            b = lambda t: (edge - s * 8 + ((edge + (mid - edge) * 0.35) - (edge - s * 8)) * t, top + 120 * t)
            v.fill([a0, a1, (edge + (mid - edge) * 0.35 * (0.2 + 0.8 * t1), top + 120), (edge + (mid - edge) * 0.35 * (0.2 + 0.8 * t0) - s * 6, top + 120)], "sr1", 0)
        v.fill([(edge + (mid - edge) * 0.33, top + 122), (edge + (mid - edge) * 0.22, FLOOR - 2), (edge - s * 6, FLOOR - 2), (edge - s * 6, top + 126)], "sr0", 0)
        v.fill([(edge + (mid - edge) * 0.26, top + 130), (edge + (mid - edge) * 0.16, FLOOR - 2), (edge + (mid - edge) * 0.08, FLOOR - 2), (edge + (mid - edge) * 0.16, top + 128)], "sc0", 0)
        tie = (edge + (mid - edge) * 0.32, top + 120)
        v.stroke([(tie[0] - 12, tie[1] - 4), (tie[0] + 12, tie[1] + 4)], 4, "rope1")
        v.ell(tie[0] - 4, tie[1] - 4, tie[0] + 4, tie[1] + 4, "gold1", 2)
    # mâts + lambrequin à festons et étoiles
    for side in (x0 - 10, x1 + 10):
        v.shape([(side - 7, top - 30), (side + 7, top - 30), (side + 7, FLOOR), (side - 7, FLOOR)], "sb1", 3)
        v.fill([(side + 1, top - 28), (side + 5, top - 28), (side + 5, FLOOR - 2), (side + 1, FLOOR - 2)], "sb0", 0)
        for yy in range(top, FLOOR, 46):
            v.stroke([(side - 6, yy), (side + 6, yy + 10)], 3, "gold1")
        v.ell(side - 9, top - 44, side + 9, top - 26, "gold1", 2.5)
    v.shape([(x0 - 20, top - 30), (x1 + 20, top - 30), (x1 + 20, top - 6), (x0 - 20, top - 6)], "sr1", 3)
    for x in range(x0 - 20, x1 + 20, 29):
        v.shape([(x, top - 6), (x + 14.5, top + 10), (x + 29, top - 6)], "sr1", 2.5)
        v.ell(x + 12, top + 5, x + 17, top + 10, "gold1", 1.5)
    for k in range(5):
        star(v, x0 + 6 + k * (x1 - x0 - 12) / 4, top - 18, 7, 3, "gold2" if k % 2 else "gold1", 1.8)

def ceiling_balloons(v, r, items):
    for (bx, by, rr, col, L) in items:
        sway = r.uniform(-8, 8)
        v.curve((bx, by + rr + 4), (bx + sway, by + rr + L * 0.5), (bx + sway * 0.4, by + rr + L), 1.3, "ink")
        balloon(v, bx, by, rr, col)

def wilted_vase(v, x=560, y=FLOOR):
    """Guéridon avec vase de fleurs fanées, pétales tombés"""
    v.shape([(x - 22, y - 70), (x + 22, y - 70), (x + 22, y - 64), (x - 22, y - 64)], "wood2", 2.5)
    v.stroke([(x, y - 64), (x, y - 4)], 5, "ink"); v.stroke([(x, y - 64), (x, y - 4)], 3, "wood1")
    v.shape([(x - 16, y), (x - 10, y - 6), (x + 10, y - 6), (x + 16, y)], "wood2", 2)
    v.shape([(x - 9, y - 70), (x - 11, y - 86), (x - 5, y - 100), (x + 5, y - 100), (x + 11, y - 86), (x + 9, y - 70)], "sb1", 2.5)
    v.fill([(x + 2, y - 98), (x + 5, y - 98), (x + 10, y - 86), (x + 8, y - 72), (x + 2, y - 72)], "sb0", 0)
    for k, (tx, ty) in enumerate(((x - 26, y - 116), (x - 4, y - 136), (x + 22, y - 112))):
        v.curve((x - 2 + k * 2, y - 100), ((x + tx) / 2, ty - 10), (tx, ty + 6), 1.8, (110, 120, 70))
        cx, cy = tx, ty + 10
        for j in range(4):           # tête penchée vers le bas
            a = math.pi * (0.2 + j * 0.2)
            v.ell(cx + math.cos(a) * 5 - 3.5, cy + math.sin(a) * 6 - 3, cx + math.cos(a) * 5 + 3.5, cy + math.sin(a) * 6 + 3, (190, 140, 150), 1.4)
        v.ell(cx - 3, cy - 2, cx + 3, cy + 3, (150, 110, 60), 1.4)
    for k in range(4):
        px = x - 18 + k * 12
        v.ell(px - 3, y - 2, px + 3, y + 1, (190, 140, 150), 1)

def trunk(v, r, x=470):
    """Malle de tournée entrouverte, costume et ruban qui dépassent"""
    v.shape([(x - 40, FLOOR), (x - 40, FLOOR - 36), (x + 40, FLOOR - 36), (x + 40, FLOOR)], "sb1", 3)
    v.fill([(x + 18, FLOOR - 34), (x + 38, FLOOR - 34), (x + 38, FLOOR - 2), (x + 18, FLOOR - 2)], "sb0", 0)
    for xx in (x - 36, x + 30):
        v.shape([(xx, FLOOR - 36), (xx + 6, FLOOR - 36), (xx + 6, FLOOR), (xx, FLOOR)], "gold0", 1.5)
    v.shape([(x - 42, FLOOR - 36), (x - 38, FLOOR - 52), (x + 38, FLOOR - 58), (x + 42, FLOOR - 40)], "sb2", 3)   # couvercle entrouvert
    v.shape([(x - 20, FLOOR - 38), (x - 10, FLOOR - 52), (x + 6, FLOOR - 46), (x + 14, FLOOR - 26), (x + 4, FLOOR - 14), (x - 6, FLOOR - 30)], (240, 216, 120), 2.5)
    for k in range(3):
        v.ell(x - 8 + k * 7 - 2.5, FLOOR - 44 + k * 6 - 2.5, x - 8 + k * 7 + 2.5, FLOOR - 44 + k * 6 + 2.5, BALLOON[k * 2][0], 0)
    v.curve((x + 24, FLOOR - 40), (x + 40, FLOOR - 20), (x + 56, FLOOR - 2), 3, "red2")
    v.shape([(x - 6, FLOOR - 26), (x + 6, FLOOR - 26), (x + 6, FLOOR - 16), (x - 6, FLOOR - 16)], "gold1", 2)

def entree3(seed=61, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    # papier peint à rayures fanées au-dessus du soubassement
    for x in range(0, W, 40):
        v.fill([(x, 118), (x + 20, 118), (x + 20, 312), (x, 312)], (220, 196, 176), 0)
    v.overlay([(0, 118), (W, 118), (W, 312), (0, 312)], (120, 120, 160, 30))
    poster(v, r, 156, 152, 84, 112, "balloon", tilt=-0.04)
    poster(v, r, 286, 146, 92, 120, "star", tilt=0.02)
    poster(v, r, 418, 160, 80, 104, "tent", tilt=0.09)
    for x in (24, 130, 260, 400, 790):
        pillar(v, x)
    bunting(v, r, (0, 124), (260, 124), sag=30, n=8, faded=0.75)
    bunting(v, r, (260, 124), (520, 124), sag=34, n=8, faded=0.7, drop=(5,))
    bunting(v, r, (520, 124), (800, 124), sag=28, n=8, faded=0.8)
    E.floor(v, r)
    tent_entrance(v, r)
    E.stairs_in(v)
    wilted_vase(v, 552)
    trunk(v, r, 360)
    # empreintes de grosses chaussures de clown qui vont vers la loge
    for k in range(7):
        x = 180 + k * 62; y = FLOOR + (3 if k % 2 else 8)
        v.overlay_ell(x - 13, y - 3, x + 13, y + 3, (60, 40, 70, 70))
        v.overlay_ell(x + 6, y - 4, x + 17, y + 4, (60, 40, 70, 70))
    confetti(v, r, 120, 600, FLOOR - 2, 410, 60)
    deflated(v, r, 230, FLOOR + 1, BALLOON[4], 0.8)
    if not anim:
        ceiling_balloons(v, random.Random(5), BAL_E)
        for x in (196, 470):
            ch(v, x, 112, 11)
    return v

BAL_E = [(90, 104, 12, BALLOON[0], 40), (114, 100, 11, BALLOON[1], 60), (330, 102, 12, BALLOON[2], 46), (352, 108, 10, BALLOON[5], 30),
         (572, 102, 12, BALLOON[3], 54), (596, 100, 11, BALLOON[4], 38)]
ENTREE_LIGHTS = [(196, 112, 70, (255, 170, 90), 0.55), (470, 112, 70, (255, 170, 90), 0.55), (60, 400, 90, (255, 190, 120), 0.4),
                 (687, 330, 90, (170, 190, 255), 0.5), (687, 360, 50, (255, 236, 190), 0.4)]

def light_entree(im, seed=9):
    sc = im.size[0] / W
    lights = [(x * sc, y * sc, rad * sc, c, i) for x, y, rad, c, i in ENTREE_LIGHTS]
    return shade(im, (0.52, 0.52, 0.66), lights, floor=FLOOR * sc, ceil=WALL_TOP * sc, haze=((90, 90, 130), 140 * sc, 0.08), bloom=0.45, seed=seed)


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    light_entree(entree3().hd()).save(out + "/etage3_entree.png")
    v, info = salle_clown()
    light(v.hd(), info).save(out + "/etage3_clown.png")
