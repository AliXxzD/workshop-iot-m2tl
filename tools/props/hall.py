# Étage 1, partie 1 : le hall d'entrée du temple (juste après le portail) et le grand escalier qui monte
# vers l'atelier du charpentier (partie 2). Cartoon HD 800x480 - contenu généré à l'aide de l'IA
import math, random
import numpy as np
from PIL import Image, ImageFilter
from ink import Ink, P
import etage1 as E
from etage1 import W, H, FLOOR, WALL_TOP, ch, pillar
from wood import grain_seg, grain_rect, nail_heads, scratches
from lighting import _arr, _img, _screen

STAIR_X0, STAIR_X1, STAIR_TOP = 452, 800, WALL_TOP + 6

def entrance(v, r):
    """Portail vu de l'intérieur : vantaux ouverts, lumière du couchant dehors"""
    x0, x1, top = 0, 118, 120
    v.fill([(x0, top), (x1, top), (x1, FLOOR), (x0, FLOOR)], (255, 186, 120), 0)
    v.fill([(x0, top), (x1, top), (x1, 210), (x0, 230)], (244, 140, 130), 0)
    v.fill([(x0, 250), (x1, 236), (x1, FLOOR), (x0, FLOOR)], (255, 214, 150), 0)
    v.fill([(x0, 300), (40, 286), (80, 296), (x1, 282), (x1, FLOOR), (x0, FLOOR)], (196, 120, 150), 0)    # montagnes au loin
    v.fill([(x0, 350), (x1, 344), (x1, FLOOR), (x0, FLOOR)], (230, 140, 180), 0)                        # sakura de la cour
    for k in range(9):
        x, y = r.uniform(4, 110), r.uniform(320, 360)
        v.ell(x - 7, y - 5, x + 7, y + 5, (246, 170, 200), 0)
    v.fill([(x0, FLOOR - 22), (x1, FLOOR - 22), (x1, FLOOR), (x0, FLOOR)], (210, 180, 170), 0)          # escalier de pierre dehors
    # chambranle + linteau
    v.shape([(x1, top - 10), (x1 + 16, top - 10), (x1 + 16, FLOOR), (x1, FLOOR)], "wood2", 4)
    grain_rect(v, r, x1 + 3, top, x1 + 13, FLOOR - 4, "wood1", "wood3", vertical=True, n=2)
    v.shape([(-10, top - 22), (x1 + 22, top - 22), (x1 + 22, top - 4), (-10, top - 4)], "wood2", 4)
    grain_rect(v, r, -6, top - 19, x1 + 18, top - 7, "wood1", "wood3", n=2, knot_p=1.0)
    # vantail ouvert vers l'intérieur (en biais), clous dorés, anneau
    a, b = x1 + 16, x1 + 60
    v.shape([(a, top - 4), (b, top + 14), (b, FLOOR + 6), (a, FLOOR)], "red1", 4)
    v.fill([(a + (b - a) * 0.55, top + 4), (b, top + 14), (b, FLOOR + 6), (a + (b - a) * 0.55, FLOOR + 3)], "red0", 0)
    for yy in range(top + 20, FLOOR - 10, 26):
        for k in range(3):
            f = (k + 1) / 4
            v.ell(a + (b - a) * f - 2, yy + 18 * f - 2, a + (b - a) * f + 2, yy + 18 * f + 2, "gold1", 1.5)
    v.ell(a + 22, 262, a + 34, 276, (0, 0, 0, 0), 0)
    ring = [(a + 28 + math.cos(q / 12 * 6.28) * 6, 272 + math.sin(q / 12 * 6.28) * 7) for q in range(13)]
    v.stroke(ring, 4.5, "ink"); v.stroke(ring, 2.5, "gold1")

