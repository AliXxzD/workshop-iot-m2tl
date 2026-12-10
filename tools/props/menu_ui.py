# Boutons du menu d'accueil en cartoon HD (même encre que les maps) : plaque de laque rouge à cadre doré, capuchons
# de bronze aux coins, état normal / sélectionné / appuyé. Sans texte : le libellé (JOUER...) est écrit par l'interface.
# Usage : python3 menu_ui.py <dossier_sortie>   - contenu généré à l'aide de l'IA
import os, sys, math
from ink import Ink, P
import cheminee

def plaque(w, h, state="normal", big=True):
    m = 10
    v = Ink(w + 2 * m, h + 2 * m, 3)
    x0, y0, x1, y1 = m, m, m + w, m + h
    dy = 4 if state == "pressed" else 0
    if state != "pressed":
        v.fill([(x0 + 6, y1 - 2), (x1 + 4, y1 - 2), (x1 + 4, y1 + 6), (x0 + 6, y1 + 6)], (26, 16, 38), 0)     # ombre portée
    y0 += dy; y1 += dy
    frame = "gold2" if state == "focus" else "gold1"
    v.shape([(x0 + 8, y0), (x1 - 8, y0), (x1, y0 + 8), (x1, y1 - 8), (x1 - 8, y1), (x0 + 8, y1), (x0, y1 - 8), (x0, y0 + 8)], frame, 4)
    i = 6
    lac = ("red1", "red0", "red2") if state != "pressed" else ("red0", (90, 18, 26), "red1")
    v.fill([(x0 + i + 4, y0 + i), (x1 - i - 4, y0 + i), (x1 - i, y0 + i + 4), (x1 - i, y1 - i - 4), (x1 - i - 4, y1 - i), (x0 + i + 4, y1 - i), (x0 + i, y1 - i - 4), (x0 + i, y0 + i + 4)], lac[0], 0)
    v.fill([(x0 + i, y0 + (y1 - y0) * 0.55), (x1 - i, y0 + (y1 - y0) * 0.5), (x1 - i, y1 - i - 4), (x1 - i - 4, y1 - i), (x0 + i + 4, y1 - i), (x0 + i, y1 - i - 4)], lac[1], 0)
    v.stroke([(x0 + i + 8, y0 + i + 5), (x1 - i - 30, y0 + i + 5)], 3, lac[2])                              # reflet laqué
    v.stroke([(x1 - i - 22, y0 + i + 5), (x1 - i - 16, y0 + i + 5)], 3, lac[2])
    v.stroke([(x0 + i + 2, y0 + i + 2), (x1 - i - 2, y0 + i + 2), (x1 - i - 2, y1 - i - 2), (x0 + i + 2, y1 - i - 2), (x0 + i + 2, y0 + i + 2)], 1.4, "gold0")
    for (cx, cy) in ((x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x0 + 2, y1 - 2), (x1 - 2, y1 - 2)):           # capuchons de bronze
        v.ell(cx - 7, cy - 7, cx + 7, cy + 7, "gold0", 2.5)
        v.ell(cx - 3, cy - 4, cx + 1, cy, "gold2", 0)
    if big:                                                                                                # médaillons latéraux
        for s, cx in ((-1, x0 + 2), (1, x1 - 2)):
            cy = (y0 + y1) / 2
            v.ell(cx - 13, cy - 13, cx + 13, cy + 13, frame, 3)
            v.ell(cx - 8, cy - 8, cx + 8, cy + 8, "red1", 1.5)
            pts = [(cx + math.cos(-math.pi / 2 + k * math.pi / 5) * (6 if k % 2 == 0 else 2.6), cy + math.sin(-math.pi / 2 + k * math.pi / 5) * (6 if k % 2 == 0 else 2.6)) for k in range(10)]
            v.shape(pts, "gold2", 1)
    if state == "focus":
        v.overlay([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (255, 230, 150, 30))
    return v.hd()

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for st in ("normal", "focus", "pressed"):
        plaque(300, 72, st, True).save(os.path.join(out, f"bouton_jouer_{st}.png"))
        plaque(210, 50, st, False).save(os.path.join(out, f"bouton_petit_{st}.png"))
