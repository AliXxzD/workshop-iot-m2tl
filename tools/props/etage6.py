# Étage 6 du temple : Maître Goon (boss). Partie 1 = le palier du showman (tapis rouge, affiches dorées à pictogrammes,
# vitrine de trophées, caisses de fusées, cordons de velours, grande porte dorée à soleil). Partie 2 = la terrasse au
# sommet de la pagode : ciel de nuit ouvert, vallée et montagnes en contrebas, avant-toits recourbés, estrade dorée du
# boss, mortiers et rampes à fusées, gong géant, braseros. Dernier étage : pas d'escalier vers le haut.
# Maître Goon est fait par l'équipe. Cartoon HD 800x480. contenu généré à l'aide de l'IA
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import Ink, P
import cheminee, ambiance
import etage1 as E
from etage1 import W, H, FLOOR, WALL_TOP, ch, pillar
from wood import grain_seg, grain_rect, nail_heads, scratches
from shade import shade, cone
from etage3 import beam, star, BALLOON

P.update(
    sky0=(14, 16, 40), sky1=(30, 30, 70), sky2=(64, 48, 100), sky3=(120, 70, 110),
    gd0=(150, 96, 20), gd1=(214, 160, 40), gd2=(246, 206, 90), gd3=(255, 240, 180),
    vel0=(110, 20, 40), vel1=(160, 30, 50), vel2=(206, 60, 70),
)
BRAZIERS = [(150, FLOOR - 70), (740, FLOOR - 70)]
STAGE = (430, 700, 34)            # estrade du boss : x0, x1, hauteur

# ---------- props communs ----------
def rocket(v, x, y, a=0.0, L=40, col="red1", s=1.0):
    """Fusée d'artifice : corps rayé, coiffe pointue, bâton, mèche"""
    ux, uy = math.sin(a), -math.cos(a)
    nx, ny = -uy, ux
    w = 5 * s
    p = lambda t, o: (x + ux * L * t + nx * o, y + uy * L * t + ny * o)
    v.shape([p(0.15, -w), p(0.75, -w), p(1.0, 0), p(0.75, w), p(0.15, w)], col, 2)
    v.fill([p(0.15, w * 0.2), p(0.75, w * 0.2), p(0.98, 0), p(0.75, w), p(0.15, w)], "red0" if col == "red1" else "gd0", 0)
    for t in (0.3, 0.55):
        v.stroke([p(t, -w), p(t, w)], 2, "gd2")
    v.stroke([p(0.15, 0), p(-0.6, 0)], 2.4, "ink"); v.stroke([p(0.15, 0), p(-0.6, 0)], 1.2, "wood3")
    v.curve(p(0.15, -w * 0.4), p(0.05, -w * 2.2), p(0.0, -w * 3), 1.2, "ink")

def rocket_crate(v, r, x, w=64, h=40, n=6):
    """Caisse de fusées avec pictogramme flamme (danger) et fusées qui dépassent"""
    for k in range(n):
        rocket(v, x - w / 2 + 8 + k * (w - 16) / max(1, n - 1), FLOOR - h + 6, a=(k - n / 2) * 0.06, L=34, col=("red1", "gd1", "sb1" if "sb1" in P else "red1")[k % 3])
    v.shape([(x - w / 2, FLOOR), (x - w / 2, FLOOR - h), (x + w / 2, FLOOR - h), (x + w / 2, FLOOR)], "plank2", 3)
    grain_rect(v, r, x - w / 2 + 3, FLOOR - h + 3, x + w / 2 - 3, FLOOR - 3, "plank1", None, n=3, knot_p=0.4)
    for yy in (FLOOR - h + 5, FLOOR - 5):
        v.stroke([(x - w / 2, yy), (x + w / 2, yy)], 3, "plank0")
    cx, cy = x, FLOOR - h / 2
    v.shape([(cx - 11, cy + 9), (cx, cy - 11), (cx + 11, cy + 9)], "gd2", 2)
    v.shape([(cx - 4, cy + 6), (cx - 5, cy - 1), (cx - 1, cy + 1), (cx, cy - 6), (cx + 3, cy), (cx + 5, cy - 2), (cx + 4, cy + 6)], "red1", 1.2)

