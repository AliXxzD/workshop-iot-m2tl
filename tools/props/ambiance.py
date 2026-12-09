# Ambiance de la cour (étage 1) : tonneaux de saké en offrande, lion-gardien de pierre, présentoir d'ema,
# + sprites animés (koï, corbeau, pétale, luciole) - cartoon HD - contenu généré à l'aide de l'IA
import math, random
from ink import Ink, P
import cheminee  # palette bois/tuiles

P.update(
    straw0=(176, 150, 98), straw1=(214, 190, 132), straw2=(238, 222, 170), straw3=(250, 242, 214),
    lab0=(28, 58, 120), lab1=(46, 92, 170),
    ema0=(196, 150, 96), ema1=(226, 186, 128), ema2=(244, 214, 162),
    koi0=(232, 96, 40), koi1=(255, 150, 70), koiw=(250, 246, 238),
    crow0=(20, 18, 30), crow1=(44, 42, 66), crow2=(84, 86, 120),
)

class Canvas:
    """Toile à l'échelle U (U px de toile par px écran), origine en bas au centre"""
    def __init__(s, w, h, U=4, seed=1):
        s.U, s.w, s.h = U, w, h
        s.v = Ink(int(w * U), int(h * U), seed)
        s.ox, s.oy = w * U / 2, h * U - 2 * U
    def T(s, x, y):
        return (s.ox + x * s.U, s.oy + y * s.U)
    def TT(s, pts):
        return [s.T(x, y) for x, y in pts]

# ---------- tonneaux de saké (komodaru) ----------
def barrel(c, x, y, w=40, h=34, motif=0):
    v, T, TT = c.v, c.T, c.TT
    r = w / 2
    body = [(x - r, y), (x - r - 2, y - h * 0.5), (x - r, y - h), (x + r, y - h), (x + r + 2, y - h * 0.5), (x + r, y)]
    v.shape(TT(body), "straw1", 8)
    v.fill(TT([(x + r * 0.45, y - 1), (x + r - 1, y - 1), (x + r + 1, y - h * 0.5), (x + r - 1, y - h + 1), (x + r * 0.45, y - h + 1)]), "straw0", 0)
    v.fill(TT([(x - r + 2, y - h + 2), (x - r * 0.5, y - h + 2), (x - r * 0.55, y - 2), (x - r + 1, y - 2)]), "straw2", 0)
    for k in range(int(w / 3)):      # paille
        xx = x - r + 2 + k * 3
        v.stroke(TT([(xx, y - h + 2), (xx + 0.3, y - 2)]), 2, "straw0" if k % 3 else "straw2")
    # étiquette (motif, pas de texte)
    lw, lh = w * 0.42, h * 0.62
    lx, ly = x - lw / 2 - 1, y - h * 0.2
    v.shape(TT([(lx, ly), (lx, ly - lh), (lx + lw, ly - lh), (lx + lw, ly)]), "lab1" if motif % 2 == 0 else "red1", 6)
    v.fill(TT([(lx + lw * 0.65, ly - 1), (lx + lw - 1, ly - 1), (lx + lw - 1, ly - lh + 1), (lx + lw * 0.65, ly - lh + 1)]), "lab0" if motif % 2 == 0 else "red0", 0)
    cx, cy = lx + lw / 2, ly - lh / 2
    if motif % 3 == 0:     # gourde dorée
        v.ell(*T(cx - 2.6, cy - 6), *T(cx + 2.6, cy - 1.5), "gold1", 4)
        v.ell(*T(cx - 3.8, cy - 2.5), *T(cx + 3.8, cy + 5), "gold1", 4)
    elif motif % 3 == 1:   # vague
        for k in range(3):
            v.curve(T(cx - 5, cy - 3 + k * 3.4), T(cx, cy - 6 + k * 3.4), T(cx + 5, cy - 3 + k * 3.4), 2.5, "paper")
    else:                  # fleur de prunier
        for k in range(5):
            a = k * 2 * math.pi / 5 - math.pi / 2
            v.ell(*T(cx + math.cos(a) * 2.6 - 2, cy + math.sin(a) * 2.6 - 2), *T(cx + math.cos(a) * 2.6 + 2, cy + math.sin(a) * 2.6 + 2), "paper", 0)
        v.ell(*T(cx - 1.2, cy - 1.2), *T(cx + 1.2, cy + 1.2), "gold1", 0)
    # cordes : cerclages + croisillons
    for yy in (y - h + 4, y - 3):
        v.stroke(TT([(x - r - 1, yy), (x + r + 1, yy)]), 3.5 * c.U * 0.5 + 6, "ink")
        v.stroke(TT([(x - r - 1, yy), (x + r + 1, yy)]), 3.5 * c.U * 0.5, "rope1")
    for s in (-1, 1):
        v.stroke(TT([(x - r * 0.85 * s, y - h + 4), (x - r * 0.6 * s, y - 3)]), 2.2 * c.U * 0.5 + 5, "ink")
        v.stroke(TT([(x - r * 0.85 * s, y - h + 4), (x - r * 0.6 * s, y - 3)]), 2.2 * c.U * 0.5, "rope0")
    # couvercle de paille visible au-dessus
    v.shape(TT([(x - r + 2, y - h), (x - r + 5, y - h - 4), (x + r - 5, y - h - 4), (x + r - 2, y - h)]), "straw2", 6)
    v.stroke(TT([(x - r + 6, y - h - 2.5), (x, y - h - 2.5)]), 2, "straw3")

