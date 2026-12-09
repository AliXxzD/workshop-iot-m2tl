# Montagnes "réalistes" en style cartoon : crêtes fractales, faces éclairées/ombrées, contreforts,
# couloirs et névés, strates rocheuses, plans dans la brume - contenu généré à l'aide de l'IA
import math, random

def ridge(anchors, rough, seed, step=5):
    """Ligne de crête par déplacement du point milieu entre des sommets imposés"""
    r = random.Random(seed)
    pts = list(anchors)
    for it in range(7):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            d = abs(b[0] - a[0])
            if d > step:
                mx = (a[0] + b[0]) / 2
                my = (a[1] + b[1]) / 2 + r.uniform(-1, 1) * rough * d * 0.5
                out.append((mx, my))
            out.append(b)
        pts = out
    return pts

def local_peaks(pts, span=6):
    pk = []
    for i in range(span, len(pts) - span):
        if pts[i][1] <= min(p[1] for p in pts[i - span:i + span + 1]):
            if not pk or pts[i][0] - pk[-1][0] > 18:
                pk.append(pts[i])
    return pk

def massif(v, anchors, base, cols, ow, seed, snowline=None, rough=0.32, strata=True, spurs=True):
    """cols = (clair, moyen, ombre, neige, neige ombrée)"""
    lit, mid, shd, sn, sns = cols
    r = random.Random(seed)
    pts = ridge(anchors, rough, seed)
    poly = [(pts[0][0], base)] + pts + [(pts[-1][0], base)]
    v.shape(poly, mid, ow, 0)
    # faces : versant qui descend vers la droite = ombre (lumière à gauche)
    peaks = local_peaks(pts)
    for (px, py) in peaks:
        # contrefort principal qui descend du sommet
        sx = px + r.uniform(4, 16)
        spur = [(px, py)]
        y = py; x = px
        while y < base:
            y += r.uniform(14, 26); x += r.uniform(2, 12)
            spur.append((x, min(y, base)))
        right = [p for p in pts if px <= p[0] <= px + (base - py) * 0.9]
        if not right:
            continue
        face = [(px, py)] + right + [(right[-1][0], base)] + list(reversed(spur))
        v.fill(face, shd, 0.4)
        # facettes claires du versant gauche
        left = [p for p in pts if px - (base - py) * 0.5 <= p[0] <= px]
        if len(left) > 2:
            lx0 = left[0][0]
            v.fill(left + [(px, py + 6), (px - 6, py + (base - py) * 0.5), (lx0 + 10, base - (base - py) * 0.2)], lit, 0.4)
        if spurs:   # arêtes secondaires et ravines au trait
            for k in range(3):
                t = r.uniform(0.15, 0.6)
                x0 = px - (base - py) * t * 0.6; y0 = py + (base - py) * t * 0.5
                v.stroke([(x0, y0), (x0 - 6 + r.uniform(-4, 4), y0 + 26), (x0 - 2, y0 + 50)], max(2, ow - 2), shd)
            v.stroke(spur[:4], max(2, ow - 2), "ink")
    # neige : au-dessus de la limite, langues dans les couloirs
    if snowline is not None:
        snow_top = [p for p in pts if p[1] < snowline]
        if snow_top:
            groups, cur = [], [snow_top[0]]
            for p in snow_top[1:]:
                if p[0] - cur[-1][0] > 8:
                    groups.append(cur); cur = [p]
                else:
                    cur.append(p)
            groups.append(cur)
            for g in groups:
                if len(g) < 3:
                    continue
                # bord inférieur naturel : marche aléatoire lissée + langues de neige dans les couloirs
                xs = [p[0] for p in g]
                tongues = [(r.uniform(xs[0], xs[-1]), r.uniform(8, 18), r.uniform(18, 46)) for _ in range(max(2, int((xs[-1] - xs[0]) / 40)))]
                w = 0; raw = []
                for (x, y) in g:
                    w = max(-10, min(14, w + r.uniform(-3, 3)))
                    t = sum(d * math.exp(-((x - tx) / tw) ** 2) for tx, tw, d in tongues)
                    raw.append((x, max(y + 7, snowline + w + t - (snowline - y) * 0.45)))
                sm = []
                for i in range(len(raw)):
                    ys = [raw[j][1] for j in range(max(0, i - 2), min(len(raw), i + 3))]
                    sm.append((raw[i][0], max(g[i][1] + 6, sum(ys) / len(ys))))
                lower = list(reversed(sm))
                sp = g + lower
                v.shape(sp, sn, max(2, ow - 1), 0)
                # neige ombrée du versant droit
                top = min(g, key=lambda p: p[1])
                shade_pts = [p for p in g if p[0] >= top[0]]
                if len(shade_pts) > 2:
                    sl = [(x, y) for (x, y) in lower if x >= top[0]]
                    v.fill(shade_pts + sl, sns, 0.3)
                for k in range(2):   # rayures de vent / rochers affleurants
                    x = r.uniform(g[0][0] + 6, g[-1][0] - 6)
                    yt = min((p for p in g), key=lambda p: abs(p[0] - x))[1]
                    v.stroke([(x, yt + 10), (x + 4, yt + 24)], max(2, ow - 2), shd)
    # strates rocheuses
    if strata:
        for k in range(6):
            x = r.uniform(pts[0][0] + 20, pts[-1][0] - 20)
            yt = min(pts, key=lambda p: abs(p[0] - x))[1]
            y = yt + r.uniform(30, (base - yt) * 0.7 + 31)
            v.stroke([(x - 14, y), (x, y - 4), (x + 16, y + 2)], max(2, ow - 3), shd)
    return pts


