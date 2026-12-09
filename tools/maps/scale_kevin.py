# Réduit les sprites cartoon de Kevin à la taille de la cinématique (hauteur 160 px, portraits 112 px), sans changer le style.
# Contenu généré à l'aide de l'IA. Usage : python3 scale_kevin.py <racine_repo> <dossier_sortie>
import glob, os, sys
from PIL import Image

def anim(files, target_h, out_dir, prefix):
    ims = [Image.open(f).convert("RGBA") for f in files]
    bbs = [im.getbbox() for im in ims]
    bb = (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))
    s = target_h / (bb[3] - bb[1])
    os.makedirs(out_dir, exist_ok=True)
    for i, im in enumerate(ims, 1):
        im = im.crop(bb)
        im.resize((round(im.width * s), target_h), Image.LANCZOS).save(os.path.join(out_dir, f"{prefix}_{i}.png"))

if __name__ == "__main__":
    repo, out = sys.argv[1], sys.argv[2]
    a = os.path.join(repo, "assets")
    anim([os.path.join(a, "source/characters/kevin_side_neutral.png")], 160, out, "kevin_idle")
    for n in ("walk", "walk_drunk", "jump"):
        fs = sorted(glob.glob(os.path.join(a, f"sprites/kevin/{n}/right_*.png")), key=lambda f: int(f.rsplit("_", 1)[1][:-4]))
        anim(fs, 160, out, f"kevin_{n}")
    for p in ("neutral", "angry", "drunk"):
        anim([os.path.join(a, f"source/characters/portraits/kevin_{p}.png")], 112, out, f"kevin_portrait_{p}")