def sake_offering(seed=2):
    c = Canvas(150, 140, 4, seed)
    v, T, TT = c.v, c.T, c.TT
    # étagère en bois brut
    v.shape(TT([(-66, 0), (-66, -8), (66, -8), (66, 0)]), "wood2", 8)
    v.fill(TT([(30, -7), (65, -7), (65, -1), (30, -1)]), "wood1", 0)
    v.stroke(TT([(-64, -6.5), (10, -6.5)]), 2.5, "wood3")
    for x in (-60, 60):
        v.shape(TT([(x - 3, 0), (x - 3, -8), (x + 3, -8), (x + 3, 0)]), "wood1", 5)
    motif = 0
    for row, n in enumerate((3, 2, 1)):
        y = -8 - row * 31
        for i in range(n):
            x = (i - (n - 1) / 2) * 42
            barrel(c, x, y, 40, 33, motif); motif += 1
    # petite coupelle de saké + gourde posée devant
    v.shape(TT([(-62, -8), (-60, -14), (-48, -14), (-46, -8)]), "paper", 5)
    v.fill(TT([(-59, -13), (-49, -13), (-49, -12), (-59, -12)]), (230, 214, 180), 0)
    return c.v

# ---------- lion-gardien de pierre (komainu) ----------
def komainu(seed=6):
    c = Canvas(110, 130, 4, seed)
    v, T, TT = c.v, c.T, c.TT
    r = random.Random(seed)
    # socle à deux degrés
    v.shape(TT([(-40, 0), (-38, -14), (38, -14), (40, 0)]), "st2", 8)
    v.fill(TT([(14, -13), (37, -13), (39, -1), (14, -1)]), "st1", 0)
    v.stroke(TT([(-36, -11.5), (0, -11.5)]), 2.5, "st3")
    v.shape(TT([(-32, -14), (-30, -22), (30, -22), (32, -14)]), "st3", 7)
    v.fill(TT([(12, -21), (29, -21), (31, -15), (12, -15)]), "st2", 0)
    for x in (-24, -8, 8, 24):      # motif nuage gravé
        v.curve(T(x - 4, -4), T(x, -10), T(x + 4, -4), 2.5, "st0")
    # queue en flamme (derrière)
    v.shape(TT([(10, -40), (22, -58), (18, -66), (28, -74), (22, -84), (30, -92), (18, -88), (14, -78), (6, -70), (2, -52)]), "st2", 8)
    for (a, b, cc) in (((16, -60), (22, -70), (18, -80)), ((10, -54), (14, -64), (10, -72))):
        v.curve(T(*a), T(*b), T(*cc), 2.5, "st1")
    # arrière-train assis
    v.shape(TT([(-6, -22), (-10, -40), (-2, -58), (14, -60), (22, -48), (20, -26), (14, -22)]), "st2", 8)
    v.fill(TT([(8, -56), (16, -58), (21, -46), (19, -26), (12, -24)]), "st1", 0)
    v.curve(T(-2, -44), T(8, -52), T(16, -42), 2.5, "st0")       # cuisse
    v.ell(*T(10, -30), *T(24, -21), "st2", 6)                   # patte arrière
    for k in range(3):
        v.stroke(TT([(13 + k * 3.5, -24), (13 + k * 3.5, -21.5)]), 2, "st0")
    # poitrail + pattes avant droites
    v.shape(TT([(-24, -22), (-22, -56), (-10, -70), (0, -62), (-4, -40), (-8, -22)]), "st2", 8)
    v.shape(TT([(-24, -22), (-24, -44), (-17, -44), (-16, -22)]), "st3", 6)
    v.shape(TT([(-13, -22), (-13, -42), (-6, -42), (-5, -22)]), "st2", 6)
    for x0 in (-24, -13):
        for k in range(3):
            v.stroke(TT([(x0 + 1.5 + k * 2.6, -24.5), (x0 + 1.5 + k * 2.6, -22)]), 2, "st0")
    # boule sous la patte (gyoku)
    v.ell(*T(-36, -32), *T(-24, -20), "st3", 6)
    v.curve(T(-34, -27), T(-30, -31), T(-26, -27), 2, "st1")
    # crinière bouclée
    for (mx, my, mr) in ((-8, -66, 9), (-2, -74, 8), (-14, -76, 9), (-6, -84, 8), (2, -64, 7), (-18, -66, 7)):
        v.ell(*T(mx - mr, my - mr), *T(mx + mr, my + mr), "st2", 7)
    for (mx, my, mr) in ((-8, -66, 9), (-2, -74, 8), (-14, -76, 9), (-6, -84, 8), (2, -64, 7), (-18, -66, 7)):
        pts = [T(mx + math.cos(a / 8 * 6.28) * mr * (0.6 - a * 0.05), my + math.sin(a / 8 * 6.28) * mr * (0.6 - a * 0.05)) for a in range(9)]
        v.stroke(pts, 2.5, "st0")
    # tête : museau carré, yeux globuleux, gueule ouverte (A-gyō)
    v.shape(TT([(-36, -74), (-38, -86), (-30, -96), (-18, -98), (-12, -90), (-14, -76), (-22, -70), (-32, -70)]), "st3", 8)
    v.fill(TT([(-20, -96), (-13, -90), (-15, -77), (-20, -74)]), "st2", 0)
    v.shape(TT([(-40, -80), (-44, -82), (-44, -88), (-36, -90)]), "st3", 6)          # nez
    v.ell(*T(-43, -88), *T(-39, -84), "st1", 0)
    v.shape(TT([(-40, -76), (-26, -78), (-28, -72), (-38, -70)]), (60, 40, 60), 6)  # gueule
    v.shape(TT([(-37, -76.5), (-35, -73.5), (-33, -76.5)]), "st4", 0)
    v.ell(*T(-32, -94), *T(-24, -86), "st4", 6)                                       # œil
    v.ell(*T(-30, -92), *T(-26.5, -88), "ink", 0)
    v.curve(T(-34, -96), T(-28, -100), T(-22, -96), 3, "ink")                         # sourcil
    v.shape(TT([(-20, -96), (-14, -104), (-12, -94)]), "st2", 6)                      # oreille
    # mousse et lichen
    for k in range(5):
        x = r.uniform(-30, 26)
        v.blob(*T(x, -22), r.uniform(3, 6) * c.U, 1.6 * c.U, "moss1", 5, n=5)
    v.ell(*T(-6, -60), *T(-1, -56), (170, 190, 120), 0)
    v.ell(*T(6, -40), *T(9, -38), (170, 190, 120), 0)
    return c.v

