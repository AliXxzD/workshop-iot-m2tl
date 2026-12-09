# Étage 2 du temple : la cuisine du ramoneur - grand foyer kamado, énorme cheminée de briques noircie, suie partout.
# Arrivée par la trémie à gauche (depuis l'atelier), escalier vers l'étage 3 condamné à droite. Cartoon HD 800x480.
# Pas de personnage : le ramoneur est fait par l'équipe. contenu généré à l'aide de l'IA
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import Ink, P
import cheminee  # palette briques / suie / braises
import etage1 as E
import ambiance  # palette paille
from etage1 import W, H, FLOOR, WALL_TOP, ch, pillar
from wood import grain_seg, grain_rect, nail_heads, scratches
from lighting import _arr, _img, _screen

SOOT = (30, 22, 30)
HX0, HX1 = 300, 540          # foyer
FX0, FX1 = 360, 480          # conduit de cheminée (bas)

def soot_blob(v, cx, cy, rx, ry, a=150, blur=10):
    """Tache de suie floue (calque flouté)"""
    S = v.SS
    lay = Image.new("L", v.im.size, 0)
    ImageDraw.Draw(lay).ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=a)
    lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
    s = Image.new("RGBA", v.im.size, SOOT + (0,)); s.putalpha(lay)
    v.im.alpha_composite(s)

def chimney(v, r):
    """Conduit de briques qui monte du foyer au plafond, hotte évasée, trappe de ramonage entrouverte"""
    top = 0
    # conduit (léger fruit)
    v.shape([(FX0 - 6, 236), (FX0 + 4, top), (FX1 - 4, top), (FX1 + 6, 236)], "br2", 4)
    y = top + 2; row = 0
    while y < 232:
        f = y / 236
        a, b = FX0 + 4 - 10 * f, FX1 - 4 + 10 * f
        xx = a - (0 if row % 2 else 9)
        while xx < b:
            bx0, bx1 = max(a + 1, xx + 1), min(b - 1, xx + 17)
            if bx1 - bx0 > 3:
                v.fill([(bx0, y + 1), (bx1, y + 1), (bx1, y + 9), (bx0, y + 9)], r.choice(("br1", "br2", "br2", "br3")), 0)
                if r.random() < 0.15:
                    v.stroke([(bx0 + 2, y + 3), (bx0 + 6, y + 7)], 1, "br0")
            xx += 18
        v.stroke([(a, y + 10), (b, y + 10)], 1.6, "br0")
        row += 1; y += 11
    v.overlay([(FX1 - 34, 2), (FX1 - 4, 2), (FX1 + 6, 234), (FX1 - 30, 234)], (50, 24, 50, 110))
    v.stroke([(FX0 + 8, 10), (FX0 + 2, 230)], 2.5, "br3")
    # hotte évasée en plâtre noirci
    v.shape([(HX0 - 10, 270), (FX0 - 6, 220), (FX1 + 6, 220), (HX1 + 10, 270)], "wall0", 4)
    v.fill([(FX1 - 10, 222), (FX1 + 6, 222), (HX1 + 8, 268), (HX1 - 40, 268)], (150, 126, 116), 0)
    v.shape([(HX0 - 16, 268), (HX1 + 16, 268), (HX1 + 16, 280), (HX0 - 16, 280)], "wood1", 4)
    grain_rect(v, r, HX0 - 12, 270, HX1 + 12, 278, "wood0", "wood2", n=2, knot_p=1.0)
    # suie : conduit et hotte noircis, coulures
    soot_blob(v, (FX0 + FX1) / 2, 250, 120, 40, 200, 12)
    soot_blob(v, (FX0 + FX1) / 2, 120, 70, 140, 120, 16)
    soot_blob(v, (FX0 + FX1) / 2, 10, 90, 40, 190, 14)
    for k in range(9):
        x = r.uniform(FX0 + 6, FX1 - 6); L = r.uniform(14, 40); y0 = r.uniform(140, 200)
        v.overlay([(x - 2.5, y0), (x + 2.5, y0), (x + 1.4, y0 + L), (x - 1.4, y0 + L)], SOOT + (150,))
        v.overlay_ell(x - 2, y0 + L - 2, x + 2, y0 + L + 3, SOOT + (150,))
    # trappe de ramonage en fonte, entrouverte, suie qui s'en échappe
    tx0, tx1, ty0, ty1 = FX0 + 30, FX1 - 30, 120, 166
    v.shape([(tx0 - 4, ty0 - 4), (tx1 + 4, ty0 - 4), (tx1 + 4, ty1 + 4), (tx0 - 4, ty1 + 4)], "iron0", 3)
    v.fill([(tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)], (14, 10, 16), 0)
    v.shape([(tx1 + 4, ty0 - 2), (tx1 + 30, ty0 + 6), (tx1 + 30, ty1 + 8), (tx1 + 4, ty1 + 2)], "iron1", 3)   # porte rabattue
    for yy in (ty0 + 10, ty1 - 8):
        v.ell(tx1 + 1, yy - 3, tx1 + 7, yy + 3, "iron2", 2)
    v.stroke([(tx1 + 12, ty0 + 18), (tx1 + 24, ty0 + 22)], 2, "iron2")
    v.ell(tx1 + 18, ty0 + 26, tx1 + 26, ty0 + 34, "iron0", 2)
    for k in range(12):          # suie qui coule de la trappe
        x = r.uniform(tx0 + 2, tx1 - 2); yb = ty1 + r.uniform(4, 22)
        v.ell(x - 3, yb - 2, x + 3, yb + 3, SOOT, 0)
    v.blob((tx0 + tx1) / 2, ty1 + 6, (tx1 - tx0) / 2, 6, (40, 30, 40), 2, n=6, lumpy=0.3)

