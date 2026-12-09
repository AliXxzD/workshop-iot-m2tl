# Étage 2 (le ramoneur) : cuisine du temple avec grande cheminée de pierre, échelle, bûches - cartoon HD
# Pas de personnage : le ramoneur est dessiné par l'équipe. contenu généré à l'aide de l'IA
import math, random
from ink import Ink, P

P.update(
    wall0=(196, 170, 150), wall1=(232, 214, 190), wall2=(250, 240, 222),
    wood0=(62, 36, 30), wood1=(98, 58, 40), wood2=(140, 86, 52), wood3=(184, 124, 74),
    tile0=(40, 44, 62), tile1=(64, 70, 92), tile2=(96, 104, 128), tile3=(140, 150, 172),
    br0=(96, 70, 66), br1=(132, 98, 86), br2=(166, 128, 108), br3=(198, 162, 136),
    soot=(30, 22, 30), smoke0=(110, 92, 120), smoke1=(150, 130, 156), smoke2=(196, 178, 196),
    ember0=(200, 60, 30), ember1=(255, 130, 40), ember2=(255, 210, 110),
)
U = 3                      # 1 px écran = 3 px de toile
CW, CH = 1260, 1300
OX, OY = 620, 1270         # pied du mur (centre) dans la toile

def T(x, y):
    return (OX + x * U, OY + y * U)

def TT(pts):
    return [T(x, y) for x, y in pts]

def roof(v, r):
    # pan de toit en tuiles kawara : avant-toit relevé aux extrémités
    eave = [(-186, -136), (-176, -142), (176, -142), (186, -136)]
    pts = [(-186, -136), (-112, -208), (112, -208), (186, -136), (176, -146), (-176, -146)]
    v.shape(TT([(-188, -133), (-180, -146), (-112, -208), (112, -208), (180, -146), (188, -133)]), "tile1", 9)
    # rangées de tuiles (lignes verticales qui convergent) + ombre à droite
    for i in range(-11, 12):
        xb = i * 15.5; xt = i * 9.6
        v.stroke(TT([(xt, -206), (xb, -146)]), 2.2, "tile0")
        v.stroke(TT([(xt - 3, -204), (xb - 5, -148)]), 1.4, "tile2")
    for k, y in enumerate((-160, -176, -192)):
        f = (y + 208) / 62
        hw = 112 + 68 * f
        v.stroke(TT([(-hw, y), (hw, y)]), 1.6, "tile0")
    v.fill(TT([(60, -206), (112, -206), (180, -147), (110, -147)]), "tile0", 0)
    v.fill(TT([(-110, -205), (-40, -205), (-80, -149), (-174, -148)]), "tile2", 0)
    # bords de tuiles rondes (abouts) le long de l'avant-toit
    for i in range(-11, 12):
        x = i * 15.5
        v.ell(*T(x - 6.5, -150), *T(x + 6.5, -137), "tile2", 5)
        v.ell(*T(x - 3, -147), *T(x + 2, -142), "tile3", 0)
    # faîtage épais + onigawara aux deux bouts
    v.shape(TT([(-122, -206), (-118, -222), (118, -222), (122, -206)]), "tile1", 9)
    v.stroke(TT([(-116, -217), (116, -217)]), 2, "tile3")
    v.fill(TT([(70, -219), (118, -219), (120, -208), (70, -208)]), "tile0", 0)
    for s in (-1, 1):
        x = s * 124
        v.shape(TT([(x - 10, -204), (x - 12, -232), (x - 4, -240), (x + 10 * s, -236), (x + 12, -204)]), "tile2", 8)
        v.curve(T(x - 6, -228), T(x + 4 * s, -224), T(x, -214), 3, "tile0")

