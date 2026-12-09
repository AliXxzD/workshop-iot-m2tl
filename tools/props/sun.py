# Soleil réaliste "shadé" : lueur atmosphérique, rayons, disque avec assombrissement du limbe, bloom - contenu généré à l'aide de l'IA
# Rendu par pixel (numpy) avec tramage léger pour éviter les bandes une fois converti en RGB565.
import numpy as np
from PIL import Image

def _screen(base, col, a):
    """Mélange 'screen' : éclaircit sans saturer brutalement"""
    c = np.array(col, dtype=np.float32) / 255.0
    return 1.0 - (1.0 - base) * (1.0 - c * a[..., None])

def render_sun(v, sx, sy, r, seed=3):
    S = v.SS
    im = np.asarray(v.im).astype(np.float32) / 255.0
    rgb, alpha = im[..., :3], im[..., 3:]
    H, W = rgb.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx / S - sx, yy / S - sy
    d = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    # 1. lueur atmosphérique large (le ciel se réchauffe autour du soleil)
    rgb = _screen(rgb, (255, 120, 70), 0.6 * np.exp(-d / (r * 4.2)))
    rgb = _screen(rgb, (255, 190, 110), 0.8 * np.exp(-d / (r * 1.4)))
    # 2. rayons crépusculaires : modulation angulaire irrégulière
    rng = np.random.default_rng(seed)
    rays = np.zeros_like(d)
    for k, a in zip((7, 11, 17, 23), (0.45, 0.3, 0.2, 0.15)):
        rays += a * (0.5 + 0.5 * np.sin(ang * k + rng.uniform(0, 6.28)))
    rays = np.clip(rays - 0.45, 0, None) ** 1.3
    rgb = _screen(rgb, (255, 214, 150), 1.2 * rays * np.exp(-d / (r * 3.2)) * (d > r))
    # 3. disque : assombrissement centre-bord (limbe) + cœur chaud
    t = np.clip(d / r, 0, 1)
    mu = np.sqrt(np.clip(1 - t * t, 0, 1))
    edge, mid, core = np.array((255, 128, 48)) / 255.0, np.array((255, 196, 96)) / 255.0, np.array((255, 252, 230)) / 255.0
    k1 = np.clip(mu ** 0.5, 0, 1)[..., None]
    disc = edge * (1 - k1) + mid * k1
    k2 = np.clip((mu - 0.55) / 0.45, 0, 1)[..., None] ** 1.4
    disc = disc * (1 - k2) + core * k2
    # bord doux (1,5 px) et légère irrégularité de chaleur en bas du disque
    cover = np.clip((r - d) * S / 1.5 + 0.5, 0, 1)
    wob = 0.04 * np.sin(yy / S * 0.9) * np.clip((dy / r), 0, 1)
    disc = np.clip(disc - wob[..., None], 0, 1)
    rgb = rgb * (1 - cover[..., None]) + disc * cover[..., None]
    # 4. bloom autour du disque
    rgb = _screen(rgb, (255, 236, 180), 0.85 * np.exp(-np.clip(d - r, 0, None) / (r * 0.16)) * (d >= r - 1))
    # tramage léger (anti-bandes RGB565)
    rgb = rgb + rng.uniform(-1.2, 1.2, rgb.shape[:2])[..., None] / 255.0
    out = np.concatenate([np.clip(rgb, 0, 1), alpha], axis=-1)
    v.im = Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA")
    from PIL import ImageDraw
    v.d = ImageDraw.Draw(v.im)
