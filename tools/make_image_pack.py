#!/usr/bin/env python3
"""Produit build/images.bin : toutes les images du jeu, lues par firmware/game/image_pack.cpp.

Format (little-endian) : en-tête (magic, version, nombre de fonds, nombre de sprites), une entrée
par image (nom, offset depuis le début du fichier, taille compressée, largeur, hauteur, format
LVGL), les fonds d'abord, puis les images compressées en zlib.
"""
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/source"
PORTRAITS = ASSETS / "characters/portraits"
KEVIN_SPRITES = ROOT / "assets/sprites/kevin"
OUTPUT = ROOT / "build/images.bin"

WIDTH, HEIGHT = 800, 480
PARTITION_SIZE = 0x9E0000  # partition « ffat » du schéma app3M_fat9M_16MB

HEADER = struct.Struct("<4sHHH2x")
ENTRY = struct.Struct("<24sIIHHHH")
MAGIC = b"GOON"
VERSION = 2

# Formats d'image de LVGL (lv_color_format_t)
RGB565 = 0x12
RGB565A8 = 0x14   # plan RGB565, puis plan alpha


# ---- Fonds -------------------------------------------------------------------

# Scènes de marche : dégradés fins, gardés tels quels.
WALK_SOURCES = {
    "courtyard": "props/floor1_scene_hd.png",
    "entrance": "props/temple_entree_hd.png",
    "hall": "props/hall_stairs_right.png",
    "workshop": "props/etage1_charpentier_hd.png",
    **{f"landing_{i}": f"props/etage{i}_entree_hd.png" for i in range(2, 7)},
    "room_2": "props/etage2_ramoneur_hd.png",
    "room_3": "props/etage3_clown_hd.png",
    "room_4": "props/etage4_fermier_hd.png",
    "room_5": "props/etage5_genie_hd.png",
    "room_6": "props/etage6_boss_hd.png",
}

# Dessins à aplats : réduits à 256 couleurs, ils se compressent mieux.
FLAT_SOURCES = {
    "home": "screens/home_3.png",
    **{f"comic_{i}": f"comic/panel_{i}.png" for i in range(1, 8)},
    **{name: f"fights/{name}.png" for name in (
        "nails", "sweep", "clown", "sheep", "cow", "lamp", "flower", "boss", "champagne",
        "goon_king")},
    "game_over": "screens/home_1.png",
}

# Gardiens : chacun donne les images vs_<nom> et win_<nom>, face à Kevin.
GUARDIANS = ["carpenter", "sweep", "clown", "farmer", "genie", "master_goon"]
PORTRAIT_HEIGHT = 330
PORTRAIT_MARGIN = 20

# Conduit du ramoneur, trop noir dans l'image pour y voir le hérisson et la suie.
FLUE_POINT = (400, 250)
FLUE_COLOR = (142, 116, 96)
FLUE_TOLERANCE = 14


def load_background(source):
    """Met l'image en 800x480, en coupant le haut si elle est trop haute."""
    with Image.open(ASSETS / source) as image:
        top = image.height - image.width * HEIGHT / WIDTH
        return image.convert("RGB").resize(
            (WIDTH, HEIGHT), Image.Resampling.LANCZOS, box=(0, top, image.width, image.height)
        )


def load_portrait(name):
    portrait = crop(load(PORTRAITS / f"{name}.png"))
    return scale(portrait, PORTRAIT_HEIGHT / portrait.height)


def compose_versus(kevin_name, guardian_name):
    """Kevin à gauche et le gardien à droite, tourné vers lui."""
    image = load_background("fights/versus.png")
    kevin = load_portrait(kevin_name)
    guardian = ImageOps.mirror(load_portrait(guardian_name))
    y = HEIGHT - PORTRAIT_HEIGHT
    image.paste(kevin, (PORTRAIT_MARGIN, y), kevin)
    image.paste(guardian, (WIDTH - PORTRAIT_MARGIN - guardian.width, y), guardian)
    return image


def compose_sake():
    """Kevin ivre, à gauche ; les choix s'affichent à droite."""
    image = load_background("fights/versus.png")
    kevin = load_portrait("kevin_drunk")
    image.paste(kevin, (PORTRAIT_MARGIN, HEIGHT - PORTRAIT_HEIGHT), kevin)
    return image


