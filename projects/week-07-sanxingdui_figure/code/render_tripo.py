# Imports the Tripo image-to-3D model, normalizes it to the real 2.62 m
# height, renders stills, and produces a turntable animation (step 4).
# Run:  blender -b -P render_tripo.py

import math
import os

import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(BASE, "..", "artifacts", "tripo-figure.glb")
OUT = os.path.join(BASE, "..", "artifacts", "renders")
RESEARCH_OUT = os.path.join(BASE, "..", "research", "outputs")
os.makedirs(OUT, exist_ok=True)

TOTAL_H = 2.62  # real-world height in metres
FPS = 24
FRAMES = 72


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for x in list(block):
            if x.users == 0:
                block.remove(x)


def import_model():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB)
    imported = [o for o in bpy.data.objects if o not in before]
    for o in imported:
        if o.type in {"LIGHT", "CAMERA"}:
            bpy.data.objects.remove(o, do_unlink=True)
    return [o for o in imported if o.type == "MESH"]


def normalize(meshes):
    pts = [
        (o.matrix_world @ Vector(c)).xyz
        for o in meshes
        for c in o.bound_box
    ]
    mn = Vector(map(min, zip(*pts)))
    mx = Vector(map(max, zip(*pts)))
    size = mx - mn
    center = (mx + mn) / 2
    scale = TOTAL_H / max(size.z, max(size), 1e-6)

    root = bpy.data.objects.new("root", None)
    bpy.context.collection.objects.link(root)
    tops = [o for o in meshes if o.parent is None or o.parent not in meshes]
    for o in tops:
        o.parent = root
    root.scale = (scale, scale, scale)
    root.location = (-center.x * scale, -center.y * scale, -mn.z * scale)
    return root


def build_lights():
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 2.5
    sun.rotation_euler = (0.7, 0.2, 0.5)
    bpy.context.collection.objects.link(sun)

    key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
    key.data.energy = 2500
    key.data.size = 4.0
    key.location = (2.5, 3.5, 3.0)
    key.rotation_euler = Vector((-0.6, -2.2, -1.7)).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(key)

    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
    fill.data.energy = 900
    fill.data.size = 5.0
    fill.location = (-3.0, 2.0, 1.8)
    fill.rotation_euler = Vector((-0.3, 2.4, -1.3)).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(fill)

    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.055, 1)


def add_camera(loc, target):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 50
    cam.location = loc
    cam.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(cam)
    return cam


def setup_output(res):
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES", "BLENDER_WORKBENCH"):
        try:
            scene.render.engine = engine
            break
        except Exception:
            continue
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = 32


def render_still(cam, path):
    scene = bpy.context.scene
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_turntable(cam, root, frames_dir):
    scene = bpy.context.scene
    scene.camera = cam
    scene.render.image_settings.file_format = "PNG"
    scene.frame_start = 1
    scene.frame_end = FRAMES

    frames_root = os.path.normpath(frames_dir)
    if os.path.isdir(frames_root):
        for f in os.listdir(frames_root):
            os.remove(os.path.join(frames_root, f))
    os.makedirs(frames_root, exist_ok=True)

    for f in range(1, FRAMES + 1):
        scene.frame_set(f)
        root.rotation_euler = (0, 0, 2 * math.pi * (f - 1) / FRAMES)
        scene.render.filepath = os.path.join(frames_root, "tt%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        if f % 15 == 0:
            print("turntable frame", f, "/", FRAMES)


def main():
    clear_scene()
    meshes = import_model()
    root = normalize(meshes)
    build_lights()
    setup_output((900, 1200))

    cam_front = add_camera((0, 5.5, 1.55), (0, 0, 1.31))
    cam_three = add_camera((3.6, 4.2, 1.7), (0, 0, 1.31))
    render_still(cam_front, os.path.join(RESEARCH_OUT, "tripo-front.png"))
    render_still(cam_three, os.path.join(RESEARCH_OUT, "tripo-threequarter.png"))

    setup_output((540, 720))
    render_turntable(add_camera((0, 5.0, 1.5), (0, 0, 1.31)), root,
                     os.path.join(OUT, "turntable_frames"))
    print("done")


main()