def byobu(v, r, x0=166, x1=424, y0=156, y1=306):
    """Paravent doré à 6 panneaux : montagnes, vagues et grue peintes (sans texte)"""
    n = 6
    pw = (x1 - x0) / n
    v.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (40, 24, 30), 4)
    for i in range(n):
        a, b = x0 + i * pw + 3, x0 + (i + 1) * pw - 3
        light = i % 2 == 0
        v.fill([(a, y0 + 4), (b, y0 + 4), (b, y1 - 4), (a, y1 - 4)], (238, 196, 92) if light else (214, 168, 70), 0)
        for k in range(4):        # feuilles d'or carrées
            yy = y0 + 10 + k * 18
            v.stroke([(a + 2, yy), (b - 2, yy)], 1, (200, 150, 60))
    # peinture continue par-dessus les panneaux
    mt = [(x0 + 4, 260), (x0 + 40, 214), (x0 + 70, 236), (x0 + 110, 186), (x0 + 150, 230), (x0 + 190, 208), (x1 - 30, 244), (x1 - 4, 232), (x1 - 4, y1 - 4), (x0 + 4, y1 - 4)]
    v.fill(mt, (84, 120, 140), 0)
    v.fill([(x0 + 100, 196), (x0 + 110, 186), (x0 + 122, 198), (x0 + 112, 194)], (250, 250, 250), 0)
    v.fill([(x0 + 4, 270), (x1 - 4, 264), (x1 - 4, y1 - 4), (x0 + 4, y1 - 4)], (40, 70, 120), 0)
    for k in range(7):            # vagues stylisées
        cx = x0 + 20 + k * 36
        for j in range(3):
            v.curve((cx - 14 + j * 4, 284 + j * 6), (cx + j * 4, 270 + j * 6), (cx + 14 + j * 4, 284 + j * 6), 2, (232, 236, 246))
    v.ell(x0 + 200, 172, x0 + 230, 196, "red1", 0)         # soleil
    # grue en vol
    gx, gy = x0 + 60, 182
    v.fill([(gx - 16, gy + 2), (gx, gy - 4), (gx + 18, gy - 10), (gx + 6, gy + 2), (gx + 24, gy + 4), (gx, gy + 6)], (250, 250, 250), 0)
    v.stroke([(gx - 16, gy + 2), (gx - 24, gy + 4)], 1.5, "ink")
    v.ell(gx - 2, gy - 2, gx + 2, gy + 2, "red1", 0)
    # charnières et cadre laqué
    for i in range(1, n):
        x = x0 + i * pw
        v.stroke([(x, y0), (x, y1)], 3, (40, 24, 30))
        for yy in (y0 + 16, y1 - 16):
            v.ell(x - 2.5, yy - 2.5, x + 2.5, yy + 2.5, "gold1", 1)
    v.stroke([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], 4, (40, 24, 30))
    # pieds
    for x in (x0 + 10, x1 - 10):
        v.shape([(x - 6, y1), (x + 6, y1), (x + 6, FLOOR), (x - 6, FLOOR)], (40, 24, 30), 2)

def taiko(v, r, x=388, base=FLOOR):
    """Grand tambour taiko sur son support"""
    cy = base - 58; rr = 40
    for s in (-1, 1):
        v.stroke([(x + s * 34, base), (x + s * 20, cy + 10)], 10, "ink"); v.stroke([(x + s * 34, base), (x + s * 20, cy + 10)], 6, "wood1")
    v.shape([(x - 44, base - 6), (x + 44, base - 6), (x + 44, base), (x - 44, base)], "wood1", 3)
    v.ell(x - rr, cy - rr, x + rr, cy + rr, (150, 60, 40), 4)
    v.ell(x - rr * 0.78, cy - rr * 0.78, x + rr * 0.78, cy + rr * 0.78, (236, 214, 170), 3)
    v.ell(x - rr * 0.6, cy - rr * 0.6, x + rr * 0.2, cy + rr * 0.2, (248, 232, 196), 0)
    # tomoe (motif tourbillon)
    for k in range(3):
        a = k * 2.094
        px, py = x + math.cos(a) * 9, cy + math.sin(a) * 9
        v.ell(px - 7, py - 7, px + 7, py + 7, "red1", 0)
        v.curve((px, py), (x + math.cos(a + 1.0) * 18, cy + math.sin(a + 1.0) * 18), (x + math.cos(a + 1.9) * 16, cy + math.sin(a + 1.9) * 16), 4, "red1")
    for k in range(16):           # clous du fût
        a = k / 16 * 6.283
        v.ell(x + math.cos(a) * rr * 0.89 - 1.6, cy + math.sin(a) * rr * 0.89 - 1.6, x + math.cos(a) * rr * 0.89 + 1.6, cy + math.sin(a) * rr * 0.89 + 1.6, "gold1", 0)
    # baguettes posées
    v.stroke([(x - 30, base - 2), (x + 4, base - 12)], 4, "ink"); v.stroke([(x - 30, base - 2), (x + 4, base - 12)], 2.4, "wood3")

