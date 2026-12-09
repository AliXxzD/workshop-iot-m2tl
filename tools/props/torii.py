# Grand torii à bannière du Maître Goon, sur escalier de pierre - dessin HD cartoon - contenu généré à l'aide de l'IA
import math
from ink import Ink

def stone_step(v, x0, x1, y0, y1, joints, seed_off=0):
    """Marche de pierre : dessus clair, face avant, ombre à droite, joints, éclats"""
    v.shape([(x0, y1), (x0 + 4, y0), (x1 - 4, y0), (x1, y1)], "st2", 10)
    v.fill([(x0 + 6, y0 + 3), (x1 - 6, y0 + 3), (x1 - 5, y0 + 12), (x0 + 5, y0 + 12)], "st3", 0)
    v.stroke([(x0 + 6, y0 + 13), (x1 - 6, y0 + 13)], 4)
    v.fill([(x1 - (x1 - x0) * 0.22, y0 + 15), (x1 - 6, y0 + 15), (x1 - 3, y1 - 3), (x1 - (x1 - x0) * 0.22, y1 - 3)], "st1", 0)
    for i, jx in enumerate(joints):
        v.stroke([(jx, y0 + 15), (jx + (2 if i % 2 else -2), y1 - 4)], 4)
    # éclats et grain
    for k, jx in enumerate(joints):
        v.ell(jx + 14, y0 + 20 + (k * 7) % 12, jx + 20, y0 + 24 + (k * 7) % 12, "st0", 0)
    v.stroke([(x0 + 30 + seed_off, y0 + 18), (x0 + 40 + seed_off, y0 + 28), (x0 + 36 + seed_off, y1 - 6)], 3)

def pillar(v, x0, x1, top, bot):
    w = x1 - x0
    v.shape([(x0, bot), (x0 + 2, top), (x1 - 2, top), (x1, bot)], "red1", 11)
    v.fill([(x1 - w * 0.32, top + 4), (x1 - 4, top + 4), (x1 - 3, bot - 4), (x1 - w * 0.32, bot - 4)], "red0", 0)
    v.stroke([(x0 + w * 0.22, top + 14), (x0 + w * 0.22, bot - 14)], 6, "red2")
    v.stroke([(x0 + w * 0.22, top + 30), (x0 + w * 0.22, top + 90)], 3, "red3")
    # écailles de laque
    for y in (top + 170, top + 330, bot - 120):
        v.shape([(x0 + w * 0.45, y), (x0 + w * 0.6, y - 6), (x0 + w * 0.68, y + 4), (x0 + w * 0.55, y + 12)], "red0", 4, 0)
    # grain du bois au trait
    for y in (top + 120, top + 260, top + 400):
        v.curve((x0 + w * 0.35, y), (x0 + w * 0.42, y + 20), (x0 + w * 0.36, y + 44), 3, "red0")

def kamaki(v, x0, x1, top, bot):
    """Manchon noir au pied du pilier, bague dorée"""
    v.shape([(x0, bot), (x0, top), (x1, top), (x1, bot)], "blk1", 10)
    v.fill([(x1 - (x1 - x0) * 0.3, top + 4), (x1 - 4, top + 4), (x1 - 4, bot - 4), (x1 - (x1 - x0) * 0.3, bot - 4)], "blk0", 0)
    v.stroke([(x0 + 10, top + 10), (x0 + 10, bot - 8)], 4, "blk2")
    v.shape([(x0 - 4, top + 8), (x0 - 4, top - 6), (x1 + 4, top - 6), (x1 + 4, top + 8)], "gold1", 8)
    v.stroke([(x0 + 2, top - 1), (x0 + (x1 - x0) * 0.5, top - 1)], 3, "gold2")

