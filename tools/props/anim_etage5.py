# Animations de l'étage 5 (palier + jardin mort du génie) : lueur magique de la lampe qui pulse, étincelles et volute
# lavande qui sortent du bec, filet de sable qui tombe d'une fissure du plafond, poussière dans le clair de lune,
# fumée du narguilé, étoiles qui scintillent sous l'arche, lanternes.
# Usage : python3 anim_etage5.py <dossier_aperçu> <dossier_assets>   - contenu généré à l'aide de l'IA
import json, math, os, random, sys
from PIL import Image, ImageDraw
import etage5 as E5
from etage5 import FLOOR, W, H, LAMP
from anim import sheet, glow_sprite
from anim_interieur import lantern_frames, smoke_frames, dust, save_preview, FPS, N
from anim_etage2 import tint
from anim_etage4 import motes_layer
from shade import glow

SPOUT = (469, 280)
SAND_X, SAND_Y0, SAND_Y1 = 476, 84, FLOOR - 8

def sparkles(x, y, n, seed):
    r = random.Random(seed)
    return [dict(x=x + r.uniform(-6, 6), y=y, ph=round(r.uniform(0, 1), 3), h=round(r.uniform(60, 140), 1), amp=round(r.uniform(6, 16), 1), f=r.choice((1, 2))) for _ in range(n)]

def put_sparkle(im, spr, it, t):
    a = (t / N + it["ph"]) % 1
    y = it["y"] - a * it["h"]; x = it["x"] + it["amp"] * math.sin(a * 2 * math.pi * it["f"]) + a * 10
    g = spr.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * math.sin(math.pi * a))))
    im.alpha_composite(g, (int(x - spr.width / 2), int(y - spr.height / 2)))

def sand_grains(n=26, seed=4):
    r = random.Random(seed)
    return [dict(dx=round(r.uniform(-1.6, 1.6), 1), ph=round(r.uniform(0, 1), 3)) for _ in range(n)]

