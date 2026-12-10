# Écran d'accueil en cartoon HD (même moteur que les étages) : la pagode au loin au coucher du soleil, torii et
# lanternes de pierre, rivière au centre, cerisiers en fleurs qui encadrent le haut de l'écran.
# Pas de texte dans l'image : le logo et la barre de chargement sont dessinés par l'interface. Haut-centre (x 200-600,
# y 50-230) et bas-centre (y 380-460) laissés calmes pour eux. contenu généré à l'aide de l'IA
import os, sys
from PIL import Image, ImageOps
from ink import Ink
import world as WD
import scenes as SC
import lighting as LI
from toro import toro
from torii import torii
from sakura import sakura

SUN = (400, 268, 50)
SCREEN = dict(name="title_screen",
              massif=[(120, 440), (190, 330), (250, 276), (300, 250), (340, 262), (380, 226), (420, 240), (460, 220), (500, 252), (560, 290), (640, 360), (720, 440)],
              clouds=[(60, 150, 140, 52), (640, 140, 170, 60)],
              trees=[(40, "c", 120), (110, "b", 92), (690, "b", 96), (770, "c", 124)],
              water=[(300, 500)])
INFO = {}

def build(anim=False, pagoda_h=214, behind=None):
    WD.SUN = SUN; SC.SUN = SUN
    strip = WD.world([SCREEN]).hd()
    spans = [tuple(s) for s in SCREEN["water"]]
    INFO["water"] = LI.water_mask(LI._arr(strip), spans)
    LI.water_light(strip, spans, SUN)
    if behind:
        behind(strip)          # calque glissé entre le ciel/montagnes et la pagode
    import temple
    INFO["pagoda"] = SC.place(strip, temple.pagoda().hd(), 400, SC.PATH_BACK - 4 + (pagoda_h - 214) // 6, pagoda_h)
    INFO["torii"] = SC.place(strip, torii().hd(), 150, SC.PATH_BACK + 4, 230)
    T = toro().hd()
    INFO["flames"] = [SC.place(strip, T, x, SC.PATH_BACK + 2, 96, glow=True) for x in (270, 540)]
    SC.place(strip, ImageOps.mirror(torii().hd()), 660, SC.PATH_BACK + 4, 230)
    # deux cerisiers qui encadrent le haut (gauche + miroir à droite)
    lay = Ink(800, 480, 305); sakura(lay, 305, falling=0 if anim else 30)
    L = lay.hd()
    lay2 = Ink(800, 480, 306); sakura(lay2, 306, falling=0 if anim else 20)
    R = ImageOps.mirror(lay2.hd())
    strip.alpha_composite(L.resize((640, 384), Image.LANCZOS), (-40, -40))
    strip.alpha_composite(R.resize((560, 336), Image.LANCZOS), (280, -40))
    LI.grade(strip, SUN)
    return strip

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    build().save(os.path.join(out, "title_screen_hd.png"))