def kamado(v, r):
    """Foyer en terre et pierre à 3 feux : bouches rougeoyantes, marmites, chaudron"""
    y0 = 300
    v.shape([(HX0, FLOOR), (HX0 + 6, y0), (HX1 - 6, y0), (HX1, FLOOR)], (184, 120, 88), 4)
    v.fill([(HX1 - 60, y0 + 3), (HX1 - 8, y0 + 3), (HX1 - 3, FLOOR - 2), (HX1 - 60, FLOOR - 2)], (146, 90, 70), 0)
    v.shape([(HX0 - 4, y0 + 4), (HX0 - 4, y0 - 8), (HX1 + 4, y0 - 8), (HX1 + 4, y0 + 4)], (204, 150, 110), 4)
    v.stroke([(HX0, y0 - 5), (HX1 - 40, y0 - 5)], 2, (230, 186, 140))
    # enduit fissuré + pierres de base
    for k in range(6):
        x = r.uniform(HX0 + 12, HX1 - 20)
        v.stroke([(x, y0 + 10), (x + r.uniform(-4, 4), y0 + 22), (x + r.uniform(-6, 6), y0 + 32)], 1.4, (130, 80, 60))
    for k in range(8):
        x = HX0 + 4 + k * 30
        v.shape([(x, FLOOR), (x + 2, FLOOR - 16), (x + 28, FLOOR - 16), (x + 30, FLOOR)], r.choice(("st1", "st2")), 2.5)
    # 3 bouches de feu
    fires = []
    for k, cx in enumerate((HX0 + 44, (HX0 + HX1) / 2, HX1 - 44)):
        mw = 22 if k != 1 else 28
        top = y0 + 26
        pts = [(cx - mw, FLOOR - 16)] + [(cx + math.cos(a) * mw, top + mw - math.sin(a) * mw) for a in [j / 10 * math.pi for j in range(11)][::-1]][::-1] + [(cx + mw, FLOOR - 16)]
        arch = [(cx - mw, FLOOR - 16)] + [(cx - math.cos(a) * mw, top + mw - math.sin(a) * mw) for a in [j / 10 * math.pi for j in range(11)]] + [(cx + mw, FLOOR - 16)]
        v.shape(arch, (24, 12, 16), 3)
        inner = [(x * 0.8 + cx * 0.2, y * 0.8 + (FLOOR - 16) * 0.2) for x, y in arch]
        v.fill(inner, "ember0", 0)
        v.fill([(cx - mw * 0.6, FLOOR - 17), (cx - mw * 0.3, FLOOR - 32), (cx, FLOOR - 24), (cx + mw * 0.3, FLOOR - 36), (cx + mw * 0.6, FLOOR - 17)], "ember1", 0)
        v.fill([(cx - mw * 0.3, FLOOR - 17), (cx, FLOOR - 28), (cx + mw * 0.3, FLOOR - 17)], "ember2", 0)
        for j in range(3):                              # bûches dans le feu
            lx = cx - mw * 0.5 + j * mw * 0.45
            v.ell(lx - 5, FLOOR - 22, lx + 5, FLOOR - 15, (60, 30, 26), 1.5)
            v.ell(lx - 2.5, FLOOR - 20, lx + 2.5, FLOOR - 17, "ember1", 0)
        fires.append((cx, FLOOR - 26))
        # récipient au-dessus
        if k == 1:      # gros chaudron noir
            v.shape([(cx - 38, y0 - 6), (cx - 42, y0 - 30), (cx - 34, y0 - 48), (cx + 34, y0 - 48), (cx + 42, y0 - 30), (cx + 38, y0 - 6)], "blk1", 4)
            v.fill([(cx + 14, y0 - 46), (cx + 34, y0 - 46), (cx + 40, y0 - 30), (cx + 36, y0 - 8), (cx + 18, y0 - 8)], "blk0", 0)
            v.stroke([(cx - 30, y0 - 40), (cx - 34, y0 - 20)], 3, "blk2")
            v.shape([(cx - 44, y0 - 52), (cx + 44, y0 - 52), (cx + 44, y0 - 46), (cx - 44, y0 - 46)], "blk2", 3)
            v.shape([(cx - 30, y0 - 58), (cx + 30, y0 - 58), (cx + 28, y0 - 52), (cx - 28, y0 - 52)], "wood2", 3)   # couvercle bois
            v.shape([(cx - 6, y0 - 64), (cx + 6, y0 - 64), (cx + 6, y0 - 58), (cx - 6, y0 - 58)], "wood1", 2)
        else:           # marmite en terre / bouilloire
            v.shape([(cx - 24, y0 - 6), (cx - 28, y0 - 24), (cx - 18, y0 - 36), (cx + 18, y0 - 36), (cx + 28, y0 - 24), (cx + 24, y0 - 6)], (150, 96, 70) if k == 0 else "iron1", 3)
            v.fill([(cx + 8, y0 - 34), (cx + 18, y0 - 34), (cx + 26, y0 - 22), (cx + 22, y0 - 8), (cx + 10, y0 - 8)], (110, 66, 50) if k == 0 else "iron0", 0)
            v.shape([(cx - 14, y0 - 40), (cx + 14, y0 - 40), (cx + 12, y0 - 36), (cx - 12, y0 - 36)], (120, 76, 56) if k == 0 else "iron0", 2)
            if k == 2:
                v.stroke([(cx + 26, y0 - 22), (cx + 38, y0 - 34)], 5, "ink"); v.stroke([(cx + 26, y0 - 22), (cx + 38, y0 - 34)], 2.6, "iron1")
                v.curve((cx - 16, y0 - 36), (cx, y0 - 58), (cx + 16, y0 - 36), 3, "iron0")
    # cendres et suie au sol devant le foyer
    for k in range(10):
        x = r.uniform(HX0 - 30, HX1 + 30)
        v.blob(x, FLOOR + 3, r.uniform(6, 14), 3, (60, 50, 56), 2, n=5)
    return fires