def walls(v, r):
    # mur : soubassement bois sombre, enduit clair au-dessus, poteaux
    v.shape(TT([(-152, 0), (-152, -138), (152, -138), (152, 0)]), "wall1", 9)
    v.fill(TT([(100, -136), (150, -136), (150, -52), (100, -52)]), "wall0", 0)
    v.fill(TT([(-148, -136), (-110, -136), (-110, -126), (-148, -126)]), "wall2", 0)
    v.shape(TT([(-152, 0), (-152, -52), (152, -52), (152, 0)]), "wood1", 9)
    for x in range(-146, 150, 11):
        v.stroke(TT([(x, -48), (x + 0.5, -3)]), 1.6, "wood0")
    v.fill(TT([(100, -48), (150, -48), (150, -3), (100, -3)]), "wood0", 0)
    v.stroke(TT([(-148, -46), (96, -46)]), 2, "wood2")
    for x in (-152, -78, 78, 152):
        v.shape(TT([(x - 7, 0), (x - 7, -140), (x + 7, -140), (x + 7, 0)]), "wood2", 7)
        v.fill(TT([(x + 2, -136), (x + 6, -136), (x + 6, -4), (x + 2, -4)]), "wood1", 0)
        v.stroke(TT([(x - 3, -130), (x - 3, -10)]), 1.5, "wood3")
    v.shape(TT([(-160, -134), (160, -134), (160, -144), (-160, -144)]), "wood2", 7)
    # fenêtres à barreaux (koshi)
    for x0 in (-130, 96):
        v.shape(TT([(x0, -122), (x0 + 36, -122), (x0 + 36, -84), (x0, -84)]), "wood0", 7)
        v.fill(TT([(x0 + 3, -119), (x0 + 33, -119), (x0 + 33, -87), (x0 + 3, -87)]), (255, 190, 110), 0)
        v.fill(TT([(x0 + 3, -119), (x0 + 33, -119), (x0 + 33, -108), (x0 + 3, -100)]), (255, 222, 150), 0)
        for k in range(1, 6):
            v.stroke(TT([(x0 + k * 6, -121), (x0 + k * 6, -85)]), 2.4, "wood1")
    # grande ouverture de la cuisine : foyer (kamado) qui rougeoie, suie au-dessus
    # suie au-dessus de la porte : tache floue irrégulière (calque à part, flouté)
    from PIL import Image, ImageDraw, ImageFilter
    lay = Image.new("L", v.im.size, 0); d = ImageDraw.Draw(lay); S = v.SS
    for k in range(10):
        x = r.uniform(-30, 30); y = r.uniform(-134, -116); rw = r.uniform(8, 18)
        (ax, ay), (bx, by) = T(x - rw, y - rw * 0.7), T(x + rw, y + rw)
        d.ellipse([ax * S, ay * S, bx * S, by * S], fill=150)
    lay = lay.filter(ImageFilter.GaussianBlur(9 * S))
    soot = Image.new("RGBA", v.im.size, (30, 22, 30, 0)); soot.putalpha(lay)
    v.im.alpha_composite(soot)
    v.shape(TT([(-44, 0), (-44, -112), (44, -112), (44, 0)]), "soot", 9)
    v.fill(TT([(-40, -108), (40, -108), (40, -98), (-40, -98)]), (54, 40, 52), 0)
    # kamado d'argile à l'intérieur
    v.shape(TT([(-34, 0), (-30, -36), (30, -36), (34, 0)]), (176, 110, 80), 6)
    v.fill(TT([(14, -34), (30, -34), (33, -3), (14, -3)]), (130, 76, 60), 0)
    v.ell(*T(-14, -26), *T(14, -4), "soot", 5)
    v.ell(*T(-11, -18), *T(11, -5), "ember0", 0)
    v.ell(*T(-8, -14), *T(8, -6), "ember1", 0)
    v.ell(*T(-4, -12), *T(4, -7), "ember2", 0)
    v.shape(TT([(-24, -36), (-20, -50), (20, -50), (24, -36)]), (70, 66, 76), 6)   # marmite
    v.stroke(TT([(-14, -46), (-4, -46)]), 2, (130, 126, 140))
    # noren (rideau) en haut de l'ouverture
    for i in range(3):
        x0 = -42 + i * 28
        v.shape(TT([(x0, -112), (x0 + 26, -112), (x0 + 26, -90), (x0, -92)]), "red1", 5)
        v.fill(TT([(x0 + 18, -110), (x0 + 25, -110), (x0 + 25, -92), (x0 + 18, -91)]), "red0", 0)
    v.stroke(TT([(-46, -113), (46, -113)]), 3, "wood2")
    # suie et salissures sur l'enduit
    for _ in range(14):
        x = r.uniform(-140, 140); y = r.uniform(-130, -60)
        if -50 < x < 50:
            continue
        v.ell(*T(x - 1.5, y - 1.5), *T(x + 1.5, y + 1.5), "wall0", 0)
    v.stroke(TT([(-120, -70), (-112, -62), (-114, -56)]), 1.5, "wall0")

