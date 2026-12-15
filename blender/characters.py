"""The six characters: who they are, their faces and their hair."""

import math

import bpy
from mathutils import Vector

from scene import (
    BLUE, HEAD_SCALE, INK, WHITE,
    add_ball, add_tube, cover_skull, face_surface, fuse, head_shape,
    hex_to_linear, make_material, principled,
)

SIDES = (-1, 1)
DEFAULT_LIP = "#8f3b3d"

CHARACTERS = {
    "mert": dict(skin="#f2bd9c", blush="#ee9a80", hair="#2a2322", brow="#2a2322", style="swept", moustache=True),
    "ece": dict(skin="#f7cdb2", blush="#f5a08f", hair="#6b3a24", brow="#5a301e", style="bob"),
    "defne": dict(skin="#f9d3bd", blush="#f6a493", hair="#d9622e", brow="#b04c22", style="bun", glasses="#1d2433"),
    "kaan": dict(skin="#8f5736", blush="#a4583c", hair="#221a1a", brow="#1c1515", style="curly", lip="#5e2422"),
    "zeynep": dict(skin="#efbd99", blush="#ec9a80", hair="#3a2620", brow="#3d2a22", style="scarf", scarf="#ffc24a"),
    "deniz": dict(skin="#e0a27c", blush="#dd8566", hair="#4a2d20", brow="#3f261b", style="beanie", beard=True),
}


def look(eyes, mouth, brow=0.36, brow_tilt=0):
    """Describe an expression. eyes and brow take one value, or a (left, right) pair."""
    pair = lambda value: value if isinstance(value, tuple) else (value, value)
    return dict(eyes=pair(eyes), mouth=mouth, brow=pair(brow), brow_tilt=brow_tilt)


RESTING = {
    "mert": look("open", "smile"),
    "ece": look("open", "grin", 0.39),
    "defne": look("open", "smile"),
    "kaan": look("open", "grin"),
    "zeynep": look("open", "smile", 0.38),
    "deniz": look("open", "smile", 0.28),
}

REACTION = {
    "mert": look("wide", "gasp", 0.47),
    "ece": look("happy", "grin", 0.42),
    "defne": look(("open", "happy"), "grin", (0.46, 0.32)),
    "kaan": look("wide", "gasp", 0.44),
    "zeynep": look("happy", "grin", 0.42),
    "deniz": look("happy", "smile"),
}

# Drawn on Mert, used for product states.
MOODS = {
    "happy": look("happy", "smile"),
    "wink": look(("open", "happy"), "smile", (0.4, 0.32)),
    "wow": look("wide", "gasp", 0.46),
    "think": look("up", "smirk", (0.34, 0.46)),
    "oops": look("open", "frown", 0.37, 0.07),
    "sleep": look("closed", "flat", 0.3),
}


def blinking(expression):
    return dict(expression, eyes=("closed", "closed"))


def build(name, expression):
    character = CHARACTERS[name]
    skin = make_material(character["skin"], 0.48, subsurface=0.22)
    hair = make_material(character["hair"], 0.42)
    surface = add_head(character)
    add_features(surface, skin)
    add_eyes(surface, expression["eyes"])
    add_brows(surface, expression, make_material(character["brow"], 0.6))
    if character.get("moustache"):
        add_moustache(surface, hair)
    mouth_height = -0.56 if character.get("moustache") else -0.47
    lip = make_material(character.get("lip", DEFAULT_LIP), 0.45)
    add_mouth(surface, expression["mouth"], mouth_height, lip)
    HAIRSTYLES[character["style"]](surface, hair, character)
    if character.get("beard"):
        add_beard(surface, hair)
    if character.get("glasses"):
        add_glasses(surface, make_material(character["glasses"], 0.25, coat=0.5))


# Face


