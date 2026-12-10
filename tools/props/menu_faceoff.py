# Menu d'accueil : Maître Goon en buste géant dans le ciel derrière la pagode (on comprend que c'est le boss, tout en
# haut), Kevin fier en bas au premier plan qui lui fait face. Les personnages sont les images de l'équipe
# (assets/source/characters), seulement recadrées, mises à l'échelle, teintées au couchant. contenu généré à l'aide de l'IA
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw
import title_hd as T

def load(path, flip=False):
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getbbox())
    return ImageOps.mirror(im) if flip else im

def rim(im, col, k=0.9, tint=(1.0, 0.94, 0.92)):
    a = np.asarray(im).astype(np.float32)
    a[..., :3] = a[..., :3] * np.array(tint) + np.array((6, 0, 4))
    al = a[..., 3] / 255
    edge = al - np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    a[..., :3] += np.clip(edge, 0, 1)[..., None] * np.array(col) * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

def goon_sky(chars, w=360):
    """Buste géant : teinté vers le ciel (lointain) et fondu en bas dans les montagnes"""
    im = load(os.path.join(chars, "portraits", "master_goon_confident.png"))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    sky = np.array((150, 90, 150), np.float32)
    a[..., :3] = a[..., :3] * 0.8 + sky * 0.2
    h = a.shape[0]
    fade = np.clip((np.arange(h) / h - 0.55) / 0.4, 0, 1)[:, None]
    a[..., 3] *= (1 - fade) * 0.92
    return rim(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"), (255, 200, 150), 1.2, tint=(1, 1, 1))

def build(chars, anim=False):
    g = goon_sky(chars)
    gpos = (400 - g.width // 2, -6)
    bg = T.build(anim=anim, pagoda_h=300, behind=lambda s: s.alpha_composite(g, gpos)).convert("RGBA")
    kev = load(os.path.join(chars, "kevin_side_neutral.png"))
    kev = kev.resize((round(kev.width * 360 / kev.height), 360), Image.LANCZOS)
    kev = rim(kev, (255, 170, 120))
    kpos = (130, 476)
    comp = bg.copy()
    lay = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([kpos[0] - 90, kpos[1] - 14, kpos[0] + 90, kpos[1] + 4], fill=(26, 16, 38, 130))
    comp.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    comp.alpha_composite(kev, (kpos[0] - kev.width // 2, kpos[1] - kev.height))
    return bg, kev, kpos, comp

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    chars = sys.argv[2] if len(sys.argv) > 2 else "../../assets/source/characters"
    os.makedirs(out, exist_ok=True)
    bg, kev, kpos, comp = build(chars, anim=True)
    bg.save(os.path.join(out, "menu_fond.png")); kev.save(os.path.join(out, "menu_kevin.png"))
    comp.save(os.path.join(out, "menu_faceoff.png"))
    print(kev.size, kpos)
