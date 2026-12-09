# Fond lointain HD cartoon : ciel du couchant, soleil, nuages, mont enneigé, chaînes en couches - contenu généré à l'aide de l'IA
import math, random
from ink import Ink, P
from mountains import massif, faceted
from nature import cumulus, stratus, conifer, broadleaf
from ground import ground

P.update(
    sky0=(48, 26, 84), sky1=(72, 36, 112), sky2=(110, 50, 140), sky3=(160, 64, 150),
    sky4=(214, 90, 140), sky5=(242, 134, 110), sky6=(252, 182, 96),
    sun0=(252, 170, 60), sun1=(255, 214, 110), sun2=(255, 238, 170),
    cl0=(170, 74, 140), cl1=(226, 120, 160), cl2=(250, 172, 172), cl3=(255, 214, 200),
    far0=(150, 92, 160), far1=(176, 112, 172), far2=(198, 140, 184),
    mt0=(84, 56, 128), mt1=(110, 78, 152), mt2=(140, 106, 178), snow0=(196, 186, 232), snow1=(244, 238, 252),
    mid0=(62, 42, 100), mid1=(82, 58, 124), mid2=(104, 78, 146),
    near0=(36, 30, 66), near1=(50, 44, 86), near2=(68, 62, 108), leaf0=(40, 66, 70), leaf1=(56, 94, 78), leaf2=(84, 128, 84),
)

def wavy_band(v, y, amp, col, seed, W=800):
    r = random.Random(seed)
    pts = [(0, 480), (0, y)]
    x = 0
    while x < W:
        x += r.uniform(60, 120)
        pts.append((min(x, W), y + r.uniform(-amp, amp)))
    pts.append((W, 480))
    v.fill(pts, col, 0)

def cloud(v, x, y, w, h, seed):
    """Nuage cartoon : lobes ronds fusionnés, contour encré continu, base plate, ventre ombré, reflets"""
    r = random.Random(seed)
    n = max(4, int(w / 30))
    lobes = []
    for i in range(n):
        t = i / (n - 1)
        rr = h * (0.38 + 0.42 * math.sin(t * math.pi)) + r.uniform(-2, 3)
        lobes.append((x + t * w, y + h - rr * 0.8, rr))
    ow = 5
    base = (x - h * 0.2, y + h - h * 0.35, x + w + h * 0.2, y + h)
    for lx, ly, lr in lobes:
        v.ell(lx - lr - ow / 2, ly - lr - ow / 2, lx + lr + ow / 2, ly + lr + ow / 2, "ink", 0)
    v.ell(base[0] - ow / 2, base[1] - ow / 2, base[2] + ow / 2, base[3] + ow / 2, "ink", 0)
    v.fill([(base[0] + h * 0.15, y + h - h * 0.2), (base[2] - h * 0.15, y + h - h * 0.2), (base[2] - h * 0.15, y + h + ow / 2), (base[0] + h * 0.15, y + h + ow / 2)], "ink", 0)
    v.ell(*base, "cl0", 0)
    for lx, ly, lr in lobes:
        v.ell(lx - lr, ly - lr, lx + lr, ly + lr, "cl1", 0)
    v.fill([(base[0] + h * 0.15, y + h - h * 0.14), (base[2] - h * 0.15, y + h - h * 0.14), (base[2] - h * 0.15, y + h), (base[0] + h * 0.15, y + h)], "cl0", 0)
    for lx, ly, lr in lobes:
        v.ell(lx - lr * 0.75, ly - lr * 0.9, lx + lr * 0.35, ly + lr * 0.05, "cl2", 0)
    lx, ly, lr = lobes[1]
    v.curve((lx - lr * 0.55, ly - lr * 0.2), (lx - lr * 0.35, ly - lr * 0.7), (lx + lr * 0.1, ly - lr * 0.8), 4, "cl3")

def mountain_range(v, base, peaks, fill, shade, ow, seed, snow=None, ridge=True):
    r = random.Random(seed)
    pts = [(-10, base)]
    for (px, py) in peaks:
        pts.append((px + r.uniform(-4, 4), py))
    pts.append((810, base))
    # sous-pics irréguliers entre les sommets
    full = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        for t in (0.33, 0.66):
            mx = a[0] + (b[0] - a[0]) * t
            my = a[1] + (b[1] - a[1]) * t + r.uniform(-10, 14)
            full.append((mx, my))
        full.append(b)
    full.append((810, 480)); full.append((-10, 480))
    v.shape(full, fill, ow, 0.6)
    # faces ombrées (versant droit de chaque sommet)
    for (px, py) in peaks:
        v.fill([(px, py + 2), (px + 70, base), (px + 18, base), (px + 4, py + 30)], shade, 0)
        if ridge:
            v.stroke([(px + 1, py + 6), (px - 8, py + 40), (px - 2, py + 70)], max(2, ow - 2), shade)
        if snow:
            s = 16
            v.shape([(px - s * 1.3, py + s * 1.4), (px, py), (px + s * 1.4, py + s * 1.6), (px + s * 0.7, py + s * 1.3),
                     (px + s * 0.2, py + s * 1.9), (px - s * 0.4, py + s * 1.3), (px - s * 0.9, py + s * 1.8)], snow, ow - 1, 0)