def reduce_colors(image):
    reduced = image.quantize(256, Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE)
    return reduced.convert("RGB")


def make_backgrounds():
    images = {name: load_background(source) for name, source in FLAT_SOURCES.items()}
    ImageDraw.floodfill(images["sweep"], FLUE_POINT, FLUE_COLOR, thresh=FLUE_TOLERANCE)
    for guardian in GUARDIANS:
        images[f"vs_{guardian}"] = compose_versus("kevin_angry", f"{guardian}_confident")
        images[f"win_{guardian}"] = compose_versus("kevin_neutral", f"{guardian}_defeated")
    images["sake"] = compose_sake()
    images = {name: reduce_colors(image) for name, image in images.items()}
    images.update({name: load_background(source) for name, source in WALK_SOURCES.items()})
    return images


# ---- Sprites -----------------------------------------------------------------

def load(path):
    with Image.open(path) as image:
        return image.convert("RGBA")


def visible_box(image):
    """Boîte du contenu visible, sans les pixels presque transparents du bord."""
    return image.getchannel("A").point(lambda alpha: 255 * (alpha > 128)).getbbox()


def crop(image):
    return image.crop(visible_box(image))


def scale(image, factor):
    size = (round(image.width * factor), round(image.height * factor))
    return image.resize(size, Image.Resampling.LANCZOS)


def crop_together(images):
    """Recadre des images sur une boîte commune : on passe de l'une à l'autre sans saut."""
    boxes = [visible_box(image) for image in images]
    common = (min(box[0] for box in boxes), min(box[1] for box in boxes),
              max(box[2] for box in boxes), max(box[3] for box in boxes))
    return [image.crop(common) for image in images]


# Groupes d'objets : fichiers de props/, puis largeur ou hauteur de leur boîte commune.
PROP_GROUPS = [
    (["nail"], {"height": 200}),
    (["mallet"], {"width": 150}),
    (["sweep_brush"], {"height": 180}),
    (["soot"], {"width": 90}),
    (["balloon_1", "balloon_2", "balloon_3"], {"height": 260}),
    (["balloon_sword"], {"height": 300}),
    (["balloon_pop"], {"width": 220}),
    (["sheep_1", "sheep_2", "sheep_scared"], {"width": 130}),
    (["cow_calm", "cow_angry"], {"width": 420}),
    (["bucket_1", "bucket_2", "bucket_3"], {"width": 110}),
    (["lamp", "lamp_hot"], {"width": 260}),
    (["sake_pour"], {"width": 170}),
    (["splash_1"], {"width": 100}),
    (["flower_1", "flower_2", "flower_3"], {"height": 300}),
    (["rocket"], {"height": 90}),
    (["firework_1", "firework_2"], {"width": 220}),
    (["staff_dull", "staff_shiny"], {"width": 500}),
    (["champagne_1", "champagne_2", "champagne_3"], {"height": 380}),
]

KEVIN_HEIGHT = 112
GUARDIAN_HEIGHT = 170
CLOWN_HEIGHT = 175
GOON_BIG_HEIGHT = 260
PLANK_WIDTH = 800
GOURD_WIDTH = 230
SAKE_JET_WIDTH = 100

# Bord du goulot de sake_pour.png, d'où sort le filet de saké à effacer.
GOURD_RIM = [(222, 470), (232, 495), (248, 518), (270, 534)]


def make_group(names, width=None, height=None):
    images = crop_together([load(ASSETS / f"props/{name}.png") for name in names])
    factor = width / images[0].width if width else height / images[0].height
    return {name: scale(image, factor) for name, image in zip(names, images)}


def make_kevin():
    sprites = {}
    for name, animation in (("kevin", "walk"), ("drunk", "walk_drunk")):
        for side in ("right", "left"):
            for frame in range(1, 9):
                # Toutes les images d'une animation ont déjà la même boîte.
                kevin = load(KEVIN_SPRITES / f"{animation}/{side}_{frame}.png")
                sprites[f"{name}_{side}_{frame}"] = scale(kevin, KEVIN_HEIGHT / kevin.height)
    idle = crop(load(ASSETS / "characters/kevin_side_neutral.png"))
    idle = scale(idle, KEVIN_HEIGHT / idle.height)
    sprites["kevin_right_idle"] = idle
    sprites["kevin_left_idle"] = ImageOps.mirror(idle)
    return sprites


