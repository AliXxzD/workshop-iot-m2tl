# Animations de l'écran d'accueil HD : pétales qui tombent des deux cerisiers, koï dans la rivière, flammes des
# lanternes de pierre, corbeau sur le torii, lucioles, reflets sur l'eau. Boucle parfaite de 4 s à 12 i/s.
# Usage : python3 anim_title.py <dossier_aperçu> <dossier_assets>   - contenu généré à l'aide de l'IA
import json, math, os, random, sys
import numpy as np
from PIL import Image
import title_hd as T
from anim import sheet, glow_sprite, torii_perch
from ambiance import koi_frames, crow_frames, petal_frames
from anim_interieur import save_preview, FPS, N

def main(prev, assets):
    os.makedirs(prev, exist_ok=True)
    base = T.build(anim=True).convert("RGBA")
    water = T.INFO["water"]
    flames = T.INFO["flames"]
    px, py = torii_perch(T.INFO["torii"])
    koi = [f.resize((36, 18), Image.LANCZOS) for f in koi_frames()]
    koi2 = [f.resize((32, 16), Image.LANCZOS) for f in koi_frames(colors=("gold1", "koiw"))]
    crow = [f.resize((36, 30), Image.LANCZOS) for f in crow_frames()]
    petal = [f.resize((12, 12), Image.LANCZOS) for f in petal_frames()]
    fly = glow_sprite(9, (210, 255, 120), 1.0)
    flame = glow_sprite(22, (255, 150, 60), 0.32)
    glint = glow_sprite(4, (255, 240, 220), 0.9)
    r = random.Random(7)
    petals = [dict(x=round(r.uniform(-20, 820), 1), y=round(r.uniform(0, 520), 1), k=r.choice((1, 2)), drift=round(r.uniform(20, 80), 1), f=r.randrange(6), amp=round(r.uniform(4, 10), 1)) for _ in range(30)]
    flies = [dict(x=round(r.uniform(20, 780), 1), y=round(r.uniform(300, 372), 1), ph=round(r.uniform(0, 6.28), 2), sp=r.choice((1, 2))) for _ in range(12)]
    ys, xs = np.nonzero(water > 0.5)
    glints = [dict(x=int(xs[i]), y=int(ys[i]), ph=round(r.uniform(0, 6.28), 2)) for i in r.sample(range(len(xs)), 14)] if len(xs) else []
    koi_paths = [dict(x0=318, x1=480, y=436, ph=0.0), dict(x0=330, x1=470, y=448, ph=0.5)]
    crow_seq = [0] * 16 + [1] * 8 + [0] * 6 + [3, 3] + [0] * 4 + [2, 2, 0, 2, 2] + [0] * 5
    frames = []
    for t in range(N):
        im = base.copy()
        a = t / N; u = a * 2 * math.pi
        kl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for k, kp in enumerate(koi_paths):
            q = (a + kp["ph"]) % 1; back = q > 0.5; s = q * 2 if not back else (1 - q) * 2
            x = kp["x0"] + (kp["x1"] - kp["x0"]) * (0.5 - 0.5 * math.cos(math.pi * s)); y = kp["y"] + 2 * math.sin(q * 4 * math.pi)
            fr = (koi if k == 0 else koi2)[t % 4]
            if back:
                fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
            kl.alpha_composite(fr, (int(x - fr.width / 2), int(y - fr.height / 2)))
        ka = np.asarray(kl).astype(np.float32); ka[..., 3] *= np.maximum(water, 0) * 0.95
        im.alpha_composite(Image.fromarray(ka.astype(np.uint8), "RGBA"))
        for g0 in glints:
            v = 0.5 + 0.5 * math.sin(u * 3 + g0["ph"])
            if v > 0.7:
                g = glint.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * (v - 0.7) * 3.3)))
                im.alpha_composite(g, (g0["x"] - 4, g0["y"] - 4))
        for k, (fx, fy) in enumerate(flames):
            fl = 0.55 + 0.25 * math.sin(u * 4 + k) + 0.2 * math.sin(u * 9 + 1 + k)
            g = flame.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * fl)))
            im.alpha_composite(g, (int(fx - 22), int(fy - 22)))
        im.alpha_composite(crow[crow_seq[t % len(crow_seq)]], (px - 18, py - 28))
        for f in flies:
            v = 0.5 + 0.5 * math.sin(u * f["sp"] * 2 + f["ph"])
            if v < 0.15:
                continue
            x = f["x"] + 8 * math.sin(u + f["ph"]); y = f["y"] + 5 * math.sin(u * 2 + f["ph"])
            g = fly.copy(); g.putalpha(g.split()[3].point(lambda q: int(q * v)))
            im.alpha_composite(g, (int(x - 9), int(y - 9)))
        for p in petals:
            y = (p["y"] + a * 520 * p["k"]) % 520 - 30
            x = (p["x"] + a * p["drift"] * p["k"] + p["amp"] * math.sin(y / 30)) % 840 - 20
            im.alpha_composite(petal[(p["f"] + t // 2) % 6], (int(x), int(y)))
        frames.append(im.convert("RGB"))
    save_preview(frames, os.path.join(prev, "accueil_anime.gif"), os.path.join(prev, "accueil_anime.mp4"))
    d = os.path.join(assets, "title_screen"); os.makedirs(d, exist_ok=True)
    base.save(os.path.join(d, "title_screen_base.png"))
    sheet(koi).save(os.path.join(d, "koi_4f.png")); sheet(koi2).save(os.path.join(d, "koi_or_4f.png"))
    sheet(crow).save(os.path.join(d, "corbeau_4f.png")); sheet(petal).save(os.path.join(d, "petale_6f.png"))
    fly.save(os.path.join(d, "luciole.png")); flame.save(os.path.join(d, "lueur_flamme.png")); glint.save(os.path.join(d, "reflet.png"))
    Image.fromarray((np.clip(water, 0, 1) * 255).astype(np.uint8)).save(os.path.join(d, "masque_eau.png"))
    spec = dict(screen="title_screen", fps=FPS, loop_frames=N,
                note="Fond sans texte : logo, barre de chargement et « touche pour commencer » dessinés par l'interface (haut-centre et bas-centre). Positions en px écran 800x480. contenu généré à l'aide de l'IA",
                petals=dict(sheet="petale_6f.png", frame_w=12, items=petals, move="a = t/N ; y = (y + 520 k a) mod 520 - 30 ; x = (x + drift k a + amp sin(y/30)) mod 840 - 20 ; image (f + t/2) mod 6"),
                koi=[dict(sheet="koi_4f.png" if k == 0 else "koi_or_4f.png", x_min=kp["x0"], x_max=kp["x1"], y=kp["y"], phase=kp["ph"], mask="masque_eau.png") for k, kp in enumerate(koi_paths)],
                flames=dict(sprite="lueur_flamme.png", centers=[[round(x), round(y)] for x, y in flames], alpha="0.55 + 0.25 sin(4u + k) + 0.2 sin(9u + 1 + k)"),
                crow=dict(sheet="corbeau_4f.png", frame_w=36, x=px - 18, y=py - 28, sequence=crow_seq),
                fireflies=dict(sprite="luciole.png", items=flies), water_glints=dict(sprite="reflet.png", items=glints))
    with open(os.path.join(d, "title_screen_anim.json"), "w") as f:
        json.dump(spec, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out", sys.argv[2] if len(sys.argv) > 2 else "out/anim")
