"""Render the artwork.

    blender -b --factory-startup --python blender/render.py -- OUTPUT [icon|moods|heads|portraits ...]
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import bpy

from characters import CHARACTERS, MOODS, REACTION, RESTING, blinking, build
from scene import BLUE, HONEY, WHITE, add_ball, add_tube, aim_camera, make_material, new_scene, render, shade_smooth

TURN_FRAMES = 7
TURN_STEP = 12  # degrees
PORTRAIT_ANGLES = {"mert": -12, "ece": 14, "defne": -10, "kaan": 12, "zeynep": -12, "deniz": 10}


def frame_head(angle=0):
    angle = math.radians(angle)
    aim_camera((9.2 * math.sin(angle), -9.2 * math.cos(angle), 0.75), (0, 0, 0.1), lens=86)


def render_portraits(output):
    for name, angle in PORTRAIT_ANGLES.items():
        new_scene(size=720, samples=110)
        build(name, RESTING[name])
        frame_head(angle)
        render(output / f"portrait-{name}.png")


def render_moods(output):
    for mood, expression in MOODS.items():
        new_scene(size=720, samples=110)
        build("mert", expression)
        frame_head(-8)
        render(output / f"mood-{mood}.png")


def render_heads(output):
    """Seven angles with open eyes, the same seven blinking, and one reaction."""
    turn = range(TURN_FRAMES)
    for name in CHARACTERS:
        resting = RESTING[name]
        for pose, expression, frames in (
            ("open", resting, turn),
            ("blink", blinking(resting), turn),
            ("react", REACTION[name], [TURN_FRAMES // 2]),
        ):
            scene = new_scene(size=420, samples=56)
            build(name, expression)
            frame_head()
            # Orbit camera and lights together, so the light stays put as the head turns.
            rig = bpy.data.objects.new("rig", None)
            scene.collection.objects.link(rig)
            for obj in scene.objects:
                if obj.type in {"LIGHT", "CAMERA"}:
                    obj.parent = rig
            for frame in frames:
                rig.rotation_euler.z = math.radians((TURN_FRAMES // 2 - frame) * TURN_STEP)
                render(output / f"head-{name}-{pose}-{frame}.png")


def render_icon(output):
    scene = new_scene(size=720, samples=110)
    white = make_material(WHITE, 0.35, subsurface=0.1)
    ink = make_material("#14171f", 0.18, coat=0.6)
    add_icon_plate(scene, make_material(BLUE, 0.32, coat=0.5))

    add_tube([(x, -0.66, -0.42) for x in (-0.74, -0.35, 0, 0.35, 0.74)], 0.17, white)
    for side in (-1, 1):
        add_ball((side * 0.74, -0.66, -0.42), 0.17, white)

    head = add_ball((0, -0.3, -0.3), (0.66, 0.34, 0.86), make_material(HONEY, 0.38, 0.15, 0.2), segments=96)
    for vertex in head.data.vertices:
        vertex.co.z = max(vertex.co.z, -0.14)  # nothing shows below the ledge
    for side in (-1, 1):
        add_ball((side * 0.23, -0.62, 0.06), (0.09, 0.06, 0.135), ink)
        add_ball((side * 0.23 - 0.03, -0.675, 0.11), (0.029, 0.014, 0.036), white)

    aim_camera((-2.2, -8.8, 1.6), (0, -0.1, -0.02), lens=80)
    render(output / "icon.png")


def add_icon_plate(scene, material, corners=160):
    rim = []
    for i in range(corners):
        angle = i * math.tau / corners
        x, z = math.cos(angle), math.sin(angle)
        rim.append((1.25 * math.copysign(abs(x) ** 0.45, x), 1.25 * math.copysign(abs(z) ** 0.45, z)))
    vertices = [(x, y, z) for y in (-0.3, 0.3) for x, z in rim]
    sides = [(i + corners, (i + 1) % corners + corners, (i + 1) % corners, i) for i in range(corners)]
    caps = [tuple(range(corners)), tuple(range(2 * corners - 1, corners - 1, -1))]

    mesh = bpy.data.meshes.new("plate")
    mesh.from_pydata(vertices, [], caps + sides)
    plate = bpy.data.objects.new("plate", mesh)
    scene.collection.objects.link(plate)
    mesh.materials.append(material)
    bevel = plate.modifiers.new("bevel", "BEVEL")
    bevel.width = 0.13
    bevel.segments = 10
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(50)
    shade_smooth(plate)
    plate.modifiers.new("normals", "WEIGHTED_NORMAL")


JOBS = {"portraits": render_portraits, "moods": render_moods, "heads": render_heads, "icon": render_icon}

if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1 :]
    destination = Path(arguments[0]).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    for job in arguments[1:] or JOBS:
        JOBS[job](destination)
