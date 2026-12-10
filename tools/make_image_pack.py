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
from PIL import Image, ImageDraw, ImageFilter, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/source"
ANIM = ROOT / "assets/maps/anim"
PORTRAITS = ASSETS / "characters/portraits"
KEVIN = ROOT / "assets/sprites/kevin"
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

# Scènes de marche : dégradés fins, gardés tels quels. Les fonds *_base.png n'ont pas les éléments
# animés, que firmware/game/ambiance.cpp dessine par-dessus.
WALK_SOURCES = {
    "courtyard": ANIM / "floor1/floor1_courtyard_base.png",
    "entrance": "props/temple_entree_hd.png",
    "hall": "props/hall_stairs_right.png",
    "workshop": ANIM / "etage1_atelier/etage1_atelier_base.png",
    **{f"landing_{i}": ANIM / f"etage{i}_entree/etage{i}_entree_base.png" for i in range(2, 7)},
    "room_2": ANIM / "etage2_cuisine/etage2_cuisine_base.png",
    "room_3": "props/etage3_clown_hd.png",
    "room_4": ANIM / "etage4_etable/etage4_etable_base.png",
    "room_5": "props/etage5_genie_hd.png",
    "room_6": ANIM / "etage6_sommet/etage6_sommet_base.png",
}

