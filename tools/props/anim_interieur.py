# Animations des intérieurs de l'étage 1 (hall + atelier) : fumée d'encens, lanternes qui se balancent et
# vacillent, poussière dans les rayons de lumière, pétales devant le portail.
# Produit : aperçus GIF/MP4 + fonds sans éléments animés + planches de sprites + JSON pour le moteur.
# Usage : python3 anim_interieur.py <dossier_aperçu> <dossier_assets>   - contenu généré à l'aide de l'IA
import json, math, os, random, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from ink import Ink
import hall as HALL
import etage1 as E1
from etage1 import ch, FLOOR, W, H
from ambiance import petal_frames
from anim import glow_sprite, sheet

FPS, N = 12, 48

def lantern_frames(n=N, amp=3.2, s=11):
    """Lanterne seule sur toile 48x64, pivot (24, 4) ; balancement pendulaire sur la boucle"""
    v = Ink(48, 64, 3)
    ch(v, 24, 33, s)
    base = v.hd()
    out = []
    for t in range(n):
        a = amp * math.sin(t / n * 2 * math.pi)
        out.append(base.rotate(a, resample=Image.BICUBIC, center=(24, 4)))
    return out, (24, 4)

def smoke_frames(n=N, w=60, h=150, seed=2):
    """Volutes d'encens : bouffées douces qui montent, ondulent, grossissent et s'effacent (boucle parfaite)"""
    r = random.Random(seed)
    puffs = [dict(o=k / 14, ph=r.uniform(0, 6.28), dr=r.uniform(0.7, 1.3)) for k in range(14)]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = []
    for t in range(n):
        a = np.zeros((h, w), np.float32)
        for p in puffs:
            age = (t / n + p["o"]) % 1
            cy = h - 6 - age * (h - 20)
            cx = w / 2 + 7 * math.sin(age * 7 + p["ph"]) * age * p["dr"] + age * 6
            rad = 2.2 + age * 9
            al = 0.95 * (1 - age) ** 1.2 * min(1, age * 8)
            a += al * np.exp(-((xx - cx) ** 2 + ((yy - cy) * 0.8) ** 2) / (2 * rad * rad))
        a = np.clip(a, 0, 0.85)
        rgb = np.zeros((h, w, 3), np.float32) + np.array((222, 214, 232), np.float32)
        out.append(Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), "RGBA"))
    return out

def dust(shafts, n_per=16, seed=3):
    """Grains de poussière dans les rayons : chaque grain fait une petite boucle (périodique)"""
    r = random.Random(seed)
    items = []
    for (x0, x1, y0, y1, lean) in shafts:
        for _ in range(n_per):
            y = r.uniform(y0, y1)
            x = r.uniform(x0, x1) - (y - y0) * lean
            items.append(dict(x=round(x, 1), y=round(y, 1), rx=round(r.uniform(3, 9), 1), ry=round(r.uniform(4, 12), 1), ph=round(r.uniform(0, 6.28), 2), tw=round(r.uniform(0.8, 2.2), 2)))
    return items

