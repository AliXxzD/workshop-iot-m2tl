# Petites animations de la cour (étage 1) : koï, lucioles, flamme du tōrō, corbeau sur le torii, pétales qui tombent.
# Produit : aperçu GIF + fond sans éléments animés + planches de sprites + anim JSON (positions/trajectoires pour le jeu)
# Usage : python3 anim.py <dossier_aperçu> <dossier_assets>    - contenu généré à l'aide de l'IA
import json, math, os, random, sys
import numpy as np
from PIL import Image
import scenes
from scenes import SW, SH
from ambiance import koi_frames, crow_frames, petal_frames

FPS, N = 12, 48            # 4 s en boucle

def sheet(frames):
    w, h = frames[0].size
    s = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.alpha_composite(f, (i * w, 0))
    return s

def glow_sprite(r, col, a):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    d = np.hypot(xx, yy) / r
    al = np.clip(np.exp(-d * d * 3.2) * a, 0, 1)
    core = np.clip(1 - d * 3, 0, 1)
    rgb = np.zeros((2 * r + 1, 2 * r + 1, 3), np.float32) + np.array(col, np.float32)
    rgb = rgb * (1 - core[..., None]) + np.array((255, 255, 230), np.float32) * core[..., None]
    out = np.dstack([rgb, np.clip(al + core, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")

def torii_perch(info):
    """Point d'appui en haut à droite du linteau du torii"""
    im, ox, oy = info
    a = np.asarray(im.split()[3])
    x = int(im.width * 0.80)
    ys = np.nonzero(a[:, x] > 128)[0]
    return ox + x, oy + int(ys[0])

def main(prev_dir, asset_dir):
    os.makedirs(prev_dir, exist_ok=True); os.makedirs(asset_dir, exist_ok=True)
    strip, screens = scenes.build(anim=True)
    base = screens["floor1_courtyard"].convert("RGBA")
    water = scenes.INFO["water"][:, :SW]
    fx, fy = scenes.INFO["flames"][0]
    px, py = torii_perch(scenes.INFO["torii"])

    koi = [f.resize((42, 21), Image.LANCZOS) for f in koi_frames()]
    koi2 = [f.resize((38, 19), Image.LANCZOS) for f in koi_frames(colors=("gold1", "koiw"))]
    crow = [f.resize((36, 30), Image.LANCZOS) for f in crow_frames()]
    petal = [f.resize((12, 12), Image.LANCZOS) for f in petal_frames()]
    fly = glow_sprite(9, (210, 255, 120), 1.0)
    flame = glow_sprite(22, (255, 150, 60), 0.32)

    r = random.Random(5)
    flies = [dict(x=r.uniform(20, 780), y=r.uniform(290, 368), ph=r.uniform(0, 6.28), sp=r.uniform(0.6, 1.4)) for _ in range(14)]
    petals = [dict(x=r.uniform(-40, 460), y=r.uniform(40, 470), vx=r.uniform(0.6, 1.6), vy=r.uniform(1.6, 3.0), f=r.randrange(6), amp=r.uniform(4, 10)) for _ in range(22)]
    koi_paths = [dict(x0=580, x1=770, y=418, ph=0.0, frames="koi"), dict(x0=600, x1=785, y=424, ph=0.55, frames="koi_or")]
    crow_seq = [0] * 16 + [1] * 8 + [0] * 6 + [3, 3] + [0] * 4 + [2, 2, 0, 2, 2] + [0] * 5

    out = []
    for t in range(N):
        im = base.copy()
        # koï : aller-retour dans l'eau, masqués par le ponton, les rochers et les nénuphars
        kl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for k, kp in enumerate(koi_paths):
            u = (t / N + kp["ph"]) % 1
            back = u > 0.5
            s = u * 2 if not back else (1 - u) * 2
            x = kp["x0"] + (kp["x1"] - kp["x0"]) * (0.5 - 0.5 * math.cos(math.pi * s))
            y = kp["y"] + 2 * math.sin(u * 6.28 * 2)
            fr = (koi if k == 0 else koi2)[t % 4]
            if back:
                fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
            kl.alpha_composite(fr, (int(x - fr.width / 2), int(y - fr.height / 2)))
        ka = np.asarray(kl).astype(np.float32)
        ka[..., 3] *= np.maximum(water, 0) * 0.95
        im.alpha_composite(Image.fromarray(ka.astype(np.uint8), "RGBA"))
        # flamme du tōrō qui vacille
        fl = 0.55 + 0.25 * math.sin(t * 1.9) + 0.2 * math.sin(t * 4.3 + 1)
        g = flame.copy(); g.putalpha(g.split()[3].point(lambda a: int(a * fl)))
        im.alpha_composite(g, (int(fx - 22), int(fy - 22)))
        # corbeau
        im.alpha_composite(crow[crow_seq[t % len(crow_seq)]], (px - 18, py - 30 + 2))
        # lucioles
        for f in flies:
            a = 0.5 + 0.5 * math.sin(t / N * 6.28 * 2 * f["sp"] + f["ph"])
            if a < 0.15:
                continue
            x = f["x"] + 8 * math.sin(t / N * 6.28 + f["ph"]); y = f["y"] + 5 * math.sin(t / N * 6.28 * 2 + f["ph"])
            g = fly.copy(); g.putalpha(g.split()[3].point(lambda v_: int(v_ * a)))
            im.alpha_composite(g, (int(x - 9), int(y - 9)))
        # pétales
        for p in petals:
            y = (p["y"] + p["vy"] * t * 2) % 520 - 30
            x = p["x"] + p["vx"] * t * 2 + p["amp"] * math.sin(y / 30)
            im.alpha_composite(petal[(p["f"] + t // 2) % 6], (int(x) % 820 - 10, int(y)))
        out.append(im.convert("RGB"))
    pal = out[0].quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    gif = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in out]
    gif[0].save(os.path.join(prev_dir, "cour_animee.gif"), save_all=True, append_images=gif[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    import shutil, subprocess, tempfile
    if shutil.which("ffmpeg"):
        tmp = tempfile.mkdtemp()
        for i, f in enumerate(out * 3):
            f.save(os.path.join(tmp, "f%03d.png" % i))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%03d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(prev_dir, "cour_animee.mp4")], check=False)
    # assets pour le jeu
    base.save(os.path.join(asset_dir, "floor1_courtyard_base.png"))
    sheet(koi).save(os.path.join(asset_dir, "koi_4f.png"))
    sheet(koi2).save(os.path.join(asset_dir, "koi_or_4f.png"))
    sheet(crow).save(os.path.join(asset_dir, "corbeau_4f.png"))
    sheet(petal).save(os.path.join(asset_dir, "petale_6f.png"))
    fly.save(os.path.join(asset_dir, "luciole.png"))
    flame.save(os.path.join(asset_dir, "flamme_halo.png"))
    spec = dict(
        screen="floor1_courtyard", fps=FPS, loop_frames=N,
        note="Positions en px écran (800x480). Les sprites se dessinent par-dessus floor1_courtyard_base.png. contenu généré à l'aide de l'IA",
        koi=[dict(sheet="koi_4f.png" if k == 0 else "koi_or_4f.png", frame_w=42 if k == 0 else 38, frames=4, x_min=kp["x0"], x_max=kp["x1"], y=kp["y"],
                  phase=kp["ph"], move="aller-retour sinusoïdal sur loop_frames, retourné au retour, masqué hors de l'eau") for k, kp in enumerate(koi_paths)],
        flame=dict(sprite="flamme_halo.png", x=round(fx), y=round(fy), alpha="0.55 + 0.25 sin(1.9 t) + 0.2 sin(4.3 t + 1)"),
        crow=dict(sheet="corbeau_4f.png", frame_w=36, x=px - 18, y=py - 28, frames="0 repos, 1 tête tournée, 2 croasse, 3 cligne", sequence=crow_seq),
        fireflies=dict(sprite="luciole.png", items=[{k: round(v, 2) for k, v in f.items()} for f in flies], blink="0.5 + 0.5 sin(2pi*2*sp*t/N + ph)"),
        petals=dict(sheet="petale_6f.png", frame_w=12, items=[{k: (round(v, 2) if isinstance(v, float) else v) for k, v in p.items()} for p in petals],
                    move="y = (y + 2 vy t) mod 520 - 30 ; x = x + 2 vx t + amp sin(y/30)"),
    )
    with open(os.path.join(asset_dir, "floor1_anim.json"), "w") as f:
        json.dump(spec, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2] if len(sys.argv) > 2 else "out/anim")
