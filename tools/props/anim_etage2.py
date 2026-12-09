# Animations de l'étage 2 (entrée + cuisine du ramoneur) : flammes, étincelles, fumée de suie de la trappe,
# vapeur des marmites, lanternes qui se balancent, lueur du feu qui vacille, fumée sous la porte.
# Usage : python3 anim_etage2.py <dossier_aperçu> <dossier_assets>   - contenu généré à l'aide de l'IA
import json, math, os, random, sys
import numpy as np
from PIL import Image
from ink import Ink
import etage2 as E2
from etage2 import FLOOR, W, H, FX0, FX1
from anim import sheet
from anim_interieur import lantern_frames, smoke_frames, save_preview, FPS, N
from shade import glow

def flame_frames(mw=24, n=12, seed=1):
    """Flammes de foyer : 5 langues qui ondulent (boucle), dégradé braise -> jaune -> blanc"""
    r = random.Random(seed)
    tongues = [dict(x=(i - 2) / 2.2, h=r.uniform(0.6, 1.0), ph=r.uniform(0, 6.28), sp=r.choice((1, 2))) for i in range(5)]
    w, h = int(mw * 2 + 8), 48
    out = []
    for f in range(n):
        v = Ink(w, h, 1)
        u = f / n * 2 * math.pi
        for layer, (col, sc) in enumerate((((255, 110, 30), 1.0), ((255, 180, 60), 0.72), ((255, 236, 160), 0.42))):
            for t in tongues:
                cx = w / 2 + t["x"] * mw * 0.8
                ht = (h - 6) * t["h"] * sc * (0.75 + 0.25 * math.sin(u * t["sp"] + t["ph"]))
                sway = 4 * math.sin(u * t["sp"] + t["ph"] * 1.7) * sc
                bw = mw * 0.32 * (0.6 + sc * 0.4)
                pts = [(cx - bw, h - 2), (cx - bw * 0.7, h - 2 - ht * 0.45), (cx + sway, h - 2 - ht), (cx + bw * 0.7, h - 2 - ht * 0.45), (cx + bw, h - 2)]
                v.fill(pts, col, 0)
        out.append(v.hd())
    return out

def sparks(fires, n_per=6, seed=4):
    r = random.Random(seed)
    return [dict(x=fx + r.uniform(-14, 14), y=FLOOR - 30, ph=r.uniform(0, 1), vx=r.uniform(-0.4, 0.4), h=r.uniform(40, 90)) for fx, fy in fires for _ in range(n_per)]

def tint(frames, col):
    out = []
    for f in frames:
        a = np.asarray(f).copy()
        a[..., 0], a[..., 1], a[..., 2] = col
        out.append(Image.fromarray(a, "RGBA"))
    return out