# ---------- présentoir d'ema ----------
def ema_rack(seed=8):
    c = Canvas(130, 120, 4, seed)
    v, T, TT = c.v, c.T, c.TT
    r = random.Random(seed)
    for x in (-50, 50):
        v.shape(TT([(x - 3.5, 0), (x - 3.5, -86), (x + 3.5, -86), (x + 3.5, 0)]), "wood2", 7)
        v.fill(TT([(x + 1, -84), (x + 3, -84), (x + 3, -2), (x + 1, -2)]), "wood1", 0)
    # petit toit
    v.shape(TT([(-62, -84), (-56, -92), (-30, -100), (30, -100), (56, -92), (62, -84)]), "tile1", 8)
    v.fill(TT([(20, -99), (30, -99), (56, -91), (60, -85), (30, -86)]), "tile0", 0)
    v.stroke(TT([(-56, -86), (56, -86)]), 3, "tile2")
    for yb in (-30, -62):
        v.shape(TT([(-52, yb), (-52, yb - 4), (52, yb - 4), (52, yb)]), "wood2", 6)
        n = 7
        for i in range(n):
            x = -45 + i * 15 + r.uniform(-1.5, 1.5)
            tilt = r.uniform(-6, 6)
            w, h = 12, 10
            cx_, cy_ = x, yb + 2 + h / 2
            ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
            pts = [(-w / 2, h / 2), (-w / 2, -h / 2 + 2), (0, -h / 2 - 1), (w / 2, -h / 2 + 2), (w / 2, h / 2)]
            rot = [(cx_ + px * ca - py * sa, cy_ + px * sa + py * ca) for px, py in pts]
            v.stroke(TT([(x, yb - 2), rot[2]]), 2, "red1")
            v.shape(TT(rot), r.choice(("ema1", "ema2", "ema1")), 5)
            v.fill(TT([rot[3], rot[4], (rot[4][0] - 2.5, rot[4][1]), (rot[3][0] - 2.5, rot[3][1])]), "ema0", 0)
            m = r.randrange(4)                 # dessins (pas d'écriture)
            if m == 0:
                v.ell(*T(cx_ - 2.4, cy_ - 2), *T(cx_ + 2.4, cy_ + 2.8), "red1", 0)
            elif m == 1:
                v.ell(*T(cx_ - 1.6, cy_ - 2.6), *T(cx_ + 1.6, cy_ + 0.2), "gold1", 0)
                v.ell(*T(cx_ - 2.4, cy_ - 0.6), *T(cx_ + 2.4, cy_ + 3.2), "gold1", 0)
            elif m == 2:
                v.curve(T(cx_ - 3.5, cy_ + 1), T(cx_, cy_ - 3), T(cx_ + 3.5, cy_ + 1), 2.5, "lab1")
            else:
                for k in range(5):
                    a = k * 1.2566
                    v.ell(*T(cx_ + math.cos(a) * 1.8 - 1.2, cy_ + math.sin(a) * 1.8 - 1.2), *T(cx_ + math.cos(a) * 1.8 + 1.2, cy_ + math.sin(a) * 1.8 + 1.2), (236, 120, 160), 0)
    # papiers de vœux noués en bas
    for i in range(6):
        x = -40 + i * 16 + r.uniform(-2, 2)
        v.shape(TT([(x - 1.5, -10), (x + 1.5, -10), (x + 2, -2), (x - 2, -2)]), "paper", 3)
        v.shape(TT([(x - 4, -10), (x + 4, -10), (x + 3, -13), (x - 3, -13)]), "paper", 3)
    v.stroke(TT([(-50, -12), (50, -12)]), 2.5, "rope0")
    return c.v

