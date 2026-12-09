# Étage 5 du temple : le génie lavande. Partie 1 = le palier, envahi par le décor du génie (voilages lavande, tapis,
# coussins, narguilé, sablier, arche en bulbe vers le jardin). Partie 2 = le jardin mort depuis 3 000 ans : terre craquelée,
# fontaine à sec, arbre mort, lavandes grises, dunes de sable et toiles d'araignée, socle de la lampe dans une niche,
# pot de la fleur de saké (en bouton sec), fenêtre sur la nuit étoilée, escalier vers l'étage 6 condamné.
# Le génie est fait par l'équipe. Cartoon HD 800x480. contenu généré à l'aide de l'IA
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import Ink, P
import cheminee, ambiance
import etage1 as E
from etage1 import W, H, FLOOR, WALL_TOP, ch, pillar
from wood import grain_seg, grain_rect, nail_heads, scratches
from shade import shade, cone
from etage3 import beam, star

P.update(
    lav0=(84, 56, 120), lav1=(130, 96, 176), lav2=(178, 146, 216), lav3=(222, 204, 244),
    sand0=(170, 136, 96), sand1=(204, 172, 124), sand2=(230, 206, 160),
    dead0=(92, 74, 66), dead1=(130, 108, 94), dead2=(168, 148, 130),
    teal0=(40, 100, 110), teal1=(70, 150, 150),
)
LAMP = (430, FLOOR - 96)          # bec de la lampe (source magique)
WIN5 = (210, 200, 70)             # fenêtre ronde (cx, cy, r)

def onion_arch(cx, base, w, h, k=1.0):
    """Contour d'arche en bulbe (orientale), base au sol : montants droits, bulbe qui s'évase puis pointe"""
    hw = w / 2
    shoulder = base - h * 0.55
    top = h * 0.45
    left = []
    for i in range(17):
        t = i / 16
        bul = 1 + 0.16 * k * math.sin(math.pi * min(t / 0.55, 1))
        x = cx - hw * bul * math.cos(math.pi / 2 * t) ** 0.75
        y = shoulder - top * (t ** 0.85)
        left.append((x, y))
    right = [(2 * cx - x, y) for x, y in left[::-1]]
    return [(cx - hw, base)] + left + right[1:] + [(cx + hw, base)]

def sand_dune(v, r, cx, base, w, h):
    pts = [(cx - w / 2, base + 2)] + [(cx - w / 2 + w * t, base - h * math.sin(math.pi * t) ** 1.4 * (1 + 0.08 * math.sin(t * 17))) for t in [i / 14 for i in range(1, 14)]] + [(cx + w / 2, base + 2)]
    v.shape(pts, "sand1", 3)
    v.fill([(cx, base - h * 0.95), (cx + w * 0.25, base - h * 0.7), (cx + w / 2 - 2, base + 1), (cx, base + 1)], "sand0", 0)
    for k in range(3):
        y = base - h * (0.25 + k * 0.22)
        v.curve((cx - w * (0.36 - k * 0.08), y + 2), (cx - w * 0.1, y - 3), (cx + w * (0.1 - k * 0.03), y + 1), 1.2, "sand2")

def cobweb(v, x, y, s, flip=1):
    """Toile d'araignée dans un angle (x, y = coin)"""
    rays = [i / 5 * math.pi / 2 for i in range(6)]
    for a in rays:
        v.stroke([(x, y), (x + flip * math.cos(a) * s, y + math.sin(a) * s)], 1, (230, 226, 240))
    for k in range(1, 5):
        rr = s * k / 5
        pts = []
        for i, a in enumerate(rays):
            sag = 0.86 if i % 2 else 1.0
            pts.append((x + flip * math.cos(a) * rr * sag, y + math.sin(a) * rr * sag))
        v.stroke(pts, 1, (230, 226, 240))