def incense(v, x=300, base=FLOOR, smoke=True):
    """Brûle-parfum en bronze sur socle, fumée"""
    v.shape([(x - 18, base), (x - 14, base - 22), (x + 14, base - 22), (x + 18, base)], "st2", 3)
    v.shape([(x - 22, base - 22), (x - 16, base - 44), (x + 16, base - 44), (x + 22, base - 22)], (110, 90, 60), 3)
    v.fill([(x + 6, base - 42), (x + 15, base - 42), (x + 20, base - 24), (x + 8, base - 24)], (80, 64, 44), 0)
    v.ell(x - 6, base - 40, x + 6, base - 30, "gold1", 2)
    for s in (-1, 1):
        v.ell(x + s * 22 - 4, base - 40, x + s * 22 + 4, base - 30, (110, 90, 60), 2)
    for k in range(3):
        sx = x - 4 + k * 4
        v.stroke([(sx, base - 44), (sx, base - 58)], 1.6, "red1")
        v.ell(sx - 1.2, base - 60, sx + 1.2, base - 57, (255, 160, 80), 0)
    for j, (col, w) in enumerate(() if not smoke else(((214, 200, 216), 3.2), ((240, 232, 240), 1.6))):
        sm = [(x + 5 * math.sin(t / 9) * (t / 70) + t * 0.08, base - 60 - t) for t in range(0, 80, 3)]
        v.stroke(sm, w, col)

