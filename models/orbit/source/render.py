"""Render the saved scenes. See README.md for invocation."""

import sys
from math import radians
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :]
root = Path(bpy.data.filepath).resolve().parent


def use_gpu(s):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    if "cpu" in argv:
        return
    for dev in ("METAL", "OPTIX", "CUDA", "HIP"):
        try:
            prefs.compute_device_type = dev
            devices = prefs.get_devices_for_type(dev)
            if not any(d.type == dev for d in devices):
                continue
            for d in devices:
                d.use = d.type == dev
            s.cycles.device = "GPU"
            print("Device:", dev, flush=True)
            return
        except (TypeError, RuntimeError):
            pass


def scene(take):
    s = next(s for s in bpy.data.scenes if s.name.startswith("02" if take else "01"))
    bpy.context.window.scene = s
    s.render.use_persistent_data = True
    use_gpu(s)
    return s


def quality(s, n, samples):
    s.cycles.samples = samples
    s.render.resolution_percentage = 100
    s.render.resolution_x = s.render.resolution_y = n
    s.render.image_settings.compression = 20


def save(s, path, frame=1):
    s.frame_set(frame)
    s.render.filepath = str(root / path)
    bpy.ops.render.render(write_still=True, scene=s.name)


if "test" in argv:
    s = scene(False)
    quality(s, 1254, 18)
    save(s, "work/reopened.png")
    s = scene(True)
    quality(s, 1080, 12)
    save(s, "work/take.png", 34)
elif "movie" in argv:
    s = scene(True)
    quality(s, 1080, 16)
    s.render.filepath = str(root / "work/video/hello-")
    s.render.image_settings.color_mode = "RGB"
    s.render.use_overwrite = False
    bpy.ops.render.render(animation=True, scene=s.name)
elif "stills" in argv:
    s = scene(False)
    quality(s, 2048, 32)
    save(s, "Orbit.png")
    s.render.film_transparent = True
    s.render.use_compositing = False
    save(s, "Orbit-alpha.png")
elif "three" in argv:
    s = scene(True)
    quality(s, 1254, 24)
    rig = next(o for o in s.objects if o.type == "ARMATURE")
    rig.pose.bones["Master"].rotation_euler = (radians(-6), radians(4), radians(-32))
    save(s, "Orbit-turn.png", 30)