def drape(v, r, x0, x1, top, bottom, col=("lav2", "lav1", "lav3"), tie=None):
    """Voilage en plis verticaux, bas ondulé, éventuellement retenu par une embrasse"""
    n = max(3, int((x1 - x0) / 16))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        yb = bottom + 4 * math.sin(i * 1.7)
        if tie:
            tx, ty = tie
            ca = a + (tx - a) * 0.8 * (1 - abs((a - tx) / (x1 - x0)) * 0.2)
            pts = [(a, top), (b, top), (b + (tx - b) * 0.85, ty), (b + (tx - b) * 0.75, yb), (a + (tx - a) * 0.75, yb), (a + (tx - a) * 0.85, ty)]
        else:
            pts = [(a, top), (b, top), (b + 1, yb + 3), (a, yb)]
        v.fill(pts, col[i % 2], 0)
    v.stroke([(x0, top), (x0 + 2, bottom)], 2, col[1])
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n
        v.stroke([(x, top + 4), (x + 1, top + 40)], 1.2, col[2])
    if tie:
        v.shape([(tie[0] - 8, tie[1] - 4), (tie[0] + 8, tie[1] - 4), (tie[0] + 8, tie[1] + 4), (tie[0] - 8, tie[1] + 4)], "gold1", 2)
        v.stroke([(tie[0], tie[1] + 4), (tie[0], tie[1] + 22)], 2, "gold1")
        v.shape([(tie[0] - 4, tie[1] + 20), (tie[0] + 4, tie[1] + 20), (tie[0] + 5, tie[1] + 34), (tie[0] - 5, tie[1] + 34)], "gold1", 1.6)

def oil_lamp(v, cx, cy, s=1.0, glow=True):
    """Lampe à huile dorée (style lampe de génie) ; (cx, cy) = centre du ventre"""
    v.shape([(cx - 30 * s, cy + 4 * s), (cx - 26 * s, cy - 8 * s), (cx - 10 * s, cy - 14 * s), (cx + 14 * s, cy - 12 * s), (cx + 26 * s, cy - 6 * s), (cx + 46 * s, cy - 20 * s), (cx + 52 * s, cy - 22 * s), (cx + 40 * s, cy - 4 * s), (cx + 24 * s, cy + 8 * s), (cx - 6 * s, cy + 12 * s)], "gold1", 3)
    v.fill([(cx - 4 * s, cy + 8 * s), (cx + 22 * s, cy + 6 * s), (cx + 38 * s, cy - 4 * s), (cx + 24 * s, cy + 2 * s), (cx - 6 * s, cy + 4 * s)], "gold0", 0)
    v.curve((cx - 30 * s, cy - 2 * s), (cx - 48 * s, cy - 6 * s), (cx - 38 * s, cy + 10 * s), 3 * s, "ink")
    v.curve((cx - 30 * s, cy - 2 * s), (cx - 46 * s, cy - 6 * s), (cx - 38 * s, cy + 9 * s), 1.6 * s, "gold1")
    v.shape([(cx - 14 * s, cy - 13 * s), (cx - 8 * s, cy - 22 * s), (cx + 4 * s, cy - 22 * s), (cx + 10 * s, cy - 13 * s)], "gold1", 2.5)
    v.ell(cx - 5 * s, cy - 30 * s, cx + 1 * s, cy - 22 * s, "gold2", 2)
    v.shape([(cx - 14 * s, cy + 10 * s), (cx + 10 * s, cy + 10 * s), (cx + 14 * s, cy + 16 * s), (cx - 18 * s, cy + 16 * s)], "gold0", 2.5)
    v.ell(cx - 22 * s, cy - 8 * s, cx - 12 * s, cy - 2 * s, "gold2", 0)
    v.stroke([(cx - 2 * s, cy - 6 * s), (cx + 18 * s, cy - 6 * s)], 1.4, "gold0")
    for k in range(3):
        v.ell(cx - 6 * s + k * 8 * s, cy - 2 * s, cx - 2 * s + k * 8 * s, cy + 2 * s, ("red1", "teal1", "lav1")[k], 1)

def pedestal(v, r, cx, top):
    """Socle de marbre lavande à moulures, tapis de velours et glands dorés"""
    v.shape([(cx - 40, FLOOR), (cx - 40, FLOOR - 12), (cx + 40, FLOOR - 12), (cx + 40, FLOOR)], "lav1", 3)
    v.shape([(cx - 26, FLOOR - 12), (cx - 22, top + 14), (cx + 22, top + 14), (cx + 26, FLOOR - 12)], "lav2", 3)
    v.fill([(cx + 6, FLOOR - 13), (cx + 10, top + 15), (cx + 21, top + 15), (cx + 25, FLOOR - 13)], "lav1", 0)
    for x in (cx - 12, cx, cx + 12):
        v.stroke([(x, top + 18), (x + (x - cx) * 0.1, FLOOR - 16)], 1.4, "lav0")
    v.shape([(cx - 36, top + 14), (cx - 36, top + 4), (cx + 36, top + 4), (cx + 36, top + 14)], "lav1", 3)
    v.shape([(cx - 34, top + 4), (cx - 30, top - 2), (cx + 30, top - 2), (cx + 34, top + 4)], (120, 40, 90), 2.5)   # coussin velours
    for x in (cx - 34, cx + 34):
        v.stroke([(x, top + 4), (x, top + 16)], 1.6, "gold1")
        v.shape([(x - 3, top + 14), (x + 3, top + 14), (x + 4, top + 24), (x - 4, top + 24)], "gold1", 1.5)
    # fêlures (3 000 ans)
    v.stroke([(cx - 18, top + 30), (cx - 10, top + 44), (cx - 14, top + 58)], 1.2, "lav0")

