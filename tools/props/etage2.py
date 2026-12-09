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

def side_door(v, r, x0=0, x1=96):
    """Porte depuis le couloir (côté gauche) : chambranle, noren relevé, lumière douce du couloir"""
    top = 150
    v.fill([(x0, top), (x1, top), (x1, FLOOR), (x0, FLOOR)], (214, 170, 120), 0)
    v.fill([(x0, top), (x1, top), (x1, top + 40), (x0, top + 40)], (180, 140, 100), 0)
    v.shape([(x1, top - 10), (x1 + 14, top - 10), (x1 + 14, FLOOR), (x1, FLOOR)], "wood2", 3)
    grain_rect(v, r, x1 + 3, top, x1 + 11, FLOOR - 4, "wood1", "wood3", vertical=True, n=2)
    v.shape([(x0 - 10, top - 24), (x1 + 20, top - 24), (x1 + 20, top - 8), (x0 - 10, top - 8)], "wood2", 3)
    grain_rect(v, r, x0 - 6, top - 21, x1 + 16, top - 11, "wood1", "wood3", n=2, knot_p=1.0)
    for i in range(3):
        a = x0 + 4 + i * 30
        v.shape([(a, top - 8), (a + 28, top - 8), (a + 26, top + 40), (a + 2, top + 42)], "red1", 3)
        v.overlay([(a + 2, top + 26), (a + 26, top + 24), (a + 26, top + 40), (a + 2, top + 42)], SOOT + (120,))