def compose(base, t, lanterns, lpivot, lant_pos, smoke, smoke_pos, motes, mote, petals=None, petal=None, door=None, flick=True):
    im = base.copy()
    if smoke is not None:
        f = smoke[t % len(smoke)]
        im.alpha_composite(f, (int(smoke_pos[0] - f.width / 2), int(smoke_pos[1] - f.height)))
    for k, (x, y) in enumerate(lant_pos):
        tt = (t + k * 11) % len(lanterns)
        im.alpha_composite(lanterns[tt], (int(x - lpivot[0]), int(y - lpivot[1])))
    for k, m in enumerate(motes):
        u = t / N * 2 * math.pi
        a = 0.5 + 0.5 * math.sin(u * m["tw"] + m["ph"])
        if a < 0.2:
            continue
        x = m["x"] + m["rx"] * math.sin(u + m["ph"]); y = m["y"] + m["ry"] * math.sin(u * 2 + m["ph"]) * 0.5
        g = mote.copy(); g.putalpha(g.split()[3].point(lambda v_: int(v_ * a * 0.8)))
        im.alpha_composite(g, (int(x - mote.width / 2), int(y - mote.height / 2)))
    if petals:
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for p in petals:
            y = (p["y"] + p["vy"] * t * 2) % 300 + 110
            x = p["x"] + p["amp"] * math.sin(y / 25 + p["f"])
            lay.alpha_composite(petal[(p["f"] + t // 2) % 6], (int(x), int(y)))
        x0, y0, x1, y1 = door
        mask = Image.new("L", im.size, 0); mask.paste(255, (x0, y0, x1, y1))
        a = np.asarray(lay).copy(); a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(mask) / 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(a, "RGBA"))
    return im

def save_preview(frames, path_gif, path_mp4):
    pal = frames[0].quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    gif = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
    gif[0].save(path_gif, save_all=True, append_images=gif[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    if shutil.which("ffmpeg"):
        tmp = tempfile.mkdtemp()
        for i, f in enumerate(frames * 3):
            f.save(os.path.join(tmp, "f%03d.png" % i))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%03d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path_mp4], check=False)

def main(prev, assets):
    os.makedirs(prev, exist_ok=True)
    lanterns, piv = lantern_frames()
    smoke = smoke_frames()
    mote = glow_sprite(3, (255, 236, 190), 0.9)
    petal = [f.resize((10, 10), Image.LANCZOS) for f in petal_frames()]
    r = random.Random(9)
    lant_y = 112 - 11 * 2.6 - 33 + 4 + 33       # même accroche que ch(x, 112, 11)
    pivot_y = 112 - 11 * 2.6
    # ---- hall ----
    hb = HALL.light(HALL.hall(anim=True).hd()).convert("RGBA")
    h_lant = [(x, pivot_y) for x in (230, 360, 600)]
    h_motes = dust([(104, 200, 140, 380, -1.0)], 22, 4)
    h_pet = [dict(x=r.uniform(-10, 110), y=r.uniform(0, 300), vy=r.uniform(1.2, 2.2), amp=r.uniform(4, 10), f=r.randrange(6)) for _ in range(10)]
    h_frames = [compose(hb, t, lanterns, piv, h_lant, smoke, (300, FLOOR - 58), h_motes, mote, h_pet, petal, (0, 110, 118, FLOOR)).convert("RGB") for t in range(N)]
    save_preview(h_frames, os.path.join(prev, "etage1_hall_anime.gif"), os.path.join(prev, "etage1_hall_anime.mp4"))
    # ---- atelier ----
    eb = E1.light(E1.etage1(anim=True).hd()).convert("RGBA")
    e_lant = [(x, pivot_y) for x in (100, 410, 600)]
    e_motes = dust([(186, 292, 150, 380, 0.55), (524, 612, 150, 380, 0.55)], 18, 6)
    e_frames = [compose(eb, t, lanterns, piv, e_lant, None, None, e_motes, mote).convert("RGB") for t in range(N)]
    save_preview(e_frames, os.path.join(prev, "etage1_atelier_anime.gif"), os.path.join(prev, "etage1_atelier_anime.mp4"))
    # ---- assets jeu ----
    for sub, base in (("etage1_hall", hb), ("etage1_atelier", eb)):
        d = os.path.join(assets, sub); os.makedirs(d, exist_ok=True)
        base.save(os.path.join(d, sub + "_base.png"))
    common = os.path.join(assets, "commun"); os.makedirs(common, exist_ok=True)
    sheet(lanterns[::4]).save(os.path.join(common, "lanterne_12f.png"))
    sheet(smoke[::2]).save(os.path.join(common, "fumee_encens_24f.png"))
    mote.save(os.path.join(common, "poussiere.png"))
    note = "Positions en px écran 800x480, boucle de loop_frames à fps. Sprites dessinés par-dessus <écran>_base.png. contenu généré à l'aide de l'IA"
    lant = dict(sheet="../commun/lanterne_12f.png", frame_w=48, frame_h=64, frames=12, pivot=list(piv), note="balancement ±3,2° ; décaler chaque lanterne de 11 images")
    spec_h = dict(screen="etage1_hall", fps=FPS, loop_frames=N, note=note,
                  lanterns=dict(lant, pos=[[x, round(pivot_y, 1)] for x, _ in h_lant]),
                  smoke=dict(sheet="../commun/fumee_encens_24f.png", frame_w=60, frame_h=150, frames=24, anchor_bottom=[300, FLOOR - 58]),
                  dust=dict(sprite="../commun/poussiere.png", items=h_motes, move="x + rx sin(u + ph), y + 0.5 ry sin(2u + ph), alpha 0.5 + 0.5 sin(tw u + ph), u = 2pi t / loop_frames"),
                  petals=dict(sheet="../floor1/petale_6f.png", clip=[0, 110, 118, FLOOR], items=h_pet, move="y = (y + 2 vy t) mod 300 + 110 ; x = x + amp sin(y/25 + f)"))
    spec_e = dict(screen="etage1_atelier", fps=FPS, loop_frames=N, note=note,
                  lanterns=dict(lant, pos=[[x, round(pivot_y, 1)] for x, _ in e_lant]),
                  dust=dict(sprite="../commun/poussiere.png", items=e_motes, move=spec_h["dust"]["move"]))
    for sub, spec in (("etage1_hall", spec_h), ("etage1_atelier", spec_e)):
        with open(os.path.join(assets, sub, sub + "_anim.json"), "w") as f:
            json.dump(spec, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2] if len(sys.argv) > 2 else "out/anim")
