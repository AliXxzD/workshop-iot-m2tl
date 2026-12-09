# Étage 1 du temple (intérieur) : l'atelier du charpentier - cartoon HD 800x480
# Arrivée par l'escalier de l'entrée (gauche), montée vers l'étage 2 condamnée par des planches clouées (droite).
# Pas de personnage : le charpentier est fait par l'équipe. contenu généré à l'aide de l'IA
import math, random
import numpy as np
from PIL import Image
from ink import Ink, P
import cheminee  # palette bois / enduit / tuiles
from temple import chochin as _chochin
from lighting import _arr, _img, _screen
from wood import grain_seg, grain_rect, nail_heads, scratches

W, H = 800, 480
FLOOR = 392          # dessus du plancher (pieds de Kevin à 400, sur les lames)
WALL_TOP = 86
P.update(
    plank0=(92, 54, 40), plank1=(130, 80, 52), plank2=(168, 110, 68), plank3=(204, 146, 92),
    iron0=(54, 56, 70), iron1=(96, 100, 118), iron2=(150, 156, 172),
    sky_a=(250, 170, 120), sky_b=(214, 110, 140), mnt=(150, 96, 150),
)

def ch(v, x, y, s):
    """lanterne en papier (réutilise celle du temple, convertie en px écran)"""
    v.stroke([(x, y - s * 2.6), (x, y - s * 1.0)], 2, "ink")
    v.ell(x - s * 0.85, y - s, x + s * 0.85, y + s, "red1", 3)
    v.fill([(x + s * 0.15, y - s * 0.9), (x + s * 0.75, y - s * 0.5), (x + s * 0.75, y + s * 0.5), (x + s * 0.15, y + s * 0.9)], "red0", 0)
    for k in (-0.45, 0, 0.45):
        v.stroke([(x - s * 0.8, y + k * s * 1.4), (x + s * 0.8, y + k * s * 1.4)], 1.2, "red0")
    v.ell(x - s * 0.5, y - s * 0.6, x - s * 0.1, y + s * 0.1, "red3", 0)
    v.ell(x - s * 0.3, y - s * 0.2, x + s * 0.3, y + s * 0.5, (255, 200, 110), 0)
    for yy in (y - s, y + s):
        v.shape([(x - s * 0.45, yy - 2), (x + s * 0.45, yy - 2), (x + s * 0.45, yy + 2), (x - s * 0.45, yy + 2)], "blk1", 2)
    v.stroke([(x, y + s + 2), (x, y + s + 7)], 2, "gold1")

# ---------- architecture ----------
def ceiling(v, r):
    v.fill([(0, 0), (W, 0), (W, WALL_TOP), (0, WALL_TOP)], (44, 26, 34), 0)
    # solives qui avancent vers nous (bouts carrés), entre elles le plafond à lattes
    for x in range(10, W, 54):
        v.fill([(x, 0), (x + 30, 0), (x + 30, 40), (x, 40)], (60, 36, 40), 0)
        v.shape([(x + 4, 40), (x + 26, 40), (x + 26, 60), (x + 4, 60)], "wood2", 3)
        v.fill([(x + 18, 42), (x + 24, 42), (x + 24, 58), (x + 18, 58)], "wood1", 0)
        v.ell(x + 11, 46, x + 19, 54, "gold1", 2)
    # grosse poutre maîtresse
    v.shape([(-10, 60), (W + 10, 60), (W + 10, WALL_TOP), (-10, WALL_TOP)], "wood2", 4)
    v.stroke([(0, 66), (W, 66)], 3, "wood3")
    v.fill([(0, WALL_TOP - 6), (W, WALL_TOP - 6), (W, WALL_TOP - 1), (0, WALL_TOP - 1)], "wood1", 0)
    grain_rect(v, r, -4, 62, W + 4, WALL_TOP - 7, "wood1", "wood3", n=6, knot_p=1.0, w=1.4)
    grain_rect(v, r, 380, 62, W + 4, WALL_TOP - 7, "wood1", None, n=3, knot_p=1.0, w=1.2)

