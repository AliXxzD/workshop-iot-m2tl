# Étage 4 du temple : le fermier. Partie 1 = le palier rustique (chapeaux de paille, mino, kakis qui sèchent, paniers de
# légumes, grande porte de grange entrouverte). Partie 2 = l'étable : enclos à moutons, stalle à vaches avec râtelier,
# tabouret et seau de traite, bidons de lait, grenier à foin, fenêtre sur les rizières au couchant, escalier vers
# l'étage 5 condamné par des bottes de foin. Les animaux (moutons, vaches) et le fermier sont des sprites de l'équipe.
# Cartoon HD 800x480. contenu généré à l'aide de l'IA
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import Ink, P
import cheminee, ambiance
import etage1 as E
from etage1 import W, H, FLOOR, WALL_TOP, ch, pillar
from wood import grain_seg, grain_rect, nail_heads, scratches
from shade import shade, cone
from etage3 import beam

P.update(
    hay0=(150, 104, 40), hay1=(204, 156, 62), hay2=(236, 196, 96), hay3=(252, 230, 150),
    mud0=(96, 66, 44), mud1=(130, 92, 60),
    leaf0=(60, 110, 60), leaf1=(96, 150, 70), leaf2=(150, 196, 96),
    pers=(236, 120, 40), pers0=(190, 80, 30),
)
WINDOW = (120, 282, 142, 262)
LOFT_Y = 150
BELL = (432, LOFT_Y + 6)

# ---------- foin / paille ----------
def hay_tufts(v, r, x0, x1, y, n=40, h=8, cols=("hay1", "hay2", "hay0")):
    """Brins de paille épars"""
    for _ in range(n):
        x = r.uniform(x0, x1); a = r.uniform(-0.9, 0.9); L = r.uniform(4, h)
        yy = y + r.uniform(-2, 3)
        v.stroke([(x, yy), (x + math.sin(a) * L, yy - math.cos(a) * L * 0.5)], 1.3, r.choice(cols))

def hay_pile(v, r, cx, base, w, h):
    """Tas de foin bombé, contour bosselé et brins qui dépassent"""
    v.blob(cx, base - h / 2, w / 2, h / 2, "hay1", 3, n=11, lumpy=0.18)
    v.fill([(cx - w * 0.45, base - 2), (cx + w * 0.45, base - 2), (cx + w * 0.4, base - h * 0.35), (cx - w * 0.4, base - h * 0.35)], "hay1", 0)
    v.blob(cx + w * 0.15, base - h * 0.45, w * 0.3, h * 0.3, "hay0", 0, n=7, lumpy=0.2)
    v.blob(cx - w * 0.15, base - h * 0.65, w * 0.25, h * 0.2, "hay2", 0, n=7, lumpy=0.2)
    for _ in range(int(w / 3)):
        a = r.uniform(-math.pi, 0); rr = r.uniform(0.85, 1.05)
        x, y = cx + math.cos(a) * w / 2 * rr, base - h / 2 + math.sin(a) * h / 2 * rr
        v.stroke([(x, y), (x + math.cos(a) * r.uniform(3, 9), y + math.sin(a) * r.uniform(3, 9))], 1.3, r.choice(("hay0", "hay2", "hay3")))

def bale(v, r, x0, y0, w, h):
    """Botte de foin rectangulaire ficelée"""
    v.shape([(x0, y0 + h), (x0, y0 + 2), (x0 + 2, y0), (x0 + w - 2, y0), (x0 + w, y0 + 2), (x0 + w, y0 + h)], "hay1", 3)
    v.fill([(x0 + w * 0.7, y0 + 2), (x0 + w - 2, y0 + 2), (x0 + w - 2, y0 + h - 2), (x0 + w * 0.7, y0 + h - 2)], "hay0", 0)
    v.fill([(x0 + 3, y0 + 2), (x0 + w - 3, y0 + 2), (x0 + w - 3, y0 + 6), (x0 + 3, y0 + 6)], "hay2", 0)
    for k in range(int(w / 5)):
        x = x0 + 3 + k * 5 + r.uniform(-1, 1)
        v.stroke([(x, y0 + 8), (x + r.uniform(-2, 2), y0 + h - 3)], 1, r.choice(("hay0", "hay2")))
    for f in (0.3, 0.7):
        v.stroke([(x0 + w * f, y0 - 1), (x0 + w * f, y0 + h + 1)], 2.4, "rope0")
    for _ in range(6):
        x = r.uniform(x0, x0 + w)
        v.stroke([(x, y0 + 1), (x + r.uniform(-4, 4), y0 - r.uniform(3, 7))], 1.2, "hay2")

def straw_floor(v, r):
    """Paille éparse sur tout le plancher + petits tas"""
    hay_tufts(v, r, 0, W, FLOOR + 2, n=180, h=10)
    hay_tufts(v, r, 0, W, FLOOR + 10, n=90, h=7)

