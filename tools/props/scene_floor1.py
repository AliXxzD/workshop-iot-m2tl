# Assemblage de l'étage 1 en cartoon HD : fond + props posés au fond du chemin (Kevin passe devant) - contenu généré à l'aide de l'IA
import sys
from PIL import Image
from backdrop import backdrop
from toro import toro
from torii import torii
from ink import Ink
from sakura import sakura

PATH_BACK = 380   # bord arrière du chemin : les props y posent leur base
FEET = 400        # ligne des pieds de Kevin (devant les props)

def place(bg, sprite, cx, base, h):
    """Pose un sprite HD réduit à la hauteur h, centré en cx, base (bas visible) sur la ligne base"""
    w = round(sprite.width * h / sprite.height)
    im = sprite.resize((w, h), Image.LANCZOS)
    bbox = im.getbbox()
    bottom = bbox[3] if bbox else h
    bg.alpha_composite(im, (int(cx - w / 2), int(base - bottom)))

def scene():
    bg = backdrop().hd()
    place(bg, torii().hd(), 130, PATH_BACK + 4, 205)
    place(bg, toro().hd(), 360, PATH_BACK + 2, 100)
    # cerisier au premier plan (au-dessus des props, cadre le haut gauche)
    layer = Ink(800, 480, 305)
    sakura(layer, 305)
    bg.alpha_composite(layer.hd())
    return bg

if __name__ == "__main__":
    scene().save(sys.argv[1] if len(sys.argv) > 1 else "floor1_hd.png")