# ---------- montagne à facettes (inspirée de la référence de Nassim : roche grise taillée, neige, pentes vertes) ----------
ROCK = [(92, 92, 104), (118, 118, 130), (146, 146, 156), (176, 176, 184), (206, 206, 212)]
SNOW = [(178, 190, 218), (214, 224, 244), (248, 250, 255)]
GRASS = [(70, 120, 52), (98, 150, 60), (132, 180, 72), (170, 206, 92)]

def faceted(v, anchors, base, seed, snowline, grassline, ow=4, rough=0.42, levels=9, tint=None, sun_x=None):
    """Massif en facettes triangulaires : chaque facette prend un ton selon son orientation
    (lumière à gauche), neige au-dessus de snowline, herbe sous grassline. Contour encré extérieur."""
    r = random.Random(seed)
    pts = ridge(anchors, rough, seed, step=10)
    sil = [(pts[0][0], base)] + pts + [(pts[-1][0], base)]
    v.shape(sil, ROCK[2], ow, 0)
    # grille déformée : niveaux entre la crête et la base
    cols = pts[::3]
    grid = []
    for l in range(levels + 1):
        row = []
        for (x, y) in cols:
            t = l / levels
            yy = y + (base - y) * (t ** 1.15)
            jx = 0 if l == 0 or l == levels else r.uniform(-6, 6)
            jy = 0 if l == 0 or l == levels else r.uniform(-5, 5)
            row.append((x + jx * (1 - t * 0.5), yy + jy))
        grid.append(row)
    pk_all = local_peaks(pts, 3) or [min(pts, key=lambda p: p[1])]
    def tone(a, b, c, i, l):
        # orientation : côté du sommet le plus proche tourné vers le soleil = éclairé, l'autre = ombre
        cx_ = (a[0] + b[0] + c[0]) / 3; cy = (a[1] + b[1] + c[1]) / 3
        pk = min(pk_all, key=lambda p: abs(p[0] - cx_) + abs(p[1] - cy) * 0.3)
        side = -1 if cx_ < pk[0] - 4 else 1
        # face tournée vers le soleil = éclairée (sun_x None : soleil à gauche)
        sun_side = -1 if sun_x is None or sun_x < pk[0] else 1
        lit = side == sun_side
        # près du soleil la lumière est plus forte (rasante), loin elle s'atténue
        near = 0.0 if sun_x is None else max(0.0, 1 - abs(cx_ - sun_x) / 700)
        k = (3.5 + near * 0.5 if lit else 1.2) + r.uniform(-0.55, 0.55)
        if cy < snowline + r.uniform(-6, 6) * (1 + l * 0.2):
            pal = SNOW; k = (2.2 if lit else 0.9) + r.uniform(-0.5, 0.5)
        elif cy > grassline + r.uniform(-10, 6):
            pal = GRASS; k = (2.3 + near * 0.6 if lit else 1.1) + r.uniform(-0.6, 0.6)
        else:
            pal = ROCK
        col = pal[max(0, min(len(pal) - 1, int(round(k))))]
        if tint:
            col = tuple(int(c_ * (1 - tint[3]) + tc * tint[3]) for c_, tc in zip(col, tint[:3]))
        return col
    for l in range(levels):
        for i in range(len(cols) - 1):
            a, b = grid[l][i], grid[l][i + 1]
            c, d = grid[l + 1][i], grid[l + 1][i + 1]
            if (i + l) % 2:
                tris = ((a, b, d), (a, d, c))
            else:
                tris = ((a, b, c), (b, d, c))
            for tri in tris:
                v.fill(list(tri), tone(*tri, i, l), 0)
    # arêtes principales encrées depuis chaque sommet
    for (px, py) in local_peaks(pts, 4):
        x, y = px, py; line = [(x, y)]
        for k in range(4):
            x += r.uniform(-14, 4); y += r.uniform(16, 30)
            if y > grassline:
                break
            line.append((x, y))
        if len(line) > 1:
            v.stroke(line, max(2, ow - 2), (70, 70, 84) if not tint else tuple(int(c_ * (1 - tint[3]) + tc * tint[3]) for c_, tc in zip((70, 70, 84), tint[:3])))
    # recontour extérieur (les facettes ont couvert le trait intérieur)
    v.stroke(pts, ow, "ink")
    return pts
