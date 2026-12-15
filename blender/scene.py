"""Scene setup and modelling helpers shared by every render."""

import math
import random

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLUE = "#2460f5"
HONEY = "#ffc24a"
INK = "#1d1a1f"
WHITE = "#ffffff"

HEAD_SCALE = (1.0, 0.93, 1.06)
GOLDEN_ANGLE = 2.399963


def hex_to_linear(value):
    channels = [int(value.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return linear + [1]


def principled(material):
    # Node names are localised, so look the shader up by type.
    return next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def make_material(color, roughness=0.5, subsurface=0, coat=0):
    material = bpy.data.materials.new("material")
    material.use_nodes = True
    inputs = principled(material).inputs
    inputs["Base Color"].default_value = hex_to_linear(color)
    inputs["Roughness"].default_value = roughness
    inputs["Subsurface Weight"].default_value = subsurface
    inputs["Subsurface Radius"].default_value = (0.35, 0.12, 0.07)
    inputs["Subsurface Scale"].default_value = 0.25
    inputs["Coat Weight"].default_value = coat
    inputs["Coat Roughness"].default_value = 0.15
    return material


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_light(location, size, energy, color=(1, 1, 1)):
    light = bpy.data.lights.new("light", "AREA")
    light.size = size
    light.energy = energy
    light.color = color
    obj = bpy.data.objects.new("light", light)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    look_at(obj, (0, 0, 0))


def use_gpu(scene):
    """Render on the GPU when there is one. Cycles falls back to the CPU."""
    preferences = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("METAL", "OPTIX", "CUDA", "HIP"):
        try:
            preferences.compute_device_type = backend
        except TypeError:
            continue
        preferences.get_devices()
        for device in preferences.devices:
            device.use = True
        scene.cycles.device = "GPU"
        return


def new_scene(size, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    use_gpu(scene)

    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"

    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs[0].default_value = (0.93, 0.95, 1, 1)
    background.inputs[1].default_value = 0.6
    scene.world = world

    add_light((-3.2, -4.5, 4.6), 3.8, 430, (1, 0.97, 0.94))  # key
    add_light((4.5, -3.5, 1), 4.5, 170, (0.95, 0.96, 1))  # fill
    add_light((1.5, 4, 4), 3, 260)  # rim

    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    return scene


def aim_camera(location, target, lens):
    camera = bpy.context.scene.camera
    camera.data.lens = lens
    camera.location = location
    look_at(camera, target)


def render(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def shade_smooth(obj):
    for polygon in obj.data.polygons:
        polygon.use_smooth = True


def add_ball(location, scale, material, rotation=(0, 0, 0), segments=48):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=segments // 2, location=location, rotation=rotation
    )
    ball = bpy.context.object
    ball.scale = scale if isinstance(scale, tuple) else (scale,) * 3
    shade_smooth(ball)
    ball.data.materials.append(material)
    return ball


def add_tube(points, radius, material, taper=None, closed=False):
    curve = bpy.data.curves.new("tube", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 8
    curve.resolution_u = 16
    curve.use_fill_caps = True

    spline = curve.splines.new("NURBS")
    spline.points.add(len(points) - 1)
    spline.order_u = min(4, len(points))
    spline.use_endpoint_u = not closed
    spline.use_cyclic_u = closed
    for i, point in enumerate(points):
        spline.points[i].co = (*point, 1)
        spline.points[i].radius = taper[i] if taper else 1

    tube = bpy.data.objects.new("tube", curve)
    bpy.context.scene.collection.objects.link(tube)
    curve.materials.append(material)
    return tube


def fuse(parts, material, voxel_size, smoothing):
    """Join overlapping parts into one soft, seamless mesh."""
    bpy.ops.object.select_all(action="DESELECT")
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    fused = bpy.context.object
    remesh = fused.modifiers.new("remesh", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = voxel_size
    remesh.use_smooth_shade = True
    smooth = fused.modifiers.new("smooth", "SMOOTH")
    smooth.factor = 0.5
    smooth.iterations = smoothing

    fused.data.materials.clear()
    fused.data.materials.append(material)
    return fused


def head_shape(x, y, z):
    """Push a point of a plain ellipsoid to fuller cheeks and a narrower crown."""
    width = 1 + 0.07 * math.exp(-(((z + 0.42) / 0.38) ** 2)) - 0.05 * max(0, z - 0.5)
    return Vector((x * width, y * (width * 0.5 + 0.5), z))


def face_surface(head):
    """Return surface(x, z, lift): the point on the front of the head at x, z."""
    tree = BVHTree.FromPolygons(
        [v.co.copy() for v in head.data.vertices],
        [p.vertices[:] for p in head.data.polygons],
    )

    def surface(x, z, lift=0):
        hit, normal, _, _ = tree.ray_cast(Vector((x, -5, z)), Vector((0, 1, 0)))
        return hit + normal * lift if hit else Vector((x, 0, z))

    return surface


def cover_skull(inside, radius, count, lift, jitter=0, seed=1):
    """Scatter balls over the skull wherever inside(x, y, z) is true.

    Fused together they become hair, a beard, a hat or a scarf.
    """
    random.seed(seed)
    balls = []
    for i in range(count):
        z = 1 - 2 * (i + 0.5) / count
        ring = math.sqrt(1 - z * z)
        angle = i * GOLDEN_ANGLE
        sx, sy, sz = HEAD_SCALE
        point = head_shape(ring * math.cos(angle) * sx, ring * math.sin(angle) * sy, z * sz)
        if not inside(*point):
            continue
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=2,
            location=point * (1 + lift + random.uniform(-jitter, jitter)),
            radius=radius * (1 + random.uniform(-jitter, jitter) * 2),
        )
        balls.append(bpy.context.object)
    return balls