def goon_banner(v, x0, x1, y0, y1):
    cx = (x0 + x1) / 2
    # tringle et anneaux
    for rx in (x0 + 26, cx, x1 - 26):
        v.ell(rx - 10, y0 - 22, rx + 10, y0 + 2, "gold1", 7)
        v.ell(rx - 4, y0 - 16, rx + 4, y0 - 4, (0, 0, 0, 0), 0)
    # tissu, bas en queue d'aronde
    pts = [(x0, y0), (x1, y0), (x1 + 6, y1 - 30), (x1, y1), (cx + 50, y1 - 26), (cx, y1 + 6), (cx - 50, y1 - 26), (x0, y1), (x0 - 6, y1 - 30)]
    v.shape(pts, "red1", 11)
    v.fill([(x1 - 50, y0 + 4), (x1 - 4, y0 + 4), (x1 + 2, y1 - 30), (x1 - 4, y1 - 8), (x1 - 50, y1 - 28)], "red0", 0)
    # plis
    for fx in (x0 + 50, cx + 30):
        v.curve((fx, y0 + 20), (fx - 10, (y0 + y1) / 2), (fx + 4, y1 - 40), 4, "red0")
    # bordure dorée
    inner = [(x0 + 18, y0 + 18), (x1 - 18, y0 + 18), (x1 - 16, y1 - 42), (cx + 46, y1 - 42), (cx, y1 - 18), (cx - 46, y1 - 42), (x0 + 16, y1 - 42)]
    n = len(inner)
    for i in range(n):
        v.stroke([inner[i], inner[(i + 1) % n]], 9, "ink")
    for i in range(n):
        v.stroke([inner[i], inner[(i + 1) % n]], 5, "gold1")
    # emblème : soleil + gourde de saké dorée (pas de personnage : le Maître Goon sera fait par l'équipe)
    cy = y0 + (y1 - y0) * 0.42
    v.ell(cx - 84, cy - 84, cx + 84, cy + 84, "red2", 9)
    v.ell(cx - 70, cy - 70, cx + 70, cy + 70, "red1", 0)
    for a in range(12):                                   # rayons
        r = math.radians(a * 30)
        v.stroke([(cx + math.cos(r) * 92, cy + math.sin(r) * 92), (cx + math.cos(r) * 112, cy + math.sin(r) * 112)], 8, "gold1")
    v.ell(cx - 30, cy - 66, cx + 30, cy - 10, "gold1", 9)          # bulbe haut
    v.ell(cx - 44, cy - 20, cx + 44, cy + 64, "gold1", 9)          # bulbe bas
    v.fill([(cx - 22, cy - 22), (cx + 22, cy - 22), (cx + 26, cy - 8), (cx - 26, cy - 8)], "gold1", 0)
    v.ell(cx + 8, cy - 8, cx + 40, cy + 58, "gold0", 0)            # ombre droite
    v.ell(cx + 6, cy - 60, cx + 26, cy - 16, "gold0", 0)
    v.curve((cx - 30, cy + 40), (cx - 34, cy + 10), (cx - 18, cy - 6), 7, "gold2")
    v.ell(cx - 18, cy - 54, cx - 6, cy - 34, "gold2", 0)
    v.shape([(cx - 10, cy - 84), (cx + 10, cy - 84), (cx + 8, cy - 64), (cx - 8, cy - 64)], "rope0", 7, 0)   # bouchon
    v.stroke([(cx - 30, cy - 14), (cx + 30, cy - 14)], 10, "ink")                                          # cordon
    v.stroke([(cx - 28, cy - 14), (cx + 28, cy - 14)], 5, "red3")
    v.curve((cx + 26, cy - 14), (cx + 54, cy + 4), (cx + 48, cy + 40), 9, "ink")
    v.curve((cx + 26, cy - 14), (cx + 54, cy + 4), (cx + 48, cy + 40), 4, "red3")
    # glands dorés
    for tx, ty in ((x0, y1), (x1, y1), (cx, y1 + 6)):
        v.ell(tx - 9, ty - 4, tx + 9, ty + 14, "gold1", 6)
        v.shape([(tx - 7, ty + 12), (tx + 7, ty + 12), (tx + 9, ty + 40), (tx - 9, ty + 40)], "gold0", 6, 0)
        for k in (-4, 0, 4):
            v.stroke([(tx + k, ty + 18), (tx + k, ty + 36)], 2, "gold2")

def shimenawa(v, x0, x1, y, sag):
    pts = [(x0 + (x1 - x0) * t / 30, y + sag * math.sin(math.pi * t / 30)) for t in range(31)]
    v.stroke(pts, 30, "ink")
    v.stroke(pts, 22, "rope1")
    v.stroke([(p[0], p[1] - 5) for p in pts], 6, "rope2")
    for i in range(1, 30):              # torsade
        px, py = pts[i]
        v.stroke([(px - 6, py - 9), (px + 4, py + 9)], 4, "rope0")
    for i in (6, 15, 24):               # shide en zigzag
        px, py = pts[i]
        z = [(px - 12, py + 8), (px + 10, py + 8), (px + 16, py + 34), (px - 2, py + 34), (px + 6, py + 62), (px - 16, py + 62), (px - 22, py + 38), (px - 6, py + 38)]
        v.shape(z, "paper", 6, 0)
        v.fill([(px + 2, py + 12), (px + 9, py + 12), (px + 13, py + 31), (px + 4, py + 31)], "paper1", 0)
    for i in (2, 28):                   # pompons de paille
        px, py = pts[i]
        v.shape([(px - 8, py + 6), (px + 8, py + 6), (px + 12, py + 44), (px - 12, py + 44)], "rope1", 6, 0)
        for k in (-6, 0, 6):
            v.stroke([(px + k, py + 14), (px + k * 1.3, py + 40)], 3, "rope0")

