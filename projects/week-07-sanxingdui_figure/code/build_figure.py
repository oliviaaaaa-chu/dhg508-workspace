# Builds a stylized 3D model of the Sanxingdui bronze standing figure
# (商青铜大立人像) from primitives, exports GLB, and renders screenshots.
# Run:  blender -b -P build_figure.py
# Scale: 1 Blender unit = 1 metre. Real object: figure 1.72 m + base 0.9 m.

import math
import os
import sys

import bpy
from mathutils import Vector

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "artifacts")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

BRONZE = (0.15, 0.24, 0.18, 1.0)
DARK = (0.09, 0.13, 0.11, 1.0)


def mat(name, color, metallic=0.4, roughness=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m


M_BRONZE = mat("bronze", BRONZE)
M_DARK = mat("bronze_dark", DARK)


def apply(obj, material):
    obj.data.materials.append(material)


def cube(name, size, loc, material=M_BRONZE, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], size[2])
    apply(o, material)
    return o


def cyl(name, r1, r2, depth, loc, material=M_BRONZE, rot=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cone_add(
        radius1=r1, radius2=r2, depth=depth, vertices=verts, location=loc, rotation=rot
    )
    o = bpy.context.active_object
    o.name = name
    apply(o, material)
    return o


def torus(name, major, minor, loc, material=M_BRONZE, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, location=loc, rotation=rot
    )
    o = bpy.context.active_object
    o.name = name
    apply(o, material)
    return o


def sphere(name, radius, loc, scale=(1, 1, 1), material=M_BRONZE):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=24, ring_count=16)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    apply(o, material)
    return o


def limb(name, p1, p2, r1, r2, material=M_BRONZE):
    """Tapered cylinder from p1 (radius r1) to p2 (radius r2)."""
    v1, v2 = Vector(p1), Vector(p2)
    d = v2 - v1
    mid = (v1 + v2) / 2
    bpy.ops.mesh.primitive_cone_add(
        radius1=r1, radius2=r2, depth=d.length, vertices=24, location=mid
    )
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    apply(o, material)
    return o


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def build_pedestal():
    # pedestal top surface exactly at z = 0.93, where the feet rest
    cube("ped_base", (0.85, 0.85, 0.35), (0, 0, 0.175), M_DARK)
    cube("ped_mid", (0.70, 0.70, 0.30), (0, 0, 0.50))
    cube("ped_top", (0.76, 0.76, 0.28), (0, 0, 0.79), M_DARK)
    # monster-face plaque on the front of the pedestal
    cube("plaque", (0.40, 0.05, 0.26), (0, 0.36, 0.50), M_DARK)
    sphere("eye_l", 0.05, (-0.09, 0.39, 0.54), scale=(1, 0.4, 0.7))
    sphere("eye_r", 0.05, (0.09, 0.39, 0.54), scale=(1, 0.4, 0.7))
    cube("brow_l", (0.11, 0.03, 0.02), (-0.09, 0.395, 0.585), M_DARK)
    cube("brow_r", (0.11, 0.03, 0.02), (0.09, 0.395, 0.585), M_DARK)
    cube("mouth", (0.14, 0.03, 0.035), (0, 0.39, 0.45), M_DARK)


def build_robes():
    # long lower robe, flaring slightly at the hem, with apron panel and band
    cyl("robe_lower", 0.215, 0.155, 0.66, (0, 0, 1.34))
    cube("apron", (0.20, 0.03, 0.42), (0, 0.19, 1.19))
    cyl("hem_band", 0.222, 0.222, 0.035, (0, 0, 1.025), M_DARK)
    # layered upper robes (three layers suggested by two stacked shells)
    cyl("robe_mid", 0.145, 0.158, 0.26, (0, 0, 1.775))
    cyl("robe_outer", 0.150, 0.152, 0.14, (0, 0, 1.955))
    # belt + checkered ribbon suggestion
    torus("belt", 0.170, 0.016, (0, 0, 1.615), rot=(math.pi / 2, 0, 0))
    # lapel V
    cube("lapel_l", (0.03, 0.012, 0.26), (-0.05, 0.152, 1.87), M_DARK, rot=(0, -0.5, 0.35))
    cube("lapel_r", (0.03, 0.012, 0.26), (0.05, 0.152, 1.87), M_DARK, rot=(0, -0.5, -0.35))