def back_wall(v, r):
    v.fill([(0, WALL_TOP), (W, WALL_TOP), (W, FLOOR), (0, FLOOR)], "wall1", 0)
    for _ in range(60):
        x, y = r.uniform(0, W), r.uniform(WALL_TOP + 10, 320)
        v.ell(x - 1.5, y - 1, x + 1.5, y + 1, "wall0", 0)
    # soubassement en planches
    v.fill([(0, 318), (W, 318), (W, FLOOR), (0, FLOOR)], "wood1", 0)
    for x in range(0, W, 14):
        grain_rect(v, r, x + 2, 322, x + 12, FLOOR - 2, (84, 50, 36), None, vertical=True, n=2, knot_p=0.25, w=1.1)
        v.stroke([(x, 320), (x, FLOOR)], 2, "wood0")
        nail_heads(v, x + 7, 325, FLOOR - 6, (54, 34, 30))
    v.shape([(-10, 312), (W + 10, 312), (W + 10, 320), (-10, 320)], "wood2", 3)
    v.stroke([(0, 314), (W, 314)], 2, "wood3")
    # poutre intermédiaire (nageshi)
    v.shape([(-10, 110), (W + 10, 110), (W + 10, 118), (-10, 118)], "wood2", 3)
    grain_rect(v, r, 0, 111, W, 117, "wood1", None, n=2, knot_p=1.0, w=1.1)
    grain_rect(v, r, -4, 312, W + 4, 320, "wood1", "wood3", n=2, knot_p=1.0, w=1.1)

def window(v, x0, x1, y0, y1):
    """Fenêtre ouverte : coulissants repoussés, vue sur le couchant et les montagnes"""
    v.shape([(x0 - 6, y0 - 6), (x1 + 6, y0 - 6), (x1 + 6, y1 + 6), (x0 - 6, y1 + 6)], "wood2", 4)
    v.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "sky_b", 0)
    for i, col in enumerate(((236, 130, 140), (248, 160, 130), (255, 196, 140))):
        y = y0 + (y1 - y0) * (0.3 + i * 0.2)
        v.fill([(x0, y), (x1, y), (x1, y1), (x0, y1)], col, 0)
    pk = [(x0, y1 - 30)] + [(x0 + (x1 - x0) * t, y1 - 30 - 34 * math.sin(t * 3.1) * (0.6 + 0.4 * math.sin(t * 9))) for t in (0.15, 0.3, 0.42, 0.55, 0.7, 0.85)] + [(x1, y1 - 26)]
    v.fill(pk + [(x1, y1), (x0, y1)], "mnt", 0)
    v.fill([(x0, y1 - 14), (x1, y1 - 18), (x1, y1), (x0, y1)], (120, 80, 130), 0)
    v.fill([(x0, y1 - 6), (x1, y1 - 8), (x1, y1), (x0, y1)], (70, 110, 70), 0)
    # meneaux
    v.stroke([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], 4, "wood1")
    v.stroke([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], 3, "wood1")
    # shoji repoussé de chaque côté
    for s, xa, xb in ((-1, x0 - 6, x0 + 18), (1, x1 - 18, x1 + 6)):
        v.shape([(xa, y0 - 4), (xb, y0 - 4), (xb, y1 + 4), (xa, y1 + 4)], (252, 240, 214), 3)
        for k in range(1, 6):
            yy = y0 + (y1 - y0) * k / 6
            v.stroke([(xa, yy), (xb, yy)], 2, "wood2")
        v.stroke([((xa + xb) / 2, y0 - 4), ((xa + xb) / 2, y1 + 4)], 2, "wood2")
        v.fill([(xb - 5, y0 - 3), (xb - 1, y0 - 3), (xb - 1, y1 + 3), (xb - 5, y1 + 3)], (220, 196, 160), 0)
    v.shape([(x0 - 12, y1 + 6), (x1 + 12, y1 + 6), (x1 + 12, y1 + 13), (x0 - 12, y1 + 13)], "wood2", 3)