def torii(seed=5):
    W, H = 720, 820
    v = Ink(W, H, seed)
    B = 806
    v.overlay_ell(10, B - 26, 710, B + 12, "shadow")
    # escalier (3 marches)
    stone_step(v, 30, 690, B - 44, B, (150, 290, 430, 560), 0)
    stone_step(v, 70, 650, B - 84, B - 40, (210, 360, 500), 40)
    stone_step(v, 110, 610, B - 124, B - 80, (260, 440), 80)
    # mousse et herbes dans les joints et sur les bords
    for x, y, rx in ((70, B - 46, 34), (610, B - 86, 26), (150, B - 126, 22), (420, B - 46, 20)):
        v.blob(x, y, rx, rx * 0.35, "moss1", 7, 7, 0.22)
        v.blob(x - rx * 0.2, y - 3, rx * 0.5, rx * 0.16, "moss2", 0, 6, 0.2)
    for gx, gy in ((34, B - 2), (684, B - 2), (112, B - 82), (606, B - 82)):
        for k, (dx, h) in enumerate(((-10, 26), (-2, 38), (6, 30), (14, 20))):
            v.shape([(gx + dx - 4, gy), (gx + dx + 4, gy), (gx + dx + (k - 1.5) * 4, gy - h)], "moss1" if k % 2 else "moss2", 5, 0)
    top = B - 124
    # piliers + manchons
    pillar(v, 160, 212, 130, top - 40)
    pillar(v, 508, 560, 130, top - 40)
    kamaki(v, 152, 220, top - 58, top + 2)
    kamaki(v, 500, 568, top - 58, top + 2)
    # nuki (traverse basse) qui dépasse des piliers, avec cales
    v.shape([(110, 214), (610, 214), (614, 250), (106, 250)], "red1", 11)
    v.fill([(110, 236), (610, 236), (612, 248), (108, 248)], "red0", 0)
    v.stroke([(120, 222), (600, 222)], 4, "red2")
    for px in (212, 508):
        side = 1 if px == 212 else -1
        v.shape([(px + side * 2, 204), (px + side * 16, 204), (px + side * 14, 260), (px + side * 2, 260)], "blk1", 7, 0)
    # gakuzuka (montant central) + plaque dorée avec emblème
    v.shape([(338, 130), (382, 130), (382, 214), (338, 214)], "red1", 10)
    v.fill([(368, 134), (380, 134), (380, 210), (368, 210)], "red0", 0)
    v.shape([(310, 138), (410, 138), (410, 206), (310, 206)], "blk1", 10)
    v.shape([(320, 148), (400, 148), (400, 196), (320, 196)], "gold1", 6)
    v.ell(344, 156, 376, 188, "gold0", 6)
    for a in range(5):                                    # fleur de cerisier stylisée
        r = math.radians(-90 + a * 72)
        v.ell(360 + math.cos(r) * 8 - 5, 172 + math.sin(r) * 8 - 5, 360 + math.cos(r) * 8 + 5, 172 + math.sin(r) * 8 + 5, "gold2", 0)
    # shimaki (poutre rouge) + kasagi (poutre noire aux bouts relevés)
    v.shape([(64, 108), (656, 108), (650, 136), (70, 136)], "red1", 11)
    v.fill([(70, 126), (650, 126), (648, 134), (72, 134)], "red0", 0)
    v.stroke([(80, 116), (520, 116)], 4, "red2")
    kas = [(4, 46), (40, 70), (140, 84), (360, 88), (580, 84), (680, 70), (716, 46), (712, 70), (690, 100), (580, 112), (360, 114), (140, 112), (30, 100), (8, 70)]
    v.shape(kas, "blk1", 12, 0.6)
    v.fill([(40, 74), (140, 88), (360, 92), (580, 88), (680, 74), (690, 82), (580, 96), (360, 98), (140, 96), (30, 82)], "blk2", 0)
    v.curve((24, 66), (200, 92), (360, 94), 4, (130, 122, 146))
    v.fill([(360, 104), (580, 102), (690, 96), (690, 100), (580, 110), (360, 112)], "blk0", 0)
    for ex in (12, 708):                                   # bouts dorés
        v.ell(ex - 10, 42, ex + 10, 62, "gold1", 7)
    # corde sacrée et bannière
    goon_banner(v, 252, 468, 290, top - 70)
    shimenawa(v, 212, 508, 268, 26)
    return v

if __name__ == "__main__":
    import sys
    torii().hd().save(sys.argv[1] if len(sys.argv) > 1 else "torii_hd.png")