def add_head(character):
    skin = make_material(character["skin"], 0.48, subsurface=0.22)
    head = add_ball((0, 0, 0), 1, skin, segments=96)
    for vertex in head.data.vertices:
        vertex.co = head_shape(*(c * s for c, s in zip(vertex.co, HEAD_SCALE)))
    paint_blush(head, skin, hex_to_linear(character["skin"]), hex_to_linear(character["blush"]))
    return face_surface(head)


def paint_blush(head, material, skin, blush):
    layer = head.data.color_attributes.new("blush", "FLOAT_COLOR", "POINT")
    for vertex in head.data.vertices:
        x, y, z = vertex.co
        amount = 0
        if y < 0:
            distance = ((abs(x) - 0.6) / 0.2) ** 2 + ((z + 0.3) / 0.15) ** 2
            amount = 0.85 * math.exp(-(distance**1.3))
        layer.data[vertex.index].color = [a * (1 - amount) + b * amount for a, b in zip(skin, blush)]
    nodes = material.node_tree.nodes
    attribute = nodes.new("ShaderNodeAttribute")
    attribute.attribute_name = "blush"
    material.node_tree.links.new(attribute.outputs["Color"], principled(material).inputs["Base Color"])


def add_features(surface, skin):
    add_ball(surface(0, -0.16, 0.03), (0.135, 0.12, 0.115), skin)
    for side in SIDES:
        add_ball((side * 1.02, 0.06, -0.1), (0.13, 0.17, 0.23), skin, rotation=(0, side * 0.12, 0))


def add_arc(surface, center, half_width, height, bend, lift, radius, material, taper, tilt=0):
    points = []
    for i in range(9):
        t = i / 4 - 1
        points.append(surface(center + half_width * t, height + bend * (1 - t * t) - tilt * t, lift))
    return add_tube(points, radius, material, taper)


def add_eyes(surface, eyes):
    ink = make_material(INK, 0.18, coat=0.6)
    white = make_material(WHITE, 0.3)
    taper = [0.55, 0.9, 1, 1, 1, 1, 1, 0.9, 0.55]
    for side, eye in zip(SIDES, eyes):
        center = side * 0.37
        if eye == "happy":
            add_arc(surface, center, 0.14, 0.06, 0.12, 0.015, 0.032, ink, taper)
        elif eye == "closed":
            add_arc(surface, center, 0.14, 0.06, -0.1, 0.015, 0.032, ink, taper)
        else:
            size = 1.18 if eye == "wide" else 1
            shift_x, shift_z = (0.035, 0.045) if eye == "up" else (0, 0)
            pupil = surface(center + shift_x, 0.06 + shift_z)
            add_ball(pupil, (0.098 * size, 0.06, 0.135 * size), ink)
            add_ball(pupil + Vector((-0.032, -0.056, 0.05)), (0.03, 0.014, 0.036), white)


def add_brows(surface, expression, material):
    taper = [0.5, 0.8, 1, 1, 1, 1, 0.9, 0.75, 0.5]
    for side, height in zip(SIDES, expression["brow"]):
        points = []
        for i in range(9):
            t = i / 4 - 1
            z = height + 0.05 * (1 - t * t) - expression["brow_tilt"] * t
            points.append(surface(side * (0.37 + 0.18 * t), z, 0.02))
        add_tube(points, 0.047, material, taper)


def add_mouth(surface, mouth, height, lip):
    taper = [0.6, 0.9, 1, 1, 1, 1, 1, 0.9, 0.6]
    if mouth == "smile":
        add_arc(surface, 0, 0.2, height, -0.1, 0.008, 0.027, lip, taper)
    elif mouth == "frown":
        add_arc(surface, 0, 0.16, height - 0.12, 0.08, 0.008, 0.027, lip, taper)
    elif mouth == "flat":
        add_arc(surface, 0, 0.12, height - 0.03, 0, 0.008, 0.026, lip, taper)
    elif mouth == "smirk":
        points = [surface(-0.1 + 0.03 * i, height - 0.02 + 0.0025 * i * i, 0.008) for i in range(7)]
        add_tube(points, 0.027, lip, [0.6, 0.9, 1, 1, 1, 0.9, 0.6])
    elif mouth == "gasp":
        add_ball(surface(0, height - 0.06, -0.02), (0.1, 0.05, 0.125), make_material("#5c1f27"))
    elif mouth == "grin":
        add_grin(surface(0, height, -0.02))


