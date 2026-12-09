# "Shader" d'éclairage pour les intérieurs : couleur de base × (ambiance + somme des sources), au lieu d'éclaircir
# en écran (qui délave). Ajoute occlusion ambiante au sol / sous le plafond, bloom des zones très claires,
# brume de fumée et tramage anti-bandes RGB565. contenu généré à l'aide de l'IA
import numpy as np
from PIL import Image, ImageFilter
from lighting import _arr, _img

def lightmap(shape, ambient, lights, flicker=None):
    Hh, Ww = shape
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    L = np.zeros((Hh, Ww, 3), np.float32) + np.array(ambient, np.float32)
    for i, (x, y, rad, col, inten) in enumerate(lights):
        k = flicker[i] if flicker is not None else 1.0
        d2 = ((xx - x) ** 2 + ((y - yy) * 1.15) ** 2) / (rad * rad)
        fall = 1.0 / (1.0 + d2 * 2.2) ** 1.6                 # décroissance douce (proche de l'inverse du carré)
        L += fall[..., None] * (np.array(col, np.float32) / 255.0) * inten * k
    return L

def shade(im, ambient, lights, floor=392, ceil=86, haze=None, bloom=0.5, ao=0.32, seed=1, extra=None):
    s = _arr(im)
    rgb = s[..., :3]
    Hh, Ww = rgb.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    L = lightmap((Hh, Ww), ambient, lights)
    if extra is not None:
        L = L + extra
    out = rgb * L
    # occlusion ambiante : jonction mur/sol, dessous du plafond, bas de l'écran
    occ = 1 - ao * np.exp(-np.clip(floor - yy, 0, None) / 16) * (yy < floor)
    occ *= 1 - ao * 0.8 * np.exp(-np.clip(yy - ceil, 0, None) / 22) * (yy > ceil)
    occ *= 1 - 0.35 * np.clip((yy - floor - 20) / 70, 0, 1)
    out *= occ[..., None]
    if haze:                                                    # fumée qui stagne (couleur, hauteur, force)
        col, ytop, a = haze
        h = np.clip(1 - (yy - 0) / ytop, 0, 1) * a
        out = out * (1 - h[..., None]) + np.array(col, np.float32) / 255 * L.mean(-1, keepdims=True) * h[..., None]
    out = np.clip(out, 0, 1.2)
    if bloom:
        hi = np.clip(out - 0.78, 0, None)
        b = Image.fromarray((np.clip(hi / 0.42, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
        b = np.asarray(b).astype(np.float32) / 255
        out = 1 - (1 - np.clip(out, 0, 1)) * (1 - b * bloom * np.array((1.0, 0.78, 0.5), np.float32))
    rng = np.random.default_rng(seed)
    out += rng.uniform(-1.2, 1.2, out.shape).astype(np.float32) / 255
    s[..., :3] = np.clip(out, 0, 1)
    return _img(s)

def glow(r, col, a, squash=1.0):
    """Sprite de lueur additive (pour faire vaciller une source dans le jeu)"""
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    d = np.hypot(xx, yy / squash) / r
    al = np.clip(np.exp(-d * d * 2.8) * a, 0, 1)
    rgb = np.zeros(al.shape + (3,), np.float32) + np.array(col, np.float32)
    return Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA")

def cone(shape, apex, target, half_w, col, inten, blur=14):
    """Faisceau de projecteur (trapèze flou de l'apex vers la cible) -> terme de lumière HxWx3"""
    from PIL import ImageDraw
    Hh, Ww = shape
    m = Image.new("L", (Ww, Hh), 0)
    ax, ay = apex; tx, ty = target
    ImageDraw.Draw(m).polygon([(ax - 6, ay), (ax + 6, ay), (tx + half_w, ty), (tx - half_w, ty)], fill=255)
    ImageDraw.Draw(m).ellipse([tx - half_w * 1.1, ty - 10, tx + half_w * 1.1, ty + 12], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255
    return m[..., None] * np.array(col, np.float32) / 255 * inten