def shelves(v, r, x0=150, x1=280):
    """Étagères : bols, pots à saumure, sacs de riz, piments et poissons séchés"""
    for yb in (168, 236):
        v.shape([(x0, yb), (x1, yb), (x1, yb + 7), (x0, yb + 7)], "wood2", 3)
        grain_rect(v, r, x0 + 2, yb + 1, x1 - 2, yb + 6, "wood1", None, n=1, knot_p=0.6)
        for x in (x0 + 8, x1 - 8):
            v.shape([(x - 3, yb + 7), (x + 3, yb + 7), (x - 8, yb + 22), (x - 12, yb + 22)], "wood1", 2)
    # étagère du haut : bols empilés, pots
    for k in range(3):
        bx = x0 + 18 + k * 14
        for j in range(3):
            v.shape([(bx - 9, 168 - j * 6), (bx - 6, 162 - j * 6), (bx + 6, 162 - j * 6), (bx + 9, 168 - j * 6)], "paper" if j % 2 else (190, 210, 230), 2)
    for k, (cx, hh, col) in enumerate(((x0 + 80, 30, (120, 70, 52)), (x0 + 108, 22, (60, 90, 120)))):
        v.shape([(cx - 11, 168), (cx - 14, 168 - hh * 0.6), (cx - 8, 168 - hh), (cx + 8, 168 - hh), (cx + 14, 168 - hh * 0.6), (cx + 11, 168)], col, 3)
        v.shape([(cx - 9, 168 - hh - 3), (cx + 9, 168 - hh - 3), (cx + 9, 168 - hh + 1), (cx - 9, 168 - hh + 1)], "paper", 2)
        v.stroke([(cx - 10, 168 - hh + 2), (cx + 10, 168 - hh + 2)], 1.6, "rope0")
    # étagère du bas : sacs de riz en paille (tawara)
    for k in range(2):
        cx = x0 + 34 + k * 56
        v.ell(cx - 26, 236 - 30, cx + 26, 236, "straw1", 3)
        for j in range(-2, 3):
            v.stroke([(cx + j * 8, 208), (cx + j * 8, 234)], 1.2, "straw0")
        for yy in (212, 228):
            v.stroke([(cx - 24, yy), (cx + 24, yy)], 2.4, "rope0")
        v.ell(cx - 26, 210, cx - 18, 232, "straw2", 2)
    # cordes à sécher sous la poutre : poissons, piments, ail
    v.stroke([(x0 - 10, 126), (x1 + 10, 130)], 2, "rope0")
    for k in range(7):
        x = x0 + k * 19; y = 128
        kind = k % 3
        if kind == 0:     # poisson séché
            v.stroke([(x, y), (x, y + 6)], 1.4, "rope0")
            v.shape([(x - 3, y + 6), (x + 3, y + 6), (x + 4, y + 26), (x, y + 32), (x - 4, y + 26)], (170, 150, 120), 2)
            v.shape([(x - 4, y + 30), (x + 4, y + 30), (x + 6, y + 36), (x - 6, y + 36)], (150, 128, 100), 1.5)
            v.ell(x - 1.6, y + 9, x + 0.6, y + 11, "ink", 0)
        elif kind == 1:   # chapelet de piments
            for j in range(4):
                v.shape([(x - 2.5, y + 4 + j * 6), (x + 2.5, y + 4 + j * 6), (x, y + 12 + j * 6)], "red1", 1.5)
        else:             # tresse d'ail
            for j in range(3):
                v.ell(x - 4, y + 4 + j * 8, x + 4, y + 12 + j * 8, (244, 236, 220), 1.5)