def pillar(v, x, y0=WALL_TOP, y1=FLOOR, w=14):
    v.shape([(x - w, y0), (x + w, y0), (x + w, y1), (x - w, y1)], "red1", 4)
    v.fill([(x + w * 0.3, y0 + 2), (x + w - 2, y0 + 2), (x + w - 2, y1 - 2), (x + w * 0.3, y1 - 2)], "red0", 0)
    v.stroke([(x - w * 0.55, y0 + 10), (x - w * 0.55, y1 - 30)], 4, "red2")
    v.stroke([(x - w * 0.55, y0 + 16), (x - w * 0.55, y0 + 60)], 2, "red3")
    v.shape([(x - w - 2, y1 - 24), (x + w + 2, y1 - 24), (x + w + 2, y1), (x - w - 2, y1)], "blk1", 3)
    v.shape([(x - w - 3, y1 - 28), (x + w + 3, y1 - 28), (x + w + 3, y1 - 23), (x - w - 3, y1 - 23)], "gold1", 2)
    v.shape([(x - w - 3, y0), (x + w + 3, y0), (x + w + 3, y0 + 8), (x - w - 3, y0 + 8)], "gold1", 2)
    for yy in (114, 316):
        v.ell(x - 5, yy - 5, x + 5, yy + 5, "gold1", 2)
        v.ell(x - 2, yy - 2, x + 2, yy + 2, "gold2", 0)

def floor(v, r):
    # dessus du plancher (lames vues en léger plongé)
    v.shape([(-10, FLOOR - 4), (W + 10, FLOOR - 4), (W + 10, 412), (-10, 412)], "plank2", 4)
    for y in (FLOOR + 2, FLOOR + 8):
        v.stroke([(0, y), (W, y)], 1.6, "plank1")
    x = 0
    while x < W:
        x += r.uniform(60, 120)
        yy = r.choice((FLOOR - 3, FLOOR + 3, FLOOR + 9))
        v.stroke([(x, yy), (x, yy + 6)], 1.6, "plank1")
    rows = ((FLOOR - 3, FLOOR + 2), (FLOOR + 2, FLOOR + 8), (FLOOR + 8, 412))
    for (ya, yb) in rows:
        x = r.uniform(-40, 0)
        while x < W:
            L = r.uniform(90, 170)
            grain_rect(v, r, x + 2, ya + 0.5, x + L - 2, yb - 0.5, "plank1", None, n=1, knot_p=0.3, w=1.1)
            v.stroke([(x + L, ya), (x + L, yb)], 1.6, "plank0")
            nail_heads(v, x + L - 4, ya + 1.5, yb - 1.5, (70, 44, 36))
            x += L
    scratches(v, r, 0, FLOOR - 2, W, 410, (190, 136, 86), 18)
    v.stroke([(0, FLOOR - 2), (W, FLOOR - 2)], 2, "plank3")
    # chant du plancher : grosse poutre avec bouts de solives et fleurons dorés
    v.shape([(-10, 412), (W + 10, 412), (W + 10, 438), (-10, 438)], "wood1", 4)
    v.stroke([(0, 416), (W, 416)], 2.5, "wood2")
    grain_rect(v, r, -4, 418, W + 4, 436, (70, 40, 30), "wood2", n=4, knot_p=1.0, w=1.3)
    grain_rect(v, r, 300, 418, W + 4, 436, (70, 40, 30), None, n=2, knot_p=1.0, w=1.2)
    for x in range(20, W, 64):
        v.shape([(x, 440), (x + 26, 440), (x + 26, 466), (x, 466)], "wood2", 3)
        v.fill([(x + 18, 442), (x + 24, 442), (x + 24, 464), (x + 18, 464)], "wood1", 0)
        v.ell(x + 8, 448, x + 18, 458, "gold1", 2)
        v.ell(x + 11, 451, x + 14, 454, "gold2", 0)
    v.fill([(0, 438), (W, 438), (W, H), (0, H)], (40, 22, 30), 0)
    for x in range(20, W, 64):
        v.shape([(x, 440), (x + 26, 440), (x + 26, 466), (x, 466)], "wood2", 3)
        v.fill([(x + 18, 442), (x + 24, 442), (x + 24, 464), (x + 18, 464)], "wood1", 0)
        v.ell(x + 8, 448, x + 18, 458, "gold1", 2)
    v.fill([(0, 470), (W, 470), (W, H), (0, H)], (28, 16, 24), 0)

