# Animations de l'étage 4 (palier + étable du fermier) : cloche de vache qui se balance, brins de paille qui tombent du
# grenier, poussière de foin dans le rayon de soleil, mouches au-dessus des auges, paille qui s'envole de la grange,
# lanternes. Usage : python3 anim_etage4.py <dossier_aperçu> <dossier_assets>   - contenu généré à l'aide de l'IA
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
from ink import Ink
import etage4 as E4
from etage4 import FLOOR, W, H, BELL, LOFT_Y
from anim import sheet, glow_sprite
from anim_interieur import lantern_frames, dust, save_preview, FPS, N
from anim_etage3 import dim

WARM = (0.92, 0.84, 0.78)

def bell_frames(n=N, amp=9.0):
    """Cloche seule sur toile 40x60, pivot (20, 2) ; balancement amorti qui reprend (boucle)"""
    v = Ink(40, 60, 2)
    E4.cowbell(v, 20, 2)
    base = dim(v.hd(), WARM)
    return [base.rotate(amp * math.sin(t / n * 2 * math.pi * 2) * (0.6 + 0.4 * math.cos(t / n * 2 * math.pi)), resample=Image.BICUBIC, center=(20, 2)) for t in range(n)], (20, 2)

def straw_sprite(seed):
    r = random.Random(seed)
    v = Ink(16, 16, seed)
    a = r.uniform(0, math.pi)
    v.stroke([(8 - math.cos(a) * 6, 8 - math.sin(a) * 6), (8 + math.cos(a) * 6, 8 + math.sin(a) * 6)], 1.6, r.choice(("hay1", "hay2", "hay3")))
    return dim(v.hd(), WARM)

def falling_straw(x0, x1, y0, y1, n, seed):
    r = random.Random(seed)
    return [dict(x=round(r.uniform(x0, x1), 1), y0=y0, y1=y1, ph=round(r.uniform(0, 1), 3), amp=round(r.uniform(4, 10), 1), spin=r.choice((-1, 1)), s=r.randrange(4)) for _ in range(n)]

def place_straw(im, sprites, it, t):
    a = (t / N + it["ph"]) % 1
    y = it["y0"] + (it["y1"] - it["y0"]) * a
    x = it["x"] + it["amp"] * math.sin(a * 2 * math.pi * 2)
    spr = sprites[it["s"]].rotate(it["spin"] * a * 720, resample=Image.BICUBIC)
    if a > 0.9:
        spr = spr.copy(); spr.putalpha(spr.split()[3].point(lambda q: int(q * (1 - a) * 10)))
    im.alpha_composite(spr, (int(x - 8), int(y - 8)))

def flies(centers, seed=5):
    r = random.Random(seed)
    return [dict(cx=cx, cy=cy, rx=round(r.uniform(8, 16), 1), ry=round(r.uniform(4, 9), 1), f=r.choice((2, 3)), ph=round(r.uniform(0, 6.28), 2)) for cx, cy in centers for _ in range(3)]

def motes_layer(im, motes, mote, t, k=0.8):
    u = t / N * 2 * math.pi
    for m in motes:
        a = 0.5 + 0.5 * math.sin(u * m["tw"] + m["ph"])
        if a < 0.2:
            continue
        x = m["x"] + m["rx"] * math.sin(u + m["ph"]); y = m["y"] + m["ry"] * math.sin(u * 2 + m["ph"]) * 0.5
        g = mote.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * a * k)))
        im.alpha_composite(g, (int(x - mote.width / 2), int(y - mote.height / 2)))

