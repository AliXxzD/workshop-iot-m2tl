# Animations de l'étage 3 (palier + loge du clown) : pluie dans le hublot, goutte de la fuite qui tombe dans le seau,
# ballons qui flottent au bout de leur ficelle, ampoule du miroir qui grésille, poussière dans le projecteur,
# projecteur qui vacille, lanternes qui se balancent.
# Usage : python3 anim_etage3.py <dossier_aperçu> <dossier_assets>   - contenu généré à l'aide de l'IA
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
from ink import Ink
import etage3 as E3
from etage3 import FLOOR, W, H, WIN, BALLOON, STAGE_X0, STAGE_X1, STAGE_H, SPOT_APEX
from anim import sheet, glow_sprite
from anim_interieur import lantern_frames, dust, save_preview, FPS, N
from shade import glow

DIM = (0.80, 0.80, 0.92)        # les sprites ajoutés après le shader prennent la teinte bleutée de la pièce

def dim(im, k=DIM):
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= np.array(k, np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

def rain_frames(n=N, rr=WIN[2], seed=2):
    """Pluie oblique dans le hublot (disque de rayon rr), boucle parfaite : chaque goutte descend d'un multiple de la hauteur"""
    r = random.Random(seed)
    S = 2 * rr
    drops = [dict(x=r.uniform(-10, S + 10), y=r.uniform(0, S), L=r.uniform(8, 16), k=r.choice((1, 2)), a=r.randint(110, 200)) for _ in range(42)]
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).ellipse([1, 1, S - 2, S - 2], fill=255)
    out = []
    for t in range(n):
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for p in drops:
            y = (p["y"] + t / n * S * p["k"]) % (S + 20) - 10
            x = p["x"] - (y - p["y"]) * 0.25
            x = (x + 10) % (S + 20) - 10
            d.line([(x, y), (x - p["L"] * 0.25, y + p["L"])], fill=(170, 190, 240, p["a"]), width=1)
        a = np.asarray(im).copy(); a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(mask) / 255).astype(np.uint8)
        out.append(Image.fromarray(a, "RGBA"))
    return out

def balloon_sprite(col, rr=13):
    v = Ink(40, 46, 1)
    E3.balloon(v, 20, 18, rr, col)
    return dim(v.hd()), (20, 18 + rr + 4)          # point d'attache de la ficelle (nœud)

def draw_string(im, a, b, sway):
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(13):
        t = i / 12
        x = a[0] + (b[0] - a[0]) * t + sway * math.sin(t * math.pi) * 0.5
        y = a[1] + (b[1] - a[1]) * t
        pts.append((x, y))
    d.line(pts, fill=(26, 16, 38, 255), width=1)

def bob(k, t, amp=3.0, sway=4.0):
    u = t / N * 2 * math.pi
    return sway * math.sin(u + k * 1.7), amp * math.sin(2 * u + k * 2.3)