# ---------- escaliers ----------
def stairs_in(v):
    """Arrivée de l'escalier depuis l'entrée : trémie dans le plancher, rampe rouge"""
    x0, x1 = 0, 120
    v.fill([(x0, FLOOR - 2), (x1, FLOOR - 2), (x1, 412), (x0, 412)], (36, 20, 28), 0)
    for k in range(4):           # marches qui descendent dans la trémie
        y = FLOOR + 2 + k * 10
        xa = x1 - 18 - k * 26
        v.shape([(xa - 26, y), (xa, y), (xa, y + 10), (xa - 26, y + 10)], "plank2", 3)
        v.stroke([(xa - 24, y + 1.5), (xa - 2, y + 1.5)], 2, "plank3")
    # rampe
    for x in (8, 40, 72, 104):
        v.shape([(x - 3, FLOOR - 46), (x + 3, FLOOR - 46), (x + 3, FLOOR - 2), (x - 3, FLOOR - 2)], "red1", 2.5)
    v.shape([(-6, FLOOR - 52), (x1, FLOOR - 52), (x1, FLOOR - 44), (-6, FLOOR - 44)], "red1", 3)
    v.stroke([(0, FLOOR - 50), (x1 - 4, FLOOR - 50)], 2, "red3")
    v.shape([(x1 - 6, FLOOR - 58), (x1 + 6, FLOOR - 58), (x1 + 6, FLOOR - 2), (x1 - 6, FLOOR - 2)], "red1", 3)
    v.ell(x1 - 8, FLOOR - 72, x1 + 8, FLOOR - 56, "gold1", 3)
    v.shape([(x1 - 2, FLOOR - 70), (x1, FLOOR - 79), (x1 + 2, FLOOR - 70)], "gold1", 2)
    v.ell(x1 - 5, FLOOR - 68, x1 - 1, FLOOR - 63, "gold2", 0)

def stairs_up(v, r, barricade=True):
    """Escalier raide vers l'étage 2, condamné par des planches clouées en croix"""
    xb, xt, yt = 640, 790, WALL_TOP
    n = 11
    # trémie au plafond
    v.fill([(xt - 90, 0), (W, 0), (W, WALL_TOP), (xt - 90, WALL_TOP)], (24, 14, 20), 0)
    v.fill([(xt - 60, 0), (W, 0), (W, 50), (xt - 60, 50)], (255, 190, 110), 0)
    v.overlay([(xt - 70, 0), (W, 0), (W, WALL_TOP + 50), (xt - 120, WALL_TOP + 50)], (255, 200, 120, 40))
    # limon arrière, marches, limon avant
    pts = lambda t: (xb + (xt - xb) * t, FLOOR - (FLOOR - yt) * t)
    v.shape([(xb - 10, FLOOR), pts(1.0), (xt + 20, yt), (xb + 20, FLOOR)], (70, 40, 34), 3)
    for k in range(n):
        t0 = (k + 0.15) / n
        x, y = pts(t0)
        v.shape([(x - 4, y - 4), (x + 34, y - 4), (x + 34, y + 3), (x - 4, y + 3)], "plank2", 3)
        v.stroke([(x - 2, y - 2.5), (x + 30, y - 2.5)], 2, "plank3")
        grain_rect(v, r, x, y - 1.5, x + 32, y + 2.5, "plank1", None, n=1, knot_p=0.2, w=1)
        v.fill([(x + 2, y + 3), (x + 32, y + 3), (x + 32, y + 6), (x + 2, y + 6)], (60, 34, 30), 0)
    v.shape([(xb - 4, FLOOR), (xb + 12, FLOOR), (xt + 40, yt - 10), (xt + 24, yt - 10)], "wood2", 3)
    v.stroke([(xb + 2, FLOOR - 4), (xt + 30, yt - 8)], 2, "wood3")
    # main courante rouge + poteau de départ
    v.shape([(xb - 6, FLOOR - 70), (xb + 6, FLOOR - 70), (xb + 6, FLOOR), (xb - 6, FLOOR)], "red1", 3)
    v.stroke([(xb, FLOOR - 66), (xt + 34, yt - 66)], 9, "ink")
    v.stroke([(xb, FLOOR - 66), (xt + 34, yt - 66)], 5, "red1")
    for k in range(1, 6):
        t = k / 6
        a, b = pts(t), (xb + (xt + 34 - xb) * t, FLOOR - 66 - (FLOOR - yt) * t)
        v.stroke([(a[0] + 10, a[1] - 4), (b[0], b[1])], 3, "red0")
    v.ell(xb - 8, FLOOR - 84, xb + 8, FLOOR - 68, "gold1", 3)
    # planches clouées en croix (condamné jusqu'à la victoire)
    for (a, b) in () if not barricade else (((616, 268), (744, 380)), ((614, 376), (742, 262)), ((612, 318), (750, 322))):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); nx, ny = -dy / L * 8, dx / L * 8
        q = [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]
        v.shape(q, "plank3", 3)
        v.fill([q[2], q[3], (a[0] - nx * 0.4, a[1] - ny * 0.4), (b[0] - nx * 0.4, b[1] - ny * 0.4)], "plank2", 0)
        grain_seg(v, r, a, b, 7, "plank1", (232, 186, 126), n=3, knot_p=0.8, w=1.2)
        for t in (0.08, 0.92):
            x, y = a[0] + dx * t, a[1] + dy * t
            v.ell(x - 3, y - 3, x + 3, y + 3, "iron1", 2)
            v.ell(x - 1.5, y - 2, x + 0.5, y, "iron2", 0)