def main(prev, assets):
    os.makedirs(prev, exist_ok=True)
    lanterns, piv = lantern_frames()
    pivot_y = 112 - 11 * 2.6
    spark = glow_sprite(4, (255, 220, 255), 1.0)
    mote = glow_sprite(3, (210, 220, 255), 0.8)
    lamp_glow = glow(90, (230, 150, 255), 0.30, squash=0.8)
    wisp = tint([f.resize((50, 130), Image.LANCZOS) for f in smoke_frames(seed=12)], (214, 180, 250))
    hookah_smoke = tint([f.resize((54, 140), Image.LANCZOS) for f in smoke_frames(seed=13)], (226, 214, 240))
    grains = sand_grains()
    # ---- jardin ----
    jb = E5.light(E5.jardin(anim=True).hd()).convert("RGBA")
    sp = sparkles(SPOUT[0], SPOUT[1], 12, 2)
    motes = dust([(220, 300, 200, FLOOR - 10, -0.4)], 24, 11)
    j_lant = [(150, pivot_y), (680, pivot_y)]
    frames = []
    for t in range(N):
        im = jb.copy()
        u = t / N * 2 * math.pi
        k = 0.7 + 0.3 * math.sin(u)
        g = lamp_glow.copy(); g.putalpha(g.split()[3].point(lambda a: int(a * k)))
        im.alpha_composite(g, (int(LAMP[0] - g.width / 2), int(LAMP[1] - g.height / 2)))
        f = wisp[t % len(wisp)]
        im.alpha_composite(f, (int(SPOUT[0] - f.width / 2 + 4), int(SPOUT[1] + 6 - f.height)))
        for it in sp:
            put_sparkle(im, spark, it, t)
        motes_layer(im, motes, mote, t, 0.7)
        d = ImageDraw.Draw(im)
        d.line([(SAND_X, SAND_Y0), (SAND_X + 0.5, SAND_Y1)], fill=(230, 206, 160, 120), width=1)
        for gr in grains:
            a = (t / N * 3 + gr["ph"]) % 1
            y = SAND_Y0 + (SAND_Y1 - SAND_Y0) * a
            d.ellipse([SAND_X + gr["dx"] - 1, y - 1, SAND_X + gr["dx"] + 1, y + 1], fill=(236, 214, 170, 255))
        for k2, (x, y) in enumerate(j_lant):
            im.alpha_composite(lanterns[(t + k2 * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage5_jardin_anime.gif"), os.path.join(prev, "etage5_jardin_anime.mp4"))
    # ---- palier ----
    eb = E5.light_entree(E5.entree5(anim=True).hd()).convert("RGBA")
    twinkle = sparkles(690, FLOOR - 40, 14, 6)
    arch_glow = glow(70, (230, 150, 255), 0.30, squash=0.9)
    e_lant = [(230, pivot_y), (430, pivot_y)]
    frames = []
    for t in range(N):
        im = eb.copy()
        u = t / N * 2 * math.pi
        k = 0.7 + 0.3 * math.sin(u + 1)
        g = arch_glow.copy(); g.putalpha(g.split()[3].point(lambda a: int(a * k)))
        im.alpha_composite(g, (int(690 - g.width / 2), int(FLOOR - 70 - g.height / 2)))
        for it in twinkle:
            put_sparkle(im, spark, it, t)
        f = hookah_smoke[t % len(hookah_smoke)]
        im.alpha_composite(f, (int(360 - f.width / 2), int(FLOOR - 112 - f.height)))
        for k2, (x, y) in enumerate(e_lant):
            im.alpha_composite(lanterns[(t + k2 * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage5_entree_anime.gif"), os.path.join(prev, "etage5_entree_anime.mp4"))
    # ---- assets ----
    for sub, base in (("etage5_entree", eb), ("etage5_jardin", jb)):
        d = os.path.join(assets, sub); os.makedirs(d, exist_ok=True)
        base.save(os.path.join(d, sub + "_base.png"))
    c = os.path.join(assets, "commun"); os.makedirs(c, exist_ok=True)
    sheet(wisp[::2]).save(os.path.join(c, "volute_lavande_24f.png"))
    sheet(hookah_smoke[::2]).save(os.path.join(c, "fumee_narguile_24f.png"))
    spark.save(os.path.join(c, "etincelle_magique.png")); lamp_glow.save(os.path.join(c, "lueur_lampe.png")); mote.save(os.path.join(c, "poussiere_lune.png"))
    note = "Positions en px écran 800x480, boucle de loop_frames à fps. Sprites dessinés par-dessus <écran>_base.png. contenu généré à l'aide de l'IA"
    lant = dict(sheet="../commun/lanterne_12f.png", frame_w=48, frame_h=64, frames=12, pivot=list(piv))
    sp_move = "a = (t/N + ph) mod 1 ; y = y - a h ; x = x + amp sin(2 pi f a) + 10 a ; alpha sin(pi a)"
    spec_j = dict(screen="etage5_jardin", fps=FPS, loop_frames=N, note=note,
                  lamp_glow=dict(sprite="../commun/lueur_lampe.png", center=list(LAMP), alpha="0.7 + 0.3 sin(u)"),
                  lamp_wisp=dict(sheet="../commun/volute_lavande_24f.png", frame_w=50, frame_h=130, anchor_bottom=[SPOUT[0] + 4, SPOUT[1] + 6]),
                  sparkles=dict(sprite="../commun/etincelle_magique.png", move=sp_move, items=sp),
                  sand_stream=dict(x=SAND_X, y0=SAND_Y0, y1=SAND_Y1, color="#ecd6aa", grains=grains, move="trait fin + grains : a = (3 t/N + ph) mod 1 ; y = y0 + (y1 - y0) a"),
                  dust=dict(sprite="../commun/poussiere_lune.png", items=motes),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in j_lant]))
    spec_e = dict(screen="etage5_entree", fps=FPS, loop_frames=N, note=note,
                  arch_glow=dict(sprite="../commun/lueur_lampe.png", scale=0.78, center=[690, FLOOR - 70], alpha="0.7 + 0.3 sin(u + 1)"),
                  sparkles=dict(sprite="../commun/etincelle_magique.png", move=sp_move, items=twinkle),
                  hookah_smoke=dict(sheet="../commun/fumee_narguile_24f.png", frame_w=54, frame_h=140, anchor_bottom=[360, FLOOR - 112]),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in e_lant]))
    for sub, spec in (("etage5_jardin", spec_j), ("etage5_entree", spec_e)):
        with open(os.path.join(assets, sub, sub + "_anim.json"), "w") as f:
            json.dump(spec, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2] if len(sys.argv) > 2 else "out/anim")