def brazier(v, x, base, flames=True):
    """Brasero en bronze sur trépied"""
    for dx in (-18, 0, 18):
        v.stroke([(x + dx * 0.6, base - 40), (x + dx, base)], 5, "ink"); v.stroke([(x + dx * 0.6, base - 40), (x + dx, base)], 2.6, "gd0")
    v.shape([(x - 28, base - 70), (x + 28, base - 70), (x + 20, base - 44), (x - 20, base - 44)], "gd1", 3)
    v.fill([(x + 6, base - 68), (x + 26, base - 68), (x + 19, base - 46), (x + 6, base - 46)], "gd0", 0)
    v.stroke([(x - 26, base - 64), (x + 26, base - 64)], 2, "gd3")
    for k in range(4):
        v.ell(x - 18 + k * 12 - 3, base - 58, x - 18 + k * 12 + 3, base - 52, "red1", 1.2)
    v.ell(x - 26, base - 76, x + 26, base - 66, "ember0", 2)
    v.ell(x - 18, base - 74, x + 18, base - 68, "ember1", 0)
    if flames:
        v.fill([(x - 20, base - 72), (x - 12, base - 100), (x - 4, base - 86), (x + 4, base - 112), (x + 12, base - 88), (x + 20, base - 72)], "ember1", 0)
        v.fill([(x - 10, base - 72), (x, base - 96), (x + 10, base - 72)], "ember2", 0)

def gold_poster(v, r, x0, y0, w, h, kind):
    """Affiche dorée à la gloire du maître : pictogrammes seulement (lunettes noires, fusée, étoile)"""
    v.shape([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], "gd1", 3)
    v.fill([(x0 + 6, y0 + 6), (x0 + w - 6, y0 + 6), (x0 + w - 6, y0 + h - 6), (x0 + 6, y0 + h - 6)], "vel1", 0)
    cx, cy = x0 + w / 2, y0 + h / 2
    lay = Ink(W, H, 2)                                  # rayons de soleil, découpés au cadre
    for k in range(12):
        a = k / 12 * 2 * math.pi
        lay.fill([(cx, cy), (cx + math.cos(a) * w, cy + math.sin(a) * w), (cx + math.cos(a + 0.18) * w, cy + math.sin(a + 0.18) * w)], "vel2", 0)
    S = v.SS
    m = Image.new("L", lay.im.size, 0); ImageDraw.Draw(m).rectangle([(x0 + 6) * S, (y0 + 6) * S, (x0 + w - 6) * S, (y0 + h - 6) * S], fill=255)
    al = np.asarray(lay.im.split()[3]).astype(np.float32) * np.asarray(m) / 255
    lay.im.putalpha(Image.fromarray(al.astype(np.uint8)))
    v.im.alpha_composite(lay.im)
    v.fill([(x0, y0 - 2), (x0 + w, y0 - 2), (x0 + w, y0), (x0, y0)], "gd1", 0)
    v.stroke([(x0 + 3, y0 + 3), (x0 + w - 3, y0 + 3), (x0 + w - 3, y0 + h - 3), (x0 + 3, y0 + h - 3), (x0 + 3, y0 + 3)], 6, "gd1")
    if kind == "glasses":
        for s in (-1, 1):
            v.shape([(cx + s * 4, cy - 8), (cx + s * 24, cy - 10), (cx + s * 22, cy + 6), (cx + s * 8, cy + 8)], "blk0", 2.5)
            v.stroke([(cx + s * 8, cy - 6), (cx + s * 16, cy - 7)], 2, "blk2")
        v.stroke([(cx - 4, cy - 6), (cx + 4, cy - 6)], 3, "ink")
    elif kind == "rocket":
        rocket(v, cx - 4, cy + 22, a=0.4, L=46, col="gd1", s=1.4)
        for k in range(6):
            a = k / 6 * 2 * math.pi
            v.stroke([(cx + 14 + math.cos(a) * 6, cy - 22 + math.sin(a) * 6), (cx + 14 + math.cos(a) * 14, cy - 22 + math.sin(a) * 14)], 2, "gd3")
    else:
        star(v, cx, cy, 22, 9, "gd2", 3)
    for k in range(2):
        v.ell(x0 + 10 + k * (w - 20) - 2.5, y0 + h - 10, x0 + 10 + k * (w - 20) + 2.5, y0 + h - 5, "gd3", 1)

