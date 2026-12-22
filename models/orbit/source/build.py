import math
import os
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.chdir(HERE.parent)
Path("work").mkdir(exist_ok=True)
from form import make_logo
from puppet import create_rig, skin
from studio import glow, studio


def collection(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def configure(s):
    s.name = "Orbit   /   Studio"
    s.render.engine = "CYCLES"
    s.cycles.samples = 24
    s.cycles.max_bounces = 3
    s.cycles.use_denoising = False
    s.cycles.transparent_max_bounces = 1
    s.cycles.use_adaptive_sampling = False
    s.render.resolution_x = s.render.resolution_y = 1536
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.render.image_settings.color_depth = "8"
    s.render.filepath = "//Renders/Orbit-"
    s.render.fps = 30
    s.frame_start = 1
    s.frame_end = 90
    s.render.filter_size = 1.52
    s.render.use_compositing = True
    s.world = None
    bpy.context.preferences.filepaths.save_version = 0


def cam(s, col):
    data = bpy.data.cameras.new("Front  •  Orthographic")
    data.type = "ORTHO"
    data.ortho_scale = 12.54
    data.passepartout_alpha = 1
    o = bpy.data.objects.new("Camera   /   Front", data)
    col.objects.link(o)
    o.location = (0, -24, 0)
    o.rotation_euler.x = math.pi * 0.5
    s.camera = o
    o.hide_select = True
    return o


def preview(s, n=1032, samples=14, frame=1):
    s.render.resolution_x = s.render.resolution_y = n
    s.cycles.samples = samples
    s.frame_set(frame)
    s.render.filepath = os.path.abspath("work/check.png")
    bpy.ops.render.render(write_still=True)


def main():
    if not bpy.app.background:
        raise RuntimeError("Run this builder with Blender in background mode.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    configure(s)
    main = collection("01   /   ORBIT", s.collection)
    char = collection("Figure", main)
    orb = collection("Halo", main)
    stage = collection("02   /   STUDIO", s.collection)
    cam(s, stage)
    mat, halo = studio(s)
    glow(s)
    widgets = collection("03   /   WIDGETS", s.collection)
    rig = create_rig(main, widgets)
    pieces = make_logo(char, orb, mat, rig, skin)
    for ob in pieces[-2:]:
        ob.data.materials[0] = halo
    dg = bpy.context.evaluated_depsgraph_get()
    ro = rig.evaluated_get(dg)
    err = max((p.head - p.bone.head_local).length for p in ro.pose.bones)
    rot = max(
        (p.matrix.to_quaternion().rotation_difference(p.bone.matrix_local.to_quaternion()).angle)
        for p in ro.pose.bones
    )
    print("REST", err, rot)
    assert err < 0.001
    from motion import greeting

    greeting(s, rig)
    if "master" in sys.argv:
        from deliver import master

        master(s, rig, pieces, stage, widgets, configure, collection, cam)
    elif "glb" in sys.argv:
        from deliver import portable

        portable(s, rig, pieces)
    elif "verify" in sys.argv:
        from check import check

        check(s, rig, pieces)
    elif "turn" in sys.argv:
        rig.pose.bones["Master"].rotation_euler = (0.23, -0.17, 0.78)
        preview(s)
    elif "proof" in sys.argv:
        s.render.resolution_x = s.render.resolution_y = 400
        s.cycles.samples = 3
        s.cycles.max_bounces = 1
        s.render.use_persistent_data = True
        for f in [1, 13, 17, 20, 22, 26, 30, 34, 38, 43, 52, 61, 66, 70, 75, 83]:
            s.frame_set(f)
            s.render.filepath = os.path.abspath(f"work/proof-{f:03d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        preview(s, frame=34 if "pose" in sys.argv else 1)


if __name__ == "__main__":
    main()