def water_barrel(v, r, x=600):
    v.shape([(x - 26, FLOOR), (x - 30, FLOOR - 30), (x - 26, FLOOR - 58), (x + 26, FLOOR - 58), (x + 30, FLOOR - 30), (x + 26, FLOOR)], "wood2", 3)
    for k in range(-3, 4):
        v.stroke([(x + k * 8, FLOOR - 56), (x + k * 8.6, FLOOR - 2)], 1.3, "wood1")
    v.fill([(x + 10, FLOOR - 56), (x + 26, FLOOR - 56), (x + 29, FLOOR - 30), (x + 25, FLOOR - 2), (x + 10, FLOOR - 2)], "wood1", 0)
    for yy in (FLOOR - 50, FLOOR - 10):
        v.stroke([(x - 28, yy), (x + 28, yy)], 3.5, "iron0")
    v.ell(x - 26, FLOOR - 64, x + 26, FLOOR - 52, (60, 100, 150), 3)
    v.ell(x - 20, FLOOR - 62, x + 6, FLOOR - 56, (120, 170, 210), 0)
    # louche en bambou posée
    v.stroke([(x - 8, FLOOR - 60), (x + 40, FLOOR - 92)], 4.5, "ink"); v.stroke([(x - 8, FLOOR - 60), (x + 40, FLOOR - 92)], 2.4, "rope1")
    v.shape([(x - 18, FLOOR - 64), (x - 6, FLOOR - 64), (x - 6, FLOOR - 52), (x - 18, FLOOR - 52)], "rope1", 2)