# ---------- l'étable ----------
def farm_window(v, r, rect=WINDOW):
    """Fenêtre à barreaux de bambou : rizières en terrasses au couchant, maisons au toit de chaume, montagnes"""
    x0, x1, y0, y1 = rect
    v.shape([(x0 - 8, y0 - 8), (x1 + 8, y0 - 8), (x1 + 8, y1 + 8), (x0 - 8, y1 + 8)], "wood2", 4)
    grain_rect(v, r, x0 - 5, y0 - 6, x1 + 5, y0 - 2, "wood1", None, n=1, knot_p=0.6)
    v.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (248, 176, 120), 0)
    v.fill([(x0, y0), (x1, y0), (x1, y0 + 30), (x0, y0 + 36)], (226, 130, 140), 0)
    v.ell(x1 - 60, y0 + 40, x1 - 26, y0 + 74, (255, 226, 150), 0)
    v.fill([(x0, y0 + 74), (x0 + 40, y0 + 52), (x0 + 70, y0 + 64), (x0 + 110, y0 + 44), (x1, y0 + 70), (x1, y1), (x0, y1)], (150, 104, 150), 0)
    v.fill([(x0, y0 + 84), (x0 + 60, y0 + 74), (x1, y0 + 86), (x1, y1), (x0, y1)], (120, 92, 130), 0)
    # terrasses : bandes vertes en escalier, eau qui reflète le ciel
    for k in range(6):
        yy = y0 + 90 + k * 13
        col = ((112, 150, 86), (130, 168, 90), (96, 136, 76))[k % 3]
        v.fill([(x0, yy + 2), (x0 + 30 + k * 4, yy - 3), (x1 - 40 + k * 3, yy + 1), (x1, yy - 2), (x1, y1), (x0, y1)], col, 0)
        v.stroke([(x0, yy + 2), (x0 + 30 + k * 4, yy - 3), (x1 - 40 + k * 3, yy + 1), (x1, yy - 2)], 1.4, (70, 100, 60))
        if k % 2 == 0:
            v.fill([(x0 + 16 + k * 6, yy + 2), (x0 + 70 + k * 3, yy), (x0 + 66 + k * 3, yy + 5), (x0 + 20 + k * 6, yy + 6)], (250, 196, 160), 0)
    for (hx, hy) in ((x0 + 40, y0 + 92), (x1 - 46, y0 + 100)):   # fermes au toit de chaume
        v.fill([(hx - 10, hy + 8), (hx - 10, hy), (hx + 10, hy), (hx + 10, hy + 8)], (200, 170, 140), 0)
        v.fill([(hx - 14, hy + 1), (hx, hy - 10), (hx + 14, hy + 1)], (130, 90, 60), 0)
        v.fill([(hx - 3, hy + 2), (hx + 3, hy + 2), (hx + 3, hy + 8), (hx - 3, hy + 8)], (255, 200, 110), 0)
    # barreaux de bambou + volet relevé
    for k in range(1, 5):
        x = x0 + (x1 - x0) * k / 5
        v.stroke([(x, y0), (x, y1)], 5, "ink"); v.stroke([(x, y0), (x, y1)], 3, (150, 170, 90))
        for yy in (y0 + 30, y0 + 80):
            v.stroke([(x - 2.5, yy), (x + 2.5, yy)], 1.4, (90, 110, 60))
    v.shape([(x0 - 14, y0 - 10), (x1 + 14, y0 - 10), (x1 + 20, y0 - 34), (x0 - 20, y0 - 34)], "wood3", 3)
    for k in range(9):
        x = x0 - 16 + k * (x1 - x0 + 32) / 8
        v.stroke([(x, y0 - 32), (x + (x - (x0 + x1) / 2) * 0.03, y0 - 12)], 1.4, "wood1")
    v.shape([(x0 - 14, y1 + 8), (x1 + 14, y1 + 8), (x1 + 14, y1 + 16), (x0 - 14, y1 + 16)], "wood2", 3)
    # pot d'herbes sur l'appui
    v.shape([(x1 - 40, y1 + 8), (x1 - 42, y1 - 8), (x1 - 20, y1 - 8), (x1 - 22, y1 + 8)], (180, 100, 70), 2)
    for k in range(5):
        v.curve((x1 - 31, y1 - 8), (x1 - 40 + k * 4, y1 - 20), (x1 - 44 + k * 6, y1 - 26 + (k % 2) * 4), 1.6, "leaf1")