def main(prev, assets):
    os.makedirs(prev, exist_ok=True)
    lanterns, piv = lantern_frames()
    pivot_y = 112 - 11 * 2.6
    flames = flame_frames()
    smoke_dark = tint([f.resize((70, 170), Image.LANCZOS) for f in smoke_frames(seed=5)], (112, 98, 114))
    steam = [f.resize((56, 84), Image.LANCZOS) for f in smoke_frames(seed=8)]
    door_smoke = tint([f.resize((60, 120), Image.LANCZOS) for f in smoke_frames(seed=11)], (70, 60, 72))
    spark = glow(3, (255, 200, 110), 1.0)
    fire_glow = glow(110, (255, 130, 50), 0.32, squash=0.8)
    door_glow = glow(120, (255, 130, 50), 0.28, squash=0.9)

    # ---- cuisine ----
    v, fires = E2.etage2(anim=True)
    kb = E2.light(v.hd(), fires).convert("RGBA")
    s_items = sparks(fires)
    k_lant = [(120, pivot_y), (620, pivot_y)]
    trap = ((FX0 + FX1) / 2, 124)
    steams = [(420, 236), (538, 262), (344, 258)]
    frames = []
    for t in range(N):
        im = kb.copy()
        u = t / N * 2 * math.pi
        fl = 0.75 + 0.15 * math.sin(u * 3) + 0.1 * math.sin(u * 7 + 1)
        g = fire_glow.copy(); g.putalpha(g.split()[3].point(lambda a: int(a * fl)))
        im.alpha_composite(g, (int(420 - g.width / 2), int(FLOOR - 40 - g.height / 2)))
        for k, (fx, fy) in enumerate(fires):
            f = flames[(t + k * 4) % len(flames)]
            sc = 1.15 if k == 1 else 0.95
            f2 = f.resize((int(f.width * sc), int(f.height * sc)), Image.LANCZOS)
            im.alpha_composite(f2, (int(fx - f2.width / 2), int(FLOOR - 16 - f2.height)))
        for sp in s_items:
            a = (t / N + sp["ph"]) % 1
            y = sp["y"] - a * sp["h"]; x = sp["x"] + sp["vx"] * a * 40 + 3 * math.sin(a * 12)
            if a > 0.85:
                continue
            g = spark.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * (1 - a))))
            im.alpha_composite(g, (int(x - 3), int(y - 3)))
        f = smoke_dark[t % len(smoke_dark)]
        im.alpha_composite(f, (int(trap[0] - f.width / 2), int(trap[1] + 30 - f.height)))
        for k, (sx, sy) in enumerate(steams):
            f = steam[(t + k * 16) % len(steam)]
            im.alpha_composite(f, (int(sx - f.width / 2), int(sy - f.height)))
        for k, (x, y) in enumerate(k_lant):
            im.alpha_composite(lanterns[(t + k * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage2_cuisine_anime.gif"), os.path.join(prev, "etage2_cuisine_anime.mp4"))

    # ---- entrée ----
    eb = E2.light_entree(E2.entree2(anim=True).hd()).convert("RGBA")
    e_lant = [(230, pivot_y), (420, pivot_y)]
    frames = []
    for t in range(N):
        im = eb.copy()
        u = t / N * 2 * math.pi
        fl = 0.7 + 0.2 * math.sin(u * 3) + 0.1 * math.sin(u * 5 + 2)
        g = door_glow.copy(); g.putalpha(g.split()[3].point(lambda a: int(a * fl)))
        im.alpha_composite(g, (int(700 - g.width / 2), int(340 - g.height / 2)))
        for k, sx in enumerate((660, 710, 750)):
            f = door_smoke[(t + k * 16) % len(door_smoke)]
            im.alpha_composite(f, (int(sx - f.width / 2), int(150 - f.height + 20)))
        for k, (x, y) in enumerate(e_lant):
            im.alpha_composite(lanterns[(t + k * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage2_entree_anime.gif"), os.path.join(prev, "etage2_entree_anime.mp4"))

    # ---- assets ----
    for sub, base in (("etage2_entree", eb), ("etage2_cuisine", kb)):
        d = os.path.join(assets, sub); os.makedirs(d, exist_ok=True)
        base.save(os.path.join(d, sub + "_base.png"))
    c = os.path.join(assets, "commun"); os.makedirs(c, exist_ok=True)
    sheet(flames).save(os.path.join(c, "flammes_12f.png"))
    sheet(smoke_dark[::2]).save(os.path.join(c, "fumee_suie_24f.png"))
    sheet(steam[::2]).save(os.path.join(c, "vapeur_24f.png"))
    spark.save(os.path.join(c, "etincelle.png"))
    fire_glow.save(os.path.join(c, "lueur_foyer.png"))
    note = "Positions en px écran 800x480, boucle de loop_frames à fps. Sprites dessinés par-dessus <écran>_base.png. contenu généré à l'aide de l'IA"
    lant = dict(sheet="../commun/lanterne_12f.png", frame_w=48, frame_h=64, frames=12, pivot=list(piv))
    spec_k = dict(screen="etage2_cuisine", fps=FPS, loop_frames=N, note=note,
                  flames=dict(sheet="../commun/flammes_12f.png", frame_w=flames[0].width, frames=12, anchors_bottom=[[round(fx), FLOOR - 16] for fx, _ in fires], scale=[0.95, 1.15, 0.95], offset_frames=4),
                  sparks=dict(sprite="../commun/etincelle.png", items=s_items, move="a = (t/N + ph) mod 1 ; y = y - a h ; x = x + 40 vx a + 3 sin(12 a) ; alpha 1-a, caché si a > 0.85"),
                  trap_smoke=dict(sheet="../commun/fumee_suie_24f.png", frame_w=70, frame_h=170, anchor_bottom=[round(trap[0]), trap[1] + 30]),
                  steam=dict(sheet="../commun/vapeur_24f.png", frame_w=56, frame_h=84, anchors_bottom=[list(p) for p in steams], offset_frames=8),
                  fire_glow=dict(sprite="../commun/lueur_foyer.png", center=[420, FLOOR - 40], alpha="0.75 + 0.15 sin(3u) + 0.1 sin(7u + 1)", blend="alpha"),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in k_lant]))
    spec_e = dict(screen="etage2_entree", fps=FPS, loop_frames=N, note=note,
                  door_glow=dict(sprite="../commun/lueur_foyer.png", center=[700, 340], alpha="0.7 + 0.2 sin(3u) + 0.1 sin(5u + 2)"),
                  door_smoke=dict(sheet="../commun/fumee_suie_24f.png", anchors_bottom=[[660, 170], [710, 170], [750, 170]], offset_frames=8),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in e_lant]))
    for sub, spec in (("etage2_cuisine", spec_k), ("etage2_entree", spec_e)):
        with open(os.path.join(assets, sub, sub + "_anim.json"), "w") as f:
            json.dump(spec, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2] if len(sys.argv) > 2 else "out/anim")