# ---------- atelier ----------
def sawhorse(v, x, top, w=60):
    for s in (-1, 1):
        for d in (-1, 1):
            v.stroke([(x + s * w * 0.32, top + 6), (x + s * w * 0.45 + d * 7, FLOOR + 2)], 9, "ink")
            v.stroke([(x + s * w * 0.32, top + 6), (x + s * w * 0.45 + d * 7, FLOOR + 2)], 5, "plank2" if d < 0 else "plank1")
    v.shape([(x - w / 2, top), (x + w / 2, top), (x + w / 2, top + 10), (x - w / 2, top + 10)], "plank2", 3)
    v.stroke([(x - w / 2 + 3, top + 2.5), (x + w / 2 - 3, top + 2.5)], 2, "plank3")
    grain_rect(v, random.Random(int(x)), x - w / 2 + 2, top + 4, x + w / 2 - 2, top + 9, "plank1", None, n=1, knot_p=0.8)
    v.stroke([(x - w * 0.36, FLOOR - 26), (x + w * 0.36, FLOOR - 26)], 4, "plank1")

def nail_beam(v, r):
    """La poutre du défi : gros madrier sur deux tréteaux, clous à moitié enfoncés"""
    x0, x1, y = 300, 520, 318
    sawhorse(v, 336, y + 22, 64); sawhorse(v, 484, y + 22, 64)
    v.shape([(x0, y), (x1, y), (x1, y + 24), (x0, y + 24)], "plank2", 4)
    v.fill([(x0 + 2, y + 16), (x1 - 2, y + 16), (x1 - 2, y + 22), (x0 + 2, y + 22)], "plank1", 0)
    v.stroke([(x0 + 4, y + 3), (x1 - 4, y + 3)], 2.5, "plank3")
    grain_rect(v, r, x0 + 4, y + 4, x1 - 4, y + 16, "plank1", "plank3", n=5, knot_p=1.0, w=1.3)
    grain_rect(v, r, x0 + 4, y + 16, x1 - 4, y + 23, "plank0", None, n=2, knot_p=0.0, w=1.1)
    for k in range(6):                  # marques de coups de marteau ratés
        hx = r.uniform(x0 + 30, x1 - 30)
        v.ell(hx - 3, y + 1, hx + 3, y + 5, "plank1", 0)
    for e in (x0, x1):                  # bout du madrier : cernes
        v.ell(e - 6, y - 1, e + 6, y + 25, "plank3", 3)
        v.ell(e - 3, y + 6, e + 3, y + 18, "plank2", 0)
        v.ell(e - 4.5, y + 3, e + 4.5, y + 21, "plank2", 0); v.ell(e - 4.5, y + 3, e + 4.5, y + 21, "plank3", 0)
        for k, f in enumerate((0.8, 0.55, 0.3)):
            pts = [(e + math.cos(q / 12 * 6.28) * 5.5 * f, y + 12 + math.sin(q / 12 * 6.28) * 11 * f) for q in range(13)]
            v.stroke(pts, 1, "plank1")
        v.stroke([(e, y + 12), (e + 3, y + 20)], 1, "plank0")      # fente de séchage
    # clous : enfoncé, à moitié, debout (3 états du mini-jeu)
    for (x, h) in ((370, 4), (410, 14), (450, 24)):
        v.shape([(x - 1.6, y + 1), (x - 1.6, y - h), (x + 1.6, y - h), (x + 1.6, y + 1)], "iron1", 2)
        v.shape([(x - 5, y - h - 3), (x + 5, y - h - 3), (x + 5, y - h), (x - 5, y - h)], "iron1", 2)
        v.stroke([(x - 0.6, y - h + 1), (x - 0.6, y - 1)], 1, "iron2")
    v.ell(430, y - 1, 436, y + 2, "plank0", 0)
    # copeaux et clous tombés autour
    for _ in range(14):
        x = r.uniform(290, 540); yy = FLOOR + r.uniform(-1, 6)
        v.curve((x, yy), (x + 4, yy - 5), (x + 8, yy), 2.2, r.choice(("plank3", (240, 200, 140))))
    for _ in range(4):
        x = r.uniform(300, 520)
        v.stroke([(x, FLOOR + 2), (x + 8, FLOOR + 4)], 2, "iron1")