def loft(v, r):
    """Grenier à foin sur une poutre au-dessus de la stalle : plancher, foin qui déborde, échelle"""
    x0, x1 = 314, 560
    v.shape([(x0, LOFT_Y - 4), (x1, LOFT_Y - 4), (x1, LOFT_Y + 8), (x0, LOFT_Y + 8)], "wood2", 3)
    grain_rect(v, r, x0 + 3, LOFT_Y - 2, x1 - 3, LOFT_Y + 6, "wood1", "wood3", n=2, knot_p=1.0)
    for x in (x0 + 20, x1 - 20):
        v.shape([(x - 8, LOFT_Y + 8), (x + 8, LOFT_Y + 8), (x + 8, LOFT_Y + 14), (x - 8, LOFT_Y + 14)], "wood1", 2)
    hay_pile(v, r, 380, LOFT_Y - 3, 120, 40)
    hay_pile(v, r, 486, LOFT_Y - 3, 140, 46)
    for k in range(14):                                  # brins qui pendent du bord
        x = r.uniform(x0 + 6, x1 - 6)
        v.stroke([(x, LOFT_Y + 6), (x + r.uniform(-3, 3), LOFT_Y + r.uniform(12, 24))], 1.3, r.choice(("hay1", "hay2")))
    # échelle
    a, b = (548, FLOOR), (566, LOFT_Y - 30)
    for dx in (0, 26):
        v.stroke([(a[0] + dx, a[1]), (b[0] + dx, b[1])], 6, "ink"); v.stroke([(a[0] + dx, a[1]), (b[0] + dx, b[1])], 3.6, "wood3")
    for k in range(1, 11):
        t = k / 11
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        v.stroke([(x, y), (x + 26, y)], 5, "ink"); v.stroke([(x, y), (x + 26, y)], 3, "wood3")
    # cloche de vache accrochée à la poutre (animée : dessinée seulement en statique)
    return (x0, x1)

def cowbell(v, x, y, s=1.0):
    v.stroke([(x, y), (x, y + 10 * s)], 2.4, "rope0")
    v.shape([(x - 7 * s, y + 10 * s), (x + 7 * s, y + 10 * s), (x + 11 * s, y + 30 * s), (x - 11 * s, y + 30 * s)], "gold0", 2.5)
    v.fill([(x + 2 * s, y + 12 * s), (x + 7 * s, y + 12 * s), (x + 10 * s, y + 28 * s), (x + 4 * s, y + 28 * s)], (140, 90, 24), 0)
    v.stroke([(x - 4 * s, y + 14 * s), (x - 6 * s, y + 26 * s)], 1.6, "gold2")
    v.ell(x - 3 * s, y + 28 * s, x + 3 * s, y + 34 * s, "iron0", 1.5)

def cow_stall(v, r, x0=318, x1=540):
    """Stalle à vaches : cloison en planches, râtelier à foin au mur, auge, chaîne, plaque pictogramme"""
    top = 196
    v.shape([(x0, FLOOR), (x0, top), (x1, top), (x1, FLOOR)], "plank2", 3)
    for x in range(x0 + 4, x1, 22):
        grain_rect(v, r, x, top + 4, x + 20, FLOOR - 2, "plank1", None, vertical=True, n=2, knot_p=0.3)
        v.stroke([(x + 21, top + 2), (x + 21, FLOOR)], 1.8, "plank0")
    v.overlay([(x0, top), (x1, top), (x1, top + 30), (x0, top + 50)], (40, 24, 20, 50))
    for x in (x0, (x0 + x1) / 2, x1):
        v.shape([(x - 7, top - 10), (x + 7, top - 10), (x + 7, FLOOR), (x - 7, FLOOR)], "wood2", 3)
        grain_rect(v, r, x - 4, top - 6, x + 4, FLOOR - 4, "wood1", "wood3", vertical=True, n=2)
        v.ell(x - 4, top - 16, x + 4, top - 8, "wood3", 2)
    # râtelier (barreaux en V) plein de foin, dans chaque moitié
    for cx in ((x0 * 3 + x1) / 4, (x0 + x1 * 3) / 4):
        rx0, rx1, ry = cx - 40, cx + 40, top + 18
        hay_pile(v, r, cx, ry + 30, 76, 36)
        v.stroke([(rx0, ry), (rx1, ry)], 5, "ink"); v.stroke([(rx0, ry), (rx1, ry)], 3, "wood3")
        v.stroke([(rx0 + 8, ry + 36), (rx1 - 8, ry + 36)], 5, "ink"); v.stroke([(rx0 + 8, ry + 36), (rx1 - 8, ry + 36)], 3, "wood3")
        for k in range(7):
            x = rx0 + 4 + k * 12
            v.stroke([(x, ry), (x * 0.85 + cx * 0.15, ry + 36)], 3, "wood1")
        # auge sous le râtelier
        v.shape([(cx - 38, FLOOR), (cx - 42, FLOOR - 26), (cx + 42, FLOOR - 26), (cx + 38, FLOOR)], "wood3", 3)
        v.fill([(cx + 14, FLOOR - 24), (cx + 40, FLOOR - 24), (cx + 37, FLOOR - 2), (cx + 14, FLOOR - 2)], "wood2", 0)
        grain_rect(v, r, cx - 36, FLOOR - 22, cx + 12, FLOOR - 4, "wood2", None, n=2, knot_p=0.6)
        hay_tufts(v, r, cx - 38, cx + 38, FLOOR - 27, n=18, h=8)
        # anneau et chaîne
        v.ell(cx - 5, top + 66, cx + 5, top + 76, "iron1", 2)
        for k in range(5):
            v.ell(cx - 3 + k * 2, top + 76 + k * 6, cx + 3 + k * 2, top + 82 + k * 6, "iron1", 1.5)
    # plaque en bois avec pictogramme de vache (sans texte)
    px, py = (x0 + x1) / 2, top - 34
    v.shape([(px - 24, py - 14), (px + 24, py - 14), (px + 24, py + 14), (px - 24, py + 14)], "wood3", 3)
    v.ell(px - 14, py - 6, px + 10, py + 8, "paper", 2)
    v.ell(px + 6, py - 8, px + 18, py + 2, "paper", 2)
    v.ell(px - 8, py - 3, px - 2, py + 3, "blk1", 0); v.ell(px + 2, py + 1, px + 8, py + 6, "blk1", 0)
    v.stroke([(px + 8, py - 8), (px + 6, py - 13)], 1.6, "ink"); v.stroke([(px + 16, py - 8), (px + 18, py - 13)], 1.6, "ink")

