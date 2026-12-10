# Menu d'accueil « face-à-face » : grand temple au fond, Kevin (gauche) et Maître Goon (droite) en grand qui se toisent.
# Les personnages sont les images de l'équipe (assets/source/characters), seulement posés, ombrés et teintés au soleil
# couchant pour s'intégrer au décor. Sorties : fond seul, calques des persos, composition. contenu généré à l'aide de l'IA
import os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps
import title_hd as T

def prep(path, h, flip=False, rim=(255, 170, 120)):
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getbbox())
    if flip:
        im = ImageOps.mirror(im)
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    # léger étalonnage coucher de soleil + liseré chaud côté temple (contre-jour)
    a[..., :3] = a[..., :3] * np.array((1.0, 0.94, 0.92)) + np.array((6, 0, 4))
    al = a[..., 3] / 255
    edge = al - np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    a[..., :3] += np.clip(edge, 0, 1)[..., None] * np.array(rim) * 0.9
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

def shadow(bg, cx, y, w):
    lay = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    from PIL import ImageDraw
    ImageDraw.Draw(lay).ellipse([cx - w / 2, y - 9, cx + w / 2, y + 9], fill=(26, 16, 38, 130))
    bg.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))

def build(chars_dir, anim=False):
    bg = T.build(anim=anim, pagoda_h=360).convert("RGBA")
    kev = prep(os.path.join(chars_dir, "kevin_side.png"), 330)
    goon = prep(os.path.join(chars_dir, "master_goon_ref.png"), 356, flip=True, rim=(255, 190, 130))
    pos = dict(kevin=(128, 474), goon=(682, 474))
    comp = bg.copy()
    for name, im in (("kevin", kev), ("goon", goon)):
        cx, base = pos[name]
        shadow(comp, cx, base - 6, im.width * 0.8)
        comp.alpha_composite(im, (int(cx - im.width / 2), int(base - im.height)))
    return bg, kev, goon, pos, comp

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    chars = sys.argv[2] if len(sys.argv) > 2 else "../../assets/source/characters"
    os.makedirs(out, exist_ok=True)
    bg, kev, goon, pos, comp = build(chars, anim=True)
    bg.save(os.path.join(out, "menu_fond.png")); kev.save(os.path.join(out, "menu_kevin.png")); goon.save(os.path.join(out, "menu_goon.png"))
    comp.save(os.path.join(out, "menu_faceoff.png"))