def build_head():
    # neck + elongated head
    cyl("neck", 0.045, 0.05, 0.09, (0, 0, 2.045))
    sphere("head", 1.0, (0, 0, 2.14), scale=(0.078, 0.088, 0.105))
    # protruding Sanxingdui eyes
    sphere("eyeL", 0.020, (-0.033, 0.082, 2.16), scale=(1, 0.7, 0.7))
    sphere("eyeR", 0.020, (0.033, 0.082, 2.16), scale=(1, 0.7, 0.7))
    # thin wide mouth
    cube("lips", (0.05, 0.015, 0.012), (0, 0.086, 2.09), M_DARK)
    # large flat ears with earlobe holes
    for side, sx in (("L", -1), ("R", 1)):
        cube(
            f"ear_{side}",
            (0.018, 0.10, 0.13),
            (sx * 0.10, 0.0, 2.15),
        )
        sphere(
            f"lobe_{side}",
            0.011,
            (sx * 0.10, 0.012, 2.095),
            material=M_DARK,
        )
    # tall crown, top broken (tilted slab to suggest the break plane)
    cyl("crown", 0.062, 0.078, 0.22, (0, 0, 2.30))
    cube("crown_break", (0.155, 0.155, 0.012), (0, 0, 2.412), M_DARK, rot=(0.10, 0.06, 0))


def build_arms_and_hands():
    # figure's right arm: raised high, hand near the face
    limb("r_upper_arm", (-0.150, 0.0, 1.960), (-0.205, 0.085, 2.06), 0.055, 0.048)
    limb("r_forearm", (-0.205, 0.085, 2.06), (-0.150, 0.200, 2.10), 0.048, 0.042)
    torus("r_hand_ring", 0.052, 0.024, (-0.150, 0.225, 2.10), rot=(0.35, 0.35, 0))
    # figure's left arm: low, hand in front of the belly
    limb("l_upper_arm", (0.150, 0.0, 1.960), (0.190, 0.070, 1.845), 0.055, 0.048)
    limb("l_forearm", (0.190, 0.070, 1.845), (0.135, 0.205, 1.735), 0.048, 0.042)
    torus("l_hand_ring", 0.052, 0.024, (0.135, 0.24, 1.715), rot=(1.15, -0.35, 0))
    # anklets + bare feet
    for side, sx in (("L", -1), ("R", 1)):
        torus(f"anklet_{side}", 0.048, 0.013, (sx * 0.065, 0, 1.005), rot=(math.pi / 2, 0, 0))
        cube(f"foot_{side}", (0.085, 0.17, 0.05), (sx * 0.065, 0.035, 0.955))


def build_lights_camera():
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = 2.0
    sun.rotation_euler = (0.7, 0.2, 0.5)
    bpy.context.collection.objects.link(sun)

    key = bpy.data.objects.new("key", bpy.data.lights.new("key", "AREA"))
    key.data.energy = 600
    key.data.size = 3.0
    key.location = (2.0, 3.0, 3.2)
    key.rotation_euler = Vector((-0.5, -2.2, -1.6)).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(key)

    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
    fill.data.energy = 200
    fill.data.size = 4.0
    fill.location = (-2.5, 2.5, 2.0)
    fill.rotation_euler = Vector((-0.4, 2.3, -1.4)).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(fill)

    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.055, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0


def add_camera(name, loc, target):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    cam.data.lens = 42
    cam.location = loc
    cam.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(cam)
    return cam


def setup_render():
    scene = bpy.context.scene
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES", "BLENDER_WORKBENCH"):
        try:
            scene.render.engine = engine
            print("engine:", engine)
            break
        except Exception:
            continue
    scene.render.resolution_x = 900
    scene.render.resolution_y = 1200
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = 32


def render(cam, path):
    bpy.context.scene.camera = cam
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    clear_scene()
    build_pedestal()
    build_robes()
    build_arms_and_hands()
    build_head()
    build_lights_camera()
    setup_render()

    cam_front = add_camera("cam_front", (0, 5.5, 1.55), (0, 0, 1.31))
    cam_three = add_camera("cam_three", (3.6, 4.2, 1.7), (0, 0, 1.31))
    render(cam_front, os.path.join(RENDER_DIR, "blender-front.png"))
    render(cam_three, os.path.join(RENDER_DIR, "blender-threequarter.png"))

    bpy.ops.export_scene.gltf(
        filepath=os.path.join(OUT_DIR, "sanxingdui-figure.glb"), export_format="GLB"
    )
    print("done")


main()