def milking(v, r, x=446):
    """Tabouret à 3 pieds et seau de traite, bidons de lait"""
    sx = x - 36
    v.shape([(sx - 18, FLOOR - 34), (sx + 18, FLOOR - 34), (sx + 18, FLOOR - 27), (sx - 18, FLOOR - 27)], "wood3", 3)
    for dx in (-12, 0, 12):
        v.stroke([(sx + dx * 0.7, FLOOR - 27), (sx + dx, FLOOR)], 3.4, "wood1")
    bx = x + 14
    v.shape([(bx - 18, FLOOR), (bx - 21, FLOOR - 34), (bx + 21, FLOOR - 34), (bx + 18, FLOOR)], "iron2", 3)
    v.fill([(bx + 6, FLOOR - 32), (bx + 19, FLOOR - 32), (bx + 16, FLOOR - 2), (bx + 6, FLOOR - 2)], "iron1", 0)
    for yy in (FLOOR - 28, FLOOR - 6):
        v.stroke([(bx - 20, yy), (bx + 20, yy)], 2, "iron0")
    v.ell(bx - 19, FLOOR - 38, bx + 19, FLOOR - 30, (250, 250, 244), 2.5)
    v.curve((bx - 20, FLOOR - 34), (bx, FLOOR - 62), (bx + 20, FLOOR - 34), 2, "iron0")

def milk_cans(v, x=600):
    for k, dx in enumerate((0, 30)):
        cx = x + dx; hh = 56 - k * 6
        v.shape([(cx - 13, FLOOR), (cx - 13, FLOOR - hh * 0.6), (cx - 7, FLOOR - hh * 0.8), (cx - 7, FLOOR - hh), (cx + 7, FLOOR - hh), (cx + 7, FLOOR - hh * 0.8), (cx + 13, FLOOR - hh * 0.6), (cx + 13, FLOOR)], "iron2", 3)
        v.fill([(cx + 4, FLOOR - hh + 2), (cx + 6, FLOOR - hh + 2), (cx + 11, FLOOR - hh * 0.6), (cx + 11, FLOOR - 2), (cx + 4, FLOOR - 2)], "iron1", 0)
        v.shape([(cx - 9, FLOOR - hh - 6), (cx + 9, FLOOR - hh - 6), (cx + 9, FLOOR - hh), (cx - 9, FLOOR - hh)], "iron1", 2)
        v.stroke([(cx - 13, FLOOR - 14), (cx + 13, FLOOR - 14)], 2, "iron0")
        v.stroke([(cx - 8, FLOOR - hh * 0.6), (cx - 8, FLOOR - 18)], 2, (230, 236, 244))

def tools_lean(v, x=578):
    """Fourche et râteau appuyés"""
    for k, (bx, tilt, kind) in enumerate(((x, 18, "fork"), (x + 16, 8, "rake"))):
        top = (bx + tilt, FLOOR - 170)
        v.stroke([(bx, FLOOR - 2), top], 5, "ink"); v.stroke([(bx, FLOOR - 2), top], 2.8, "rope1")
        if kind == "fork":
            v.stroke([(top[0] - 10, top[1] + 2), (top[0] + 10, top[1] - 2)], 3, "iron1")
            for dx in (-9, -3, 3, 9):
                v.stroke([(top[0] + dx, top[1] + 1 - dx * 0.2), (top[0] + dx + 1, top[1] - 26 - dx * 0.2)], 2.2, "iron1")
        else:
            v.shape([(top[0] - 16, top[1]), (top[0] + 16, top[1] - 4), (top[0] + 16, top[1] + 2), (top[0] - 16, top[1] + 6)], "wood2", 2)
            for k2 in range(6):
                xx = top[0] - 14 + k2 * 5.6
                v.stroke([(xx, top[1] + 4 - k2 * 0.6), (xx, top[1] + 12 - k2 * 0.6)], 1.8, "wood1")