def stanchions(v, x0, x1):
    """Poteaux dorés et cordon de velours"""
    xs = [x0 + (x1 - x0) * k / 3 for k in range(4)]
    for k in range(3):
        v.curve((xs[k], FLOOR - 38), ((xs[k] + xs[k + 1]) / 2, FLOOR - 22), (xs[k + 1], FLOOR - 38), 5, "ink")
        v.curve((xs[k], FLOOR - 38), ((xs[k] + xs[k + 1]) / 2, FLOOR - 22), (xs[k + 1], FLOOR - 38), 3, "vel1")
    for x in xs:
        v.shape([(x - 3, FLOOR - 4), (x - 3, FLOOR - 40), (x + 3, FLOOR - 40), (x + 3, FLOOR - 4)], "gd1", 2)
        v.ell(x - 6, FLOOR - 48, x + 6, FLOOR - 36, "gd2", 2)
        v.shape([(x - 10, FLOOR), (x - 8, FLOOR - 6), (x + 8, FLOOR - 6), (x + 10, FLOOR)], "gd1", 2)

def trophy_case(v, r, x0=300, x1=470):
    """Vitrine des trophées du maître : coupes, ceinture de champion, médailles"""
    top, base = 150, FLOOR - 4
    v.shape([(x0, base), (x0, top), (x1, top), (x1, base)], "wood1", 3)
    v.fill([(x0 + 8, top + 8), (x1 - 8, top + 8), (x1 - 8, base - 30), (x0 + 8, base - 30)], (60, 30, 40), 0)
    for yy in (top + 70, top + 140):
        v.shape([(x0 + 8, yy), (x1 - 8, yy), (x1 - 8, yy + 6), (x0 + 8, yy + 6)], "wood3", 2)
    # coupes
    for k, (cx, hh) in enumerate(((x0 + 34, 44), (x0 + 86, 56), (x0 + 136, 40))):
        yb = top + 70
        v.shape([(cx - 12, yb), (cx - 12, yb - 6), (cx + 12, yb - 6), (cx + 12, yb)], "gd0", 2)
        v.stroke([(cx, yb - 6), (cx, yb - hh * 0.45)], 4, "gd1")
        v.shape([(cx - 16, yb - hh), (cx + 16, yb - hh), (cx + 10, yb - hh * 0.45), (cx - 10, yb - hh * 0.45)], "gd1", 2.5)
        v.fill([(cx + 4, yb - hh + 2), (cx + 14, yb - hh + 2), (cx + 9, yb - hh * 0.47), (cx + 4, yb - hh * 0.47)], "gd0", 0)
        for s in (-1, 1):
            v.curve((cx + s * 15, yb - hh + 4), (cx + s * 26, yb - hh * 0.8), (cx + s * 10, yb - hh * 0.55), 2.4, "gd1")
        star(v, cx, yb - hh * 0.72, 5, 2, "gd3", 0)
    # ceinture de champion
    yb = top + 140
    v.shape([(x0 + 16, yb - 20), (x1 - 16, yb - 20), (x1 - 16, yb - 6), (x0 + 16, yb - 6)], "blk1", 2)
    v.ell((x0 + x1) / 2 - 22, yb - 34, (x0 + x1) / 2 + 22, yb + 4, "gd1", 3)
    star(v, (x0 + x1) / 2, yb - 15, 12, 5, "red1", 1.6)
    for s in (-1, 1):
        v.ell((x0 + x1) / 2 + s * 40 - 8, yb - 22, (x0 + x1) / 2 + s * 40 + 8, yb - 4, "gd2", 2)
    # médailles en bas
    for k in range(4):
        cx = x0 + 30 + k * 36
        v.stroke([(cx - 6, top + 150), (cx, top + 172), (cx + 6, top + 150)], 3, ("red1", "sb1" if "sb1" in P else "red1")[k % 2])
        v.ell(cx - 8, top + 170, cx + 8, top + 186, "gd1", 2)
    # vitre
    v.overlay([(x0 + 14, top + 10), (x0 + 40, top + 10), (x0 + 20, base - 34), (x0 + 10, base - 34)], (255, 255, 255, 40))
    v.stroke([(x0 + 8, top + 8), (x1 - 8, top + 8), (x1 - 8, base - 30), (x0 + 8, base - 30), (x0 + 8, top + 8)], 2.5, "gd1")
    v.shape([(x0 - 6, top - 10), (x1 + 6, top - 10), (x1 + 6, top), (x0 - 6, top)], "gd1", 3)

