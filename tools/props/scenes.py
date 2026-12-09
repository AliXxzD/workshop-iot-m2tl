# Écrans liés en cartoon HD : panorama continu + props posés au fond du chemin - contenu généré à l'aide de l'IA
# Usage : python3 scenes.py <dossier_sortie>   -> floor1_courtyard.png, floor2_bridge.png, world_strip.png
import os, sys
from PIL import Image
from ink import Ink
from world import world, SW, SH, SCREENS
from toro import toro
from torii import torii
from sakura import sakura

PATH_BACK = 380   # bord arrière du chemin : base des props
FEET = 400        # pieds de Kevin

def place(bg, sprite, cx, base, h):
    w = round(sprite.width * h / sprite.height)
    im = sprite.resize((w, h), Image.LANCZOS)
    bb = im.getbbox()
    bg.alpha_composite(im, (int(cx - w / 2), int(base - (bb[3] if bb else h))))

def build():
    strip = world().hd()
    TORO, TORII = toro().hd(), torii().hd()
    # étage 1
    place(strip, TORII, 130, PATH_BACK + 4, 205)
    place(strip, TORO, 360, PATH_BACK + 2, 100)
    # étage 2 : un tōrō de chaque côté de l'entrée (après le ponton qui vient de l'étage 1)
    place(strip, TORO, SW + 236, PATH_BACK + 2, 100)
    place(strip, TORO, SW + 560, PATH_BACK + 2, 100)
    # cerisier de l'étage 1 au premier plan
    layer = Ink(SW, SH, 305); sakura(layer, 305)
    strip.alpha_composite(layer.hd(), (0, 0))
    screens = {s["name"]: strip.crop((k * SW, 0, (k + 1) * SW, SH)) for k, s in enumerate(SCREENS)}
    return strip, screens

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    strip, screens = build()
    strip.save(os.path.join(out, "world_strip.png"))
    for name, im in screens.items():
        im.save(os.path.join(out, name + ".png"))