# ---------- sprites animés ----------
def koi_frames(n=4, colors=("koi0", "koiw")):
    """Koï vu de dessus, nageant vers la droite : la queue ondule"""
    frames = []
    for f in range(n):
        c = Canvas(40, 20, 6, 1)
        v, T, TT = c.v, c.T, c.TT
        ph = math.sin(f / n * 2 * math.pi)
        yb = -10
        body = []
        for k in range(13):
            t = k / 12
            x = 14 - t * 26
            w = 4.6 * math.sin(math.pi * min(1, t * 1.15 + 0.08)) + 0.8
            body.append((x, yb + ph * 2.2 * t * t - w))
        for k in range(12, -1, -1):
            t = k / 12
            x = 14 - t * 26
            w = 4.6 * math.sin(math.pi * min(1, t * 1.15 + 0.08)) + 0.8
            body.append((x, yb + ph * 2.2 * t * t + w))
        tx, ty = -12, yb + ph * 2.2
        tail = [(tx + 1, ty - 1), (tx - 7, ty - 5 + ph), (tx - 5, ty + ph * 0.5), (tx - 7, ty + 5 + ph), (tx + 1, ty + 1)]
        v.shape(TT(tail), colors[1], 4)
        v.shape(TT(body), colors[1], 4)
        v.fill(TT([(9, yb - 3.5), (2, yb - 4.4), (-4, yb - 1), (-1, yb + 3.8), (6, yb + 3.2)]), colors[0], 0)
        v.ell(*T(-8, yb - 2 + ph), *T(-3, yb + 2 + ph), colors[0], 0)
        for s in (-1, 1):
            v.shape(TT([(5, yb + s * 3.5), (1, yb + s * 8 - ph * s), (-1, yb + s * 4)]), colors[1], 3)
        v.ell(*T(10.5, yb - 2.6), *T(12, yb - 1.1), "ink", 0)
        v.ell(*T(10.5, yb + 1.1), *T(12, yb + 2.6), "ink", 0)
        frames.append(c.v.hd())
    return frames