def golden_doors(v, r, x0=600, x1=772):
    """Grande porte dorée à deux vantaux entrouverts, soleil en relief, nuit et lueur d'artifice derrière"""
    top = 126
    mid = (x0 + x1) / 2
    v.fill([(x0, top), (x1, top), (x1, FLOOR), (x0, FLOOR)], "sky0", 0)
    v.fill([(mid - 26, top), (mid + 26, top), (mid + 26, FLOOR), (mid - 26, FLOOR)], "sky1", 0)
    for k in range(6):
        x, y = mid + r.uniform(-20, 20), r.uniform(top + 10, FLOOR - 80)
        v.ell(x - 1, y - 1, x + 1, y + 1, (255, 250, 220), 0)
    v.overlay_ell(mid - 20, top + 30, mid + 20, top + 70, (255, 120, 160, 120))
    for s in (-1, 1):
        a, b = (x0, mid - 22) if s < 0 else (mid + 22, x1)
        v.shape([(a, top), (b, top), (b, FLOOR), (a, FLOOR)], "gd1", 3)
        v.fill([(a + 6, top + 6), (b - 6, top + 6), (b - 6, FLOOR - 6), (a + 6, FLOOR - 6)], "gd2", 0)
        v.fill([(b - 18 if s < 0 else a + 6, top + 6), (b - 6 if s < 0 else a + 18, top + 6), (b - 6 if s < 0 else a + 18, FLOOR - 6), (b - 18 if s < 0 else a + 6, FLOOR - 6)], "gd1", 0)
        for yy in range(top + 20, FLOOR - 10, 34):
            for xx in (a + 14, b - 14):
                v.ell(xx - 3, yy - 3, xx + 3, yy + 3, "gd0", 1.2)
        # soleil en relief au milieu de chaque vantail
        cx, cy = (a + b) / 2, top + 100
        for k in range(12):
            ang = k / 12 * 2 * math.pi
            v.stroke([(cx + math.cos(ang) * 16, cy + math.sin(ang) * 16), (cx + math.cos(ang) * 30, cy + math.sin(ang) * 30)], 3, "gd0")
        v.ell(cx - 13, cy - 13, cx + 13, cy + 13, "gd1", 2.5)
        star(v, cx, cy, 8, 3.4, "gd3", 1.4)
        v.shape([(cx - 18, top + 170), (cx + 18, top + 170), (cx + 18, top + 220), (cx - 18, top + 220)], "gd1", 2)
        v.ell((b - 26 if s < 0 else a + 14), FLOOR - 160, (b - 14 if s < 0 else a + 26), FLOOR - 148, "gd0", 2)
    v.shape([(x0 - 16, top - 30), (x1 + 16, top - 30), (x1 + 16, top - 8), (x0 - 16, top - 8)], "vel1", 3)
    for k in range(7):
        star(v, x0 + k * (x1 - x0) / 6, top - 19, 7, 3, "gd2", 1.6)
    for side in (x0 - 8, x1 + 8):
        v.shape([(side - 9, top - 8), (side + 9, top - 8), (side + 9, FLOOR), (side - 9, FLOOR)], "vel1", 3)
        v.fill([(side + 2, top - 6), (side + 7, top - 6), (side + 7, FLOOR - 2), (side + 2, FLOOR - 2)], "vel0", 0)
        for yy in range(top + 6, FLOOR, 40):
            v.ell(side - 4, yy - 4, side + 4, yy + 4, "gd1", 1.5)

