"""A two-arc puppet. All solver operations are native pose constraints, no runtime script."""

import math
from math import cos, pi, sin

import bpy
from form import center, xyz
from mathutils import Vector

N = {"Arm": 16, "Leg": 12}


def start(part):
    return 0.0 if part == "Arm" else 0.25


def name_section(part, side, index):
    if index == 0:
        return "Chest" if part == "Arm" else "Hips"
    return f"DEF-{part}.{index:02d}.{'L' if side > 0 else 'R'}"


def skin(part, side, t):
    u = max(-1, (t - start(part)) / (1 - start(part)) * N[part])
    i = math.floor(u)
    a = u - i
    weights = {}
    # Cubic B-spline skinning eliminates hard changes in the reflection at a joint.
    for k, w in enumerate(
        ((1 - a) ** 3, 4 - 6 * a * a + 3 * a**3, 1 + 3 * a + 3 * a * a - 3 * a**3, a**3)
    ):
        j = min(N[part], i + k - 1)
        if j < 0 and part == "Arm":
            name = name_section(part, -side, -j)
        else:
            name = name_section(part, side, max(0, j))
        weights[name] = weights.get(name, 0) + w / 6
    return weights


def loop(rad, n=56):
    return [(rad * cos(j * 2 * pi / n), rad * sin(j * 2 * pi / n)) for j in range(n + 1)]


def shape_geometry(shape):
    if shape == "Whole":
        return [
            [(5.13 * x, 5.74 * z), (5.74 * x, 5.74 * z), (5.74 * x, 5.13 * z)]
            for x in [-1, 1]
            for z in [-1, 1]
        ]
    if shape == "Star":
        return [[(-0.46, 0), (0, 0.189), (0.46, 0), (0, -0.189), (-0.46, 0)]]
    if shape == "Pearl":
        return [loop(0.84)] + [
            [(a * 0.75, b * 0.75), (a * 0.93, b * 0.93)] for a, b in [(0, 1), (1, 0), (-1, 0), (0, -1)]
        ]
    if shape == "Bend":
        return [[(0, 0.245), (0.245, 0), (0, -0.245), (-0.245, 0), (0, 0.245)]]
    if shape == "Chest" or shape == "Hips":
        x = 0.75 if shape == "Chest" else 0.55
        return [
            [
                (-x, 0),
                (-x + 0.18, 0.16),
                (x - 0.18, 0.16),
                (x, 0),
                (x - 0.18, -0.16),
                (-x + 0.18, -0.16),
                (-x, 0),
            ]
        ]
    if shape == "Foot":
        return [[(0.37 * cos((i + 0.5) * pi / 4), 0.30 * sin((i + 0.5) * pi / 4)) for i in range(9)]]
    if shape == "Hand":
        return [loop(0.354), [(-0.122, 0), (0.122, 0)], [(0, -0.122), (0, 0.122)]]
    if shape == "Ground":
        h = -0.36
        return [
            [
                (-1.5, h),
                (-1.27, h + 0.13),
                (-1.27, h + 0.056),
                (1.27, h + 0.056),
                (1.27, h + 0.13),
                (1.5, h),
                (1.27, h - 0.13),
                (1.27, h - 0.056),
                (-1.27, h - 0.056),
                (-1.27, h - 0.13),
                (-1.5, h),
            ]
        ]
    if shape in ("North", "South"):
        sign = 1 if shape == "North" else -1
        r = 5.52
        return [[(sin(i * 0.01) * r, cos(i * 0.01) * sign * r) for i in range(-83, 84)]] + [
            [
                (sin(i) * r, cos(i) * sign * r),
                (sin(i + 0.04) * (r + 0.115), cos(i + 0.04) * sign * (r + 0.115)),
                (sin(i + 0.04) * (r - 0.115), cos(i + 0.04) * sign * (r - 0.115)),
                (sin(i) * r, cos(i) * sign * r),
            ]
            for i in [-0.83, 0.79]
        ]
    raise ValueError(shape)


def widget(shape, col):
    name = "WGT-" + shape
    if name in bpy.data.objects:
        return bpy.data.objects[name]
    v = []
    e = []
    for line in shape_geometry(shape):
        for i, (x, z) in enumerate(line):
            if i:
                e.append((len(v) - 1, len(v)))
            v.append((x, 0, z))
    data = bpy.data.meshes.new(name)
    data.from_pydata(v, e, [])
    ob = bpy.data.objects.new(name, data)
    col.objects.link(ob)
    ob.hide_render = True
    ob.hide_select = True
    return ob


def blend(bone, rig, entries):
    c = bone.constraints.new("ARMATURE")
    c.name = "Follow arc"
    c.use_deform_preserve_volume = True
    for target, w in entries:
        if w < 1e-9:
            continue
        t = c.targets.new()
        t.target = rig
        t.subtarget = target
        t.weight = w
    return c