def chimney(v, r, x0=48, x1=94, bot=-176, top=-326):
    """Cheminée de pierre en briques, fruit léger, chapeau tuilé, suie qui coule du haut"""
    w = x1 - x0
    v.shape(TT([(x0 - 3, bot), (x0 + 2, top), (x1 - 2, top), (x1 + 3, bot)]), "br2", 9)
    # briques en quinconce, ton variable
    row = 0; y = top + 4
    while y < bot - 2:
        f = (y - top) / (bot - top)
        a, b = x0 + 2 - 5 * f, x1 - 2 + 5 * f
        off = 0 if row % 2 else 7
        xx = a - off
        while xx < b:
            bx0, bx1 = max(a + 1, xx + 1), min(b - 1, xx + 13)
            if bx1 - bx0 > 3:
                col = r.choice(("br1", "br2", "br2", "br3"))
                v.fill(TT([(bx0, y + 1), (bx1, y + 1), (bx1, y + 8), (bx0, y + 8)]), col, 0)
            xx += 14
        v.stroke(TT([(a, y + 9.5), (b, y + 9.5)]), 1.6, "br0")
        row += 1; y += 10
    # ombre côté droit
    v.overlay(TT([(x1 - w * 0.3, top + 2), (x1 - 2, top + 2), (x1 + 2, bot - 2), (x1 - w * 0.3 + 4, bot - 2)]), (60, 30, 60, 110))
    v.stroke(TT([(x0 + 5, top + 14), (x0 + 3, bot - 8)]), 2, "br3")
    # suie : bande noire au sommet qui coule en traînées
    v.overlay(TT([(x0 + 1, top), (x1 - 1, top), (x1 - 1, top + 26), (x0 + 1, top + 22)]), (30, 22, 30, 190))
    for k in range(5):
        x = x0 + 6 + k * (w - 12) / 4 + r.uniform(-2, 2)
        L = r.uniform(18, 46)
        v.overlay(TT([(x - 3.5, top + 20), (x + 3.5, top + 20), (x + 1.8, top + 20 + L), (x - 1.8, top + 20 + L)]), (30, 22, 30, 150))
        v.overlay_ell(*T(x - 2.6, top + 18 + L), *T(x + 2.6, top + 23 + L), (30, 22, 30, 150))
    # fissure et lézarde
    v.stroke(TT([(x0 + 12, top + 60), (x0 + 18, top + 72), (x0 + 15, top + 84), (x0 + 21, top + 96)]), 2, "br0")
    # solin sur le toit
    v.shape(TT([(x0 - 8, bot + 6), (x0 - 6, bot - 8), (x1 + 6, bot - 8), (x1 + 8, bot + 6)]), "tile2", 7)
    v.fill(TT([(x1 - 6, bot - 6), (x1 + 6, bot - 6), (x1 + 7, bot + 4), (x1 - 6, bot + 4)]), "tile0", 0)
    # couronne + chapeau tuilé (petit toit sur pieds, la fumée sort dessous)
    v.shape(TT([(x0 - 7, top + 6), (x0 - 7, top - 6), (x1 + 7, top - 6), (x1 + 7, top + 6)]), "st2", 8)
    v.fill(TT([(x1 - 6, top - 4), (x1 + 5, top - 4), (x1 + 5, top + 4), (x1 - 6, top + 4)]), "st1", 0)
    v.stroke(TT([(x0 - 4, top - 3), (x0 + 20, top - 3)]), 2, "st4")
    v.shape(TT([(x0 - 4, top - 6), (x0 - 4, top - 22), (x0 + 1, top - 22), (x0 + 1, top - 6)]), "st1", 5)
    v.shape(TT([(x1 - 1, top - 6), (x1 - 1, top - 22), (x1 + 4, top - 22), (x1 + 4, top - 6)]), "st1", 5)
    v.fill(TT([(x0 + 2, top - 7), (x1 - 2, top - 7), (x1 - 2, top - 20), (x0 + 2, top - 20)]), "soot", 0)
    v.shape(TT([(x0 - 18, top - 18), (x0 + 4, top - 38), (x1 - 4, top - 38), (x1 + 18, top - 18), (x1 + 10, top - 22), (x0 - 10, top - 22)]), "tile1", 8)
    for i in range(7):
        xx = x0 - 12 + i * (w + 24) / 6
        v.stroke(TT([(x0 + 6 + i * (w - 12) / 6, top - 36), (xx, top - 21)]), 1.6, "tile0")
    v.fill(TT([(x1 - 6, top - 36), (x1 - 4, top - 37), (x1 + 16, top - 19), (x1 + 4, top - 21)]), "tile0", 0)
    v.stroke(TT([(x0 + 4, top - 39), (x1 - 4, top - 39)]), 4, "tile2")
    return (x0 + x1) / 2, top - 20