def sheep_pen(v, r, x0=96, x1=290):
    """Enclos à moutons : barrière basse, litière de paille, abreuvoir, touffes de laine accrochées, cloche"""
    hb = FLOOR - 56
    hay_pile(v, r, (x0 + x1) / 2 - 30, FLOOR + 2, 120, 22)
    hay_pile(v, r, x1 - 40, FLOOR + 2, 70, 16)
    # abreuvoir en pierre
    v.shape([(x0 + 20, FLOOR), (x0 + 18, FLOOR - 20), (x0 + 70, FLOOR - 20), (x0 + 68, FLOOR)], "st2", 3)
    v.fill([(x0 + 24, FLOOR - 19), (x0 + 66, FLOOR - 19), (x0 + 64, FLOOR - 14), (x0 + 26, FLOOR - 14)], (100, 150, 190), 0)
    # barrière
    posts = [x0 + k * (x1 - x0) / 4 for k in range(5)]
    for yy in (hb + 10, hb + 32):
        v.shape([(x0 - 4, yy), (x1 + 4, yy - 2), (x1 + 4, yy + 7), (x0 - 4, yy + 9)], "wood3", 2.5)
        grain_rect(v, r, x0, yy + 1, x1, yy + 6, "wood2", None, n=1, knot_p=0.4)
    for k, x in enumerate(posts):
        v.shape([(x - 6, FLOOR), (x - 6, hb + 2), (x, hb - 4), (x + 6, hb + 2), (x + 6, FLOOR)], "wood2", 3)
        grain_rect(v, r, x - 3, hb + 4, x + 3, FLOOR - 3, "wood1", None, vertical=True, n=1, knot_p=0.4)
    v.stroke([(x0, hb + 12), (x0 + (x1 - x0) / 4, hb + 40)], 6, "ink"); v.stroke([(x0, hb + 12), (x0 + (x1 - x0) / 4, hb + 40)], 3.6, "wood3")   # écharpe
    for (wx, wy) in ((x0 + 60, hb + 14), (x0 + 128, hb + 36), (x1 - 20, hb + 12)):   # laine
        v.blob(wx, wy, 7, 5, (246, 240, 228), 2, n=6, lumpy=0.4)
    cowbell(v, posts[2], hb - 2, 0.6)
    # pictogramme mouton sur une petite planche
    px, py = posts[1], hb - 26
    v.shape([(px - 20, py - 12), (px + 20, py - 12), (px + 20, py + 12), (px - 20, py + 12)], "wood3", 3)
    v.stroke([(px, py + 12), (px, hb - 4)], 3, "wood1")
    for k in range(5):
        v.ell(px - 13 + k * 5, py - 7 + (k % 2) * 3, px - 5 + k * 5, py + 1 + (k % 2) * 3, "paper", 1.5)
    v.ell(px + 8, py - 4, px + 16, py + 4, "blk1", 1.5)

def barn_door_left(v, r, x0=0, x1=92):
    """Arrivée depuis le palier : porte coulissante de grange repoussée, lumière chaude"""
    top = 150
    v.fill([(x0, top), (x1, top), (x1, FLOOR), (x0, FLOOR)], (230, 186, 120), 0)
    v.fill([(x0, top), (x1, top), (x1, top + 40), (x0, top + 40)], (200, 156, 100), 0)
    v.shape([(x0 - 6, top - 24), (x1 + 24, top - 24), (x1 + 24, top - 14), (x0 - 6, top - 14)], "iron0", 2.5)   # rail
    v.shape([(x0 - 40, top - 14), (x0 + 26, top - 14), (x0 + 26, FLOOR), (x0 - 40, FLOOR)], "plank2", 3)
    grain_rect(v, r, x0 - 36, top - 10, x0 + 22, FLOOR - 4, "plank1", None, vertical=True, n=3, knot_p=0.4)
    v.stroke([(x0 + 22, top - 10), (x0 - 36, FLOOR - 6)], 6, "ink"); v.stroke([(x0 + 22, top - 10), (x0 - 36, FLOOR - 6)], 3.6, "plank3")
    v.shape([(x1, top - 14), (x1 + 14, top - 14), (x1 + 14, FLOOR), (x1, FLOOR)], "wood2", 3)
    hay_tufts(v, r, x0, x1, FLOOR - 1, n=20, h=8)

def bales_block(v, r):
    """Escalier vers l'étage 5 condamné : mur de bottes de foin, fourche plantée, corde"""
    rows = [(650, FLOOR - 34, 4), (664, FLOOR - 68, 4), (678, FLOOR - 102, 3), (700, FLOOR - 136, 2)]
    for (x0, y0, n) in rows:
        for k in range(n):
            bale(v, r, x0 + k * 38, y0, 38, 34)
    v.stroke([(760, FLOOR - 100), (780, FLOOR - 196)], 5, "ink"); v.stroke([(760, FLOOR - 100), (780, FLOOR - 196)], 2.8, "rope1")
    top = (780, FLOOR - 196)
    v.stroke([(top[0] - 10, top[1] + 2), (top[0] + 10, top[1] - 2)], 3, "iron1")
    for dx in (-9, -3, 3, 9):
        v.stroke([(top[0] + dx, top[1]), (top[0] + dx + 1, top[1] - 24)], 2.2, "iron1")
    v.curve((640, FLOOR - 120), (720, FLOOR - 150), (796, FLOOR - 128), 3, "rope0")
    v.curve((640, FLOOR - 60), (720, FLOOR - 80), (796, FLOOR - 66), 3, "rope0")