def fuji(v, cx, base, h, hw):
    top = base - h
    body = [(cx - hw, base), (cx - hw * 0.55, base - h * 0.35), (cx - 26, top + 6), (cx - 14, top), (cx + 14, top), (cx + 26, top + 6),
            (cx + hw * 0.55, base - h * 0.35), (cx + hw, base)]
    v.shape(body, "mt1", 6, 0.8)
    v.fill([(cx + 4, top + 2), (cx + 26, top + 6), (cx + hw * 0.55, base - h * 0.35), (cx + hw - 4, base), (cx + hw * 0.2, base)], "mt0", 0)
    for dx in (-0.35, -0.15, 0.25, 0.45):                      # ravines
        v.curve((cx + dx * hw * 0.3, top + 40), (cx + dx * hw * 0.7, base - h * 0.45), (cx + dx * hw, base - 10), 3, "mt0" if dx < 0 else "mid0")
    v.curve((cx - hw * 0.7, base - h * 0.22), (cx - hw * 0.45, base - h * 0.42), (cx - 30, top + 30), 4, "mt2")
    # calotte de neige à coulures
    sh = h * 0.26
    cap = [(cx - 14, top), (cx + 14, top), (cx + 26, top + 6), (cx + 26 + sh * 0.95, top + sh)]
    n = 9
    for i in range(1, n):
        t = i / n
        xx = cx + 26 + sh * 0.95 - t * (52 + sh * 1.9)
        cap.append((xx, top + sh + (22 if i % 2 else -6) + (12 if i in (3, 6) else 0)))
    cap += [(cx - 26 - sh * 0.95, top + sh), (cx - 26, top + 6)]
    v.shape(cap, "snow1", 6, 0)
    v.fill([(cx + 4, top + 3), (cx + 26, top + 7), (cx + 24 + sh * 0.9, top + sh), (cx + sh * 0.5, top + sh + 14), (cx + 10, top + sh * 0.6)], "snow0", 0)
    v.curve((cx - 30, top + 26), (cx - 22, top + 12), (cx - 10, top + 6), 4, (255, 255, 255))
    for k in (-0.5, 0, 0.4):
        v.stroke([(cx + k * 30, top + 8), (cx + k * 60, top + sh * 0.8)], 3, "snow0")

def pines(v, base_pts, col, outline=4, seed=3):
    r = random.Random(seed)
    for x, y in base_pts:
        h = r.uniform(26, 44); w = h * 0.42
        tri = [(x - w, y), (x - w * 0.5, y - h * 0.4), (x - w * 0.75, y - h * 0.4), (x - w * 0.25, y - h * 0.75), (x - w * 0.45, y - h * 0.75), (x, y - h),
               (x + w * 0.45, y - h * 0.75), (x + w * 0.25, y - h * 0.75), (x + w * 0.75, y - h * 0.4), (x + w * 0.5, y - h * 0.4), (x + w, y)]
        v.shape(tri, col, outline, 0)