def etage2(seed=31, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    shelves(v, r)
    for x in (24, 210, 610, 790):
        pillar(v, x)
    soot_marks(v, r)
    chimney(v, r)
    E.floor(v, r)
    side_door(v, r)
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



# ================= Étage 2, partie 1 : le palier / couloir d'entrée =================
def fusuma(v, r, x0, x1, y0=140, y1=FLOOR - 4, scene="pin"):
    """Portes coulissantes peintes (pin ou bambous), poignées rondes en laiton"""
    n = 2
    pw = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * pw, x0 + (i + 1) * pw
        v.shape([(a, y0), (b, y0), (b, y1), (a, y1)], (232, 214, 170), 3)
        v.fill([(a + 3, y0 + 3), (b - 3, y0 + 3), (b - 3, y1 - 3), (a + 3, y1 - 3)], (238, 222, 178), 0)
        for k in range(1, 8):
            v.stroke([(a + 4, y0 + k * (y1 - y0) / 8), (b - 4, y0 + k * (y1 - y0) / 8)], 1, (222, 202, 154))
    # peinture continue
    if scene == "pin":
        tx = x0 + (x1 - x0) * 0.3
        v.stroke([(tx, y1 - 6), (tx + 6, y1 - 80), (tx - 4, y1 - 140), (tx + 10, y0 + 20)], 8, (70, 50, 40))
        for (bx, by, L, s) in ((tx + 4, y1 - 100, 70, 1), (tx - 2, y1 - 150, 50, -1), (tx + 6, y0 + 40, 60, 1)):
            v.stroke([(bx, by), (bx + s * L * 0.5, by - 8), (bx + s * L, by - 2)], 4, (70, 50, 40))
            for k in range(4):
                cx, cy = bx + s * L * (0.3 + k * 0.22), by - 10 - (k % 2) * 4
                v.ell(cx - 16, cy - 7, cx + 16, cy + 7, (60, 110, 70), 0)
                v.ell(cx - 12, cy - 6, cx + 8, cy + 2, (90, 140, 84), 0)
        v.fill([(x0 + 3, y1 - 26), (x1 - 3, y1 - 34), (x1 - 3, y1 - 3), (x0 + 3, y1 - 3)], (150, 170, 190), 0)
    else:
        for k in range(6):
            bx = x0 + 20 + k * (x1 - x0 - 40) / 5
            v.stroke([(bx, y1 - 4), (bx + 4, y0 + 6)], 5, (100, 140, 80))
            for j in range(5):
                yy = y1 - 30 - j * 40
                v.stroke([(bx - 2, yy), (bx + 3, yy)], 2, (70, 100, 60))
                v.fill([(bx + 2, yy - 6), (bx + 26, yy - 14), (bx + 6, yy - 2)], (80, 130, 70), 0)
    # cadre laqué noir + poignées
    v.stroke([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 5, "blk1")
    v.stroke([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], 5, "blk1")
    for hx in ((x0 + x1) / 2 - 12, (x0 + x1) / 2 + 12):
        v.ell(hx - 6, (y0 + y1) / 2 - 6, hx + 6, (y0 + y1) / 2 + 6, "gold0", 2)
        v.ell(hx - 3, (y0 + y1) / 2 - 3, hx + 3, (y0 + y1) / 2 + 3, "blk1", 0)
    # traces de doigts noirs de suie
    for k in range(3):
        hx = (x0 + x1) / 2 + 14 + k * 4
        v.overlay_ell(hx - 2, (y0 + y1) / 2 + 10 + k * 3, hx + 2, (y0 + y1) / 2 + 18 + k * 3, SOOT + (120,))

def kitchen_door(v, r, x0=630, x1=770):
    """Porte de la cuisine : linteau, noren rouges fendus, intérieur orangé enfumé, fumée qui s'échappe"""
    top = 150
    v.fill([(x0, top), (x1, top), (x1, FLOOR), (x0, FLOOR)], (60, 26, 24), 0)
    v.fill([(x0 + 10, top + 60), (x1 - 10, top + 60), (x1 - 10, FLOOR), (x0 + 10, FLOOR)], (150, 60, 30), 0)
    # au fond : silhouette du foyer avec ses bouches rougeoyantes
    v.fill([(x0 + 14, FLOOR), (x0 + 20, FLOOR - 60), (x1 - 20, FLOOR - 60), (x1 - 14, FLOOR)], (90, 40, 30), 0)
    for k in range(3):
        cx = x0 + 40 + k * 30
        v.ell(cx - 10, FLOOR - 40, cx + 10, FLOOR - 6, (255, 140, 50), 0)
        v.ell(cx - 6, FLOOR - 26, cx + 6, FLOOR - 6, (255, 210, 110), 0)
    v.fill([(x0 + 40, top + 40), (x1 - 40, top + 40), (x1 - 46, FLOOR - 60), (x0 + 46, FLOOR - 60)], (70, 32, 28), 0)   # conduit
    for k in range(4):
        soot_blob(v, x0 + 30 + k * 26, top + 50 + k * 10, 24, 18, 120, 8)
    for side in (x0, x1):
        v.shape([(side - 8, top - 10), (side + 8, top - 10), (side + 8, FLOOR), (side - 8, FLOOR)], "wood2", 3)
        grain_rect(v, r, side - 5, top, side + 5, FLOOR - 4, "wood1", "wood3", vertical=True, n=2)
    v.shape([(x0 - 16, top - 24), (x1 + 16, top - 24), (x1 + 16, top - 6), (x0 - 16, top - 6)], "wood2", 3)
    grain_rect(v, r, x0 - 12, top - 21, x1 + 12, top - 9, "wood1", "wood3", n=2, knot_p=1.0)
    # noren en 3 pans, bas qui ondule, emblème
    pw = (x1 - x0) / 3
    for i in range(3):
        a, b = x0 + 2 + i * pw, x0 + (i + 1) * pw - 2
        v.shape([(a, top - 6), (b, top - 6), (b + 2, top + 64), (a + 1, top + 62)], "red1", 3)
        v.fill([(b - 10, top - 4), (b - 1, top - 4), (b + 1, top + 62), (b - 10, top + 60)], "red0", 0)
        soot = [(a + 2, top + 48), (b, top + 46), (b + 2, top + 64), (a + 1, top + 62)]
        v.overlay(soot, SOOT + (120,))
    cx, cy = (x0 + x1) / 2, top + 22
    v.ell(cx - 14, cy - 14, cx + 14, cy + 14, "paper", 2)
    v.ell(cx - 4, cy - 10, cx + 4, cy - 2, "red1", 0); v.ell(cx - 6, cy - 3, cx + 6, cy + 9, "red1", 0)
    soot_blob(v, (x0 + x1) / 2, top - 30, 90, 30, 150, 12)

def kamidana(v, x=574, y=176):
    """Petit autel shinto mural : sanctuaire miniature, offrandes, shimenawa"""
    v.shape([(x - 44, y), (x + 44, y), (x + 44, y + 8), (x - 44, y + 8)], "wood3", 3)
    for s in (-1, 1):
        v.shape([(x + s * 40 - 3, y + 8), (x + s * 40 + 3, y + 8), (x + s * 36, y + 26), (x + s * 34, y + 26)], "wood2", 2)
    v.shape([(x - 16, y), (x - 16, y - 26), (x + 16, y - 26), (x + 16, y)], (240, 222, 180), 3)
    v.fill([(x - 6, y - 2), (x + 6, y - 2), (x + 6, y - 20), (x - 6, y - 20)], (200, 170, 110), 0)
    v.shape([(x - 26, y - 24), (x, y - 40), (x + 26, y - 24)], "tile1", 3)
    v.stroke([(x - 40, y - 6), (x + 40, y - 6)], 4, "rope1")
    for k in (-24, 24):
        v.shape([(k + x - 3, y - 4), (k + x + 3, y - 4), (k + x + 3, y + 8), (k + x - 3, y + 8)], "paper", 2)
    # offrandes : sake, riz, sel, sakaki
    v.shape([(x - 36, y), (x - 34, y - 14), (x - 28, y - 14), (x - 26, y)], "paper", 2)
    v.shape([(x + 24, y), (x + 26, y - 10), (x + 36, y - 10), (x + 38, y)], "paper", 2)
    v.ell(x + 26, y - 14, x + 36, y - 8, (250, 250, 250), 0)
    v.stroke([(x - 31, y - 14), (x - 28, y - 30)], 1.6, (60, 100, 50))
    v.ell(x - 34, y - 32, x - 24, y - 24, (70, 120, 60), 0)

def entree2(seed=41, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    fusuma(v, r, 150, 300, scene="pin")
    fusuma(v, r, 340, 500, scene="bambou")
    kamidana(v)
    for x in (24, 130, 320, 520, 790):
        pillar(v, x)
    # la suie commence à s'étendre depuis la cuisine (à droite)
    for k in range(6):
        soot_blob(v, 640 + r.uniform(-60, 120), r.uniform(80, 300), r.uniform(20, 60), r.uniform(16, 40), 70 + k * 10, 12)
    soot_blob(v, 700, 40, 200, 50, 150, 18)
    E.floor(v, r)
    kitchen_door(v, r)
    E.stairs_in(v)
    # sacs de charbon livrés, parapluie, geta
    for k, (sx, sw) in enumerate(((548, 30), (580, 32))):
        v.shape([(sx - sw / 2, FLOOR), (sx - sw / 2 - 2, FLOOR - 20), (sx - 6, FLOOR - 32), (sx + 6, FLOOR - 32), (sx + sw / 2 + 2, FLOOR - 20), (sx + sw / 2, FLOOR)], "straw1", 2.5)
        v.stroke([(sx - 5, FLOOR - 31), (sx + 5, FLOOR - 31)], 2, "rope0")
        for j in range(4):
            v.ell(sx - 8 + j * 5, FLOOR - 38, sx - 2 + j * 5, FLOOR - 31, "blk1", 1.5)
    v.stroke([(140, FLOOR - 2), (126, FLOOR - 110)], 6, "ink"); v.stroke([(140, FLOOR - 2), (126, FLOOR - 110)], 3, "red1")
    v.shape([(118, FLOOR - 108), (136, FLOOR - 108), (142, FLOOR - 40), (124, FLOOR - 36)], (220, 70, 60), 3)
    for j in range(3):
        v.stroke([(126 + j * 5, FLOOR - 106), (128 + j * 5, FLOOR - 40)], 1.2, (170, 40, 40))
    for k, gx in enumerate((176, 196)):
        v.shape([(gx - 8, FLOOR + 2), (gx + 8, FLOOR + 2), (gx + 8, FLOOR - 2), (gx - 8, FLOOR - 2)], "wood3", 2)
        v.stroke([(gx - 5, FLOOR + 3), (gx - 5, FLOOR + 6)], 2.5, "wood1"); v.stroke([(gx + 5, FLOOR + 3), (gx + 5, FLOOR + 6)], 2.5, "wood1")
        v.curve((gx - 6, FLOOR - 2), (gx, FLOOR - 7), (gx + 6, FLOOR - 2), 1.6, "red1")
    # empreintes de suie qui sortent de la cuisine
    for k in range(6):
        x = 620 - k * 44; y = FLOOR + (3 if k % 2 else 7)
        v.overlay_ell(x - 5, y - 2, x + 5, y + 2, SOOT + (150 - k * 18,))
    if not anim:
        for x in (230, 420):
            ch(v, x, 112, 11)
    return v

def light_entree(im, seed=7):
    s = _arr(im)
    rgb = s[..., :3]
    Hh, Ww = rgb.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    d = np.hypot(xx - 700, (yy - 340) * 1.2)
    rgb = _screen(rgb, (255, 120, 40), 0.40 * np.exp(-(d / 170) ** 2))
    for (lx, ly) in ((230, 112), (420, 112), (60, 380)):
        d = np.hypot(xx - lx, (yy - ly) * 1.1)
        rgb = _screen(rgb, (255, 160, 80), 0.3 * np.exp(-(d / 90) ** 2))
    haze = np.clip(1 - yy / 240, 0, 1) * np.clip((xx - 400) / 400, 0, 1) * 0.18
    rgb = rgb * (1 - haze[..., None]) + np.array((0.42, 0.36, 0.42), np.float32) * haze[..., None]
    vig = np.clip(1 - (((xx - Ww / 2) / (Ww * 0.75)) ** 2 + ((yy - Hh * 0.45) / (Hh * 0.9)) ** 2), 0, 1) ** 0.35
    rgb = rgb * (0.72 + 0.28 * vig[..., None])
    rng = np.random.default_rng(seed)
    rgb += rng.uniform(-1.2, 1.2, rgb.shape).astype(np.float32) / 255
    s[..., :3] = np.clip(rgb, 0, 1)
    return _img(s)


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    light_entree(entree2().hd()).save(out + "/etage2_entree.png")
    v, fires = etage2()
    light(v.hd(), fires).save(out + "/etage2_cuisine.png")