def niche(v, cx, base=FLOOR - 40, w=150, h=220):
    pts = onion_arch(cx, base, w, h)
    v.shape(pts, "lav0", 4)
    inner = onion_arch(cx, base - 4, w - 20, h - 18)
    v.fill(inner, (56, 36, 90), 0)
    for k in range(9):                          # motif d'étoiles peint au fond
        x = cx - 40 + (k % 3) * 40; y = base - 40 - (k // 3) * 40
        star(v, x, y, 5, 2, "gold1", 0)
    v.stroke(pts + [pts[0]], 3, "gold1")

def dead_tree(v, r, cx, base):
    """Arbre mort dans une jardinière craquelée"""
    v.shape([(cx - 36, base), (cx - 40, base - 30), (cx + 40, base - 30), (cx + 36, base)], (150, 90, 70), 3)
    v.fill([(cx + 14, base - 28), (cx + 38, base - 28), (cx + 35, base - 2), (cx + 14, base - 2)], (120, 70, 56), 0)
    v.fill([(cx - 36, base - 30), (cx + 36, base - 30), (cx + 34, base - 34), (cx - 34, base - 34)], (110, 84, 64), 0)
    for k in range(5):
        x = cx - 30 + k * 14
        v.stroke([(x, base - 32), (x + 4, base - 26), (x + 1, base - 20)], 1, (80, 60, 50))
    def branch(x, y, a, L, wd, depth):
        x2, y2 = x + math.cos(a) * L, y - math.sin(a) * L
        v.stroke([(x, y), (x2, y2)], wd + 2.4, "ink"); v.stroke([(x, y), (x2, y2)], wd, "dead1")
        if depth:
            branch(x2, y2, a + r.uniform(0.25, 0.6), L * 0.7, wd * 0.65, depth - 1)
            branch(x2, y2, a - r.uniform(0.25, 0.6), L * 0.72, wd * 0.65, depth - 1)
    branch(cx, base - 32, math.pi / 2 + 0.08, 60, 9, 4)
    for k in range(5):                               # dernières feuilles sèches
        x, y = cx + r.uniform(-60, 60), base - r.uniform(90, 160)
        v.fill([(x, y), (x + 5, y + 2), (x + 1, y + 6)], (170, 140, 90), 0)

def dry_lavender(v, r, cx, base, w=60):
    for k in range(int(w / 5)):
        x = cx - w / 2 + k * 5 + r.uniform(-2, 2)
        top = base - r.uniform(30, 52)
        bend = r.uniform(-8, 8)
        v.curve((x, base), (x + bend * 0.3, (base + top) / 2), (x + bend, top), 1.6, "dead1")
        for j in range(4):
            yy = top + j * 4
            v.ell(x + bend - 2, yy - 2, x + bend + 2, yy + 2, ("dead2", (150, 130, 160))[j % 2], 0)
    v.blob(cx, base - 4, w / 2, 6, (110, 84, 64), 2, n=6, lumpy=0.3)

def dry_fountain(v, r, cx, base=FLOOR):
    """Fontaine à sec : vasque fêlée, bec en forme de poisson, mousse morte, sable au fond"""
    v.shape([(cx - 70, base), (cx - 74, base - 30), (cx + 74, base - 30), (cx + 70, base)], "st2", 3)
    v.fill([(cx + 30, base - 28), (cx + 72, base - 28), (cx + 68, base - 2), (cx + 30, base - 2)], "st1", 0)
    v.shape([(cx - 78, base - 30), (cx - 78, base - 38), (cx + 78, base - 38), (cx + 78, base - 30)], "st3", 3)
    v.fill([(cx - 70, base - 38), (cx + 70, base - 38), (cx + 60, base - 42), (cx - 60, base - 42)], "sand1", 0)
    v.stroke([(cx - 30, base - 30), (cx - 22, base - 18), (cx - 28, base - 6)], 1.4, "st0")
    v.stroke([(cx + 44, base - 36), (cx + 50, base - 24)], 1.4, "st0")
    v.shape([(cx - 10, base - 38), (cx - 8, base - 92), (cx + 8, base - 92), (cx + 10, base - 38)], "st2", 3)
    v.shape([(cx - 30, base - 92), (cx - 26, base - 100), (cx + 26, base - 100), (cx + 30, base - 92)], "st3", 3)
    v.shape([(cx - 6, base - 100), (cx - 14, base - 116), (cx - 2, base - 130), (cx + 10, base - 120), (cx + 18, base - 124), (cx + 14, base - 108), (cx + 6, base - 100)], "st2", 2.5)   # poisson
    v.ell(cx - 6, base - 122, cx - 2, base - 118, "ink", 0)
    v.ell(cx - 14, base - 114, cx - 8, base - 110, "ink", 0)
    for k in range(4):                               # traces de calcaire
        x = cx - 50 + k * 30
        v.stroke([(x, base - 30), (x + 1, base - 14)], 1.6, (210, 206, 200))

def round_window(v, r, rect=WIN5):
    """Fenêtre ronde à croisillons sur la nuit étoilée, lune, toits du temple en contrebas"""
    cx, cy, rr = rect
    v.ell(cx - rr - 12, cy - rr - 12, cx + rr + 12, cy + rr + 12, "lav0", 4)
    v.ell(cx - rr - 4, cy - rr - 4, cx + rr + 4, cy + rr + 4, "gold1", 2)
    lay = Ink(W, H, 4)
    lay.fill([(cx - rr, cy - rr), (cx + rr, cy - rr), (cx + rr, cy + rr), (cx - rr, cy + rr)], "night1" if "night1" in P else (34, 42, 76), 0)
    lay.fill([(cx - rr, cy + 10), (cx + rr, cy), (cx + rr, cy + rr), (cx - rr, cy + rr)], (60, 56, 110), 0)
    lay.ell(cx + 10, cy - 46, cx + 44, cy - 12, (250, 244, 220), 0)
    lay.ell(cx + 18, cy - 44, cx + 48, cy - 14, (60, 56, 110), 0)                 # croissant
    for k in range(24):
        x, y = r.uniform(cx - rr, cx + rr), r.uniform(cy - rr, cy + 10)
        lay.ell(x - 1, y - 1, x + 1, y + 1, (255, 250, 230), 0)
    lay.fill([(cx - rr, cy + 40), (cx - 30, cy + 24), (cx + 10, cy + 40), (cx + 10, cy + rr), (cx - rr, cy + rr)], (30, 26, 56), 0)   # toit en contrebas
    lay.fill([(cx + 4, cy + 50), (cx + 40, cy + 34), (cx + rr, cy + 46), (cx + rr, cy + rr), (cx + 4, cy + rr)], (30, 26, 56), 0)
    for k in range(-2, 3):                        # croisillons en losanges (dans le calque, donc découpés au rond)
        lay.stroke([(cx + k * 28 - 50, cy - 60), (cx + k * 28 + 50, cy + 60)], 2, "lav0")
        lay.stroke([(cx + k * 28 + 50, cy - 60), (cx + k * 28 - 50, cy + 60)], 2, "lav0")
    m = Image.new("L", lay.im.size, 0); S = v.SS
    ImageDraw.Draw(m).ellipse([(cx - rr) * S, (cy - rr) * S, (cx + rr) * S, (cy + rr) * S], fill=255)
    a = lay.im.split()[3]
    lay.im.putalpha(Image.fromarray((np.asarray(a).astype(np.float32) * np.asarray(m) / 255).astype(np.uint8)))
    v.im.alpha_composite(lay.im)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        x, y = cx + math.cos(a) * (rr + 8), cy + math.sin(a) * (rr + 8)
        v.ell(x - 2.5, y - 2.5, x + 2.5, y + 2.5, "gold2", 1)

def sake_flower_pot(v, cx, base):
    """Pot en céramique de la fleur de saké : tige sèche et bouton fermé (elle éclôt dans le mini-jeu)"""
    v.shape([(cx - 18, base), (cx - 24, base - 30), (cx - 20, base - 36), (cx + 20, base - 36), (cx + 24, base - 30), (cx + 18, base)], "teal1", 3)
    v.fill([(cx + 6, base - 34), (cx + 20, base - 34), (cx + 23, base - 30), (cx + 17, base - 2), (cx + 6, base - 2)], "teal0", 0)
    for k in range(3):
        v.ell(cx - 14 + k * 10, base - 22, cx - 8 + k * 10, base - 16, "paper", 1)
    v.fill([(cx - 19, base - 36), (cx + 19, base - 36), (cx + 17, base - 39), (cx - 17, base - 39)], (110, 84, 64), 0)
    v.curve((cx, base - 38), (cx + 8, base - 64), (cx - 4, base - 86), 2.4, (120, 120, 80))
    v.fill([(cx + 3, base - 58), (cx + 16, base - 64), (cx + 6, base - 54)], (150, 140, 90), 0)
    v.shape([(cx - 4, base - 84), (cx - 10, base - 94), (cx - 4, base - 106), (cx + 2, base - 94)], (200, 150, 190), 2)
    v.fill([(cx - 4, base - 86), (cx - 1, base - 94), (cx - 4, base - 104), (cx - 6, base - 94)], (170, 110, 160), 0)

def blocked_stairs(v, r):
    """Escalier vers l'étage 6 condamné : dune de sable, toiles d'araignée, tenture scellée d'un sceau doré"""
    sand_dune(v, r, 720, FLOOR, 170, 70)
    v.shape([(652, 150), (790, 70), (800, 90), (800, 300), (664, 300)], "lav1", 3)
    for k in range(6):
        x = 664 + k * 22
        v.stroke([(x, 300 - 2), (x + 2, 150 - k * 13 + 6)], 2, "lav0")
    for x in range(664, 800, 18):
        v.shape([(x, 300), (x + 9, 312), (x + 18, 300)], "lav1", 2)
        v.ell(x + 6, 308, x + 12, 314, "gold1", 1.2)
    v.ell(708, 190, 752, 234, "gold1", 3)
    star(v, 730, 212, 14, 6, "red1", 2)
    cobweb(v, 800, WALL_TOP + 2, 60, flip=-1)
    cobweb(v, 652, 300, 34, flip=1)

def jardin(seed=91, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    # mur enduit lavande délavé, frise dorée écaillée
    v.fill([(0, 118), (W, 118), (W, 312), (0, 312)], (196, 176, 210), 0)
    for k in range(40):
        x, y = r.uniform(0, W), r.uniform(124, 306)
        v.overlay_ell(x - r.uniform(10, 40), y - 8, x + r.uniform(10, 40), y + 8, (120, 100, 140, 26))
    for x in range(0, W, 40):
        v.shape([(x + 6, 126), (x + 20, 120), (x + 34, 126), (x + 20, 132)], "gold1" if (x // 40) % 3 else (200, 180, 160), 1.4)
    for k in range(5):                                # écaillures
        x, y = r.uniform(40, W - 40), r.uniform(150, 290)
        v.shape([(x, y), (x + 14, y - 3), (x + 18, y + 6), (x + 4, y + 9)], (226, 214, 232), 1.4)
    round_window(v, r)
    niche(v, LAMP[0], base=FLOOR - 12, w=170, h=250)
    for x in (24, 330, 560, 790):
        pillar(v, x)
    drape(v, r, 300, 362, 118, 300, tie=(316, 220))
    drape(v, r, 528, 590, 118, 300, tie=(574, 220))
    E.floor(v, r)
    # terre craquelée posée sur le plancher (jardin intérieur)
    v.shape([(100, FLOOR + 6), (120, FLOOR - 4), (640, FLOOR - 4), (660, FLOOR + 6)], (150, 116, 86), 2.5)
    for k in range(40):
        x = r.uniform(120, 640)
        v.stroke([(x, FLOOR - 3), (x + r.uniform(-8, 8), FLOOR + 1), (x + r.uniform(-10, 10), FLOOR + 5)], 1, (100, 74, 56))
    E.stairs_up(v, random.Random(seed + 1), barricade=False)
    blocked_stairs(v, r)
    dry_fountain(v, r, WIN5[0])
    pedestal(v, r, LAMP[0], FLOOR - 74)
    oil_lamp(v, LAMP[0] - 8, FLOOR - 92, 0.9)
    dead_tree(v, r, 610, FLOOR)
    dry_lavender(v, r, 300, FLOOR, 56)
    dry_lavender(v, r, 520, FLOOR, 50)
    sake_flower_pot(v, 360, FLOOR)
    sand_dune(v, r, 130, FLOOR, 110, 26)
    sand_dune(v, r, 500, FLOOR, 70, 14)
    cobweb(v, 0, WALL_TOP + 2, 70)
    cobweb(v, 344, 118, 30)
    # tas de sable qui tombe d'une fissure du plafond (le filet est animé)
    v.stroke([(468, 60), (476, 70), (470, 80)], 2, (30, 20, 26))
    sand_dune(v, r, 478, FLOOR, 30, 10)
    if not anim:
        v.stroke([(476, 86), (477, FLOOR - 8)], 1.6, "sand2")
        for x in (150, 680):
            ch(v, x, 112, 11)
    return v

JARDIN_LIGHTS = [(LAMP[0], LAMP[1], 130, (230, 150, 255), 0.9), (LAMP[0], LAMP[1] + 10, 40, (255, 220, 150), 0.6),
                 (150, 112, 70, (255, 170, 90), 0.42), (680, 112, 70, (255, 170, 90), 0.42), (40, 300, 110, (220, 170, 240), 0.45)]
MOON_APEX, MOON_TARGET = (230, 180), (300, FLOOR)

def light(im, seed=12):
    """Shader : nuit lavande, clair de lune bleuté par la fenêtre ronde, lueur magique de la lampe"""
    sc = im.size[0] / W
    ex = cone((im.size[1], im.size[0]), (MOON_APEX[0] * sc, MOON_APEX[1] * sc), (MOON_TARGET[0] * sc, MOON_TARGET[1] * sc), 60 * sc, (170, 190, 255), 0.4, blur=14 * sc)
    lights = [(x * sc, y * sc, rad * sc, c, i) for x, y, rad, c, i in JARDIN_LIGHTS]
    out = shade(im, (0.40, 0.36, 0.56), lights, floor=FLOOR * sc, ceil=WALL_TOP * sc, haze=((90, 70, 130), 160 * sc, 0.10), bloom=0.55, seed=seed, extra=ex)
    return beam(out, MOON_APEX, MOON_TARGET, 60, 0.10, col=(190, 200, 255))

# ================= Étage 5, partie 1 : le palier =================
def rug(v, r, x0, x1):
    """Tapis oriental sur le plancher (vu en plongée sur la bande du sol), franges"""
    y0, y1 = FLOOR - 2, FLOOR + 14
    v.shape([(x0 + 10, y0), (x1 - 10, y0), (x1, y1), (x0, y1)], (120, 40, 90), 2.5)
    v.fill([(x0 + 16, y0 + 2), (x1 - 16, y0 + 2), (x1 - 8, y1 - 2), (x0 + 8, y1 - 2)], "lav1", 0)
    for k in range(int((x1 - x0) / 24)):
        x = x0 + 20 + k * 24
        v.shape([(x, y0 + 8), (x + 6, y0 + 4), (x + 12, y0 + 8), (x + 6, y0 + 12)], "gold1", 1)
    for x in range(int(x0), int(x1), 5):
        v.stroke([(x, y1), (x, y1 + 4)], 1, "paper1")

def cushions(v, x):
    for k, (dx, col, w) in enumerate(((0, (120, 40, 90), 56), (40, "teal1", 50), (20, "gold1", 40))):
        cx = x + dx; base = FLOOR - (0 if k < 2 else 22)
        v.shape([(cx - w / 2, base), (cx - w / 2 - 4, base - 12), (cx - w / 2 + 2, base - 24), (cx + w / 2 - 2, base - 24), (cx + w / 2 + 4, base - 12), (cx + w / 2, base)], col, 3)
        v.stroke([(cx - w / 2 + 6, base - 12), (cx + w / 2 - 6, base - 12)], 1.4, "gold2")
        for s in (-1, 1):
            v.shape([(cx + s * (w / 2 + 2) - 2, base - 26), (cx + s * (w / 2 + 2) + 2, base - 26), (cx + s * (w / 2 + 5), base - 20), (cx + s * (w / 2 - 1), base - 20)], "gold1", 1)

def hookah(v, x):
    """Narguilé : vase bleu, tige dorée, foyer, tuyau ; la fumée est animée"""
    v.shape([(x - 18, FLOOR), (x - 24, FLOOR - 22), (x - 14, FLOOR - 40), (x + 14, FLOOR - 40), (x + 24, FLOOR - 22), (x + 18, FLOOR)], "teal1", 3)
    v.fill([(x + 4, FLOOR - 38), (x + 14, FLOOR - 38), (x + 22, FLOOR - 22), (x + 16, FLOOR - 2), (x + 4, FLOOR - 2)], "teal0", 0)
    v.ell(x - 14, FLOOR - 30, x - 6, FLOOR - 22, (180, 230, 230), 0)
    v.shape([(x - 4, FLOOR - 40), (x - 4, FLOOR - 92), (x + 4, FLOOR - 92), (x + 4, FLOOR - 40)], "gold1", 2.5)
    for yy in (FLOOR - 56, FLOOR - 72):
        v.ell(x - 8, yy - 4, x + 8, yy + 4, "gold1", 2)
    v.shape([(x - 16, FLOOR - 92), (x + 16, FLOOR - 92), (x + 12, FLOOR - 98), (x - 12, FLOOR - 98)], "gold0", 2)
    v.shape([(x - 7, FLOOR - 98), (x - 9, FLOOR - 110), (x + 9, FLOOR - 110), (x + 7, FLOOR - 98)], (150, 80, 60), 2)
    v.ell(x - 5, FLOOR - 114, x + 5, FLOOR - 108, (255, 140, 60), 1.5)
    v.curve((x + 14, FLOOR - 30), (x + 70, FLOOR - 70), (x + 60, FLOOR - 4), 3.4, "ink")
    v.curve((x + 14, FLOOR - 30), (x + 70, FLOOR - 70), (x + 60, FLOOR - 4), 1.8, (120, 40, 90))
    return (x, FLOOR - 114)

def hourglass(v, x, y):
    """Sablier sur tabouret : tout le sable est en bas (3 000 ans)"""
    v.shape([(x - 16, y - 2), (x + 16, y - 2), (x + 16, y + 4), (x - 16, y + 4)], "wood2", 2.5)
    v.shape([(x - 16, y - 54), (x + 16, y - 54), (x + 16, y - 48), (x - 16, y - 48)], "wood2", 2.5)
    for s in (-1, 1):
        v.stroke([(x + s * 13, y - 48), (x + s * 13, y - 2)], 3, "wood1")
    v.shape([(x - 10, y - 48), (x + 10, y - 48), (x + 2, y - 26), (x + 10, y - 2), (x - 10, y - 2), (x - 2, y - 26)], (220, 230, 240), 1.6)
    v.fill([(x - 9, y - 3), (x + 9, y - 3), (x + 5, y - 12), (x - 5, y - 12)], "sand1", 0)
    v.stroke([(x - 12, y + 4), (x - 14, y + 40)], 3, "wood1"); v.stroke([(x + 12, y + 4), (x + 14, y + 40)], 3, "wood1")
    cobweb(v, x - 16, y - 54, 14, flip=1)

def genie_arch(v, r, cx=690):
    """Arche en bulbe vers le jardin du génie : intérieur violet nuit, lueur de la lampe au fond"""
    pts = onion_arch(cx, FLOOR, 150, 260)
    v.shape(pts, "lav0", 5)
    inner = onion_arch(cx, FLOOR, 124, 236)
    v.fill(inner, (40, 28, 70), 0)
    v.fill([(cx - 62, FLOOR - 40), (cx + 62, FLOOR - 40), (cx + 62, FLOOR), (cx - 62, FLOOR)], (60, 44, 96), 0)
    v.overlay_ell(cx - 50, FLOOR - 120, cx + 50, FLOOR - 20, (220, 150, 255, 60))
    v.overlay_ell(cx - 26, FLOOR - 90, cx + 26, FLOOR - 40, (255, 210, 255, 70))
    v.shape([(cx - 14, FLOOR - 40), (cx - 10, FLOOR - 62), (cx + 10, FLOOR - 62), (cx + 14, FLOOR - 40)], (90, 70, 130), 2)   # socle au loin
    for k in range(14):
        x, y = cx + r.uniform(-50, 50), FLOOR - r.uniform(60, 220)
        v.ell(x - 1, y - 1, x + 1, y + 1, (255, 230, 255), 0)
    v.stroke(pts + [pts[0]], 3, "gold1")
    for k, f in enumerate((0.15, 0.85)):
        v.shape([(cx - 75 + f * 150 - 8, FLOOR), (cx - 75 + f * 150 - 8, FLOOR - 150), (cx - 75 + f * 150 + 8, FLOOR - 150), (cx - 75 + f * 150 + 8, FLOOR)], "lav1", 0) if False else None
    for s in (-1, 1):                                 # colonnes torsadées
        x = cx + s * 82
        v.shape([(x - 9, FLOOR), (x - 9, FLOOR - 160), (x + 9, FLOOR - 160), (x + 9, FLOOR)], "lav2", 3)
        for yy in range(int(FLOOR - 156), int(FLOOR - 4), 16):
            v.stroke([(x - 8, yy + 10), (x + 8, yy)], 2.4, "lav1")
        v.shape([(x - 13, FLOOR - 168), (x + 13, FLOOR - 168), (x + 13, FLOOR - 158), (x - 13, FLOOR - 158)], "gold1", 2.5)
    drape(v, r, cx - 90, cx - 40, 118, 340, tie=(cx - 72, 260))
    drape(v, r, cx + 40, cx + 90, 118, 340, tie=(cx + 72, 260))

def brass_lantern(v, x, y):
    """Lanterne orientale en laiton ajouré (fixe)"""
    v.stroke([(x, y - 30), (x, y - 14)], 2, "gold0")
    v.shape([(x - 4, y - 16), (x + 4, y - 16), (x + 12, y - 4), (x + 12, y + 14), (x, y + 24), (x - 12, y + 14), (x - 12, y - 4)], "gold1", 2.5)
    for k in range(3):
        v.ell(x - 6 + k * 6 - 1.6, y + 2, x - 6 + k * 6 + 1.6, y + 8, (255, 230, 160), 0)
    star(v, x, y - 6, 3.6, 1.6, (255, 230, 160), 0)
    v.stroke([(x, y + 24), (x, y + 32)], 2, "gold0")

def entree5(seed=101, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    v.fill([(0, 118), (W, 118), (W, 312), (0, 312)], (206, 190, 222), 0)
    for x in range(0, W, 60):                          # papier peint à motifs (étoiles et losanges délavés)
        for y in range(140, 300, 44):
            xx = x + (20 if (y // 44) % 2 else 0)
            v.shape([(xx, y - 8), (xx + 8, y), (xx, y + 8), (xx - 8, y)], (186, 166, 206), 0)
    for x in (24, 130, 300, 790):
        pillar(v, x)
    drape(v, r, 150, 290, 118, 180)
    drape(v, r, 320, 560, 118, 170)
    genie_arch(v, r)
    E.floor(v, r)
    rug(v, r, 160, 560)
    E.stairs_in(v)
    cushions(v, 210)
    smoke = hookah(v, 360)
    hourglass(v, 470, FLOOR - 40)
    sand_dune(v, r, 560, FLOOR, 60, 12)
    for x in (210, 470):
        brass_lantern(v, x, 210)
    cobweb(v, 0, WALL_TOP + 2, 50)
    if not anim:
        for x in (230, 430):
            ch(v, x, 112, 11)
    return v

ENTREE_LIGHTS = [(230, 112, 70, (255, 170, 90), 0.5), (430, 112, 70, (255, 170, 90), 0.5), (60, 400, 90, (255, 190, 120), 0.4),
                 (690, 300, 120, (220, 150, 255), 0.8), (210, 216, 50, (255, 200, 120), 0.35), (470, 216, 50, (255, 200, 120), 0.35),
                 (360, FLOOR - 112, 30, (255, 140, 60), 0.4)]

def light_entree(im, seed=13):
    sc = im.size[0] / W
    lights = [(x * sc, y * sc, rad * sc, c, i) for x, y, rad, c, i in ENTREE_LIGHTS]
    return shade(im, (0.52, 0.48, 0.62), lights, floor=FLOOR * sc, ceil=WALL_TOP * sc, haze=((120, 100, 150), 140 * sc, 0.08), bloom=0.5, seed=seed)


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    light_entree(entree5().hd()).save(out + "/etage5_entree.png")
    light(jardin().hd()).save(out + "/etage5_jardin.png")