def grain_sacks(v, x=270):
    for k, (sx, sw) in enumerate(((x, 30), (x + 26, 28))):
        v.shape([(sx - sw / 2, FLOOR), (sx - sw / 2 - 2, FLOOR - 22), (sx - 6, FLOOR - 36), (sx + 6, FLOOR - 36), (sx + sw / 2 + 2, FLOOR - 22), (sx + sw / 2, FLOOR)], "straw1", 2.5)
        v.stroke([(sx - 5, FLOOR - 34), (sx + 5, FLOOR - 34)], 2, "rope0")
        v.fill([(sx + 3, FLOOR - 32), (sx + sw / 2, FLOOR - 20), (sx + sw / 2 - 1, FLOOR - 2), (sx + 4, FLOOR - 2)], "straw0", 0)

def etable(seed=71, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    # murs en planches de grange au-dessus du soubassement
    for x in range(0, W, 30):
        v.fill([(x, 118), (x + 29, 118), (x + 29, 312), (x, 312)], ((214, 176, 130), (204, 164, 120))[(x // 30) % 2], 0)
        v.stroke([(x, 118), (x, 312)], 1.4, (150, 110, 80))
    farm_window(v, r)
    for x in (24, 300, 790):
        pillar(v, x)
    # mino (cape de paille) et chapeau accrochés
    E.floor(v, r)
    straw_floor(v, r)
    barn_door_left(v, r)
    E.stairs_up(v, random.Random(seed + 1), barricade=False)
    bales_block(v, r)
    cow_stall(v, r)
    loft(v, r)
    sheep_pen(v, r)
    milking(v, r)
    milk_cans(v, 596)
    tools_lean(v, 560)
    if not anim:
        cowbell(v, *BELL)
        for x in (200, 700):
            ch(v, x, 112, 11)
    return v

ETABLE_LIGHTS = [(200, 112, 70, (255, 170, 90), 0.45), (700, 112, 70, (255, 170, 90), 0.45), (40, 300, 110, (255, 210, 150), 0.5),
                 (201, 200, 110, (255, 190, 130), 0.55), (400, 360, 140, (255, 196, 120), 0.25)]
SUN_APEX, SUN_TARGET = (220, 220), (330, FLOOR)

def light(im, seed=10):
    """Shader : grange chaude au couchant, rayon de soleil oblique qui entre par la fenêtre"""
    sc = im.size[0] / W
    ex = cone((im.size[1], im.size[0]), (SUN_APEX[0] * sc, SUN_APEX[1] * sc), (SUN_TARGET[0] * sc, SUN_TARGET[1] * sc), 70 * sc, (255, 200, 130), 0.5, blur=14 * sc)
    lights = [(x * sc, y * sc, rad * sc, c, i) for x, y, rad, c, i in ETABLE_LIGHTS]
    out = shade(im, (0.56, 0.48, 0.46), lights, floor=FLOOR * sc, ceil=WALL_TOP * sc, haze=((150, 120, 90), 160 * sc, 0.10), bloom=0.5, seed=seed, extra=ex)
    return beam(out, SUN_APEX, SUN_TARGET, 70, 0.14, col=(255, 214, 150))

# ================= Étage 4, partie 1 : le palier =================
def straw_hats(v, x0=150):
    """Patères : deux chapeaux de paille coniques et un mino (cape de paille)"""
    v.shape([(x0 - 10, 146), (x0 + 160, 146), (x0 + 160, 154), (x0 - 10, 154)], "wood2", 3)
    for k in range(4):
        v.stroke([(x0 + 10 + k * 44, 154), (x0 + 14 + k * 44, 164)], 3, "wood1")
    for cx in (x0 + 14, x0 + 58):
        v.shape([(cx - 30, 192), (cx, 160), (cx + 30, 192)], "straw1", 3)
        for k in range(-3, 4):
            v.stroke([(cx, 162), (cx + k * 9, 191)], 1, "straw0")
        v.curve((cx - 30, 192), (cx, 197), (cx + 30, 192), 2, "straw0")
        v.curve((cx - 12, 192), (cx, 226), (cx + 12, 192), 1.4, "red1")
    # mino
    mx = x0 + 120
    v.shape([(mx - 12, 162), (mx + 12, 162), (mx + 38, 278), (mx + 20, 272), (mx, 284), (mx - 20, 272), (mx - 38, 278)], "straw1", 3)
    for k in range(4):
        yy = 180 + k * 24
        hw0, hw1 = 12 + 26 * (yy - 162) / 116 - 3, 12 + 26 * (yy + 22 - 162) / 116 - 4
        for j in range(-5, 6):
            v.stroke([(mx + j / 5 * hw0, yy), (mx + j / 5 * hw1, yy + 22)], 1.1, ("straw0", "straw2")[j % 2])
    v.stroke([(mx - 14, 166), (mx + 14, 166)], 3, "rope0")

def persimmons(v, r, x0=300, x1=540):
    """Kakis qui sèchent (hoshigaki) suspendus en chapelets sous la poutre"""
    for k in range(6):
        x = x0 + k * (x1 - x0) / 5
        n = 5 + (k % 2)
        v.stroke([(x, 118), (x, 128 + n * 15)], 1.4, "rope0")
        for j in range(n):
            y = 132 + j * 15
            v.ell(x - 7, y - 6, x + 7, y + 7, "pers", 2)
            v.ell(x + 1, y - 4, x + 6, y + 5, "pers0", 0)
            v.ell(x - 4, y - 4, x - 1, y - 1, (255, 200, 120), 0)
            v.shape([(x - 3, y - 7), (x + 3, y - 7), (x, y - 4)], "leaf0", 1)

def veg_bench(v, r, x=420):
    """Banc avec paniers : daikon, choux, œufs"""
    v.shape([(x - 80, FLOOR - 40), (x + 80, FLOOR - 40), (x + 80, FLOOR - 32), (x - 80, FLOOR - 32)], "wood3", 3)
    grain_rect(v, r, x - 76, FLOOR - 39, x + 76, FLOOR - 33, "wood2", None, n=1, knot_p=0.6)
    for dx in (-70, 70):
        v.stroke([(x + dx, FLOOR - 32), (x + dx, FLOOR)], 5, "ink"); v.stroke([(x + dx, FLOOR - 32), (x + dx, FLOOR)], 3, "wood2")
    def basket(cx, by, w=46, h=22):
        v.shape([(cx - w / 2, by - h), (cx + w / 2, by - h), (cx + w / 2 - 5, by), (cx - w / 2 + 5, by)], "straw1", 2.5)
        for k in range(1, 4):
            v.stroke([(cx - w / 2 + 3, by - h + k * h / 4), (cx + w / 2 - 3, by - h + k * h / 4)], 1, "straw0")
        v.curve((cx - w / 2 + 4, by - h), (cx, by - h - 22), (cx + w / 2 - 4, by - h), 2.4, "straw0")
    bx = x - 48                       # daikon
    for k in range(3):
        a = -0.4 + k * 0.35
        v.shape([(bx - 4 + k * 8, FLOOR - 62), (bx + 4 + k * 8, FLOOR - 62), (bx + 2 + k * 8 + math.sin(a) * 40, FLOOR - 60 - 4), (bx + k * 8 + math.sin(a) * 44, FLOOR - 62)], "paper", 2)
        v.blob(bx + k * 8 - 4, FLOOR - 70, 8, 6, "leaf1", 2, n=5, lumpy=0.4)
    basket(bx + 8, FLOOR - 40)
    cx = x + 8                        # choux
    for k in range(3):
        v.ell(cx - 14 + k * 12, FLOOR - 66 + (k % 2) * 4, cx + 2 + k * 12, FLOOR - 50 + (k % 2) * 4, "leaf2", 2)
        v.curve((cx - 10 + k * 12, FLOOR - 58), (cx - 6 + k * 12, FLOOR - 64), (cx - 2 + k * 12, FLOOR - 58), 1.2, "leaf0")
    basket(cx, FLOOR - 40)
    ex = x + 58                       # œufs
    for k in range(5):
        v.ell(ex - 15 + k * 6, FLOOR - 56 - (k % 2) * 4, ex - 7 + k * 6, FLOOR - 46 - (k % 2) * 4, (248, 236, 214), 1.6)
    basket(ex, FLOOR - 40, 40, 18)
    # citrouille sous le banc
    v.ell(x - 22, FLOOR - 26, x + 18, FLOOR, (230, 130, 50), 2.5)
    for k in (-10, 0, 10):
        v.curve((x - 2 + k, FLOOR - 25), (x - 2 + k * 1.6, FLOOR - 13), (x - 2 + k, FLOOR - 1), 1.4, (180, 90, 30))
    v.stroke([(x - 2, FLOOR - 26), (x + 2, FLOOR - 34)], 3, "leaf0")

def barn_door(v, r, x0=604, x1=768):
    """Grande porte de grange entrouverte : vantail en planches à croix de saint André, foin doré à l'intérieur"""
    top = 138
    v.fill([(x0, top), (x1, top), (x1, FLOOR), (x0, FLOOR)], (120, 76, 40), 0)
    v.fill([(x0, FLOOR - 70), (x1, FLOOR - 86), (x1, FLOOR), (x0, FLOOR)], (220, 160, 70), 0)
    v.blob(x0 + 90, FLOOR - 60, 60, 30, "hay2", 0, n=8, lumpy=0.2)
    v.blob(x0 + 130, FLOOR - 90, 40, 24, "hay1", 0, n=7, lumpy=0.2)
    v.overlay([(x0 + 60, top), (x0 + 90, top), (x0 + 150, FLOOR), (x0 + 70, FLOOR)], (255, 220, 150, 70))
    # vantail repoussé à gauche (sur le mur)
    vx0, vx1 = x0 - 12, x0 + 58
    v.shape([(vx0, top - 4), (vx1, top - 4), (vx1, FLOOR), (vx0, FLOOR)], "plank2", 3)
    for x in range(int(vx0) + 2, int(vx1), 14):
        grain_rect(v, r, x, top, x + 12, FLOOR - 2, "plank1", None, vertical=True, n=2, knot_p=0.3)
        v.stroke([(x + 13, top - 2), (x + 13, FLOOR)], 1.4, "plank0")
    for (a, b) in (((vx0 + 4, top + 4), (vx1 - 4, FLOOR - 4)), ((vx1 - 4, top + 4), (vx0 + 4, FLOOR - 4))):
        v.stroke([a, b], 8, "ink"); v.stroke([a, b], 5, "plank3")
    for yy in (top + 4, FLOOR - 8):
        v.shape([(vx0 + 2, yy - 4), (vx1 - 2, yy - 4), (vx1 - 2, yy + 4), (vx0 + 2, yy + 4)], "plank3", 2.5)
    nail_heads(v, vx0 + 8, top + 8, FLOOR - 12, (54, 34, 30))
    # encadrement + linteau + rail
    for side in (x0, x1):
        v.shape([(side - 7, top - 12), (side + 7, top - 12), (side + 7, FLOOR), (side - 7, FLOOR)], "wood2", 3)
        grain_rect(v, r, side - 4, top - 8, side + 4, FLOOR - 4, "wood1", "wood3", vertical=True, n=2)
    v.shape([(x0 - 30, top - 30), (x1 + 16, top - 30), (x1 + 16, top - 12), (x0 - 30, top - 12)], "iron0", 3)
    for x in (vx0 + 8, vx1 - 8):
        v.ell(x - 6, top - 26, x + 6, top - 14, "iron1", 2)
    # paille qui déborde sur le seuil + empreintes de sabots
    hay_pile(v, r, x0 + 70, FLOOR + 3, 90, 14)
    for k in range(6):
        hx = x0 - 30 - k * 48; hy = FLOOR + (4 if k % 2 else 8)
        for dx in (-3, 3):
            v.overlay_ell(hx + dx - 3, hy - 2, hx + dx + 2, hy + 2, (80, 56, 40, 110))

def entree4(seed=81, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    for x in range(0, W, 30):
        v.fill([(x, 118), (x + 29, 118), (x + 29, 312), (x, 312)], ((222, 190, 146), (212, 178, 136))[(x // 30) % 2], 0)
        v.stroke([(x, 118), (x, 312)], 1.4, (160, 120, 86))
    for x in (24, 130, 290, 560, 790):
        pillar(v, x)
    straw_hats(v)
    persimmons(v, r)
    E.floor(v, r)
    straw_floor(v, r)
    barn_door(v, r)
    E.stairs_in(v)
    veg_bench(v, r, 430)
    bale(v, r, 520, FLOOR - 34, 44, 34)
    tools_lean(v, 548)
    # bottes de paysan boueuses
    for k, bx in enumerate((176, 198)):
        v.shape([(bx - 8, FLOOR), (bx - 8, FLOOR - 34), (bx + 6, FLOOR - 34), (bx + 6, FLOOR - 8), (bx + 14, FLOOR - 6), (bx + 14, FLOOR)], (70, 90, 70), 2.5)
        v.fill([(bx - 7, FLOOR - 12), (bx + 13, FLOOR - 10), (bx + 13, FLOOR - 1), (bx - 7, FLOOR - 1)], "mud0", 0)
    if not anim:
        for x in (210, 470):
            ch(v, x, 112, 11)
    return v

ENTREE_LIGHTS = [(210, 112, 70, (255, 170, 90), 0.5), (470, 112, 70, (255, 170, 90), 0.5), (60, 400, 90, (255, 190, 120), 0.4),
                 (686, 330, 120, (255, 200, 110), 0.7)]

def light_entree(im, seed=11):
    sc = im.size[0] / W
    lights = [(x * sc, y * sc, rad * sc, c, i) for x, y, rad, c, i in ENTREE_LIGHTS]
    return shade(im, (0.58, 0.52, 0.52), lights, floor=FLOOR * sc, ceil=WALL_TOP * sc, haze=((140, 110, 90), 140 * sc, 0.08), bloom=0.45, seed=seed)


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    light_entree(entree4().hd()).save(out + "/etage4_entree.png")
    light(etable().hd()).save(out + "/etage4_etable.png")