def grand_stairs(v, r):
    """Grand escalier latéral vers l'atelier : limon sculpté, marches avec tapis rouge, rampe laquée, dessous fermé"""
    x0, x1, top = STAIR_X0, STAIR_X1 + 40, STAIR_TOP
    n = 15
    run = (x1 - x0) / n; rise = (FLOOR - top) / n
    # dessous de l'escalier : panneaux + jarres de saké rangées
    v.fill([(x0 + 40, FLOOR), (x1, top + 40), (x1, FLOOR)], (64, 34, 32), 0)
    for k in range(4):
        jx = x0 + 150 + k * 40
        if jx > W:
            break
        jy = FLOOR
        v.shape([(jx - 12, jy), (jx - 15, jy - 18), (jx - 8, jy - 30), (jx + 8, jy - 30), (jx + 15, jy - 18), (jx + 12, jy)], (120, 70, 50), 3)
        v.fill([(jx + 4, jy - 28), (jx + 8, jy - 30), (jx + 15, jy - 18), (jx + 12, jy - 2), (jx + 5, jy - 2)], (90, 50, 38), 0)
        v.shape([(jx - 9, jy - 30), (jx + 9, jy - 30), (jx + 7, jy - 36), (jx - 7, jy - 36)], "paper", 2)
        v.stroke([(jx - 9, jy - 31), (jx + 9, jy - 31)], 2, "rope0")
    # marches
    for k in range(n):
        sx = x0 + k * run; sy = FLOOR - (k + 1) * rise
        v.shape([(sx, sy), (sx + run + 6, sy), (sx + run + 6, sy + rise), (sx, sy + rise)], "plank2", 3)
        grain_rect(v, r, sx + 2, sy + 2, sx + run + 4, sy + rise - 1, "plank1", None, n=1, knot_p=0.15, w=1)
        v.stroke([(sx + 1, sy + 1.5), (sx + run + 5, sy + 1.5)], 2, "plank3")
        # tapis rouge qui couvre le giron et retombe sur le nez de marche
        v.shape([(sx + 2, sy - 3), (sx + run + 4, sy - 3), (sx + run + 4, sy + 3), (sx + 2, sy + 3)], "red1", 2)
        v.stroke([(sx + 4, sy - 1.5), (sx + run + 2, sy - 1.5)], 1.6, "red3")
        v.ell(sx + run - 1, sy - 1.5, sx + run + 3, sy + 2.5, "gold1", 1)            # tringle dorée
    # limon avant sculpté (côté visible)
    lim = [(x0 - 8, FLOOR), (x0 + 30, FLOOR), (x1 + 10, top + 30), (x1 + 10, top - 4), (x1 - 20, top - 4)]
    v.shape([(x0 - 6, FLOOR), (x0 + 28, FLOOR), (x1 + 10, top + 34), (x1 + 10, top + 4)], "wood2", 4)
    grain_seg(v, r, (x0 + 10, FLOOR - 6), (x1 + 6, top + 18), 9, "wood1", "wood3", n=4, knot_p=1.0, w=1.3)
    for k in range(1, 6):        # fleurons dorés le long du limon
        t = k / 6
        cx, cy = x0 + 11 + (x1 - x0) * t, FLOOR - 6 - (FLOOR - top - 18) * t
        v.ell(cx - 4, cy - 4, cx + 4, cy + 4, "gold1", 2)
        v.ell(cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5, "gold2", 0)
    # balustres + main courante laquée + poteau de départ à giboshi
    rail = lambda t: (x0 + 4 + (x1 - x0) * t, FLOOR - 70 - (FLOOR - top) * t)
    foot = lambda t: (x0 + 10 + (x1 - x0) * t, FLOOR - 10 - (FLOOR - top - 4) * t)
    for k in range(1, 16):
        t = k / 15
        a, b = foot(t), rail(t)
        v.stroke([a, b], 6, "ink"); v.stroke([a, b], 3.2, "red1" if k % 2 else "red0")
    v.stroke([rail(0), rail(1.1)], 12, "ink"); v.stroke([rail(0), rail(1.1)], 7, "red1")
    v.stroke([(rail(0)[0] + 2, rail(0)[1] - 2), (rail(1.1)[0] + 2, rail(1.1)[1] - 2)], 2, "red3")
    px = x0 + 2
    v.shape([(px - 9, FLOOR), (px + 9, FLOOR), (px + 9, FLOOR - 82), (px - 9, FLOOR - 82)], "red1", 4)
    v.fill([(px + 3, FLOOR - 80), (px + 8, FLOOR - 80), (px + 8, FLOOR - 2), (px + 3, FLOOR - 2)], "red0", 0)
    v.shape([(px - 11, FLOOR - 26), (px + 11, FLOOR - 26), (px + 11, FLOOR), (px - 11, FLOOR)], "blk1", 3)
    v.shape([(px - 12, FLOOR - 30), (px + 12, FLOOR - 30), (px + 12, FLOOR - 25), (px - 12, FLOOR - 25)], "gold1", 2)
    v.shape([(px - 11, FLOOR - 86), (px + 11, FLOOR - 86), (px + 11, FLOOR - 80), (px - 11, FLOOR - 80)], "gold1", 2)
    v.ell(px - 10, FLOOR - 104, px + 10, FLOOR - 84, "gold1", 3)
    v.shape([(px - 3, FLOOR - 102), (px, FLOOR - 114), (px + 3, FLOOR - 102)], "gold1", 2)
    v.ell(px - 6, FLOOR - 100, px - 1, FLOOR - 94, "gold2", 0)
    # trémie lumineuse au plafond (vers l'atelier)
    v.fill([(STAIR_X1 - 150, 0), (W, 0), (W, WALL_TOP - 2), (STAIR_X1 - 150, WALL_TOP - 2)], (26, 14, 20), 0)
    v.fill([(STAIR_X1 - 120, 0), (W, 0), (W, 46), (STAIR_X1 - 120, 46)], (255, 196, 120), 0)