def make_guardian(name, height):
    guardian = ImageOps.mirror(crop(load(ASSETS / f"characters/{name}_ref.png")))   # vers Kevin
    return scale(guardian, height / guardian.height)


def make_plank():
    """Planche sans transparence, sur fond noir comme son contour : plus légère et plus rapide."""
    plank = crop(load(ASSETS / "props/plank.png"))
    opaque = Image.new("RGB", plank.size)
    opaque.paste(plank, mask=plank)
    return scale(opaque, PLANK_WIDTH / plank.width)


def make_gourd():
    """Gourde sans son filet de saké, goulot vers le haut à gauche."""
    gourd = load(ASSETS / "props/sake_pour.png")
    draw = ImageDraw.Draw(gourd)
    draw.polygon([(0, 470), *GOURD_RIM, (270, 1024), (0, 1024)], fill=(0, 0, 0, 0))
    draw.line(GOURD_RIM, fill="black", width=9)
    gourd = crop(gourd.rotate(-45, Image.Resampling.BICUBIC, expand=True))
    return scale(gourd, GOURD_WIDTH / gourd.width)


def make_sake_jet():
    """Giclée retournée : elle part du bas à droite et monte vers la gauche."""
    jet = ImageOps.flip(load(ASSETS / "props/sake_jet.png"))
    jet = crop(jet.rotate(15, Image.Resampling.BICUBIC, expand=True))
    return scale(jet, SAKE_JET_WIDTH / jet.width)


def make_sprites():
    sprites = make_kevin()
    for name in GUARDIANS:
        sprites[name] = make_guardian(name, CLOWN_HEIGHT if name == "clown" else GUARDIAN_HEIGHT)
    sprites["goon_big"] = make_guardian("master_goon", GOON_BIG_HEIGHT)
    for names, size in PROP_GROUPS:
        sprites.update(make_group(names, **size))
    for pose in ("1", "2", "scared"):
        sprites[f"sheep_right_{pose}"] = ImageOps.mirror(sprites[f"sheep_{pose}"])
    sprites["plank"] = make_plank()
    sprites["gourd"] = make_gourd()
    sprites["sake_jet"] = make_sake_jet()
    return sprites


# ---- Fichier -----------------------------------------------------------------

def to_rgb565(image):
    red, green, blue = np.moveaxis(np.asarray(image.convert("RGB"), dtype=np.uint16), 2, 0)
    pixels = (red >> 3) << 11 | (green >> 2) << 5 | blue >> 3
    return pixels.astype("<u2").tobytes()


def encode(image):
    """Format LVGL et pixels d'une image, avec sa transparence si elle en a une."""
    if image.mode == "RGB":
        return RGB565, to_rgb565(image)
    return RGB565A8, to_rgb565(image) + image.getchannel("A").tobytes()


def main():
    backgrounds = make_backgrounds()
    sprites = make_sprites()

    images = [*backgrounds.items(), *sprites.items()]
    encoded = [(name, image, *encode(image)) for name, image in images]

    table = HEADER.pack(MAGIC, VERSION, len(backgrounds), len(sprites))
    offset = HEADER.size + ENTRY.size * len(encoded)
    body = b""
    for name, image, color_format, pixels in encoded:
        data = zlib.compress(pixels, 9)
        table += ENTRY.pack(name.encode(), offset + len(body), len(data),
                            image.width, image.height, color_format, 0)
        body += data
        print(f"{name:<20} {image.width:>4} x {image.height:<4} {len(data):>8} octets")

    pack = table + body
    if len(pack) > PARTITION_SIZE:
        raise SystemExit(f"Pack trop gros : {len(pack)} octets pour {PARTITION_SIZE}")
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_bytes(pack)
    sprite_bytes = sum(len(pixels) for _, _, _, pixels in encoded[len(backgrounds):])
    print(f"Sprites décompressés en PSRAM : {sprite_bytes} octets")
    print(f"{OUTPUT} : {len(pack)} octets sur {PARTITION_SIZE}")


if __name__ == "__main__":
    main()
