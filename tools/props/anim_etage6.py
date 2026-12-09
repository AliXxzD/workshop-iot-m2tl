# Animations de l'étage 6 (palier du showman + terrasse du sommet) : feux d'artifice dans le ciel (fusée qui monte puis
# gerbe de particules qui retombent), flammes des braseros, étincelles des mèches, étoiles qui scintillent, reflets sur
# les trophées, éclairs d'artifice entre les portes dorées, lanternes.
# Usage : python3 anim_etage6.py <dossier_aperçu> <dossier_assets>   - contenu généré à l'aide de l'IA
import json, math, os, random, sys
from PIL import Image, ImageDraw
import etage6 as E6
from etage6 import FLOOR, W, H, BRAZIERS
from anim import sheet, glow_sprite
from anim_interieur import lantern_frames, save_preview, FPS, N
from anim_etage2 import flame_frames
from shade import glow

COLS = [(255, 120, 170), (120, 200, 255), (255, 220, 110), (170, 255, 150), (220, 150, 255)]

def bursts(seed=3):
    r = random.Random(seed)
    out = []
    for k in range(4):
        out.append(dict(t0=k * 12, x=r.uniform(220, 720), y=r.uniform(60, 170), x_start=r.uniform(200, 700), rad=r.uniform(46, 70), col=list(COLS[k % len(COLS)]), n=26, seed=r.randrange(999)))
    return out

def draw_burst(im, b, t, spark, flash):
    """Fusée qui monte 5 images, puis gerbe sur 18 images (particules + traînée, gravité, fondu)"""
    age = (t - b["t0"]) % N
    d = ImageDraw.Draw(im)
    if age < 5:
        a = age / 5
        x = b["x_start"] + (b["x"] - b["x_start"]) * a; y = 300 + (b["y"] - 300) * a
        d.line([(x, y), (x - (b["x"] - b["x_start"]) * 0.05, y + 18)], fill=(255, 230, 180, 200), width=2)
        im.alpha_composite(spark, (int(x - spark.width / 2), int(y - spark.height / 2)))
        return
    e = age - 5
    if e >= 18:
        return
    p = e / 18
    if e < 3:
        g = flash.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * (1 - e / 3))))
        im.alpha_composite(g, (int(b["x"] - g.width / 2), int(b["y"] - g.height / 2)))
    r = random.Random(b["seed"])
    col = tuple(b["col"])
    for i in range(b["n"]):
        ang = i / b["n"] * 2 * math.pi + r.uniform(-0.1, 0.1)
        sp = b["rad"] * r.uniform(0.8, 1.05)
        dist = sp * (1 - (1 - p) ** 2.2)
        x = b["x"] + math.cos(ang) * dist; y = b["y"] + math.sin(ang) * dist + 30 * p * p
        x2 = b["x"] + math.cos(ang) * dist * 0.8; y2 = b["y"] + math.sin(ang) * dist * 0.8 + 30 * (p * 0.9) ** 2
        al = int(255 * (1 - p) ** 1.3)
        d.line([(x2, y2), (x, y)], fill=col + (al,), width=2)
        if p > 0.5 and (i + e) % 3 == 0:
            continue
        d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=(255, 255, 240, al))