def workbench(v, r):
    x0, x1, top = 160, 292, 326
    for x in (x0 + 10, x1 - 10):
        v.shape([(x - 6, top + 10), (x + 6, top + 10), (x + 6, FLOOR), (x - 6, FLOOR)], "plank1", 3)
    v.shape([(x0 + 4, FLOOR - 24), (x1 - 4, FLOOR - 24), (x1 - 4, FLOOR - 16), (x0 + 4, FLOOR - 16)], "plank1", 3)
    v.shape([(x0, top), (x1, top), (x1, top + 12), (x0, top + 12)], "plank2", 4)
    v.stroke([(x0 + 3, top + 2.5), (x1 - 3, top + 2.5)], 2, "plank3")
    grain_rect(v, r, x0 + 2, top + 4, x1 - 2, top + 11, "plank1", None, n=2, knot_p=1.0)
    for x in (x0 + 10, x1 - 10):
        grain_rect(v, r, x - 5, top + 13, x + 5, FLOOR - 1, "plank0", None, vertical=True, n=2, knot_p=0.5, w=1.1)
    # outils : rabot kanna, ciseaux, pot à encre sumitsubo, équerre
    v.shape([(x0 + 14, top), (x0 + 16, top - 10), (x0 + 50, top - 10), (x0 + 52, top)], "plank3", 3)
    v.fill([(x0 + 30, top - 9), (x0 + 34, top - 9), (x0 + 34, top - 1), (x0 + 30, top - 1)], "iron1", 0)
    v.shape([(x0 + 62, top - 2), (x0 + 96, top - 6), (x0 + 97, top - 3), (x0 + 63, top + 0.5)], "iron1", 2)
    v.shape([(x0 + 92, top - 8), (x0 + 108, top - 10), (x0 + 108, top - 4), (x0 + 92, top - 3)], "wood2", 2)
    v.shape([(x1 - 30, top), (x1 - 28, top - 14), (x1 - 8, top - 14), (x1 - 6, top)], "red1", 3)
    v.ell(x1 - 22, top - 12, x1 - 14, top - 4, "blk1", 2)
    v.stroke([(x1 - 6, top - 8), (x1 + 6, top - 4)], 1.5, "ink")
    # équerre posée contre l'établi
    v.shape([(x1 + 4, FLOOR), (x1 + 4, top + 16), (x1 + 10, top + 16), (x1 + 10, FLOOR - 6), (x1 + 36, FLOOR - 6), (x1 + 36, FLOOR)], "iron1", 3)
    # seau de clous
    bx = x0 - 10
    v.shape([(bx - 14, FLOOR), (bx - 16, FLOOR - 26), (bx + 16, FLOOR - 26), (bx + 14, FLOOR)], "wood2", 3)
    for yy in (FLOOR - 20, FLOOR - 6):
        v.stroke([(bx - 15, yy), (bx + 15, yy)], 3, "blk1")
    for k in range(9):
        x = bx - 12 + k * 3
        v.stroke([(x, FLOOR - 26), (x + r.uniform(-3, 3), FLOOR - 33)], 2, "iron2")