def brooms(v, x=560):
    """Balais et hérisson de ramoneur oubliés contre le mur"""
    for k, (dx, tilt) in enumerate(((0, 10), (14, 16))):
        bx = x + dx
        v.stroke([(bx, FLOOR - 4), (bx + tilt, FLOOR - 150)], 5, "ink"); v.stroke([(bx, FLOOR - 4), (bx + tilt, FLOOR - 150)], 2.8, "rope1")
        v.shape([(bx - 10, FLOOR), (bx - 6, FLOOR - 26), (bx + 6, FLOOR - 26), (bx + 12, FLOOR)], "straw1", 2.5)
        for j in range(-3, 4):
            v.stroke([(bx + j * 1.6, FLOOR - 24), (bx + j * 3, FLOOR - 1)], 1, "straw0")
        v.stroke([(bx - 7, FLOOR - 22), (bx + 7, FLOOR - 22)], 2.4, "rope0")

def firewood(v, r, x0=640, rows=4):
    for row in range(rows):
        n = 5 - row
        for i in range(n):
            cx = x0 + 12 + i * 22 + row * 11; cy = FLOOR - 10 - row * 19
            v.ell(cx - 11, cy - 10, cx + 11, cy + 10, "plank3", 2.5)
            v.ell(cx - 7, cy - 6.5, cx + 7, cy + 6.5, (226, 176, 112), 0)
            for f in (0.6, 0.3):
                v.stroke([(cx + math.cos(q / 12 * 6.28) * 9 * f, cy + math.sin(q / 12 * 6.28) * 8 * f) for q in range(13)], 1, "plank1")
            v.ell(cx + 3, cy - 2, cx + 10, cy + 8, (150, 96, 60), 0)

def sooty_window(v, x0=60, x1=140, y0=150, y1=250):
    """Petite fenêtre à barreaux, fumée qui s'échappe"""
    v.shape([(x0 - 6, y0 - 6), (x1 + 6, y0 - 6), (x1 + 6, y1 + 6), (x0 - 6, y1 + 6)], "wood1", 3)
    v.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (236, 140, 130), 0)
    v.fill([(x0, y0 + 50), (x1, y0 + 40), (x1, y1), (x0, y1)], (255, 190, 130), 0)
    v.fill([(x0, y1 - 30), (x0 + 30, y1 - 44), (x0 + 56, y1 - 34), (x1, y1 - 46), (x1, y1), (x0, y1)], "mnt", 0)
    for k in range(1, 6):
        x = x0 + (x1 - x0) * k / 6
        v.stroke([(x, y0), (x, y1)], 4, "wood0")
    soot_blob(v, (x0 + x1) / 2, y0 - 10, 60, 24, 140, 10)

def soot_marks(v, r):
    """Suie au plafond, sur les murs, empreintes noires au sol"""
    soot_blob(v, 400, 40, 380, 60, 140, 20)
    for k in range(14):
        soot_blob(v, r.uniform(0, W), r.uniform(90, 320), r.uniform(24, 70), r.uniform(16, 46), 140, 14)
    soot_blob(v, 400, 300, 440, 30, 120, 16)            # bas des murs noircis
    for k in range(8):                  # empreintes de pas vers l'escalier
        x = 170 + k * 46; y = FLOOR + (3 if k % 2 else 7)
        v.overlay_ell(x - 5, y - 2, x + 5, y + 2, SOOT + (140,))
        v.overlay_ell(x + 6, y - 1.5, x + 9, y + 1.5, SOOT + (140,))