def add_grin(center):
    tilt = (-0.35, 0, 0)
    mouth = add_ball(center, (0.25, 0.055, 0.2), make_material("#6b1f2a"), tilt, segments=64)
    for vertex in mouth.data.vertices:
        if vertex.co.z > 0:
            vertex.co.z *= 0.14
    teeth, tongue = make_material(WHITE, 0.3), make_material("#f0707a")
    add_ball(center + Vector((0, -0.035, -0.02)), (0.185, 0.04, 0.035), teeth, tilt)
    add_ball(center + Vector((0, -0.012, -0.135)), (0.12, 0.05, 0.05), tongue, tilt)


def add_moustache(surface, hair):
    halves = []
    for side in SIDES:
        points = [
            surface(0, -0.33, 0.04),
            surface(side * 0.12, -0.34, 0.06),
            surface(side * 0.26, -0.4, 0.05),
            surface(side * 0.36, -0.43, 0.03),
        ]
        halves.append(add_tube(points, 0.085, hair, [1, 1.1, 0.85, 0.3]))
    fuse(halves, hair, 0.018, 5)


def add_beard(surface, hair):
    def inside(x, y, z):
        below_cheeks = z < -0.22 - 0.35 * (1 - abs(x)) and y < 0.25
        around_mouth = abs(x) < 0.27 and z > -0.62 and y < 0
        return below_cheeks and not around_mouth

    fuse(cover_skull(inside, 0.17, 1500, 0), hair, 0.028, 16)
    halves = []
    for side in SIDES:
        points = [
            surface(0, -0.34, 0.02),
            surface(side * 0.16, -0.35, 0.03),
            surface(side * 0.32, -0.44, 0.02),
            surface(side * 0.38, -0.56, 0.02),
        ]
        halves.append(add_tube(points, 0.06, hair, [1, 1, 1, 0.9]))
    fuse(halves, hair, 0.018, 4)


def add_glasses(surface, frame):
    for side in SIDES:
        depth = min(surface(side * 0.37, 0.05).y, surface(side * 0.15, 0.05).y) - 0.1
        rim = []
        for i in range(16):
            angle = i * math.tau / 16
            x = side * 0.38 + 0.27 * math.cos(angle)
            rim.append((x, depth + 0.12 * max(0, abs(x) - 0.3), 0.05 + 0.25 * math.sin(angle)))
        add_tube(rim, 0.032, frame, closed=True)
        add_tube([(side * 0.64, depth + 0.06, 0.1), (side * 0.92, -0.45, 0.08), (side * 1.03, 0, 0.05)], 0.028, frame)
    add_tube([(-0.12, depth, 0.1), (0, depth - 0.03, 0.14), (0.12, depth, 0.1)], 0.028, frame)


# Hair. Every style gets (surface, hair material, character).


def swept(surface, hair, character):
    def inside(x, y, z):
        return z > 0.6 - 0.9 * max(0, y + 0.35) and (y > -0.35 or z > 0.66) and z > -0.55

    parts = cover_skull(inside, 0.17, 800, 0.04)
    locks = [
        (0.55, -0.75, 0.52, 0.2),
        (0.5, -0.45, 0.58, 0.22),
        (0.45, -0.12, 0.64, 0.22),
        (0.5, 0.25, 0.68, 0.21),
        (0.55, 0.62, 0.6, 0.2),
    ]
    for root, tip, height, radius in locks:
        points = [
            (root * 0.7, 0.1, 1.12),
            (root * 0.5 + tip * 0.4, -0.42, 1.16),
            surface(tip, height + 0.1, 0.14),
            surface(tip - 0.1, height - 0.06, 0.05),
        ]
        parts.append(add_tube(points, radius, hair, [1, 1.05, 0.85, 0.2]))
    fuse(parts, hair, 0.03, 12)