def smoke(v, r, sx, sy):
    """Panache de fumée de bois : bouffées qui grossissent et dérivent vers la droite"""
    puffs = []
    x, y, s = sx, sy, 6
    for i in range(9):
        puffs.append((x, y, s))
        x += r.uniform(5, 10) + i * 1.2; y -= r.uniform(5, 9); s += 1.6
    for x, y, s in reversed(puffs):
        v.blob(*T(x, y), s * U, s * 0.8 * U, "smoke1", 7, n=7, lumpy=0.2)
    for x, y, s in reversed(puffs):
        v.ell(*T(x + s * 0.15, y - s * 0.05), *T(x + s * 0.85, y + s * 0.7), "smoke0", 0)
        v.ell(*T(x - s * 0.75, y - s * 0.7), *T(x + s * 0.1, y + s * 0.05), "smoke2", 0)

def ladder(v, x0, y0, x1, y1, rungs=9):
    """Échelle de bambou appuyée contre l'avant-toit (praticable par Kevin)"""
    dx, dy = x1 - x0, y1 - y0
    for off in (-9, 9):
        a, b = T(x0 + off, y0), T(x1 + off, y1)
        v.stroke([a, b], 6 * U * 0.5 + 9, "ink")
        v.stroke([a, b], 6 * U * 0.5, "rope1")
        v.stroke([(a[0] + 4, a[1]), (b[0] + 4, b[1])], 3, "rope0")
        for k in range(1, 5):          # nœuds du bambou
            t = k / 5
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            v.stroke([(p[0] - 6, p[1]), (p[0] + 6, p[1])], 3, "rope0")
    for k in range(1, rungs + 1):
        t = k / (rungs + 1)
        x, y = x0 + dx * t, y0 + dy * t
        v.stroke([T(x - 9, y), T(x + 9, y)], 9, "ink")
        v.stroke([T(x - 9, y), T(x + 9, y)], 5, "rope1")
        v.stroke([T(x - 8, y - 0.6), T(x - 2, y - 0.6)], 2, "rope2")
        v.stroke([T(x - 10, y + 1), T(x - 8, y + 3)], 2.5, "rope0")    # ligature

def woodpile(v, r, x0, x1, top):
    """Pile de bûches : bouts ronds avec cernes, sous un petit auvent"""
    rows = 4
    rr = 7.5
    for row in range(rows):
        y = -rr - row * rr * 1.75
        n = int((x1 - x0) / (rr * 2)) - (row % 2)
        for i in range(n):
            x = x0 + rr + (row % 2) * rr + i * rr * 2 + r.uniform(-0.6, 0.6)
            v.ell(*T(x - rr, y - rr), *T(x + rr, y + rr), "wood3", 6)
            v.ell(*T(x - rr * 0.62, y - rr * 0.62), *T(x + rr * 0.62, y + rr * 0.62), (214, 160, 98), 0)
            v.ell(*T(x - rr * 0.3, y - rr * 0.3), *T(x + rr * 0.3, y + rr * 0.3), "wood3", 0)
            v.stroke([T(x - rr * 0.6, y), T(x - rr * 0.1, y + rr * 0.1)], 1.5, "wood1")
            v.ell(*T(x + rr * 0.25, y - rr * 0.05), *T(x + rr * 0.95, y + rr * 0.95), (120, 76, 46), 0)

def coal_bucket(v, x, y):
    v.shape(TT([(x - 11, y), (x - 13, y - 20), (x + 13, y - 20), (x + 11, y)]), "wood2", 7)
    v.fill(TT([(x + 4, y - 18), (x + 12, y - 18), (x + 10, y - 2), (x + 4, y - 2)]), "wood1", 0)
    for yy in (y - 15, y - 5):
        v.stroke(TT([(x - 12, yy), (x + 12, yy)]), 3, "blk1")
    for i in range(6):
        cx = x - 9 + i * 3.6
        v.ell(*T(cx - 3, y - 26 + (i % 2) * 2), *T(cx + 3, y - 19), "blk1", 4)
    v.curve(T(x - 13, y - 20), T(x, y - 40), T(x + 13, y - 20), 3, "blk1")

def kitchen(seed=9):
    v = Ink(CW, CH, seed)
    r = random.Random(seed)
    cx, cy = chimney(v, r)
    roof(v, r)
    # la cheminée passe devant le pan avant : on la redessine par-dessus le toit
    chimney(v, random.Random(seed))
    smoke(v, r, cx + 4, cy - 6)
    walls(v, r)
    woodpile(v, r, 158, 218, -64)
    coal_bucket(v, -112, 0)
    ladder(v, -196, 0, -170, -150)
    return v

if __name__ == "__main__":
    import sys
    kitchen().hd().save(sys.argv[1] if len(sys.argv) > 1 else "kitchen_hd.png")
