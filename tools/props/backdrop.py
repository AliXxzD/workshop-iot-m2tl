# Fond lointain HD cartoon : ciel du couchant, soleil, nuages, mont enneigé, chaînes en couches - contenu généré à l'aide de l'IA
import math, random
from ink import Ink, P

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

def backdrop(seed=11, sun_xy=(610, 232), sun_r=70):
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
    cloud(v, 40, 120, 170, 44, seed + 21)
    cloud(v, 560, 98, 200, 50, seed + 22)
    cloud(v, 330, 168, 110, 30, seed + 23)
    cloud(v, sx - 30, sy + 22, 140, 30, seed + 24)
    # chaîne lointaine (brume)
    mountain_range(v, 360, [(40, 262), (130, 236), (230, 268), (320, 244), (640, 250), (730, 226)], "far1", "far0", 4, seed + 31, ridge=False)
    v.overlay([(0, 300), (800, 300), (800, 480), (0, 480)], (198, 140, 184, 70))
    # mont enneigé
    fuji(v, 430, 400, 250, 300)
    # brume plate entre les plans
    for i in range(14):
        cx = i * 62 + r.uniform(-10, 10)
        v.overlay_ell(cx - 50, 326, cx + 50, 356, (226, 160, 196, 110))
    # chaîne moyenne enneigée
    mountain_range(v, 420, [(-20, 300), (90, 266), (180, 318), (290, 346), (560, 352), (650, 316), (730, 272), (820, 300)], "mid1", "mid0", 5, seed + 41, snow="snow1")
    pines(v, [(30, 388), (60, 384), (150, 394), (630, 392), (668, 380), (700, 386), (760, 392)], "mid0", 4, seed)
    # collines proches avec bosquets
    hills = [(-10, 480), (-10, 420), (90, 396), (210, 414), (330, 404), (450, 420), (560, 400), (690, 410), (810, 392), (810, 480)]
    v.shape(hills, "near1", 5, 0.6)
    v.fill([(330, 408), (450, 424), (560, 404), (600, 480), (360, 480)], "near0", 0)
    for x, y, rr in ((40, 410, 30), (120, 404, 24), (260, 418, 28), (520, 410, 26), (620, 406, 32), (760, 400, 26)):
        v.blob(x, y, rr, rr * 0.7, "leaf1", 5, 7, 0.25)
        v.blob(x - rr * 0.25, y - rr * 0.25, rr * 0.5, rr * 0.35, "leaf2", 0, 6, 0.2)
        v.fill([(x + rr * 0.1, y + rr * 0.1), (x + rr, y), (x + rr * 0.8, y + rr * 0.6), (x, y + rr * 0.6)], "leaf0", 0)
    # oiseaux
    for x, y, s in ((230, 150, 1), (256, 140, 0.8), (276, 158, 0.7)):
        v.curve((x - 12 * s, y - 4 * s), (x - 5 * s, y - 8 * s), (x, y), 3)
        v.curve((x, y), (x + 5 * s, y - 8 * s), (x + 12 * s, y - 4 * s), 3)
    return v

if __name__ == "__main__":
    import sys
    backdrop().hd().save(sys.argv[1] if len(sys.argv) > 1 else "backdrop_hd.png")
