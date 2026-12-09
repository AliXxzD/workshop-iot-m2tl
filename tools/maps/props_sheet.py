# Planche + sprites séparés (PNG transparents) des props d'Asie de l'Est - contenu généré à l'aide de l'IA
# Usage : python3 props_sheet.py <dossier_sortie>
import os, sys
from PIL import Image, ImageDraw
import gen_maps as g
import detail_props as dp

class AlphaCanvas(g.Canvas):
    def __init__(s, w, h):
        s.im = Image.new("RGBA", (w * g.K, h * g.K), (0, 0, 0, 0))
        s.d = ImageDraw.Draw(s.im)

# nom, (largeur, hauteur) en unités, fonction de dessin (base au bas de la boîte)
PROPS = [
    ("prop_stone_lantern", (38, 66), lambda cv, w, h: dp.stone_lantern(cv, w / 2, h - 2, 1.3)),
    ("prop_komainu_left", (48, 62), lambda cv, w, h: dp.komainu(cv, w / 2, h - 2, 1.1, 1)),
    ("prop_komainu_right", (48, 62), lambda cv, w, h: dp.komainu(cv, w / 2, h - 2, 1.1, -1)),
    ("prop_taiko", (62, 62), lambda cv, w, h: dp.taiko(cv, w / 2 - 4, h - 2, 1.3)),
    ("prop_hokora", (52, 62), lambda cv, w, h: dp.hokora(cv, w / 2, h - 2, 1.2)),
    ("prop_torii_shimenawa", (90, 84), lambda cv, w, h: dp.shimenawa_torii(cv, 12, h - 2, 66, 74)),
    ("prop_pavilion", (104, 104), lambda cv, w, h: dp.pavilion(cv, w / 2, h - 2)),
]

def render(out):
    os.makedirs(out, exist_ok=True)
    ims = []
    for name, (w, h), fn in PROPS:
        cv = AlphaCanvas(w, h)
        fn(cv, w, h)
        im = cv.im.reduce(g.K // g.SCALE)
        im.save(os.path.join(out, name + ".png"))
        ims.append((name, im))
    W = sum(im.width for _, im in ims) + 20 * (len(ims) + 1)
    H = max(im.height for _, im in ims) + 40
    sheet = Image.new("RGBA", (W, H), (58, 44, 82, 255))
    x = 20
    for _, im in ims:
        sheet.alpha_composite(im, (x, H - 20 - im.height)); x += im.width + 20
    sheet.save(os.path.join(out, "props_sheet.png"))

if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "props")
