# Monde continu : un seul panorama pour les écrans extérieurs liés (étage 1 -> étage 2 ...),
# découpé en écrans 800x480 dont les bords se raccordent exactement - contenu généré à l'aide de l'IA
import math, random
from ink import Ink
from backdrop import wavy_band, P  # palette ciel/montagnes
from mountains import faceted
from nature import cumulus, conifer, broadleaf, backlit_wisp
from ground import ground
from sun import render_sun

SW, SH = 800, 480
# Écrans liés, de gauche à droite. Coordonnées locales à l'écran (0-800).
SCREENS = [
    dict(name="floor1_courtyard",
         massif=[(150, 440), (210, 340), (260, 280), (300, 230), (336, 246), (372, 176), (402, 196), (436, 140), (470, 172), (510, 186), (552, 232), (610, 280), (680, 350), (740, 440)],
         clouds=[(400, 132, 220, 86), (70, 130, 120, 46)],
         trees=[(30, "b", 96), (120, "c", 110), (190, "b", 78), (590, "b", 88), (660, "c", 120)],
         water=[(560, 800)]),
    dict(name="floor2_ramoneur",
         massif=[(80, 440), (150, 330), (214, 262), (250, 214), (286, 236), (330, 168), (360, 186), (392, 158), (430, 196), (500, 250), (560, 330), (640, 440)],
         clouds=[(-100, 120, 170, 64), (560, 110, 200, 70)],
         trees=[(250, "c", 116), (330, "b", 90), (560, "c", 104), (640, "b", 96), (740, "c", 120)],
         water=[(0, 200)]),
]
SUN = (596, 214, 58)          # dans l'écran 1

def world(screens=SCREENS, seed=11):
    n = len(screens)
    W = SW * n
    v = Ink(W, SH, seed)
    r = random.Random(seed)
    # ciel continu
    v.fill([(0, 0), (W, 0), (W, SH), (0, SH)], "sky0", 0)
    for i, (y, col) in enumerate(((60, "sky1"), (112, "sky2"), (164, "sky3"), (214, "sky4"), (262, "sky5"), (306, "sky6"))):
        pts = [(0, SH)] + [(x, y + 5 * math.sin(x / 47 + i) + 3 * math.sin(x / 13 + i * 2)) for x in range(0, W + 1, 8)] + [(W, SH)]
        v.fill(pts, col, 0)
    for _ in range(26 * n):
        x, y = r.uniform(10, W - 10), r.uniform(50, 120); rr = r.choice((1.5, 2, 3))
        v.ell(x - rr, y - rr, x + rr, y + rr, "cl3", 0)
    sx, sy, sr = SUN
    render_sun(v, sx, sy, sr, seed)
    for k, s in enumerate(screens):
        ox = k * SW
        for j, (cx, cy, w, h) in enumerate(s["clouds"]):
            cumulus(v, ox + cx, cy, w, h, seed + 21 + k * 10 + j, sun_dir=1 if ox + cx < sx else -1)
    backlit_wisp(v, sx - 120, sx + 30, sy + 22, 16, seed + 24)
    backlit_wisp(v, sx - 20, sx + 150, sy + 40, 13, seed + 25)
    backlit_wisp(v, sx + 50, sx + 190, sy - 22, 11, seed + 26)
    # crêtes lointaines continues
    far = [(-10, 300)]
    x = -10
    while x < W + 10:
        x += r.uniform(70, 100); far.append((x, r.uniform(228, 282)))
    faceted(v, far, 380, seed + 31, snowline=262, grassline=999, ow=3, levels=5, tint=(214, 150, 196, 0.55), sun_x=sx)
    v.overlay([(0, 250), (W, 250), (W, SH), (0, SH)], (214, 150, 190, 50))
    # massifs principaux (un par écran)
    for k, s in enumerate(screens):
        ox = k * SW
        faceted(v, [(ox + a, b) for a, b in s["massif"]], 440, seed + 37 + k, snowline=232, grassline=360, ow=5, levels=9, tint=(150, 110, 170, 0.18), sun_x=sx)
    mist = [(0, SH), (0, 380)] + [(x, 372 + 8 * math.sin(x / 37) + 5 * math.sin(x / 13)) for x in range(0, W + 1, 10)] + [(W, SH)]
    v.overlay(mist, (226, 160, 196, 55))
    # contreforts continus (alternance haut/bas), centrés sur les raccords d'écrans pour lier les plans
    side = [(-20, 330)]
    x = -20
    while x < W + 20:
        x += r.uniform(46, 70)
        near_join = min(abs(x - j * SW) for j in range(n + 1))
        y = r.uniform(252, 300) if near_join < 170 else r.uniform(380, 440)
        side.append((x, y))
    side.append((W + 20, 440))
    faceted(v, side, 440, seed + 41, snowline=286, grassline=340, ow=5, levels=8, tint=(120, 90, 150, 0.12), sun_x=sx)
    # forêt de sapins continue
    x = 10
    i = 0
    while x < W:
        conifer(v, x, 400 + r.uniform(-4, 6), r.uniform(34, 52), seed + 100 + i, 3, (150, 110, 170, 0.25), light=1 if x < sx else -1)
        x += r.uniform(24, 40); i += 1
    # collines continues
    hills = [(-10, SH), (-10, 420)] + [(x, 404 + 9 * math.sin(x / 61) + 5 * math.sin(x / 23)) for x in range(0, W + 11, 12)] + [(W + 10, SH)]
    v.shape(hills, "near1", 5, 0)
    # arbres proches + sol (spans d'eau en coordonnées monde)
    for k, s in enumerate(screens):
        ox = k * SW
        for j, (x, kind, hh) in enumerate(s["trees"]):
            (broadleaf if kind == "b" else conifer)(v, ox + x, 430 + r.uniform(-6, 6), hh, seed + 200 + k * 10 + j, 4, light=1 if ox + x < sx else -1)
    water = []
    for k, s in enumerate(screens):
        for (a, b) in s["water"]:
            water.append((k * SW + a, k * SW + b))
    water.sort()
    merged = []
    for a, b in water:                       # fusionne l'eau qui traverse un raccord
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    ground(v, merged, seed + 7)
    return v

def screens_of(v, screens=SCREENS):
    im = v.hd()
    return {s["name"]: im.crop((k * SW, 0, (k + 1) * SW, SH)) for k, s in enumerate(screens)}

if __name__ == "__main__":
    import sys
    world().hd().save(sys.argv[1] if len(sys.argv) > 1 else "world_hd.png")