# Fonds complets dont on efface seulement les lanternes et la fumée, avec ces zones du *_base.png.
ERASED_ZONES = {
    "hall": (ANIM / "etage1_hall/etage1_hall_base.png",
             [(210, 80, 250, 136), (340, 80, 380, 136), (580, 80, 620, 136), (290, 245, 320, 336)]),
    "room_3": (ANIM / "etage3_clown/etage3_clown_base.png",
               [(130, 80, 170, 136), (680, 80, 720, 136)]),
    "room_5": (ANIM / "etage5_jardin/etage5_jardin_base.png",
               [(130, 80, 170, 136), (660, 80, 700, 136)]),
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

# Échafaudage de la montée vers le gardien, dessiné sur la scène d'entrée de chaque étage.
# Garder les mêmes coordonnées dans firmware/game/scaffold.h.
CLIMB_SCENES = ["hall", *(f"landing_{i}" for i in range(2, 7))]
CLIMB_BRIGHTNESS = 0.45
BEAMS = [(0, 800, 450), (0, 700, 340), (100, 800, 230), (0, 700, 120)]   # gauche, droite, dessus
BEAM_HEIGHT = 20
BEAM_COLOR = (192, 57, 43)
BEAM_EDGE_COLOR = (226, 172, 60)
LADDERS = [640, 160, 640]   # milieu ; l'échelle i relie les poutres i et i + 1
LADDER_WIDTH = 44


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


def draw_beam(image, left, right, top):
    draw = ImageDraw.Draw(image)
    bottom = top + BEAM_HEIGHT - 1
    draw.rectangle((left, top, right - 1, bottom), fill=BEAM_COLOR, outline="black", width=4)
    draw.rectangle((left + 4, top + 4, right - 5, top + 5), fill=BEAM_EDGE_COLOR)


def draw_ladder(image, x, top, bottom):
    tile = crop(load(ASSETS / "props/ladder_tile.png"))
    tile = scale(tile, LADDER_WIDTH / tile.width)
    ladder = Image.new("RGBA", (LADDER_WIDTH, bottom - top))
    for y in range(0, ladder.height, tile.height):
        ladder.paste(tile, (0, y))
    image.paste(ladder, (x - LADDER_WIDTH // 2, top), ladder)


def compose_climb(scene):
    """Scène assombrie, avec l'échafaudage devant."""
    image = load_background(WALK_SOURCES[scene]).point(lambda level: level * CLIMB_BRIGHTNESS)
    for left, right, top in BEAMS:
        draw_beam(image, left, right, top)
    for i, x in enumerate(LADDERS):
        draw_ladder(image, x, top=BEAMS[i + 1][2], bottom=BEAMS[i][2])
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
    for floor, scene in enumerate(CLIMB_SCENES, start=1):
        images[f"climb_{floor}"] = compose_climb(scene)
    images = {name: reduce_colors(image) for name, image in images.items()}
    images.update({name: load_background(source) for name, source in WALK_SOURCES.items()})
    for name, (base, zones) in ERASED_ZONES.items():
        for zone in zones:
            images[name].paste(load_background(base).crop(zone), zone)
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

# Montée vers le gardien (firmware/game/climb.cpp)
SMALL_KEVIN_HEIGHT = 64
SMALL_JUMP_HEIGHT = 60   # jambes repliées
SMALL_GUARDIAN_HEIGHT = 85
THROWN_OBJECTS = ["throw_log", "throw_soot", "throw_ball", "throw_hay", "throw_vase", "throw_bomb"]
THROWN_SIZE = 36
OUTLINE_WIDTH = 2
OUTLINE_COLOR = (255, 243, 214)


def make_group(names, width=None, height=None):
    images = crop_together([load(ASSETS / f"props/{name}.png") for name in names])
    factor = width / images[0].width if width else height / images[0].height
    return {name: scale(image, factor) for name, image in zip(names, images)}


def scale_to_height(image, height):
    return scale(image, height / image.height)


def make_walk(prefix, animation, height):
    sprites = {}
    for side in ("right", "left"):
        for frame in range(1, 9):
            kevin = load(KEVIN / f"{animation}/{side}_{frame}.png")   # toutes ont déjà la même boîte
            sprites[f"{prefix}_{side}_{frame}"] = scale_to_height(kevin, height)
    return sprites


def make_idle(height):
    return scale_to_height(crop(load(ASSETS / "characters/kevin_side_neutral.png")), height)


def make_kevin():
    sprites = make_walk("kevin", "walk", KEVIN_HEIGHT)
    sprites.update(make_walk("drunk", "walk_drunk", KEVIN_HEIGHT))
    idle = make_idle(KEVIN_HEIGHT)
    sprites["kevin_right_idle"] = idle
    sprites["kevin_left_idle"] = ImageOps.mirror(idle)
    return sprites


def make_small_kevin():
    sprites = make_walk("small", "walk", SMALL_KEVIN_HEIGHT)
    idle = make_idle(SMALL_KEVIN_HEIGHT)
    sprites["small_idle_right"] = idle
    sprites["small_idle_left"] = ImageOps.mirror(idle)
    for side in ("right", "left"):
        sprites[f"small_jump_{side}"] = scale_to_height(load(KEVIN / f"jump/{side}_2.png"), SMALL_JUMP_HEIGHT)
    for frame in range(1, 9):
        climbing = load(KEVIN / f"climb_ladder/{frame}.png")   # toutes ont déjà la même boîte
        sprites[f"small_climb_{frame}"] = scale_to_height(climbing, SMALL_KEVIN_HEIGHT)
    return sprites


def make_guardian(name, height):
    guardian = ImageOps.mirror(crop(load(ASSETS / f"characters/{name}_ref.png")))   # vers Kevin
    return scale(guardian, height / guardian.height)


def add_outline(image):
    """Cerne l'image de clair, pour qu'elle ressorte sur le décor sombre de la montée."""
    image = ImageOps.expand(image, OUTLINE_WIDTH, fill=(0, 0, 0, 0))
    outlined = Image.new("RGBA", image.size, OUTLINE_COLOR)
    outlined.putalpha(image.getchannel("A").filter(ImageFilter.MaxFilter(2 * OUTLINE_WIDTH + 1)))
    outlined.alpha_composite(image)
    return outlined


def make_thrown(name):
    """Objet au milieu d'un carré, pour qu'il tourne sur lui-même."""
    inner_size = THROWN_SIZE - 2 * OUTLINE_WIDTH
    thrown = crop(load(ASSETS / f"props/{name}.png"))
    return add_outline(ImageOps.pad(thrown, (inner_size, inner_size), color=(0, 0, 0, 0)))


def make_climb_sprites():
    sprites = make_small_kevin()
    for name in GUARDIANS:   # à gauche de Kevin : tournés vers la droite
        guardian = ImageOps.mirror(make_guardian(name, SMALL_GUARDIAN_HEIGHT - 2 * OUTLINE_WIDTH))
        sprites[f"small_{name}"] = add_outline(guardian)
    for name in THROWN_OBJECTS:
        sprites[name] = make_thrown(name)
    return sprites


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
    sprites.update(make_animations())
    sprites.update(make_climb_sprites())
    return sprites


# ---- Décors animés -----------------------------------------------------------
# Un effet = une planche : ses images, de même largeur, côte à côte (voir ambiance.cpp).

# Planches fournies : fichier, nombre d'images, une image gardée sur N, zone gardée dans l'image.
ANIMATION_SHEETS = {
    "lantern": ("commun/lanterne_12f.png", 12, 2, (8, 0, 40, 56)),
    "flame": ("commun/flammes_12f.png", 12, 2, (4, 11, 52, 48)),
    "cowbell": ("commun/cloche_vache_12f.png", 12, 2, (2, 0, 38, 38)),
    "smoke": ("commun/fumee_encens_24f.png", 24, 4, (10, 6, 58, 150)),
    "steam": ("commun/vapeur_24f.png", 24, 4, (10, 4, 54, 84)),
    "wisp": ("commun/volute_lavande_24f.png", 24, 4, (8, 8, 48, 130)),
    "rain": ("commun/pluie_hublot_12f.png", 12, 3, (0, 0, 108, 48)),
    "petal": ("floor1/petale_6f.png", 6, 1, (0, 0, 12, 12)),
    "koi": ("floor1/koi_4f.png", 4, 1, (0, 0, 42, 21)),
    "crow": ("floor1/corbeau_4f.png", 4, 1, (0, 0, 36, 30)),
    "straw": ("commun/brins_paille_4.png", 4, 1, (0, 0, 16, 16)),
    "sparkle": ("commun/etincelle_magique.png", 1, 1, (0, 0, 9, 9)),
}

# Paires de ballons du palier 3 : cases de la planche des ballons, de 40x46.
BALLOON_PAIRS = {"balloons_1": (0, 1), "balloons_2": (2, 5), "balloons_3": (3, 4)}
BALLOON_CELL = (40, 46)
BALLOON_SHIFT = (24, -4)   # du ballon de gauche à celui de droite
STRING_LENGTH = 34

BURST_SIZE = 80
BURST_FRAMES = 6
BURST_RAYS = 16
BURST_COLOR = (255, 190, 110)


def make_sheet(frames):
    width, height = frames[0].size
    sheet = Image.new("RGBA", (width * len(frames), height))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * width, 0))
    return sheet


def reduce_sheet(source, frame_count, keep_every, zone):
    sheet = load(ANIM / source)
    width = sheet.width // frame_count
    frames = [sheet.crop((i * width, 0, (i + 1) * width, sheet.height))
              for i in range(0, frame_count, keep_every)]
    return make_sheet([frame.crop(zone) for frame in frames])


def make_balloon_pair(cells):
    sheet = load(ANIM / "commun/ballons_6couleurs.png")
    width, height = BALLOON_CELL
    dx, dy = BALLOON_SHIFT
    pair = Image.new("RGBA", (width + dx, height - dy + STRING_LENGTH))
    draw = ImageDraw.Draw(pair)
    for cell, (x, y) in zip(cells, [(0, -dy), (dx, 0)]):
        knot = (x + 20, y + 35)
        draw.line([knot, (knot[0] + 2, knot[1] + STRING_LENGTH)], fill="black")
        balloon = sheet.crop((cell * width, 0, (cell + 1) * width, height))
        pair.alpha_composite(balloon, (x, y))
    return pair


def make_burst():
    """Feu d'artifice : une image vide, puis des rayons qui s'écartent et pâlissent."""
    frames = [Image.new("RGBA", (BURST_SIZE, BURST_SIZE)) for _ in range(BURST_FRAMES + 1)]
    for i, frame in enumerate(frames[1:], start=1):
        progress = i / BURST_FRAMES
        outer = (BURST_SIZE / 2 - 3) * progress ** 0.5
        inner = outer * progress
        color = (*BURST_COLOR, round(255 * (1.15 - progress)))
        draw = ImageDraw.Draw(frame)
        for angle in np.linspace(0, 2 * np.pi, BURST_RAYS, endpoint=False):
            (x1, y1), (x2, y2) = [(BURST_SIZE / 2 + r * np.cos(angle), BURST_SIZE / 2 + r * np.sin(angle))
                                  for r in (inner, outer)]
            draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
    return make_sheet(frames)


def make_glint():
    """Reflet : une image vide, puis une étoile à quatre branches qui grandit et rétrécit."""
    frames = []
    for radius in (0, 4, 7, 4):
        frame = Image.new("RGBA", (15, 15))
        if radius:
            points = [(7, 7 - radius), (8, 6), (7 + radius, 7), (8, 8),
                      (7, 7 + radius), (6, 8), (7 - radius, 7), (6, 6)]
            ImageDraw.Draw(frame).polygon(points, fill="white")
        frames.append(frame)
    return make_sheet(frames)


def make_animations():
    sheets = {name: reduce_sheet(*spec) for name, spec in ANIMATION_SHEETS.items()}
    sheets.update({name: make_balloon_pair(cells) for name, cells in BALLOON_PAIRS.items()})
    sheets["burst"] = make_burst()
    sheets["glint"] = make_glint()
    return sheets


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
    print(f"{len(sprites)} sprites, {sprite_bytes} octets décompressés")
    print(f"{OUTPUT} : {len(pack)} octets sur {PARTITION_SIZE}")


if __name__ == "__main__":
    main()