def main(prev, assets):
    os.makedirs(prev, exist_ok=True)
    lanterns, piv = lantern_frames()
    pivot_y = 112 - 11 * 2.6
    rain = rain_frames()
    mote = glow_sprite(3, (255, 240, 200), 0.9)
    bulb = glow(9, (255, 230, 150), 0.9)
    drop = glow(2, (170, 200, 255), 1.0)
    spot_glow = glow(110, (255, 236, 190), 0.18, squash=0.5)

    # ---- loge du clown ----
    v, info = E3.salle_clown(anim=True)
    lb = E3.light(v.hd(), info).convert("RGBA")
    tied = [(302, 190, BALLOON[0], (STAGE_X0 + 8, FLOOR - STAGE_H - 4)), (322, 214, BALLOON[2], (STAGE_X0 + 8, FLOOR - STAGE_H - 4)),
            (534, 200, BALLOON[4], (STAGE_X1 - 8, FLOOR - STAGE_H - 4))]
    tied_spr = [balloon_sprite(c) for _, _, c, _ in tied]
    motes = dust([(330, 520, 130, FLOOR - STAGE_H - 10, -0.9)], 26, 7)
    flick_bulb = (E3.vanity.__defaults__[1] - 18 + 6, 150 - 4 + 2 * (FLOOR - 70 - 18 - 150 + 8) / 5)   # ampoule qui grésille
    leak = (WIN[0] + 20, WIN[1] + WIN[2] + 12)
    bucket = FLOOR - STAGE_H - 26
    l_lant = [(150, pivot_y), (700, pivot_y)]
    frames = []
    for t in range(N):
        im = lb.copy()
        u = t / N * 2 * math.pi
        im.alpha_composite(rain[t], (WIN[0] - WIN[2], WIN[1] - WIN[2]))
        fl = 0.85 + 0.1 * math.sin(u * 2) + (0.08 if t % 17 == 3 else 0)
        g = spot_glow.copy(); g.putalpha(g.split()[3].point(lambda a: int(a * fl)))
        im.alpha_composite(g, (int(420 - g.width / 2), int(FLOOR - STAGE_H - 10 - g.height / 2)))
        for m in motes:
            a = 0.5 + 0.5 * math.sin(u * m["tw"] + m["ph"])
            if a < 0.2:
                continue
            x = m["x"] + m["rx"] * math.sin(u + m["ph"]); y = m["y"] + m["ry"] * math.sin(u * 2 + m["ph"]) * 0.5
            gm = mote.copy(); gm.putalpha(gm.split()[3].point(lambda q: int(q * a * 0.8)))
            im.alpha_composite(gm, (int(x - mote.width / 2), int(y - mote.height / 2)))
        for k, ((bx, by, col, anchor), (spr, knot)) in enumerate(zip(tied, tied_spr)):
            dx, dy = bob(k, t)
            draw_string(im, (bx + dx, by + 17 + dy), anchor, dx)
            im.alpha_composite(spr, (int(bx + dx - knot[0]), int(by + dy - 18)))
        ph = (t % 24) / 24                              # goutte : tombe en 0..0.7, éclabousse ensuite
        if ph < 0.7:
            y = leak[1] + (bucket - leak[1]) * (ph / 0.7) ** 2
            im.alpha_composite(drop, (int(leak[0] - 2), int(y)))
        else:
            ImageDraw.Draw(im).ellipse([leak[0] - 6 * (ph - 0.6) * 8, bucket - 2, leak[0] + 6 * (ph - 0.6) * 8, bucket + 2], outline=(170, 200, 255, int(255 * (1 - ph) * 3)))
        on = not (t % 12 in (2, 3, 7) or 30 <= t < 34)  # ampoule qui grésille
        if on:
            im.alpha_composite(bulb, (int(flick_bulb[0] - 9), int(flick_bulb[1] - 9)))
        for k, (x, y) in enumerate(l_lant):
            im.alpha_composite(lanterns[(t + k * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage3_clown_anime.gif"), os.path.join(prev, "etage3_clown_anime.mp4"))

    # ---- palier ----
    eb = E3.light_entree(E3.entree3(anim=True).hd()).convert("RGBA")
    bal = E3.BAL_E
    bal_spr = [balloon_sprite(c, rr) for _, _, rr, c, _ in bal]
    e_motes = dust([(650, 730, 150, FLOOR - 40, -0.25)], 16, 8)
    e_lant = [(196, pivot_y), (470, pivot_y)]
    frames = []
    for t in range(N):
        im = eb.copy()
        u = t / N * 2 * math.pi
        for k, ((bx, by, rr, col, L), (spr, knot)) in enumerate(zip(bal, bal_spr)):
            dx, dy = bob(k, t, amp=1.2, sway=1.6)       # collés au plafond : ils frémissent, la ficelle balance
            sw = 6 * math.sin(u + k * 1.3)
            im.alpha_composite(spr, (int(bx + dx - knot[0]), int(by + dy - 18)))
            draw_string(im, (bx + dx, by + rr + 4 + dy), (bx + sw, by + rr + L), sw * 0.6)
        for m in e_motes:
            a = 0.5 + 0.5 * math.sin(u * m["tw"] + m["ph"])
            if a < 0.2:
                continue
            x = m["x"] + m["rx"] * math.sin(u + m["ph"]); y = m["y"] + m["ry"] * math.sin(u * 2 + m["ph"]) * 0.5
            gm = mote.copy(); gm.putalpha(gm.split()[3].point(lambda q: int(q * a * 0.7)))
            im.alpha_composite(gm, (int(x - mote.width / 2), int(y - mote.height / 2)))
        for k, (x, y) in enumerate(e_lant):
            im.alpha_composite(lanterns[(t + k * 11) % N], (int(x - piv[0]), int(y - piv[1])))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "etage3_entree_anime.gif"), os.path.join(prev, "etage3_entree_anime.mp4"))

    # ---- assets ----
    for sub, base in (("etage3_entree", eb), ("etage3_clown", lb)):
        d = os.path.join(assets, sub); os.makedirs(d, exist_ok=True)
        base.save(os.path.join(d, sub + "_base.png"))
    c = os.path.join(assets, "commun"); os.makedirs(c, exist_ok=True)
    sheet(rain[::4]).save(os.path.join(c, "pluie_hublot_12f.png"))
    sheet([balloon_sprite(col)[0] for col in BALLOON]).save(os.path.join(c, "ballons_6couleurs.png"))
    bulb.save(os.path.join(c, "ampoule.png")); drop.save(os.path.join(c, "goutte.png")); spot_glow.save(os.path.join(c, "lueur_projecteur.png"))
    note = "Positions en px écran 800x480, boucle de loop_frames à fps. Sprites dessinés par-dessus <écran>_base.png. contenu généré à l'aide de l'IA"
    lant = dict(sheet="../commun/lanterne_12f.png", frame_w=48, frame_h=64, frames=12, pivot=list(piv))
    bal_note = "ballons_6couleurs.png : 6 cases 40x46, nœud en (20, 35). Décalage dx = sway sin(u + 1.7k), dy = amp sin(2u + 2.3k), u = 2pi t/loop_frames ; ficelle = trait noir du nœud à l'ancre"
    spec_l = dict(screen="etage3_clown", fps=FPS, loop_frames=N, note=note,
                  rain=dict(sheet="../commun/pluie_hublot_12f.png", frame_w=2 * WIN[2], frame_h=2 * WIN[2], frames=12, top_left=[WIN[0] - WIN[2], WIN[1] - WIN[2]]),
                  spot_glow=dict(sprite="../commun/lueur_projecteur.png", center=[420, FLOOR - STAGE_H - 10], alpha="0.85 + 0.1 sin(2u), +0.08 si t mod 17 = 3"),
                  dust=dict(sprite="../commun/poussiere.png", items=motes),
                  balloons=dict(sheet="../commun/ballons_6couleurs.png", note=bal_note, amp=3.0, sway=4.0,
                                items=[dict(color=BALLOON.index(c), center=[bx, by], anchor=list(a)) for bx, by, c, a in tied]),
                  drip=dict(sprite="../commun/goutte.png", start=list(leak), end_y=bucket, period=24, move="tombe (accéléré) sur 70 % de la période, puis rond qui s'élargit"),
                  buzzing_bulb=dict(sprite="../commun/ampoule.png", center=[round(x, 1) for x in flick_bulb], off_frames="t mod 12 in (2,3,7) ou 30 <= t < 34"),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in l_lant]))
    spec_e = dict(screen="etage3_entree", fps=FPS, loop_frames=N, note=note,
                  balloons=dict(sheet="../commun/ballons_6couleurs.png", note=bal_note + " ; collés au plafond : amp 1.2, sway 1.6, bas de ficelle balance de 6 sin(u + 1.3k)", amp=1.2, sway=1.6,
                                items=[dict(color=BALLOON.index(c), center=[bx, by], string_len=L) for bx, by, rr, c, L in bal]),
                  dust=dict(sprite="../commun/poussiere.png", items=e_motes),
                  lanterns=dict(lant, pos=[[x, round(y, 1)] for x, y in e_lant]))
    for sub, spec in (("etage3_clown", spec_l), ("etage3_entree", spec_e)):
        with open(os.path.join(assets, sub, sub + "_anim.json"), "w") as f:
            json.dump(spec, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2] if len(sys.argv) > 2 else "out/anim")