def create_rig(col, custom):
    custom.hide_render = True
    custom.hide_viewport = True
    arm = bpy.data.armatures.new("Orbit   /   Skeleton")
    rig = bpy.data.objects.new("Orbit   /   Controls", arm)
    col.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    rig.show_in_front = True
    arm.display_type = "STICK"
    arm.show_names = False
    groups = ["01   Main", "02   Hands + feet", "03   Bend", "04   Orbit", "05   Skin", "06   Mechanics"]
    collections = [arm.collections.new(n) for n in groups]
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, head, parent=None, group=0, deform=False, along=(0, 0.45, 0)):
        b = arm.edit_bones.new(name)
        b.head = head
        b.tail = head + Vector(along)
        b.use_deform = deform
        if parent:
            b.parent = arm.edit_bones[parent]
        collections[group].assign(b)
        return b

    controls = {}
    gold = (1.0, 0.695, 0.19)
    ice = (0.12, 0.88, 1.0)
    purple = (0.88, 0.37, 1.0)
    white = (0.96, 0.96, 1.0)

    def ctrl(name, p, parent, group, shape, col, deform=False):
        bone(name, p, parent, group, deform)
        controls[name] = (shape, col)

    ctrl("Master", Vector(), None, 0, "Whole", gold)
    ctrl("North", xyz(618, 616), "Master", 3, "North", ice, True)
    ctrl("South", xyz(618, 616), "Master", 3, "South", purple, True)
    ctrl("Character", xyz(621, 1005), "Master", 0, "Ground", gold)
    ctrl("Body", xyz(621, 609), "Character", 0, "Star", gold)
    ctrl("Hips", xyz(621, 683.35), "Body", 0, "Hips", white, True)
    ctrl("Chest", xyz(623, 530.75), "Body", 0, "Chest", white, True)
    ctrl("Head", xyz(624.8, 334.7, -5), "Chest", 0, "Pearl", gold, True)
    operations = []
    for part in ("Arm", "Leg"):
        is_arm = part == "Arm"
        root = "Chest" if is_arm else "Hips"
        for side in [-1, 1]:
            suffix = ".L" if side > 0 else ".R"
            color = purple if side > 0 else ice
            end = "Hand" if is_arm else "Foot"
            bend = "Elbow" if is_arm else "Knee"
            aim = end + suffix
            guide = bend + suffix
            pivot = "MCH-Follow." + guide

            def pos(q, side=side, part=part):
                return xyz(*center(side, part, start(part) + (1 - start(part)) * q))

            ctrl(aim, pos(1), "Chest" if is_arm else "Character", 1, end, color)
            mid = math.sqrt(1 / 3)
            bone(pivot, pos(mid), group=5)
            operations.append((pivot, [(root, 2 / 3), (aim, 1 / 3)], None, False))
            ctrl(guide, pos(mid), pivot, 2, "Bend", color)

            def coeff(q, root=root, guide=guide, aim=aim):
                return [(root, (1 - q) ** 2 * (1 + 2 * q)), (guide, 3 * q * q * (1 - q)), (aim, q**3)]

            for j in range(1, N[part] + 1):
                q = j / N[part]
                b = name_section(part, side, j)
                target = "MCH-Tangent." + b[4:]
                # Short secant for a smooth bend even at very low joint counts.
                reverse = j == N[part]
                q2 = q + (-0.0015 if reverse else 0.0015)
                tangent = (pos(q2) - pos(q)).normalized()
                if reverse:
                    tangent.negate()
                bone(b, pos(q), group=4, deform=True, along=tangent * 0.135)
                bone(target, pos(q2), group=5, along=(0, 0.055, 0))
                operations.append((target, coeff(q2), None, False))
                operations.append((b, coeff(q), target, reverse))
    bpy.ops.object.mode_set(mode="POSE")
    for name, entries, target, reverse in operations:
        pb = rig.pose.bones[name]
        blend(pb, rig, entries)
        if target:
            c = pb.constraints.new("DAMPED_TRACK")
            c.name = "Align section"
            c.target = rig
            c.subtarget = target
            c.track_axis = "TRACK_NEGATIVE_Y" if reverse else "TRACK_Y"
    for name, (shape, color) in controls.items():
        p = rig.pose.bones[name]
        p.rotation_mode = "XYZ"
        p.custom_shape = widget(shape, custom)
        p.use_custom_shape_bone_size = False
        p.custom_shape_wire_width = 2.4
        p.color.palette = "CUSTOM"
        p.color.custom.normal = color
        p.color.custom.select = (1.0, 0.48, 0.12)
        p.color.custom.active = (1.0, 1.0, 0.51)
        if "." in name:
            p.lock_rotation = (True,) * 3
            p.lock_scale = (True,) * 3
    collections[4].is_visible = False
    collections[5].is_visible = False
    bpy.ops.pose.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.update()
    return rig