def soot_stairs_block(v, r):
    """Escalier vers l'étage 3 condamné : sacs de suie entassés et grille de fonte"""
    x0, x1 = 692, 790
    for k in range(5):
        v.stroke([(x0 + k * 22, FLOOR - 120), (x0 + k * 22, FLOOR)], 5, "ink"); v.stroke([(x0 + k * 22, FLOOR - 120), (x0 + k * 22, FLOOR)], 2.6, "iron1")
        v.ell(x0 + k * 22 - 3, FLOOR - 128, x0 + k * 22 + 3, FLOOR - 120, "iron1", 2)
    for yy in (FLOOR - 100, FLOOR - 40):
        v.shape([(x0 - 6, yy), (x1 + 6, yy), (x1 + 6, yy + 6), (x0 - 6, yy + 6)], "iron0", 2.5)
    # cadenas
    cx, cy = (x0 + x1) / 2, FLOOR - 72
    v.curve((cx - 6, cy), (cx, cy - 16), (cx + 6, cy), 3, "iron1")
    v.shape([(cx - 9, cy), (cx + 9, cy), (cx + 9, cy + 14), (cx - 9, cy + 14)], "gold0", 2.5)
    v.ell(cx - 2, cy + 4, cx + 2, cy + 8, "ink", 0)
    # sacs de suie
    for k, (sx, sy, sw) in enumerate(((700, FLOOR, 30), (734, FLOOR, 32), (768, FLOOR, 28), (716, FLOOR - 26, 28), (752, FLOOR - 26, 28))):
        v.shape([(sx - sw / 2, sy), (sx - sw / 2 - 2, sy - 18), (sx - 6, sy - 28), (sx + 6, sy - 28), (sx + sw / 2 + 2, sy - 18), (sx + sw / 2, sy)], (70, 60, 66), 2.5)
        v.stroke([(sx - 5, sy - 27), (sx + 5, sy - 27)], 2, "rope0")
        v.fill([(sx + 2, sy - 26), (sx + sw / 2, sy - 16), (sx + sw / 2 - 2, sy - 2), (sx + 4, sy - 2)], (50, 42, 48), 0)

def etage2(seed=31, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    sooty_window(v)
    shelves(v, r)
    for x in (24, 210, 610, 790):
        pillar(v, x)
    soot_marks(v, r)
    chimney(v, r)
    E.floor(v, r)
    E.stairs_in(v)
    stairs_r = random.Random(seed + 1)
    E.stairs_up(v, stairs_r, barricade=False)
    soot_blob(v, 720, 260, 90, 140, 110, 16)          # l'escalier aussi est noirci
    soot_stairs_block(v, r)
    fires = kamado(v, r)
    water_barrel(v, r, 600)
    brooms(v, 556)
    firewood(v, r, 210)
    if not anim:
        for x in (120, 620):
            ch(v, x, 112, 11)
    return v, fires

def light(im, fires, seed=6):
    """Lueur du foyer (orange, forte) + lanternes + brume de fumée légère + coins sombres"""
    s = _arr(im)
    rgb = s[..., :3]
    Hh, Ww = rgb.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    rgb = rgb * 0.86                                         # pièce enfumée, plus sombre
    for (fx, fy) in fires:
        d = np.hypot(xx - fx, (yy - fy) * 1.2)
        rgb = _screen(rgb, (255, 120, 40), 0.42 * np.exp(-(d / 150) ** 2))
        rgb = _screen(rgb, (255, 200, 110), 0.35 * np.exp(-(d / 40) ** 2))
    for (lx, ly) in ((120, 112), (620, 112), (110, 200)):
        d = np.hypot(xx - lx, (yy - ly) * 1.1)
        rgb = _screen(rgb, (255, 160, 80), 0.28 * np.exp(-(d / 90) ** 2))
    haze = np.clip(1 - yy / 260, 0, 1) * 0.16                 # fumée qui stagne sous le plafond
    rgb = rgb * (1 - haze[..., None]) + np.array((0.42, 0.36, 0.42), np.float32) * haze[..., None]
    vig = np.clip(1 - (((xx - Ww / 2) / (Ww * 0.72)) ** 2 + ((yy - Hh * 0.5) / (Hh * 0.85)) ** 2), 0, 1) ** 0.4
    rgb = rgb * (0.66 + 0.34 * vig[..., None])
    rng = np.random.default_rng(seed)
    rgb += rng.uniform(-1.2, 1.2, rgb.shape).astype(np.float32) / 255
    s[..., :3] = np.clip(rgb, 0, 1)
    return _img(s)

if __name__ == "__main__":
    import sys
    v, fires = etage2()
    light(v.hd(), fires).save(sys.argv[1] if len(sys.argv) > 1 else "etage2.png")