def carpet(v):
    """Tapis rouge du portail jusqu'au pied de l'escalier"""
    v.shape([(96, FLOOR - 1), (STAIR_X0 + 4, FLOOR - 1), (STAIR_X0 + 4, FLOOR + 9), (96, FLOOR + 9)], "red1", 2)
    v.stroke([(100, FLOOR + 1), (STAIR_X0, FLOOR + 1)], 1.6, "gold1")
    v.stroke([(100, FLOOR + 7), (STAIR_X0, FLOOR + 7)], 1.6, "gold0")

def banner(v, x, y0=124, y1=290):
    v.stroke([(x - 18, y0), (x + 18, y0)], 6, "ink"); v.stroke([(x - 18, y0), (x + 18, y0)], 3, "gold1")
    v.shape([(x - 14, y0 + 2), (x + 14, y0 + 2), (x + 14, y1), (x, y1 + 12), (x - 14, y1)], "red1", 3)
    v.fill([(x + 6, y0 + 4), (x + 13, y0 + 4), (x + 13, y1 - 1), (x + 6, y1 + 4)], "red0", 0)
    v.ell(x - 9, y0 + 24, x + 9, y0 + 42, "gold1", 2)
    v.ell(x - 3, y0 + 26, x + 3, y0 + 32, "red1", 0); v.ell(x - 4, y0 + 30, x + 4, y0 + 39, "red1", 0)
    for k in range(3):
        v.stroke([(x - 10, y0 + 60 + k * 14), (x + 10, y0 + 60 + k * 14)], 2, "gold1")
    v.ell(x - 3, y1 + 8, x + 3, y1 + 16, "gold1", 1.5)

def hall(seed=21, anim=False):
    v = Ink(W, H, seed)
    r = random.Random(seed)
    E.ceiling(v, r)
    E.back_wall(v, r)
    byobu(v, r)
    for x in (150, 440):
        pillar(v, x)
    banner(v, 470); banner(v, 640)
    for x in (560, 720):
        pillar(v, x)
    E.floor(v, r)
    carpet(v)
    entrance(v, r)
    incense(v, 300, smoke=not anim)
    taiko(v, r, 386)
    grand_stairs(v, r)
    if not anim:
        for x in (230, 360, 600):
            ch(v, x, 112, 11)
    return v

def light(im, seed=5):
    """Lumière chaude du portail (gauche) qui s'étale sur le sol, lanternes, lueur de la trémie, coins sombres"""
    s = _arr(im)
    rgb = s[..., :3]
    Hh, Ww = rgb.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    shaft = ((xx < 118 + (yy - 120) * 1.4) & (yy > 120) & (yy < FLOOR + 16) & (xx > 100)).astype(np.float32) * 0.28
    shaft *= np.clip(1 - (xx - 118) / 420, 0, 1)
    sh = Image.fromarray((shaft * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))
    rgb = _screen(rgb, (255, 180, 110), np.asarray(sh).astype(np.float32) / 255)
    for (lx, ly, a, rad) in ((230, 112, 0.3, 90), (360, 112, 0.3, 90), (600, 112, 0.3, 90), (740, 30, 0.45, 140), (60, 280, 0.35, 160)):
        d = np.hypot(xx - lx, (yy - ly) * 1.1)
        rgb = _screen(rgb, (255, 160, 80), a * np.exp(-(d / rad) ** 2))
    vig = np.clip(1 - (((xx - Ww / 2) / (Ww * 0.75)) ** 2 + ((yy - Hh * 0.45) / (Hh * 0.9)) ** 2), 0, 1) ** 0.35
    rgb = rgb * (0.72 + 0.28 * vig[..., None])
    rng = np.random.default_rng(seed)
    rgb += rng.uniform(-1.2, 1.2, rgb.shape).astype(np.float32) / 255
    s[..., :3] = np.clip(rgb, 0, 1)
    return _img(s)

if __name__ == "__main__":
    import sys
    light(hall().hd()).save(sys.argv[1] if len(sys.argv) > 1 else "hall.png")