def bob(surface, hair, character):
    def inside(x, y, z):
        return (z > 0.62 or y > -0.1 or (abs(x) > 0.82 and y > -0.42)) and z > -0.75

    parts = cover_skull(inside, 0.24, 1300, 0.05)
    parts.append(add_ball((0, 0.02, 0.66), (0.86, 0.8, 0.68), hair))
    for x in (-0.62, -0.38, -0.13, 0.13, 0.38, 0.62):
        points = [(x * 0.4, 0, 1.2), (x * 0.85, -0.62, 1.06), surface(x, 0.56, 0.11), surface(x * 1.02, 0.4, 0.07)]
        parts.append(add_tube(points, 0.19, hair, [1, 1, 0.85, 0.45]))
    for side in SIDES:
        points = [
            (side * 0.75, -0.3, 0.75),
            (side * 1.08, -0.32, 0.2),
            (side * 1.13, -0.28, -0.35),
            (side * 1.0, -0.36, -0.78),
        ]
        parts.append(add_tube(points, 0.23, hair, [0.8, 1, 1.05, 0.6]))
    fuse(parts, hair, 0.032, 14)


def bun(surface, hair, character):
    parts = cover_skull(lambda x, y, z: z > 0.55 - 1.1 * max(0, y + 0.45) and z > -0.6, 0.19, 1300, 0.01)
    for x in (-0.6, -0.3, 0, 0.3, 0.6):
        points = [surface(x * 1.15, 0.62, 0.02), (x * 0.95, -0.42, 1.04), (x * 0.4, 0.1, 1.16)]
        parts.append(add_tube(points, 0.13, hair, [0.7, 1, 1]))
    parts.append(add_ball((0, 0.12, 1.43), (0.42, 0.4, 0.36), hair))
    fuse(parts, hair, 0.028, 14)


def curly(surface, hair, character):
    parts = cover_skull(lambda x, y, z: z > 0.5 - max(0, y + 0.4) and z > -0.5, 0.2, 260, 0.17, jitter=0.07, seed=4)
    fuse(parts, hair, 0.026, 2)


def beanie(surface, hair, character):
    wool = make_material(BLUE, 0.75)
    parts = cover_skull(lambda x, y, z: z > 0.5 - 0.21 * (y + 0.9), 0.15, 900, 0.1)
    parts.append(add_ball((0, 0.1, 1.0), (0.75, 0.75, 0.4), wool))
    fuse(parts, wool, 0.035, 14)

    angles = [i * math.tau / 20 for i in range(20)]
    brim = [(1.1 * math.cos(a), 1.05 * math.sin(a), 0.43 - 0.16 * math.sin(a)) for a in angles]
    add_tube(brim, 0.155, make_material("#1c4fd6", 0.75), closed=True)

    fuse(cover_skull(lambda x, y, z: -0.45 < z < 0.4 and y > 0.15, 0.15, 600, 0.02), hair, 0.03, 6)


def scarf(surface, hair, character):
    cloth = make_material(character["scarf"], 0.7)

    def inside(x, y, z):
        return (x / 0.8) ** 2 + ((z + 0.06) / 0.83) ** 2 > 1 or y > 0

    parts = cover_skull(inside, 0.15, 1200, 0.06)
    parts.append(add_ball((0, -0.02, -1.08), (0.78, 0.66, 0.36), cloth))
    fuse(parts, cloth, 0.032, 24)

    angles = [i * math.tau / 28 for i in range(28)]
    hem = [surface(0.756 * math.cos(a), -0.06 + 0.8 * math.sin(a), 0.13) for a in angles]
    add_tube(hem, 0.05, cloth, closed=True)


HAIRSTYLES = {"swept": swept, "bob": bob, "bun": bun, "curly": curly, "beanie": beanie, "scarf": scarf}