def main(prev, assets):
    os.makedirs(prev, exist_ok=True)
    lanterns, piv = lantern_frames()
    pivot_y = 112 - 11 * 2.6
    bells, bpiv = bell_frames()
    straws = [straw_sprite(s) for s in range(4)]
    mote = glow_sprite(3, (255, 226, 160), 0.9)
    # ---- étable ----
    lb = E4.light(E4.etable(anim=True).hd()).convert("RGBA")
    fall = falling_straw(330, 540, LOFT_Y + 10, FLOOR - 4, 10, 3)
    motes = dust([(196, 290, 230, FLOOR - 10, -0.9)], 28, 9)
    fl = flies([(375, FLOOR - 40), (485, FLOOR - 40)])
    l_lant = [(200, pivot_y), (700, pivot_y)]
    frames = []
    for t in range(N):
        im = lb.copy()
        u = t / N * 2 * math.pi
        motes_layer(im, motes, mote, t)
        for it in fall:
            place_straw(im, straws, it, t)
        im.alpha_composite(bells[t], (int(BELL[0] - bpiv[0]), int(BELL[1] - bpiv[1])))
        d = ImageDraw.Draw(im)
        for f in fl:
            x = f["cx"] + f["rx"] * math.sin(u * f["f"] + f["ph"]); y = f["cy"] + f["ry"] * math.sin(u * f["f"] * 2 + f["ph"] * 1.3)
            d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(30, 24, 30, 255))
            if t % 2:
                d.line([(x - 3, y - 2), (x + 3, y - 2)], fill=(220, 220, 230, 160))
        for k, (x, y) in enumerate(l_lant):
            im.alpha_composite(lanterns[(t + k * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage4_etable_anime.gif"), os.path.join(prev, "etage4_etable_anime.mp4"))
    # ---- palier ----
    eb = E4.light_entree(E4.entree4(anim=True).hd()).convert("RGBA")
    e_motes = dust([(640, 760, 170, FLOOR - 20, 0.0)], 22, 10)
    drift = [dict(it, y0=FLOOR - 100, y1=FLOOR - 4) for it in falling_straw(560, 640, 0, 0, 6, 8)]
    e_lant = [(210, pivot_y), (470, pivot_y)]
    frames = []
    for t in range(N):
        im = eb.copy()
        motes_layer(im, e_motes, mote, t)
        for it in drift:
            place_straw(im, straws, it, t)
        for k, (x, y) in enumerate(e_lant):
            im.alpha_composite(lanterns[(t + k * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage4_entree_anime.gif"), os.path.join(prev, "etage4_entree_anime.mp4"))
    # ---- assets ----
    for sub, base in (("etage4_entree", eb), ("etage4_etable", lb)):
        d = os.path.join(assets, sub); os.makedirs(d, exist_ok=True)
        base.save(os.path.join(d, sub + "_base.png"))
    c = os.path.join(assets, "commun"); os.makedirs(c, exist_ok=True)
    sheet(bells[::4]).save(os.path.join(c, "cloche_vache_12f.png"))
    sheet(straws).save(os.path.join(c, "brins_paille_4.png"))
    mote.save(os.path.join(c, "poussiere_foin.png"))
    note = "Positions en px écran 800x480, boucle de loop_frames à fps. Sprites dessinés par-dessus <écran>_base.png. contenu généré à l'aide de l'IA"
    lant = dict(sheet="../commun/lanterne_12f.png", frame_w=48, frame_h=64, frames=12, pivot=list(piv))
    straw_move = "brins_paille_4.png (4 cases 16x16) ; a = (t/N + ph) mod 1 ; y = y0 + (y1 - y0) a ; x = x + amp sin(4 pi a) ; rotation spin*720 a degrés ; fondu après a = 0.9"
    spec_l = dict(screen="etage4_etable", fps=FPS, loop_frames=N, note=note,
                  cowbell=dict(sheet="../commun/cloche_vache_12f.png", frame_w=40, frame_h=60, frames=12, pivot=list(bpiv), pos=list(BELL)),
                  falling_straw=dict(sheet="../commun/brins_paille_4.png", move=straw_move, items=fall),
                  dust=dict(sprite="../commun/poussiere_foin.png", items=motes),
                  flies=dict(color="#1e181e", radius=1.5, items=fl, move="x = cx + rx sin(f u + ph) ; y = cy + ry sin(2 f u + 1.3 ph) ; ailes 1 image sur 2"),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in l_lant]))
    spec_e = dict(screen="etage4_entree", fps=FPS, loop_frames=N, note=note,
                  dust=dict(sprite="../commun/poussiere_foin.png", items=e_motes),
                  drifting_straw=dict(sheet="../commun/brins_paille_4.png", move=straw_move, items=drift),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in e_lant]))
    for sub, spec in (("etage4_etable", spec_l), ("etage4_entree", spec_e)):
        with open(os.path.join(assets, sub, sub + "_anim.json"), "w") as f:
            json.dump(spec, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2] if len(sys.argv) > 2 else "out/anim")
