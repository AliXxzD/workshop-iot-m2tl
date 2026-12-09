# Veinage du bois au trait (cartoon) : fibres ondulées, nœuds avec cernes, reflets, usure, clous - contenu généré à l'aide de l'IA
import math, random

def grain_seg(v, r, a, b, hw, dark, light=None, n=None, knot_p=0.35, w=1.3):
    """Veinage le long du segment a->b sur une pièce de demi-épaisseur hw (px écran)"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    n = n or max(1, int(hw * 2 / 3.2))
    knots = []
    if r.random() < knot_p and L > hw * 4:
        knots.append((r.uniform(0.2, 0.8) * L, r.uniform(-0.4, 0.4) * hw, r.uniform(0.25, 0.45) * hw * 2))
    for i in range(n):
        off = -hw * 0.8 + hw * 1.6 * (i + 0.5) / n + r.uniform(-0.4, 0.4)
        ph = r.uniform(0, 6.28); amp = r.uniform(0.3, 0.9); fr = r.uniform(18, 40)
        pts = []
        t = r.uniform(0, 6)
        while t < L - 2:
            o = off + amp * math.sin(t / fr * 6.28 + ph)
            for (kt, ko, ks) in knots:          # les fibres contournent le nœud
                d = t - kt
                if abs(d) < ks * 2.2:
                    push = (ks * 1.1) * math.exp(-(d / ks) ** 2)
                    o += push if o > ko else -push
            pts.append((a[0] + ux * t + nx * o, a[1] + uy * t + ny * o))
            t += 3
        # traits interrompus (plus naturel)
        k = 0
        while k < len(pts) - 2:
            seg = r.randint(4, 14)
            if r.random() < 0.8:
                v.stroke(pts[k:k + seg], w, dark)
            k += seg + r.randint(1, 4)
    for (kt, ko, ks) in knots:
        cx, cy = a[0] + ux * kt + nx * ko, a[1] + uy * kt + ny * ko
        rx, ry = ks * 0.9, ks * 0.5
        ang = math.atan2(uy, ux)
        def ell(sc):
            return [(cx + math.cos(q) * rx * sc * math.cos(ang) - math.sin(q) * ry * sc * math.sin(ang),
                     cy + math.cos(q) * rx * sc * math.sin(ang) + math.sin(q) * ry * sc * math.cos(ang)) for q in [j / 12 * 6.283 for j in range(13)]]
        v.fill(ell(1.0), dark, 0)
        v.stroke(ell(1.25), w, dark)
        if light:
            v.fill(ell(0.45), light, 0)
    if light:                                   # reflet le long de l'arête éclairée
        o = -hw * 0.7
        v.stroke([(a[0] + ux * 3 + nx * o, a[1] + uy * 3 + ny * o), (a[0] + ux * (L * r.uniform(0.3, 0.7)) + nx * o, a[1] + uy * (L * 0.5) + ny * o)], w, light)

def grain_rect(v, r, x0, y0, x1, y1, dark, light=None, vertical=False, **kw):
    if vertical:
        cx = (x0 + x1) / 2
        grain_seg(v, r, (cx, y0), (cx, y1), (x1 - x0) / 2, dark, light, **kw)
    else:
        cy = (y0 + y1) / 2
        grain_seg(v, r, (x0, cy), (x1, cy), (y1 - y0) / 2, dark, light, **kw)

def nail_heads(v, x, y0, y1, col=(60, 50, 60)):
    for y in (y0, y1):
        v.ell(x - 1.3, y - 1.3, x + 1.3, y + 1.3, col, 0)

def scratches(v, r, x0, y0, x1, y1, col, n=6):
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        L = r.uniform(5, 14); a = r.uniform(-0.2, 0.2)
        v.stroke([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], 1, col)