def entree6(seed=111, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    # mur tendu de velours rouge à losanges dorés
    v.fill([(0, 118), (W, 118), (W, 312), (0, 312)], "vel1", 0)
    for x in range(0, W + 40, 40):
        for y in range(130, 312, 40):
            xx = x + (20 if ((y - 130) // 40) % 2 else 0)
            v.stroke([(xx - 20, y), (xx, y - 20), (xx + 20, y), (xx, y + 20), (xx - 20, y)], 1.2, "vel0")
            v.ell(xx - 2, y - 2, xx + 2, y + 2, "gd1", 0)
    for x in (24, 130, 290, 500, 790):
        pillar(v, x)
    gold_poster(v, r, 150, 150, 84, 112, "glasses")
    gold_poster(v, r, 520, 150, 60, 80, "star")
    E.floor(v, r)
    # tapis rouge jusqu'à la porte
    v.shape([(120, FLOOR - 2), (W, FLOOR - 2), (W, FLOOR + 12), (110, FLOOR + 12)], "vel1", 2.5)
    v.stroke([(124, FLOOR), (W, FLOOR)], 2, "gd1"); v.stroke([(116, FLOOR + 10), (W, FLOOR + 10)], 2, "gd1")
    golden_doors(v, r)
    trophy_case(v, r)
    E.stairs_in(v)
    rocket_crate(v, r, 520, 60, 36, 5)
    rocket_crate(v, r, 562, 44, 28, 3)
    stanchions(v, 170, 280)
    # confettis dorés éparpillés
    for _ in range(50):
        x, y = r.uniform(130, 790), r.uniform(FLOOR - 2, FLOOR + 12)
        v.stroke([(x - 2, y), (x + 2, y + r.uniform(-1, 1))], 2, r.choice(("gd2", "gd3", "red2")))
    if not anim:
        for x in (210, 400):
            ch(v, x, 112, 11)
    return v

ENTREE_LIGHTS = [(210, 112, 70, (255, 170, 90), 0.55), (400, 112, 70, (255, 170, 90), 0.55), (60, 400, 90, (255, 190, 120), 0.4),
                 (386, 230, 90, (255, 220, 140), 0.35), (686, 200, 80, (255, 130, 170), 0.3)]

def light_entree(im, seed=14):
    sc = im.size[0] / W
    lights = [(x * sc, y * sc, rad * sc, c, i) for x, y, rad, c, i in ENTREE_LIGHTS]
    return shade(im, (0.56, 0.48, 0.52), lights, floor=FLOOR * sc, ceil=WALL_TOP * sc, haze=((110, 70, 90), 140 * sc, 0.06), bloom=0.5, seed=seed)

# ================= Étage 6, partie 2 : la terrasse du sommet =================
def night_sky(v, r):
    v.fill([(0, 0), (W, 0), (W, 330), (0, 330)], "sky0", 0)
    for i, col in enumerate(("sky1", "sky2", "sky3")):
        y = 150 + i * 50
        v.fill([(0, y + 10 * math.sin(i)), (W, y - 6), (W, 330), (0, 330)], col, 0)
    for _ in range(90):
        x, y = r.uniform(0, W), r.uniform(0, 220)
        s = r.choice((0.8, 0.8, 1.2, 1.8))
        v.ell(x - s, y - s, x + s, y + s, (255, 250, 230), 0)
    v.ell(372, 36, 422, 86, (250, 244, 220), 0)                       # pleine lune
    for (mx, my, mr) in ((390, 52, 6), (406, 70, 4), (384, 74, 3)):
        v.ell(mx - mr, my - mr, mx + mr, my + mr, (226, 220, 200), 0)
    # traînées de fumée d'anciennes fusées
    for k in range(3):
        x = 260 + k * 190
        v.overlay([(x, 300), (x + 6, 300), (x + 20 + k * 4, 120), (x + 12 + k * 4, 120)], (200, 190, 220, 30))
    # bouquets lointains statiques (les vrais sont animés)
    for (cx, cy, rr, col) in ((560, 80, 40, (255, 180, 220)), (480, 140, 22, (180, 220, 255))):
        for k in range(16):
            a = k / 16 * 2 * math.pi
            v.stroke([(cx + math.cos(a) * rr * 0.4, cy + math.sin(a) * rr * 0.4), (cx + math.cos(a) * rr, cy + math.sin(a) * rr)], 1.2, col)

def valley(v, r):
    """Montagnes, vallée et village aux lanternes loin en contrebas"""
    pk = [(0, 250), (80, 210), (150, 236), (240, 190), (330, 228), (430, 200), (520, 236), (620, 196), (720, 232), (W, 212), (W, 330), (0, 330)]
    v.fill(pk, (52, 40, 84), 0)
    v.fill([(0, 270), (120, 252), (260, 274), (400, 256), (560, 278), (700, 258), (W, 270), (W, 330), (0, 330)], (36, 30, 64), 0)
    for _ in range(40):
        x, y = r.uniform(0, W), r.uniform(280, 326)
        v.ell(x - 1.2, y - 1.2, x + 1.2, y + 1.2, (255, 190, 110), 0)
    v.fill([(0, 300), (W, 296), (W, 330), (0, 330)], (28, 24, 50), 0)

def balustrade(v, r):
    """Garde-corps laqué rouge du dernier toit, dorures, vue au-delà"""
    top = 312
    v.shape([(-10, top - 8), (W + 10, top - 8), (W + 10, top + 2), (-10, top + 2)], "red1", 3)
    v.stroke([(0, top - 5), (W, top - 5)], 2, "red3")
    v.shape([(-10, FLOOR - 26), (W + 10, FLOOR - 26), (W + 10, FLOOR - 18), (-10, FLOOR - 18)], "red1", 3)
    for x in range(10, W, 26):
        v.shape([(x - 4, top + 2), (x + 4, top + 2), (x + 4, FLOOR - 26), (x - 4, FLOOR - 26)], "red0", 1.8)
        v.stroke([(x - 1.5, top + 4), (x - 1.5, FLOOR - 28)], 1.2, "red2")
    v.fill([(0, FLOOR - 18), (W, FLOOR - 18), (W, FLOOR - 2), (0, FLOOR - 2)], "red0", 0)
    for x in range(0, W, 130):
        v.shape([(x - 7, top - 22), (x + 7, top - 22), (x + 7, FLOOR - 2), (x - 7, FLOOR - 2)], "red1", 3)
        v.shape([(x - 10, top - 30), (x + 10, top - 30), (x + 10, top - 22), (x - 10, top - 22)], "gd1", 2)
        v.ell(x - 6, top - 42, x + 6, top - 30, "gd2", 2)

def eaves(v, r):
    """Avant-toits recourbés du toit supérieur, en haut à gauche et à droite, clochettes"""
    for s in (-1, 1):
        x0 = 0 if s < 0 else W
        pts = [(x0, 0), (x0 - s * 220, 0), (x0 - s * 200, 30), (x0 - s * 150, 52), (x0 - s * 80, 62), (x0 - s * 30, 64), (x0, 66)]
        pts = [(x0, 0), (x0 + -s * -220 * -1, 0)] if False else pts
        q = [(x if s > 0 else x, y) for x, y in pts]
        q = [(x0 + (x - x0), y) for x, y in pts]
        if s < 0:
            q = [(220 - x if False else x, y) for x, y in pts]
        v.shape([(x0, 0), (x0 + s * -1 * 0, 0)] + [], "tile1", 0) if False else None
        poly = [(x0, 0), (x0 + (220 if s < 0 else -220), 0), (x0 + (196 if s < 0 else -196), 28), (x0 + (150 if s < 0 else -150), 50), (x0 + (80 if s < 0 else -80), 60), (x0, 64)]
        tip = (x0 + (236 if s < 0 else -236), -4)
        v.shape(poly[:1] + [tip] + poly[2:], "tile1", 4)
        for k in range(1, 9):
            t = k / 9
            a = (x0 + (230 if s < 0 else -230) * (1 - t), 0)
            b = (x0 + (190 if s < 0 else -190) * (1 - t) ** 0.9, 30 + 32 * t)
            v.stroke([a, b], 2.2, "tile0")
        v.stroke([tip, poly[2], poly[3], poly[4], poly[5]], 7, "red1")
        v.stroke([tip, poly[2], poly[3], poly[4], poly[5]], 2.5, "red3")
        bx, by = poly[2]
        v.stroke([(bx, by), (bx, by + 14)], 1.6, "ink")
        v.shape([(bx - 6, by + 14), (bx + 6, by + 14), (bx + 8, by + 26), (bx - 8, by + 26)], "gd1", 2)

def gong(v, cx=300, cy=230):
    """Gong géant sur portique laqué"""
    for x in (cx - 70, cx + 70):
        v.shape([(x - 7, FLOOR), (x - 7, cy - 90), (x + 7, cy - 90), (x + 7, FLOOR)], "red1", 3)
        v.fill([(x + 2, cy - 88), (x + 5, cy - 88), (x + 5, FLOOR - 2), (x + 2, FLOOR - 2)], "red0", 0)
    v.shape([(cx - 92, cy - 102), (cx - 80, cy - 92), (cx + 80, cy - 92), (cx + 92, cy - 102), (cx + 92, cy - 88), (cx - 92, cy - 88)], "blk1", 3)
    v.stroke([(cx - 30, cy - 88), (cx - 20, cy - 56)], 2, "rope0"); v.stroke([(cx + 30, cy - 88), (cx + 20, cy - 56)], 2, "rope0")
    v.ell(cx - 56, cy - 58, cx + 56, cy + 54, "gd1", 4)
    v.ell(cx - 46, cy - 48, cx + 46, cy + 44, "gd2", 0)
    v.ell(cx - 18, cy - 20, cx + 18, cy + 16, "gd1", 2.5)
    v.ell(cx - 30, cy - 36, cx - 10, cy - 20, "gd3", 0)
    for k in range(3):
        rr = 26 + k * 7
        v.stroke([(cx + math.cos(a) * rr, cy - 2 + math.sin(a) * rr) for a in [math.pi * (0.1 + i / 16 * 0.6) for i in range(17)]], 1.2, "gd0")
    # maillet appuyé
    v.stroke([(cx + 66, FLOOR - 4), (cx + 92, FLOOR - 86)], 5, "ink"); v.stroke([(cx + 66, FLOOR - 4), (cx + 92, FLOOR - 86)], 2.8, "wood3")
    v.ell(cx + 82, FLOOR - 104, cx + 104, FLOOR - 82, "vel1", 3)

def boss_stage(v, r):
    """Estrade dorée du boss : marches, bordure de cercles, coussin et grand éventail doré derrière"""
    x0, x1, h = STAGE
    cx = (x0 + x1) / 2
    # grand éventail-soleil derrière l'estrade
    for k in range(13):
        a = math.pi + k / 12 * math.pi
        a2 = math.pi + (k + 1) / 12 * math.pi
        col = "gd1" if k % 2 == 0 else "vel1"
        v.shape([(cx, FLOOR - h - 6), (cx + math.cos(a) * 150, FLOOR - h - 6 + math.sin(a) * 150), (cx + math.cos(a2) * 150, FLOOR - h - 6 + math.sin(a2) * 150)], col, 2.5) if k < 12 else None
    v.ell(cx - 40, FLOOR - h - 46, cx + 40, FLOOR - h + 34, "gd2", 3)
    star(v, cx, FLOOR - h - 6, 22, 9, "red1", 2.5)
    # plateau
    v.shape([(x0, FLOOR), (x0 + 10, FLOOR - h), (x1 - 10, FLOOR - h), (x1, FLOOR)], "vel1", 3)
    v.shape([(x0 + 4, FLOOR - h + 2), (x0 + 8, FLOOR - h - 6), (x1 - 8, FLOOR - h - 6), (x1 - 4, FLOOR - h + 2)], "gd1", 3)
    v.stroke([(x0 + 10, FLOOR - h - 3), (x1 - 10, FLOOR - h - 3)], 2, "gd3")
    for x in range(int(x0) + 20, int(x1) - 10, 24):
        v.ell(x - 5, FLOOR - h / 2 - 5, x + 5, FLOOR - h / 2 + 5, "gd1", 2)
    # marches devant
    for k in range(2):
        v.shape([(cx - 50 + k * 10, FLOOR - k * 12), (cx - 50 + k * 10, FLOOR - 12 - k * 12), (cx + 50 - k * 10, FLOOR - 12 - k * 12), (cx + 50 - k * 10, FLOOR - k * 12)], "vel2", 2.5)
        v.stroke([(cx - 48 + k * 10, FLOOR - 11 - k * 12), (cx + 48 - k * 10, FLOOR - 11 - k * 12)], 1.6, "gd2")

def mortar_rack(v, r, x, n=4, tilt=0.18):
    """Batterie de mortiers à fusées (tubes en bambou cerclés), mèches"""
    v.shape([(x - n * 11 - 6, FLOOR), (x - n * 11 - 6, FLOOR - 20), (x + n * 11 + 6, FLOOR - 20), (x + n * 11 + 6, FLOOR)], "plank2", 3)
    grain_rect(v, r, x - n * 11 - 3, FLOOR - 18, x + n * 11 + 3, FLOOR - 3, "plank1", None, n=2, knot_p=0.4)
    tops = []
    for k in range(n):
        bx = x - n * 11 + 11 + k * 22
        a = tilt * (1 if k % 2 else -1) * 0.5 + tilt
        L = 64 + (k % 2) * 12
        tx, ty = bx + math.sin(a) * L, FLOOR - 20 - math.cos(a) * L
        nx, ny = math.cos(a) * 9, math.sin(a) * 9
        v.shape([(bx - nx, FLOOR - 20 - ny), (tx - nx, ty - ny), (tx + nx, ty + ny), (bx + nx, FLOOR - 20 + ny)], (150, 170, 90), 3)
        for t in (0.3, 0.7):
            px, py = bx + (tx - bx) * t, FLOOR - 20 + (ty - FLOOR + 20) * t
            v.stroke([(px - nx, py - ny), (px + nx, py + ny)], 3, "rope0")
        v.ell(tx - 9, ty - 4, tx + 9, ty + 4, (40, 30, 30), 2)
        tops.append((tx, ty))
    v.curve((x - n * 11, FLOOR - 10), (x, FLOOR + 6), (x + n * 11 + 30, FLOOR - 4), 1.6, "ink")
    return tops

def rocket_launcher(v, r, x):
    """Rampe de fusées inclinée sur chevalet"""
    v.stroke([(x - 20, FLOOR), (x + 10, FLOOR - 90)], 5, "ink"); v.stroke([(x - 20, FLOOR), (x + 10, FLOOR - 90)], 3, "wood3")
    v.stroke([(x + 30, FLOOR), (x + 10, FLOOR - 90)], 5, "ink"); v.stroke([(x + 30, FLOOR), (x + 10, FLOOR - 90)], 3, "wood3")
    v.shape([(x - 34, FLOOR - 40), (x + 50, FLOOR - 104), (x + 56, FLOOR - 96), (x - 28, FLOOR - 32)], "wood2", 3)
    for k in range(4):
        rocket(v, x - 18 + k * 18, FLOOR - 50 - k * 14, a=0.92, L=40, col=("red1", "gd1")[k % 2])

def sommet(seed=121, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    night_sky(v, r)
    valley(v, r)
    eaves(v, r)
    balustrade(v, r)
    E.floor(v, r)
    gong(v)
    boss_stage(v, r)
    fuses = mortar_rack(v, r, 80, 4) + mortar_rack(v, r, 760, 2, -0.2)
    rocket_launcher(v, r, 420)
    rocket_crate(v, r, 220, 56, 32, 4)
    for x, y in BRAZIERS:
        brazier(v, x, FLOOR, flames=not anim)
    # bannières qui pendent des avant-toits
    for (x, col) in ((190, "vel1"), (610, "vel1")):
        v.stroke([(x, 50), (x, 64)], 2, "ink")
        v.shape([(x - 16, 64), (x + 16, 64), (x + 16, 180), (x, 196), (x - 16, 180)], col, 3)
        v.fill([(x + 6, 66), (x + 14, 66), (x + 14, 178), (x + 6, 186)], "vel0", 0)
        star(v, x, 110, 10, 4, "gd2", 2)
        for yy in (140, 158):
            v.stroke([(x - 12, yy), (x + 12, yy)], 2, "gd1")
    if not anim:
        for x in (120, 680):
            ch(v, x, 96, 11)
    return v, fuses

LIGHTS = lambda: [(x, y - 30, 120, (255, 150, 70), 0.9) for x, y in BRAZIERS] + [
    (120, 96, 70, (255, 170, 90), 0.45), (680, 96, 70, (255, 170, 90), 0.45), (397, 61, 150, (200, 210, 255), 0.25)]

def light(im, seed=15):
    """Shader : nuit au sommet, braseros, deux projecteurs dorés croisés sur l'estrade"""
    sc = im.size[0] / W
    shp = (im.size[1], im.size[0])
    cx = (STAGE[0] + STAGE[1]) / 2
    ex = cone(shp, (300 * sc, 0), (cx * sc, (FLOOR - STAGE[2]) * sc), 70 * sc, (255, 220, 140), 0.45, blur=14 * sc) + \
         cone(shp, (800 * sc, 0), (cx * sc, (FLOOR - STAGE[2]) * sc), 70 * sc, (255, 220, 140), 0.45, blur=14 * sc)
    lights = [(x * sc, y * sc, rad * sc, c, i) for x, y, rad, c, i in LIGHTS()]
    out = shade(im, (0.48, 0.46, 0.66), lights, floor=FLOOR * sc, ceil=-100, haze=None, bloom=0.55, seed=seed, extra=ex)
    out = beam(out, (300, 0), (cx, FLOOR - STAGE[2]), 70, 0.10, col=(255, 226, 160))
    return beam(out, (800, 0), (cx, FLOOR - STAGE[2]), 70, 0.10, col=(255, 226, 160))


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    light_entree(entree6().hd()).save(out + "/etage6_entree.png")
    v, fuses = sommet()
    light(v.hd()).save(out + "/etage6_sommet.png")
