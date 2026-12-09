# Moteur de dessin "encre cartoon" pour les props HD - contenu généré à l'aide de l'IA
# Style aligné sur les sprites de Kevin : contour encré épais, traits intérieurs fins,
# ombres en aplat (lumière à gauche), hachures et textures au trait, pas de dégradé.
import math, random
from PIL import Image, ImageDraw

INK = (26, 16, 38)
P = dict(
    ink=INK,
    st0=(78, 66, 92), st1=(112, 100, 124), st2=(150, 138, 156), st3=(190, 180, 190), st4=(226, 218, 222),
    moss0=(58, 96, 44), moss1=(96, 140, 52), moss2=(150, 186, 66), moss3=(198, 220, 110),
    glow0=(238, 120, 40), glow1=(255, 176, 60), glow2=(255, 222, 120), glow3=(255, 248, 210),
    shadow=(26, 16, 38, 90),
    red0=(120, 26, 34), red1=(186, 42, 40), red2=(226, 82, 56), red3=(246, 140, 96),
    blk0=(30, 24, 40), blk1=(54, 46, 70), blk2=(86, 78, 104),
    gold0=(176, 120, 30), gold1=(232, 182, 58), gold2=(255, 226, 120),
    rope0=(170, 130, 70), rope1=(220, 182, 110), rope2=(246, 222, 160),
    paper=(250, 246, 236), paper1=(214, 206, 200),
    sil=(44, 26, 40),
)

class Ink:
    """Toile supersamplée x SS ; coordonnées en pixels de l'image HD finale"""
    SS = 2
    def __init__(s, w, h, seed=1):
        s.w, s.h = w, h
        s.im = Image.new("RGBA", (w * s.SS, h * s.SS), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)
        s.r = random.Random(seed)
    def c(s, col):
        return P[col] if isinstance(col, str) else col
    def _pts(s, pts, wobble):
        if not wobble:
            return [(x * s.SS, y * s.SS) for x, y in pts]
        out = []
        n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            L = math.hypot(x1 - x0, y1 - y0)
            k = max(1, int(L / 18))
            for j in range(k):
                t = j / k
                jx = s.r.uniform(-wobble, wobble) if j else 0
                jy = s.r.uniform(-wobble, wobble) if j else 0
                out.append(((x0 + (x1 - x0) * t + jx) * s.SS, (y0 + (y1 - y0) * t + jy) * s.SS))
        return out
    def shape(s, pts, fill, ow=10, wobble=1.2):
        """Forme pleine + contour encré (contour dessiné en dessous, épaissi, pour des coins ronds)"""
        q = s._pts(pts, wobble)
        if ow:
            s.d.polygon(q, fill=INK)
            s.d.line(q + [q[0]], fill=INK, width=int(ow * s.SS), joint="curve")
            for x, y in q:
                rr = ow * s.SS / 2
                s.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=INK)
        s.d.polygon(q, fill=s.c(fill))
        return q
    def fill(s, pts, col, wobble=0.8):
        s.d.polygon(s._pts(pts, wobble), fill=s.c(col))
    def ell(s, x0, y0, x1, y1, fill, ow=10):
        S = s.SS
        if ow:
            s.d.ellipse([(x0 - ow / 2) * S, (y0 - ow / 2) * S, (x1 + ow / 2) * S, (y1 + ow / 2) * S], fill=INK)
        s.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=s.c(fill))
    def stroke(s, pts, w=4, col="ink"):
        S = s.SS
        q = [(x * S, y * S) for x, y in pts]
        s.d.line(q, fill=s.c(col), width=int(w * S), joint="curve")
        rr = w * S / 2
        for x, y in (q[0], q[-1]):
            s.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=s.c(col))
    def curve(s, p0, p1, p2, w=4, col="ink", n=16):
        pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]
        s.stroke(pts, w, col)
    def blob(s, cx, cy, rx, ry, fill, ow=8, n=9, lumpy=0.25):
        """Touffe organique (mousse, nuage) : contour bosselé"""
        pts = []
        for i in range(n * 3):
            a = 2 * math.pi * i / (n * 3)
            bump = 1 + lumpy * abs(math.sin(a * n / 2))
            pts.append((cx + math.cos(a) * rx * bump, cy + math.sin(a) * ry * bump))
        return s.shape(pts, fill, ow, wobble=0)
    def overlay(s, pts, col):
        """Aplat semi-transparent (lueur, ombre portée) sur ce qui est déjà dessiné"""
        lay = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).polygon(s._pts(pts, 0), fill=s.c(col))
        s.im.alpha_composite(lay)
    def overlay_ell(s, x0, y0, x1, y1, col):
        S = s.SS
        lay = Image.new("RGBA", s.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=s.c(col))
        s.im.alpha_composite(lay)
    def hd(s):
        return s.im.resize((s.w, s.h), Image.LANCZOS)