def main(prev, assets):
    os.makedirs(prev, exist_ok=True)
    lanterns, piv = lantern_frames()
    flames = flame_frames(mw=22, seed=7)
    spark = glow(3, (255, 220, 150), 1.0)
    flash = glow(60, (255, 230, 200), 0.35)
    brz_glow = glow(90, (255, 140, 60), 0.28, squash=0.8)
    star_g = glow_sprite(3, (255, 250, 230), 1.0)
    # ---- sommet ----
    v, fuses = E6.sommet(anim=True)
    sb = E6.light(v.hd()).convert("RGBA")
    bs = bursts()
    r = random.Random(5)
    twinkle = [dict(x=round(r.uniform(0, W), 1), y=round(r.uniform(10, 200), 1), ph=round(r.uniform(0, 6.28), 2), f=r.choice((1, 2, 3))) for _ in range(16)]
    fuse_items = [dict(x=round(x, 1), y=round(y, 1), ph=round(r.uniform(0, 1), 2)) for x, y in fuses]
    s_lant = [(120, 96 - 11 * 2.6), (680, 96 - 11 * 2.6)]
    frames = []
    for t in range(N):
        im = sb.copy()
        u = t / N * 2 * math.pi
        for s in twinkle:
            a = 0.5 + 0.5 * math.sin(u * s["f"] + s["ph"])
            if a > 0.6:
                g = star_g.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * (a - 0.6) * 2.5)))
                im.alpha_composite(g, (int(s["x"] - 3), int(s["y"] - 3)))
        for b in bs:
            draw_burst(im, b, t, spark, flash)
        for k, (x, y) in enumerate(BRAZIERS):
            fl = 0.75 + 0.15 * math.sin(u * 3 + k) + 0.1 * math.sin(u * 7 + k * 2)
            g = brz_glow.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * fl)))
            im.alpha_composite(g, (int(x - g.width / 2), int(FLOOR - 90 - g.height / 2)))
            f = flames[(t + k * 5) % len(flames)]
            f2 = f.resize((int(f.width * 1.2), int(f.height * 1.2)), Image.LANCZOS)
            im.alpha_composite(f2, (int(x - f2.width / 2), int(FLOOR - 72 - f2.height)))
        for fz in fuse_items:                         # étincelles au bout des mortiers
            a = (t / N * 4 + fz["ph"]) % 1
            for j in range(3):
                ang = -math.pi / 2 + (j - 1) * 0.6
                x = fz["x"] + math.cos(ang) * a * 14; y = fz["y"] - 2 + math.sin(ang) * a * 14 + a * a * 8
                g = spark.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * (1 - a))))
                im.alpha_composite(g, (int(x - 3), int(y - 3)))
        for k, (x, y) in enumerate(s_lant):
            im.alpha_composite(lanterns[(t + k * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage6_sommet_anime.gif"), os.path.join(prev, "etage6_sommet_anime.mp4"))
    # ---- palier ----
    eb = E6.light_entree(E6.entree6(anim=True).hd()).convert("RGBA")
    door_flash = glow(50, (255, 140, 200), 0.5, squash=1.6)
    glints = [(330, 186), (386, 176), (436, 190), (386, 274), (608, 200), (738, 200)]
    e_lant = [(210, 112 - 11 * 2.6), (400, 112 - 11 * 2.6)]
    frames = []
    for t in range(N):
        im = eb.copy()
        for k, tf in enumerate((6, 22, 38)):          # éclairs d'artifice dans l'entrebâillement
            e = (t - tf) % N
            if e < 6:
                g = door_flash.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * (1 - e / 6))))
                im.alpha_composite(g, (int(686 - g.width / 2), int(180 + k * 40 - g.height / 2)))
        for k, (x, y) in enumerate(glints):           # reflets qui passent sur l'or
            e = (t - k * 8) % N
            if e < 4:
                g = star_g.resize((13, 13), Image.LANCZOS)
                g.putalpha(g.split()[3].point(lambda q: int(q * (1 - abs(e - 1.5) / 2.5))))
                im.alpha_composite(g, (int(x - 6), int(y - 6)))
        for k, (x, y) in enumerate(e_lant):
            im.alpha_composite(lanterns[(t + k * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage6_entree_anime.gif"), os.path.join(prev, "etage6_entree_anime.mp4"))
    # ---- assets ----
    for sub, base in (("etage6_entree", eb), ("etage6_sommet", sb)):
        d = os.path.join(assets, sub); os.makedirs(d, exist_ok=True)
        base.save(os.path.join(d, sub + "_base.png"))
    c = os.path.join(assets, "commun"); os.makedirs(c, exist_ok=True)
    flash.save(os.path.join(c, "flash_artifice.png")); brz_glow.save(os.path.join(c, "lueur_brasero.png"))
    door_flash.save(os.path.join(c, "eclair_porte.png")); star_g.save(os.path.join(c, "scintillement.png"))
    note = "Positions en px écran 800x480, boucle de loop_frames à fps. Sprites dessinés par-dessus <écran>_base.png. contenu généré à l'aide de l'IA"
    lant = dict(sheet="../commun/lanterne_12f.png", frame_w=48, frame_h=64, frames=12, pivot=list(piv))
    spec_s = dict(screen="etage6_sommet", fps=FPS, loop_frames=N, note=note,
                  fireworks=dict(items=bs, flash="../commun/flash_artifice.png", spark="../commun/etincelle.png",
                                 move="age = (t - t0) mod N ; montée 5 images de (x_start, 300) à (x, y) ; puis 18 images : n particules à angle i/n 2pi, dist = rad (1 - (1-p)^2.2), +30 p² de gravité, alpha (1-p)^1.3, p = (age-5)/18 ; flash les 3 premières images"),
                  braziers=dict(sheet="../commun/flammes_12f.png", scale=1.2, anchors_bottom=[[x, FLOOR - 72] for x, _ in BRAZIERS], glow="../commun/lueur_brasero.png", glow_center_y=FLOOR - 90),
                  fuse_sparks=dict(sprite="../commun/etincelle.png", items=fuse_items, move="a = (4 t/N + ph) mod 1 ; 3 étincelles en éventail vers le haut, rayon 14 a, chute 8 a²"),
                  stars=dict(sprite="../commun/scintillement.png", items=twinkle, move="a = 0.5 + 0.5 sin(f u + ph) ; visible si a > 0.6"),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in s_lant]))
    spec_e = dict(screen="etage6_entree", fps=FPS, loop_frames=N, note=note,
                  door_flashes=dict(sprite="../commun/eclair_porte.png", center_x=686, ys=[180, 220, 260], start_frames=[6, 22, 38], length=6),
                  glints=dict(sprite="../commun/scintillement.png", pos=[list(p) for p in glints], stagger=8, length=4),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in e_lant]))
    for sub, spec in (("etage6_sommet", spec_s), ("etage6_entree", spec_e)):
        with open(os.path.join(assets, sub, sub + "_anim.json"), "w") as f:
            json.dump(spec, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2] if len(sys.argv) > 2 else "out/anim")
