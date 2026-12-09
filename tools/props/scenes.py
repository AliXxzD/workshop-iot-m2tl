# Écrans liés en cartoon HD : panorama continu + props posés au fond du chemin - contenu généré à l'aide de l'IA
# Usage : python3 scenes.py <dossier_sortie>   -> floor1_courtyard.png, temple_entree.png, world_strip.png
import os, sys
from PIL import Image, ImageOps
from ink import Ink
from world import world, SW, SH, SCREENS, SUN
from lighting import cast_shadow, lantern_glow, water_light, grade
from toro import toro
from torii import torii
from sakura import sakura
from ambiance import sake_offering, komainu

PATH_BACK = 380   # bord arrière du chemin : base des props
FEET = 400        # pieds de Kevin

def place(bg, sprite, cx, base, h, glow=False):
    """Pose un prop au fond du chemin, éclairé côté soleil (miroir s'il est à gauche du soleil), avec ombre portée"""
    if cx < SUN[0]:
        sprite = ImageOps.mirror(sprite)        # les props sont dessinés éclairés à gauche
    w = round(sprite.width * h / sprite.height)
    im = sprite.resize((w, h), Image.LANCZOS)
    bb = im.getbbox()
    ox, oy = int(cx - w / 2), int(base - (bb[3] if bb else h))
    cast_shadow(bg, im, ox, oy, SUN)
    bg.alpha_composite(im, (ox, oy))
    if glow:
        return lantern_glow(bg, im, ox, oy)
    return im, ox, oy

def water_spans():
    spans = sorted((k * SW + a, k * SW + b) for k, s in enumerate(SCREENS) for a, b in s["water"])
    merged = []
    for a, b in spans:
        if merged and a <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    return merged

INFO = {}   # positions utiles aux animations (flammes, torii, masque d'eau)

def build(anim=False):
    import numpy as np
    from lighting import water_mask, _arr
    strip = world().hd()
    INFO["water"] = water_mask(_arr(strip), water_spans())
    water_light(strip, water_spans(), SUN)
    TORO, TORII = toro().hd(), torii().hd()
    # étage 1
    INFO["torii"] = place(strip, TORII, 130, PATH_BACK + 4, 205)
    place(strip, komainu().hd(), 262, PATH_BACK + 3, 98)
    INFO["flames"] = [place(strip, TORO, 360, PATH_BACK + 2, 100, glow=True)]
    place(strip, sake_offering().hd(), 478, PATH_BACK + 3, 126)
    # entrée du temple (après la cour) : façade monumentale cadrée serrée (le haut de la pagode sort de l'écran),
    # dessinée à l'échelle 1,47 (U=4.4) pour garder la même épaisseur de trait ; porte ~1,8x Kevin
    import temple
    temple.U, temple.CW, temple.CH, temple.OX, temple.OY = 4.4, 2400, 1240, 1200, 1220
    place(strip, temple.pagoda().hd(), SW + 478, PATH_BACK + 6, round(temple.CH / 3))
    # cerisier de l'étage 1 au premier plan
    layer = Ink(SW, SH, 305); sakura(layer, 305, falling=0 if anim else 40)
    strip.alpha_composite(layer.hd(), (0, 0))
    grade(strip, SUN)
    screens = {s["name"]: strip.crop((k * SW, 0, (k + 1) * SW, SH)) for k, s in enumerate(SCREENS)}
    return strip, screens

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    strip, screens = build()
    strip.save(os.path.join(out, "world_strip.png"))
    for name, im in screens.items():
        im.save(os.path.join(out, name + ".png"))