def tool_rack(v, r, x0=330, x1=486, y0=150, y1=262):
    """Panneau d'outils sur le mur : scies, maillets, équerre, ciseaux, cordeau"""
    v.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "plank1", 4)
    v.fill([(x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x1 - 3, y1 - 3), (x0 + 3, y1 - 3)], "plank2", 0)
    for x in range(int(x0) + 12, int(x1) + 12, 12):
        grain_rect(v, r, x - 10, y0 + 4, x - 2, y1 - 4, (150, 96, 60), None, vertical=True, n=2, knot_p=0.4, w=1)
        if x < x1:
            v.stroke([(x, y0 + 3), (x, y1 - 3)], 1.4, "plank1")
    for y in (y0 + 10, y0 + 60):
        v.stroke([(x0 + 4, y), (x1 - 4, y)], 4, "wood1")
    # scie japonaise (ryōba)
    v.shape([(x0 + 14, y0 + 16), (x0 + 30, y0 + 16), (x0 + 30, y0 + 50), (x0 + 14, y0 + 50)], "iron2", 2)
    for k in range(9):
        y = y0 + 18 + k * 3.6
        v.stroke([(x0 + 12, y), (x0 + 14, y + 1.8)], 1.4, "iron0")
        v.stroke([(x0 + 32, y), (x0 + 30, y + 1.8)], 1.4, "iron0")
    v.shape([(x0 + 19, y0 + 50), (x0 + 25, y0 + 50), (x0 + 25, y0 + 98), (x0 + 19, y0 + 98)], "rope1", 2)
    for k in range(5):
        v.stroke([(x0 + 19, y0 + 56 + k * 8), (x0 + 25, y0 + 59 + k * 8)], 1.4, "rope0")
    # maillets
    for (x, s) in ((x0 + 56, 1.0), (x0 + 84, 0.8)):
        v.shape([(x - 12 * s, y0 + 14), (x + 12 * s, y0 + 14), (x + 12 * s, y0 + 30 * s + 6), (x - 12 * s, y0 + 30 * s + 6)], "plank3", 3)
        v.ell(x - 12 * s - 3, y0 + 14, x - 12 * s + 3, y0 + 30 * s + 6, "plank2", 2)
        v.shape([(x - 2, y0 + 30 * s + 6), (x + 2, y0 + 30 * s + 6), (x + 2, y0 + 30 * s + 50), (x - 2, y0 + 30 * s + 50)], "plank1", 2)
    # équerre (sashigane)
    v.shape([(x1 - 48, y0 + 14), (x1 - 42, y0 + 14), (x1 - 42, y0 + 70), (x1 - 14, y0 + 70), (x1 - 14, y0 + 76), (x1 - 48, y0 + 76)], "iron1", 2.5)
    for k in range(8):
        v.stroke([(x1 - 46, y0 + 18 + k * 6.5), (x1 - 44, y0 + 18 + k * 6.5)], 1, "iron0")
    # ciseaux à bois
    for k in range(4):
        x = x0 + 104 + k * 9
        v.shape([(x - 2, y0 + 64), (x + 2, y0 + 64), (x + 2, y0 + 84), (x - 2, y0 + 84)], "wood2", 2)
        v.shape([(x - 1.6, y0 + 84), (x + 1.6, y0 + 84), (x + 1 + k * 0.3, y0 + 100), (x - 1 - k * 0.3, y0 + 100)], "iron2", 1.5)
    # cordeau enroulé
    v.ell(x0 + 52, y0 + 72, x0 + 84, y0 + 102, "rope1", 3)
    v.ell(x0 + 60, y0 + 80, x0 + 76, y0 + 94, "plank2", 0)
    v.curve((x0 + 56, y0 + 76), (x0 + 68, y0 + 70), (x0 + 80, y0 + 78), 1.6, "rope0")