def crow_frames():
    """Corbeau perché (vers la gauche) : 0 repos, 1 tête tournée, 2 croasse, 3 clignement"""
    frames = []
    for f in range(4):
        c = Canvas(36, 30, 6, 3)
        v, T, TT = c.v, c.T, c.TT
        for x in (-2, 4):                                    # pattes
            v.stroke(TT([(x, -2), (x - 1, -9)]), 3, "gold0")
            v.stroke(TT([(x - 3, -1), (x + 2, -1)]), 2.5, "gold0")
        v.shape(TT([(8, -10), (18, -6), (19, -9), (12, -13)]), "crow0", 5)         # queue
        v.shape(TT([(-8, -14), (-4, -20), (6, -20), (12, -12), (6, -6), (-4, -6)]), "crow1", 6)   # corps
        v.shape(TT([(-2, -17), (8, -16), (13, -10), (4, -10)]), "crow0", 0)         # aile
        v.curve(T(0, -15), T(6, -14), T(10, -11), 2, "crow2")
        hx = -9 if f != 1 else -7
        v.ell(*T(hx - 5, -26), *T(hx + 5, -17), "crow1", 6)                         # tête
        if f == 1:
            v.shape(TT([(hx + 3, -22), (hx + 10, -20.5), (hx + 3, -19.5)]), "crow0", 4)
        elif f == 2:
            v.shape(TT([(hx - 4, -22.5), (hx - 12, -24), (hx - 4, -21)]), "crow0", 4)
            v.shape(TT([(hx - 4, -20.5), (hx - 11, -18), (hx - 4, -19.5)]), "crow0", 4)
        else:
            v.shape(TT([(hx - 4, -22.5), (hx - 11, -21), (hx - 4, -19.5)]), "crow0", 4)
        if f == 3:
            v.stroke(TT([(hx - 2.5, -22.5), (hx - 0.5, -22.5)]), 2, "crow2")
        else:
            v.ell(*T(hx - 3, -24), *T(hx - 0.6, -21.6), (255, 230, 150), 0)
            v.ell(*T(hx - 2.2, -23.2), *T(hx - 1.2, -22.2), "ink", 0)
        v.stroke(TT([(hx - 2, -25), (hx + 3, -25.5)]), 1.6, "crow2")
        frames.append(c.v.hd())
    return frames

def petal_frames(n=6):
    """Pétale qui tournoie en tombant (rotation + aplatissement)"""
    from sakura import BLOS
    frames = []
    for f in range(n):
        c = Canvas(14, 14, 8, 1)
        v, T, TT = c.v, c.T, c.TT
        a = f / n * 2 * math.pi
        sx = 0.35 + 0.65 * abs(math.cos(a))
        pts = [(-5, 0), (0, -3.5), (6, -1), (3, 3), (-2, 3)]
        ca, sa = math.cos(a * 0.5), math.sin(a * 0.5)
        q = [((px * sx) * ca - py * sa, -7 + (px * sx) * sa + py * ca) for px, py in pts]
        v.shape(TT(q), BLOS["p3"] if f % 2 else BLOS["p2"], 3)
        v.stroke(TT([q[0], q[2]]), 1.5, BLOS["p1"])
        frames.append(c.v.hd())
    return frames