def backdrop(seed=11, sun_xy=(176, 214), sun_r=62):
    W, H = 800, 480
    v = Ink(W, H, seed)
    r = random.Random(seed)
    # ciel en bandes ondulées
    v.fill([(0, 0), (W, 0), (W, H), (0, H)], "sky0", 0)
    for i, (y, col) in enumerate(((60, "sky1"), (112, "sky2"), (164, "sky3"), (214, "sky4"), (262, "sky5"), (306, "sky6"))):
        wavy_band(v, y, 7, col, seed + i)
    for _ in range(26):                                        # étoiles
        x, y = r.uniform(10, 790), r.uniform(50, 120)
        rr = r.choice((1.5, 2, 3))
        v.ell(x - rr, y - rr, x + rr, y + rr, "cl3", 0)
    for x, y in ((120, 70), (660, 84)):                        # étoiles scintillantes
        v.stroke([(x - 7, y), (x + 7, y)], 3, "sun2"); v.stroke([(x, y - 7), (x, y + 7)], 3, "sun2")
    # soleil : halo plat + disque rayé
    sx, sy = sun_xy
    v.overlay_ell(sx - sun_r - 40, sy - sun_r - 40, sx + sun_r + 40, sy + sun_r + 40, (255, 200, 110, 60))
    v.ell(sx - sun_r, sy - sun_r, sx + sun_r, sy + sun_r, "sun1", 5)
    v.ell(sx - sun_r + 10, sy - sun_r + 10, sx + sun_r * 0.4, sy + sun_r * 0.2, "sun2", 0)
    for k, yy in enumerate(range(int(sy + 14), int(sy + sun_r), 13)):
        hw = math.sqrt(max(0, sun_r ** 2 - (yy - sy) ** 2)) - 2
        v.fill([(sx - hw, yy), (sx + hw, yy), (sx + hw, yy + 3 + k * 1.4), (sx - hw, yy + 3 + k * 1.4)], "sky5", 0)
    # nuages
    cumulus(v, 400, 132, 220, 86, seed + 21)
    cumulus(v, 680, 170, 200, 78, seed + 22)
    cumulus(v, 70, 130, 120, 46, seed + 23)
    stratus(v, sx - 70, sx + 140, sy + 34, 8, seed + 24)
    stratus(v, 520, 790, 236, 7, seed + 25)
    # plan 4 : crêtes lointaines, facettes teintées par la brume
    faceted(v, [(-10, 300), (80, 248), (170, 280), (260, 236), (340, 274), (440, 250), (540, 262), (620, 230), (720, 260), (810, 244)], 380,
            seed + 31, snowline=262, grassline=999, ow=3, levels=5, tint=(214, 150, 196, 0.55))
    v.overlay([(0, 250), (800, 250), (800, 480), (0, 480)], (214, 150, 190, 50))
    # plan 3 : grand massif gris enneigé (pic principal)
    faceted(v, [(150, 440), (210, 340), (260, 280), (300, 230), (336, 246), (372, 176), (402, 196), (436, 140), (470, 172), (510, 186), (552, 232), (610, 280), (680, 350), (740, 440)], 440,
            seed + 37, snowline=232, grassline=360, ow=5, levels=9, tint=(150, 110, 170, 0.18))
    mist = [(0, 480), (0, 380)] + [(x, 372 + 8 * math.sin(x / 37) + 5 * math.sin(x / 13)) for x in range(0, 801, 10)] + [(800, 480)]
    v.overlay(mist, (226, 160, 196, 55))                        # brume de vallée
    # plan 2 : contreforts latéraux, pentes vertes
    faceted(v, [(-20, 320), (40, 270), (96, 296), (150, 258), (210, 330), (270, 440)], 440, seed + 41, snowline=286, grassline=340, ow=5, levels=8, tint=(120, 90, 150, 0.12))
    faceted(v, [(540, 440), (610, 330), (676, 268), (716, 290), (768, 252), (820, 296)], 440, seed + 43, snowline=284, grassline=344, ow=5, levels=8, tint=(120, 90, 150, 0.12))
    # forêts de sapins à la base des montagnes (plus petits et brumeux au loin)
    for i in range(26):
        x = 10 + i * 31 + r.uniform(-8, 8)
        if 250 < x < 560 and i % 2:
            continue
        conifer(v, x, 400 + r.uniform(-4, 6), r.uniform(34, 52), seed + 100 + i, 3, (150, 110, 170, 0.25))
    # collines proches
    hills = [(-10, 480), (-10, 420), (90, 400), (210, 414), (330, 404), (450, 420), (560, 400), (690, 410), (810, 396), (810, 480)]
    v.shape(hills, "near1", 5, 0.6)
    v.fill([(330, 408), (450, 424), (560, 404), (600, 480), (360, 480)], "near0", 0)
    # arbres proches : feuillus et grands sapins
    for k, (x, kind, hh) in enumerate(((30, "b", 96), (120, "c", 110), (190, "b", 78), (590, "b", 88), (660, "c", 120), (740, "b", 100))):
        y = 430 + r.uniform(-6, 6)
        (broadleaf if kind == "b" else conifer)(v, x, y, hh, seed + 200 + k, 4)
    ground(v)
    # oiseaux
    for x, y, s in ((500, 170, 1), (526, 160, 0.8), (546, 178, 0.7)):
        v.curve((x - 12 * s, y - 4 * s), (x - 5 * s, y - 8 * s), (x, y), 3)
        v.curve((x, y), (x + 5 * s, y - 8 * s), (x + 12 * s, y - 4 * s), 3)
    return v

if __name__ == "__main__":
    import sys
    backdrop().hd().save(sys.argv[1] if len(sys.argv) > 1 else "backdrop_hd.png")