def lumber(v, r):
    """Planches et rondins stockés contre le mur, entre l'atelier et l'escalier"""
    # planches debout appuyées
    for k, (x, tilt, col) in enumerate(((548, 18, "plank3"), (566, 14, "plank2"), (584, 20, "plank3"), (598, 12, "plank1"))):
        v.shape([(x, FLOOR), (x + 14, FLOOR), (x + 14 + tilt, FLOOR - 176), (x + tilt, FLOOR - 176)], col, 3)
        grain_seg(v, r, (x + 7, FLOOR - 2), (x + 7 + tilt, FLOOR - 174), 6, "plank1" if col != "plank1" else "plank0", "plank3" if col != "plank3" else None, n=3, knot_p=0.7, w=1.2)
    # pile de rondins
    for row, n in enumerate((3, 2)):
        for i in range(n):
            cx = 556 + i * 26 + row * 13; cy = FLOOR - 12 - row * 22
            v.ell(cx - 12, cy - 12, cx + 12, cy + 12, "plank3", 3)
            v.ell(cx - 8, cy - 8, cx + 8, cy + 8, (226, 176, 112), 0)
            v.ell(cx - 4, cy - 4, cx + 4, cy + 4, "plank3", 0)
            for f in (0.75, 0.5, 0.25):
                v.stroke([(cx + math.cos(q / 12 * 6.28) * 10 * f, cy + math.sin(q / 12 * 6.28) * 10 * f) for q in range(13)], 1, "plank1")
            v.stroke([(cx, cy), (cx + 6, cy + 7)], 1.2, "plank0")
            v.ell(cx + 4, cy - 2, cx + 11, cy + 8, (150, 96, 60), 0)

def etage1(seed=12, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    ceiling(v, r)
    back_wall(v, r)
    window(v, 182, 296, 140, 270)
    window(v, 520, 616, 140, 270)
    tool_rack(v, r)
    for x in (24, 160, 318, 500, 640, 790):
        pillar(v, x)
    lumber(v, r)
    floor(v, r)
    stairs_in(v)
    stairs_up(v, r)
    workbench(v, r)
    nail_beam(v, r)
    if not anim:
        for x in (100, 410, 600):
            ch(v, x, 112, 11)
    return v

def light(im, seed=4):
    """Rayons de couchant par les fenêtres (vers le bas-gauche), lueur des lanternes, coins plus sombres"""
    s = _arr(im)
    rgb = s[..., :3]
    Hh, Ww = rgb.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    shaft = np.zeros((Hh, Ww), np.float32)
    for (x0, x1, y0, y1) in ((182, 296, 140, 270), (520, 616, 140, 270)):
        # projection oblique : de la fenêtre vers le sol, décalée vers la gauche
        t = np.clip((yy - y0) / (FLOOR - y0), 0, 1)
        shift = (yy - y0) * 0.55
        inside = (xx > x0 - shift) & (xx < x1 - shift) & (yy > y0) & (yy < FLOOR + 14)
        shaft += inside * (0.30 - 0.12 * t)
    from PIL import ImageFilter
    sh = Image.fromarray((np.clip(shaft, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    shaft = np.asarray(sh).astype(np.float32) / 255
    rgb = _screen(rgb, (255, 190, 120), shaft)
    for (lx, ly) in ((100, 112), (410, 112), (600, 112), (740, 30)):
        d = np.hypot(xx - lx, (yy - ly) * 1.1)
        rgb = _screen(rgb, (255, 160, 80), 0.32 * np.exp(-(d / 90) ** 2))
    # ombre dans les coins + bas
    vig = np.clip(1 - (((xx - Ww / 2) / (Ww * 0.75)) ** 2 + ((yy - Hh * 0.45) / (Hh * 0.9)) ** 2), 0, 1) ** 0.35
    rgb = rgb * (0.72 + 0.28 * vig[..., None])
    rng = np.random.default_rng(seed)
    rgb += rng.uniform(-1.2, 1.2, rgb.shape).astype(np.float32) / 255
    s[..., :3] = np.clip(rgb, 0, 1)
    return _img(s)

if __name__ == "__main__":
    import sys
    light(etage1().hd()).save(sys.argv[1] if len(sys.argv) > 1 else "etage1.png")
