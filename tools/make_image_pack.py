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
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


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

CLIMB_SCENE = "props/hall_stairs_right.png"   # hall du temple, aussi décor de l'échafaudage

# Scènes à dégradés fins, gardées telles quelles. Les fonds *_base.png n'ont pas les éléments
# animés, que firmware/game/ambiance.cpp dessine par-dessus.
DETAILED_SOURCES = {
    "courtyard": ANIM / "floor1/floor1_courtyard_base.png",
    "entrance": "props/temple_entree_hd.png",
    "hall": CLIMB_SCENE,
    "workshop": ANIM / "etage1_atelier/etage1_atelier_base.png",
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
    **{f"comic_{i}": f"comic/panel_{i}.png" for i in range(1, 8)},
    **{name: f"fights/{name}.png" for name in (
        "nails", "sweep", "clown", "cow", "lamp", "flower", "boss", "champagne",
        "goon_king")},
    **{name: f"levels/{name}.png" for name in ("balloons", "ride", "carpet", "tower")},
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

# Échafaudage du niveau de l'étage 1, dessiné sur le hall du temple.
# Garder les mêmes coordonnées dans firmware/game/scaffold.h.
CLIMB_BRIGHTNESS = 0.45
BEAMS = [(0, 800, 450), (0, 700, 340), (100, 800, 230), (0, 700, 120)]   # gauche, droite, dessus
BEAM_HEIGHT = 20
BEAM_COLOR = (192, 57, 43)
BEAM_EDGE_COLOR = (226, 172, 60)
LADDERS = [640, 160, 640]   # milieu ; l'échelle i relie les poutres i et i + 1
LADDER_WIDTH = 44

# Chapiteau du niveau de l'étage 3, adouci : Kevin, orange, se perdrait sur ses bandes rouges.
BALLOONS_COLOR = 0.6        # 0 = gris, 1 = couleurs d'origine
BALLOONS_BRIGHTNESS = 0.55

# Cheminée du niveau de l'étage 2 : deux murs de briques, et le conduit au milieu.
CHIMNEY_COLOR = (108, 86, 76)   # la suie noire doit s'y voir
CHIMNEY_WALL = 150          # largeur d'un mur
BRICK_SIZE = (50, 24)
BRICK_COLORS = [(127, 53, 36), (112, 46, 34), (140, 64, 44)]


def load_background(source, top_cut=1):
    """Met l'image en 800x480. Si elle est trop haute, top_cut est la part coupée en haut, le reste en bas."""
    with Image.open(ASSETS / source) as image:
        height = image.width * HEIGHT / WIDTH
        top = (image.height - height) * top_cut
        return image.convert("RGB").resize(
            (WIDTH, HEIGHT), Image.Resampling.LANCZOS, box=(0, top, image.width, top + height)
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


def compose_chimney():
    """Conduit uni entre deux murs de briques, décalées d'un rang à l'autre."""
    image = Image.new("RGB", (WIDTH, HEIGHT), CHIMNEY_COLOR)
    draw = ImageDraw.Draw(image)
    width, height = BRICK_SIZE
    for row in range(HEIGHT // height):
        edge = CHIMNEY_WALL - (row % 2) * width // 2   # bord du mur, en dents de scie
        for column, x in enumerate(range(edge - width, -width, -width)):
            color = BRICK_COLORS[(row * 2 + column) % len(BRICK_COLORS)]
            for left in (x, WIDTH - x - width):
                draw.rectangle((left, row * height, left + width, (row + 1) * height),
                               fill=color, outline="black", width=3)
    return image


def soften(image, color, brightness):
    """Image plus grise et plus sombre."""
    return ImageEnhance.Brightness(ImageEnhance.Color(image).enhance(color)).enhance(brightness)


def compose_climb():
    """Scène assombrie, avec l'échafaudage devant."""
    image = load_background(CLIMB_SCENE).point(lambda level: level * CLIMB_BRIGHTNESS)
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
    images["home"] = load_background("screens/home_new_a.png", top_cut=0.5)
    ImageDraw.floodfill(images["sweep"], FLUE_POINT, FLUE_COLOR, thresh=FLUE_TOLERANCE)
    images["balloons"] = soften(images["balloons"], BALLOONS_COLOR, BALLOONS_BRIGHTNESS)
    for guardian in GUARDIANS:
        images[f"vs_{guardian}"] = compose_versus("kevin_angry", f"{guardian}_confident")
        images[f"win_{guardian}"] = compose_versus("kevin_neutral", f"{guardian}_defeated")
    images["sake"] = compose_sake()
    images["climb_1"] = compose_climb()
    images["chimney"] = compose_chimney()
    images = {name: reduce_colors(image) for name, image in images.items()}
    images.update({name: load_background(source) for name, source in DETAILED_SOURCES.items()})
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
    (["sweep_brush"], {"height": 180}),
    (["soot"], {"width": 90}),
    (["balloon_sword"], {"height": 300}),
    (["balloon_pop"], {"width": 220}),
    (["sheep_1", "sheep_2"], {"width": 130}),
    (["cow_calm"], {"width": 409}),
    (["bucket_1", "bucket_2", "bucket_3"], {"width": 110}),
    (["lamp", "lamp_hot"], {"width": 260}),
    (["splash_1"], {"width": 100}),
    (["flower_1", "flower_2", "flower_3"], {"height": 300}),
    (["rocket"], {"height": 90}),
    (["firework_1", "firework_2"], {"width": 220}),
    (["shield_dull", "shield_shiny"], {"width": 175}),
    (["giant_rocket"], {"width": 360}),
    (["champagne_1", "champagne_2", "champagne_3"], {"height": 380}),
]

KEVIN_HEIGHT = 112
GUARDIAN_HEIGHT = 170
CLOWN_HEIGHT = 175
GOON_BIG_HEIGHT = 260
PLANK_WIDTH = 800
BALLOON_HEIGHT = 260
BALLOON_WIDENINGS = (1, 1.25, 1.5)
NAIL_ANGLE = 14          # clou tordu, en degrés
NAIL_OUTSIDE = 42        # partie du clou hors de la planche quand il se tord (nails.cpp)
GOURD_WIDTH = 230
SAKE_JET_WIDTH = 100

# Bord du goulot de sake_pour.png, d'où sort le filet de saké à effacer.
GOURD_RIM = [(222, 470), (232, 495), (248, 518), (270, 534)]

# Montée vers le gardien (firmware/game/climb.cpp)
SMALL_KEVIN_HEIGHT = 64
SMALL_JUMP_HEIGHT = 60   # jambes repliées
SMALL_GUARDIAN_HEIGHT = 85
THROWN_SIZE = 36
THROWN_FRAMES = 8        # images d'un tour complet
OUTLINE_WIDTH = 2
OUTLINE_COLOR = (255, 243, 214)


def make_group(names, folder="props", width=None, height=None):
    images = crop_together([load(ASSETS / f"{folder}/{name}.png") for name in names])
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


def guardian_height(name):
    return CLOWN_HEIGHT if name == "clown" else GUARDIAN_HEIGHT


def make_guardian(name, height):
    guardian = crop(load(ASSETS / f"characters/{name}_ref.png"))
    if name != "genie":   # tourné vers Kevin, sauf le génie : sa lampe changerait de côté
        guardian = ImageOps.mirror(guardian)
    return scale(guardian, height / guardian.height)


def add_outline(image):
    """Cerne l'image de clair, pour qu'elle ressorte sur le décor sombre de la montée."""
    image = ImageOps.expand(image, OUTLINE_WIDTH, fill=(0, 0, 0, 0))
    outlined = Image.new("RGBA", image.size, OUTLINE_COLOR)
    outlined.putalpha(image.getchannel("A").filter(ImageFilter.MaxFilter(2 * OUTLINE_WIDTH + 1)))
    outlined.alpha_composite(image)
    return outlined


def make_thrown(name, angle=0):
    """Objet au milieu d'un carré, tourné de angle degrés dans le sens des aiguilles d'une montre."""
    thrown = crop(load(ASSETS / f"props/throw_{name}.png"))
    side = max(thrown.size)
    square = ImageOps.pad(thrown, (side, side), color=(0, 0, 0, 0))
    inner_size = THROWN_SIZE - 2 * OUTLINE_WIDTH
    return add_outline(scale(square.rotate(-angle, Image.Resampling.BICUBIC), inner_size / side))


def make_rolling(name):
    """Planche de l'objet sur un tour complet : le faire tourner en jeu ralentirait l'affichage."""
    return make_sheet([make_thrown(name, i * 360 / THROWN_FRAMES) for i in range(THROWN_FRAMES)])


def make_climb_sprites():
    sprites = make_small_kevin()
    carpenter = make_guardian("carpenter", SMALL_GUARDIAN_HEIGHT - 2 * OUTLINE_WIDTH)
    sprites["small_carpenter"] = add_outline(ImageOps.mirror(carpenter))   # tourné vers Kevin
    sprites["roll_log"] = make_rolling("log")
    sprites["throw_bomb"] = make_thrown("bomb")   # tour et combat contre Maître Goon
    sprites["throw_ball"] = make_thrown("ball")   # ballons du clown
    return sprites


# ---- Niveaux d'action (level_*.cpp) ---

# Groupes d'objets : fichiers de levels/, puis largeur ou hauteur de leur boîte commune.
LEVEL_GROUPS = [
    (["ride_1", "ride_2", "ride_jump"], {"height": 130}),
    (["fence"], {"height": 60}),
    (["mud"], {"width": 110}),
    (["carpet_1", "carpet_2"], {"width": 150}),
    (["bat"], {"width": 60}),
    (["brick"], {"width": 44}),
    (["banana_bunch"], {"width": 56}),
    (["balloon_red", "balloon_blue", "balloon_yellow"], {"width": 110}),
]
# Objets des épreuves, repris plus petits : nom, fichier de props/, largeur.
LEVEL_PROPS = [("vase", "throw_vase", 56), ("soot_small", "soot", 44), ("balloon_burst", "balloon_pop", 100)]
CHAIN_SIZE = (22, 120)   # morceau de chaîne à empiler : le dessin remplit toute la hauteur


def make_golden(image):
    """Recolore une image grise en doré, contour noir compris."""
    grey = ImageOps.autocontrast(image.convert("L"), mask=image.getchannel("A").point(lambda a: 255 * (a > 128)))
    golden = ImageOps.colorize(grey, black="black", mid=(226, 160, 30), white=(255, 232, 130)).convert("RGBA")
    golden.putalpha(image.getchannel("A"))
    return golden


def make_level_sprites():
    sprites = {}
    for names, size in LEVEL_GROUPS:
        sprites.update(make_group(names, "levels", **size))
    for name, prop, width in LEVEL_PROPS:
        sprites[name] = make_group([prop], width=width)[prop]
    for name in ("bat", "vase"):   # violets sur une grotte violette
        sprites[name] = add_outline(sprites[name])
    chain = crop(load(ASSETS / "levels/chain.png"))
    sprites["chain"] = chain.resize(CHAIN_SIZE, Image.Resampling.LANCZOS)
    sprites["chain_gold"] = make_golden(chain).resize(CHAIN_SIZE, Image.Resampling.LANCZOS)
    return sprites


# ---- Personnages des épreuves (actors.cpp) ---

KEVIN_ACTS = ["hammer", "sweep", "blow", "milk", "rub", "throw", "shake"]
KEVIN_ACT_HEIGHT = 175
GOON_POSES = ["laugh", "1", "2", "hurt", "throw", "shield", "beard"]


def find_feet(image):
    """Abscisse du milieu des pieds d'un personnage."""
    _, top, _, bottom = visible_box(image)
    alpha = np.asarray(image.getchannel("A"))[bottom - (bottom - top) // 12:bottom]
    return round(np.average(np.arange(image.width), weights=alpha.sum(axis=0, dtype=float) + 1e-9))


def center_on(image, x):
    """Recadre l'image en gardant l'abscisse x au milieu : le jeu place les personnages par ce point."""
    left, top, right, bottom = visible_box(image)
    half = max(x - left, right - x)
    return image.crop((x - half, top, x + half, bottom))


def make_poses(names, height):
    """Poses d'un personnage, dessinées au même endroit et à la même échelle ; la première, haute
    de height, sert de repère."""
    images = [load(ASSETS / f"acts/{name}.png") for name in names]
    feet = find_feet(images[0])
    centered = [center_on(image, feet) for image in images]
    factor = height / centered[0].height
    return {name: scale(image, factor) for name, image in zip(names, centered)}


def make_actors():
    sprites = {}
    for act in KEVIN_ACTS:
        sprites.update(make_poses([f"act_{act}_1", f"act_{act}_2"], KEVIN_ACT_HEIGHT))
    for name in GUARDIANS[:-1]:
        sprites.update(make_poses([f"{name}_hurt", f"{name}_laugh"], guardian_height(name)))
    sprites.update(make_poses([f"goon_big_{pose}" for pose in GOON_POSES], GOON_BIG_HEIGHT))
    return sprites


# ---- Bandeau (hud.cpp, trial.cpp) ---

# Milieu et rayon du visage dans un portrait, en fraction de sa largeur.
FACES = {
    "kevin": (0.53, 0.30, 0.34),
    "carpenter": (0.49, 0.37, 0.35),
    "sweep": (0.53, 0.46, 0.33),
    "clown": (0.50, 0.44, 0.35),
    "farmer": (0.48, 0.39, 0.36),
    "genie": (0.52, 0.39, 0.33),
    "master_goon": (0.48, 0.32, 0.34),
    "monk": (0.50, 0.43, 0.27),
    "assassin": (0.54, 0.35, 0.21),
}
FACE_SIZE = 78
KEVIN_FACE_COLOR = (240, 128, 24)
GUARDIAN_FACE_COLOR = (20, 110, 110)
GOLD = (236, 184, 64)
HEART_SIZE = 28
HEART_COLOR = (224, 36, 44)
HEART_EMPTY_COLOR = (70, 60, 64)
BIG_FONT = ROOT / "assets/fonts/Bangers-Regular.ttf"
BIG_WORDS = {"count_3": ("3", 150), "count_2": ("2", 150), "count_1": ("1", 150),
             "count_goon": ("GOON !", 100), "versus": ("VS", 90)}


def make_face(portrait, face, color):
    """Visage dans un rond, cerné de noir et d'or."""
    size = 4 * FACE_SIZE   # dessiné en grand puis réduit, pour des bords lisses
    image = load(ASSETS / f"characters/{portrait}.png")
    x, y, radius = (round(value * image.width) for value in face)
    head = image.crop((x - radius, y - radius, x + radius, y + radius)).resize((size, size))

    medal = Image.new("RGBA", (size, size))
    draw = ImageDraw.Draw(medal)
    draw.ellipse((0, 0, size - 1, size - 1), fill="black")
    draw.ellipse((12, 12, size - 13, size - 13), fill=GOLD)
    draw.ellipse((22, 22, size - 23, size - 23), fill="black")
    inside = Image.new("L", (size, size))
    ImageDraw.Draw(inside).ellipse((30, 30, size - 31, size - 31), fill=255)
    background = Image.new("RGBA", (size, size), color)
    background.alpha_composite(head)
    medal.paste(background, mask=inside)
    return medal.resize((FACE_SIZE, FACE_SIZE), Image.Resampling.LANCZOS)


def make_faces():
    faces = {
        "kevin_face": make_face("portraits/kevin_angry", FACES["kevin"], KEVIN_FACE_COLOR),
        "kevin_face_glad": make_face("portraits/kevin_neutral", FACES["kevin"], KEVIN_FACE_COLOR),
        "kevin_face_drunk": make_face("portraits/kevin_drunk", FACES["kevin"], KEVIN_FACE_COLOR),
        "monk_face": make_face("monk_ref", FACES["monk"], GUARDIAN_FACE_COLOR),
        "assassin_face": make_face("assassin_ref", FACES["assassin"], GUARDIAN_FACE_COLOR),
    }
    for name in GUARDIANS:   # tournés vers Kevin
        for suffix, mood in (("face", "confident"), ("face_hurt", "defeated")):
            face = make_face(f"portraits/{name}_{mood}", FACES[name], GUARDIAN_FACE_COLOR)
            faces[f"{name}_{suffix}"] = ImageOps.mirror(face)
    return faces


def make_heart(color):
    size = 8 * HEART_SIZE
    heart = Image.new("RGBA", (size, size))
    draw = ImageDraw.Draw(heart)
    for margin, fill in ((4, "black"), (24, color)):   # contour, puis intérieur
        left, right, middle = margin, size - margin, size // 2
        lobe = (right - left) * 0.54
        draw.ellipse((left, margin, left + lobe, margin + lobe), fill=fill)
        draw.ellipse((right - lobe, margin, right, margin + lobe), fill=fill)
        draw.polygon([(left + lobe * 0.08, margin + lobe * 0.72), (right - lobe * 0.08, margin + lobe * 0.72),
                      (middle, size - margin)], fill=fill)
        draw.rectangle((middle - lobe * 0.4, margin + lobe * 0.4, middle + lobe * 0.4, margin + lobe * 0.8), fill=fill)
    return heart.resize((HEART_SIZE, HEART_SIZE), Image.Resampling.LANCZOS)


def make_half_heart(full, empty):
    """Moitié gauche pleine, moitié droite vide."""
    heart = empty.copy()
    heart.paste(full.crop((0, 0, HEART_SIZE // 2, HEART_SIZE)), (0, 0))
    return heart


def make_big_word(text, size):
    font = ImageFont.truetype(BIG_FONT, size)
    stroke = size // 12
    left, top, right, bottom = font.getbbox(text, stroke_width=stroke)
    word = Image.new("RGBA", (right - left, bottom - top))
    ImageDraw.Draw(word).text((-left, -top), text, font=font, fill=(255, 210, 74),
                              stroke_width=stroke, stroke_fill="black")
    return word


def make_hud():
    sprites = make_faces()
    sprites["heart_full"] = make_heart(HEART_COLOR)
    sprites["heart_empty"] = make_heart(HEART_EMPTY_COLOR)
    sprites["heart_half"] = make_half_heart(sprites["heart_full"], sprites["heart_empty"])
    sprites.update({name: make_big_word(*word) for name, word in BIG_WORDS.items()})
    return sprites


def make_plank():
    """Planche sans transparence, sur fond noir comme son contour : plus légère et plus rapide."""
    plank = crop(load(ASSETS / "props/plank.png"))
    opaque = Image.new("RGB", plank.size)
    opaque.paste(plank, mask=plank)
    return scale(opaque, PLANK_WIDTH / plank.width)


def make_bent_nail(nail):
    """Clou tordu, penché autour de l'endroit où il entre dans la planche ; cet endroit est au milieu."""
    box = ImageOps.expand(nail, nail.height, fill=(0, 0, 0, 0))   # place pour pencher
    x, y = box.width // 2, nail.height + NAIL_OUTSIDE
    return center_on(box.rotate(-NAIL_ANGLE, Image.Resampling.BICUBIC, center=(x, y)), x)


def make_balloons():
    """Ballon de plus en plus gonflé, de balloon_1 à balloon_9 : chaque dessin est élargi d'avance,
    la carte est trop lente pour le faire en jeu. Boîte commune."""
    drawings = make_group(["balloon_1", "balloon_2", "balloon_3"], height=BALLOON_HEIGHT).values()
    sprites = {}
    for drawing in drawings:
        box_width = round(drawing.width * max(BALLOON_WIDENINGS))
        for widening in BALLOON_WIDENINGS:
            wide = drawing.resize((round(drawing.width * widening), drawing.height), Image.Resampling.LANCZOS)
            box = Image.new("RGBA", (box_width, drawing.height))
            box.paste(wide, ((box_width - wide.width) // 2, 0))
            sprites[f"balloon_{len(sprites) + 1}"] = box
    return sprites


def make_gourd(width=GOURD_WIDTH):
    """Gourde sans son filet de saké, goulot vers le haut à gauche."""
    gourd = load(ASSETS / "props/sake_pour.png")
    draw = ImageDraw.Draw(gourd)
    draw.polygon([(0, 470), *GOURD_RIM, (270, 1024), (0, 1024)], fill=(0, 0, 0, 0))
    draw.line(GOURD_RIM, fill="black", width=9)
    gourd = crop(gourd.rotate(-45, Image.Resampling.BICUBIC, expand=True))
    return scale(gourd, width / gourd.width)


def make_sake_jet():
    """Giclée retournée : elle part du bas à droite et monte vers la gauche."""
    jet = ImageOps.flip(load(ASSETS / "props/sake_jet.png"))
    jet = crop(jet.rotate(15, Image.Resampling.BICUBIC, expand=True))
    return scale(jet, SAKE_JET_WIDTH / jet.width)


TORNADO_SIZE = (170, 170)
TORNADO_RINGS = 9


def make_tornado(phase):
    """Tornade de barbe : des anneaux empilés, du plus étroit en bas au plus large en haut."""
    zoom = 4   # dessinée en grand puis réduite, pour des bords lisses
    width, height = (zoom * side for side in TORNADO_SIZE)
    tornado = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(tornado)
    for i in range(TORNADO_RINGS):
        progress = i / (TORNADO_RINGS - 1)   # 0 en bas, 1 en haut
        x = width / 2 + 10 * zoom * np.sin(phase + 1.1 * i)
        y = height * (0.94 - 0.8 * progress)
        half_width = width * (0.08 + 0.32 * progress)
        half_height = height * (0.04 + 0.07 * progress)
        ring = (x - half_width, y - half_height, x + half_width, y + half_height)
        draw.ellipse(ring, fill="white" if i % 2 else (222, 214, 198), outline="black", width=3 * zoom)
    return tornado.resize(TORNADO_SIZE, Image.Resampling.LANCZOS)


# ---- Transition (curtain.cpp) ---

RAY_COLORS = ((255, 206, 48), (255, 164, 28))
RAY_COUNT = 12
SPIN_FRAMES = 10
SPIN_SIZE = 340    # longueur de la gourde sur la dernière image
SPIN_ANGLE = 45    # degrés d'une image à la suivante


def make_rays():
    """Soleil de bande dessinée, de la taille de l'écran."""
    width, height = 2 * WIDTH, 2 * HEIGHT   # dessiné en grand puis réduit, pour des bords lisses
    rays = Image.new("RGB", (width, height), RAY_COLORS[0])
    draw = ImageDraw.Draw(rays)
    circle = (width / 2 - width, height / 2 - width, width / 2 + width, height / 2 + width)
    step = 360 / RAY_COUNT
    for i in range(RAY_COUNT):
        draw.pieslice(circle, i * step, (i + 0.5) * step, fill=RAY_COLORS[1])
    return rays.resize((WIDTH, HEIGHT), Image.Resampling.BOX)


def make_spin(rays):
    """Gourde qui tourne en grossissant, sur le morceau de rays qu'elle cache au milieu de l'écran :
    sans transparence, elle se dessine plus vite."""
    gourd = make_gourd(SPIN_SIZE)
    sprites = {}
    for frame in range(1, SPIN_FRAMES + 1):
        turned = gourd.rotate(SPIN_ANGLE * (SPIN_FRAMES - frame), Image.Resampling.BICUBIC, expand=True)
        turned = scale(crop(turned), (frame / SPIN_FRAMES) ** 1.5)
        left, top = (WIDTH - turned.width) // 2, (HEIGHT - turned.height) // 2
        image = rays.crop((left, top, left + turned.width, top + turned.height))
        image.paste(turned, mask=turned)
        sprites[f"spin_{frame}"] = image
    return sprites


def make_transition():
    rays = make_rays()
    return {"rays": rays, **make_spin(rays)}


# ---- Titres et bulles (ui.cpp, dialogue.cpp) ---

TITLES = {"VENGEANCE OF THE GOON": 76, "GAME OVER": 100, "GOON KING": 100}   # taille des lettres
TITLE_ARC = 16       # hauteur de l'arc
TITLE_SHADOW = 7
TITLE_SHADOW_COLOR = (176, 24, 24)
PLAY_WIDTH = 244
PLAY_TEXT_SIZE = 46
CREAM = (255, 243, 214)
TAIL_SIZE = (30, 32)
SHOUT_SIZES = {"shout_small": (330, 190), "shout_large": (740, 210)}
SHOUT_SPIKES = 22
SHOUT_RED = (216, 30, 30)
SHOUT_YELLOW = (255, 220, 70)


def bend(image, height):
    """Courbe l'image en arc : ses bords descendent de height pixels."""
    bent = Image.new("RGBA", (image.width, image.height + height))
    for x in range(image.width):
        drop = height * (2 * x / image.width - 1) ** 2
        bent.paste(image.crop((x, 0, x + 1, image.height)), (x, round(drop)))
    return bent


def make_title(text, size):
    """Titre en arc, avec une ombre dure."""
    word = scale(bend(make_big_word(text, 2 * size), 2 * TITLE_ARC), 0.5)   # en grand, pour un arc lisse
    title = Image.new("RGBA", (word.width + TITLE_SHADOW, word.height + TITLE_SHADOW))
    title.paste(TITLE_SHADOW_COLOR, (TITLE_SHADOW, TITLE_SHADOW), word)
    title.alpha_composite(word)
    return title


def make_bubble_tail():
    """Pointe de bulle vers la gauche, ouverte à droite."""
    width, height = (4 * side for side in TAIL_SIZE)
    tail = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(tail)
    draw.polygon([(0, height / 2), (width, 0), (width, height)], fill="black")
    draw.polygon([(34, height / 2), (width, 18), (width, height - 18)], fill=CREAM)
    return tail.resize(TAIL_SIZE, Image.Resampling.LANCZOS)


def star_points(size, margin):
    """Étoile à longues et petites pointes, à margin du bord de l'image."""
    points = []
    for i in range(2 * SHOUT_SPIKES):
        reach = 0.76 if i % 2 else 1 if i % 4 else 0.9
        angle = np.pi * i / SHOUT_SPIKES
        points.append(tuple(side / 2 + (side / 2 - margin) * reach * turn(angle)
                            for side, turn in zip(size, (np.cos, np.sin))))
    return points


def make_shout(size):
    """Éclat rouge et jaune des cris."""
    large = tuple(4 * side for side in size)
    burst = Image.new("RGBA", large)
    draw = ImageDraw.Draw(burst)
    for margin, color in ((0, "black"), (24, SHOUT_RED), (80, SHOUT_YELLOW)):
        draw.polygon(star_points(large, margin), fill=color)
    return burst.resize(size, Image.Resampling.LANCZOS)


def make_play_button():
    plate = crop(load(ROOT / "assets/maps/ui/menu/bouton_jouer_normal.png"))
    button = scale(plate, PLAY_WIDTH / plate.width)
    word = make_big_word("JOUER", PLAY_TEXT_SIZE)
    button.alpha_composite(word, ((button.width - word.width) // 2, (button.height - word.height) // 2))
    return button


def make_comic_style():
    sprites = {text: make_title(text, size) for text, size in TITLES.items()}
    sprites["play_button"] = make_play_button()
    sprites["bubble_tail"] = make_bubble_tail()
    sprites.update({name: make_shout(size) for name, size in SHOUT_SIZES.items()})
    return sprites


# ---- Conseils (hint.cpp) ---
# Un conseil = une planche d'images carrées. Elles sont dessinées sur 320 pixels, puis réduites.

HINTS = ASSETS / "hints"
HINT_CANVAS = 320
HINT_SIZES = {"hint": 160, "tip": 104}   # grand conseil de la fiche, petit conseil du jeu
HINT_RED = (216, 30, 30)
HINT_GREY = (214, 208, 200)
HINT_ARROWS = {   # de la queue à la pointe
    "left": ((150, 286), (30, 286)),
    "right": ((170, 286), (290, 286)),
    "up": ((282, 130), (282, 16)),
    "down": ((282, 150), (282, 264)),
}
HAND_HEIGHT = 240
STICK_BASE = (150, 196)   # milieu du socle du joystick
STICK_CAP_WIDTH = 130


def paste_centered(frame, image, x, y):
    frame.paste(image, (round(x - image.width / 2), round(y - image.height / 2)), image)


def draw_arrow(frame, tail, tip, color):
    tail, tip = np.array(tail), np.array(tip)
    along = (tip - tail) / np.linalg.norm(tip - tail)
    across = np.array([-along[1], along[0]])
    neck = tip - 40 * along
    points = [tail + 11 * across, neck + 11 * across, neck + 28 * across, tip,
              neck - 28 * across, neck - 11 * across, tail - 11 * across]
    ImageDraw.Draw(frame).polygon([tuple(point) for point in points], fill=color, outline="black", width=6)


def make_hint_frame(arrows=(), lit=None):
    """Image vide avec ses flèches, en gris ; celle du mouvement en cours, lit, est rouge."""
    frame = Image.new("RGB", (HINT_CANVAS, HINT_CANVAS), "white")
    for name in arrows:
        draw_arrow(frame, *HINT_ARROWS[name], HINT_RED if name == lit else HINT_GREY)
    return frame


def draw_hand(frame, dx=0, dy=0, angle=0):
    """Main qui tient la banane, décalée du milieu de l'image. Le bras vient de la gauche."""
    hand = ImageOps.mirror(crop(load(HINTS / "banana_hand.png")))
    hand = scale_to_height(hand, HAND_HEIGHT).rotate(angle, Image.Resampling.BICUBIC, expand=True)
    paste_centered(frame, hand, HINT_CANVAS / 2 + dx, HINT_CANVAS / 2 + dy)
    return frame


def draw_stick(frame, dx=0, dy=0):
    """Joystick penché : dx et dy décalent son bouton."""
    x, y = STICK_BASE
    draw = ImageDraw.Draw(frame)
    draw.ellipse((x - 98, y - 40, x + 98, y + 62), fill="black")
    draw.ellipse((x - 92, y - 42, x + 92, y + 42), fill=(250, 217, 0), outline="black", width=7)
    draw.ellipse((x - 44, y - 20, x + 44, y + 20), fill=(72, 72, 78), outline="black", width=6)
    draw.line([(x, y + 2), (x + dx, y - 90 + dy)], fill="black", width=40)
    cap = load(HINTS / "joystick.png")
    left, top, right, bottom = visible_box(cap)
    cap = crop(cap.crop((left, top, right, top + (bottom - top) * 47 // 100)))   # sans le pied
    paste_centered(frame, scale(cap, STICK_CAP_WIDTH / cap.width), x + dx, y - 90 + dy)
    return frame


def make_strike_frames():
    raised = draw_hand(make_hint_frame(["down"]), -40, -20, 20)
    struck = draw_hand(make_hint_frame(["down"], "down"), -50, 20, -70)
    paste_centered(struck, make_shout((110, 110)), 232, 96)
    return [raised, raised, struck, struck]


def make_up_down_frames():
    arrows = ["up", "down"]
    middle = draw_hand(make_hint_frame(arrows), -30)
    return [draw_hand(make_hint_frame(arrows, "up"), -30, -34), middle,
            draw_hand(make_hint_frame(arrows, "down"), -30, 34), middle]


def make_left_right_frames():
    arrows = ["left", "right"]
    middle = draw_hand(make_hint_frame(arrows), 0, -30)
    return [draw_hand(make_hint_frame(arrows, "left"), -60, -30), middle,
            draw_hand(make_hint_frame(arrows, "right"), 60, -30), middle]


def make_tilt_frames():
    arrows = ["up", "down"]
    middle = draw_hand(make_hint_frame(arrows), -30, 0, -95)
    return [draw_hand(make_hint_frame(arrows, "up"), -30, 0, -45), middle,
            draw_hand(make_hint_frame(arrows, "down"), -30, 0, -140), middle]


def make_up_down_tilt_frames():
    tilted = draw_hand(make_hint_frame(["down"], "down"), -30, 0, -140)
    return [*make_up_down_frames(), draw_hand(make_hint_frame(["down"]), -30, 0, -70), tilted, tilted]


def make_blow_frames():
    blowing = crop(load(HINTS / "blow.png"))
    blowing = scale(blowing, (HINT_CANVAS - 12) / blowing.width)
    frames = []
    for length in (70, 130, 190):   # le souffle avance
        frame = make_hint_frame()
        paste_centered(frame, blowing, HINT_CANVAS / 2, 130)
        draw_arrow(frame, (65, 286), (65 + length, 286), HINT_RED)
        frames.append(frame)
    return [*frames, frames[-1]]


def make_stick_side(arrows, side):
    """Joystick penché vers un côté, dont la flèche s'allume."""
    dx, dy = {"left": (-62, 12), "right": (62, 12), "up": (0, -34)}[side]
    return draw_stick(make_hint_frame(arrows, side), dx, dy)


def make_shake_frames():
    arrows = ["left", "right"]
    middle = draw_stick(make_hint_frame(arrows))
    return [make_stick_side(arrows, "left"), middle, make_stick_side(arrows, "right"), middle]


def make_run_jump_frames():
    pressed = make_hint_frame(["left", "right"])
    draw_stick(pressed, 0, 34)
    draw_arrow(pressed, (STICK_BASE[0], 4), (STICK_BASE[0], 84), HINT_RED)
    paste_centered(pressed, make_shout((90, 90)), 262, 80)
    return [*make_shake_frames(), pressed, pressed]


def make_climb_frames():
    arrows = ["left", "right", "up"]
    middle = draw_stick(make_hint_frame(arrows))
    return [make_stick_side(arrows, "left"), middle, make_stick_side(arrows, "right"), middle,
            make_stick_side(arrows, "up"), middle]


def make_spin_frames():
    x, y = STICK_BASE
    frames = []
    for angle in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        turn = np.array([np.cos(angle), np.sin(angle)])
        frame = make_hint_frame()
        draw = ImageDraw.Draw(frame)
        draw.ellipse((x - 138, y - 62, x + 138, y + 96), outline=HINT_GREY, width=14)
        draw_stick(frame, *(turn * (62, 26)))
        spot = np.array([x, y + 17]) + turn * (131, 72)
        half = np.array([-turn[1] * 52, turn[0] * 42])
        draw_arrow(frame, spot - half, spot + half, HINT_RED)
        frames.append(frame)
    return frames


def make_hints():
    strike = make_strike_frames()
    shake = make_shake_frames()
    hints = {
        "strike": strike,
        "aim_strike": [*shake, *strike],
        "up_down": make_up_down_frames(),
        "up_down_tilt": make_up_down_tilt_frames(),
        "left_right": make_left_right_frames(),
        "tilt": make_tilt_frames(),
        "blow": make_blow_frames(),
        "shake_joystick": shake,
        "run_jump": make_run_jump_frames(),
        "climb": make_climb_frames(),
        "spin": make_spin_frames(),
    }
    sprites = {}
    for prefix, side in HINT_SIZES.items():
        for name, frames in hints.items():
            small = [frame.resize((side, side), Image.Resampling.LANCZOS) for frame in frames]
            sprites[f"{prefix}_{name}"] = reduce_colors(make_sheet(small).convert("RGB"))
    return sprites


def make_sprites():
    sprites = make_kevin()
    for name in GUARDIANS:
        guardian = make_guardian(name, guardian_height(name))
        sprites[name] = center_on(guardian, find_feet(guardian))
    for names, size in PROP_GROUPS:
        sprites.update(make_group(names, **size))
    sprites["tornado_1"] = make_tornado(0)
    sprites["tornado_2"] = make_tornado(np.pi)
    sprites["giant_rocket_back"] = ImageOps.mirror(sprites["giant_rocket"])
    sprites["nail_bent"] = make_bent_nail(sprites["nail"])
    sprites["plank"] = make_plank()
    sprites.update(make_balloons())
    sprites["gourd"] = make_gourd()
    sprites["sake_jet"] = make_sake_jet()
    sprites.update(make_animations())
    sprites.update(make_climb_sprites())
    sprites.update(make_level_sprites())
    sprites.update(make_actors())
    sprites.update(make_hud())
    sprites.update(make_transition())
    sprites.update(make_comic_style())
    sprites.update(make_hints())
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
}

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


def make_animations():
    sheets = {name: reduce_sheet(*spec) for name, spec in ANIMATION_SHEETS.items()}
    sheets["burst"] = make_burst()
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
