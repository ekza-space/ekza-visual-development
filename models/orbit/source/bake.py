"""Fit Blender's dual quaternion deformations to ordinary glTF linear skinning.

Each loop in the swept mesh uses a single combination of weights. It therefore
moves rigidly even as the surface bends. Fit loop transforms from the evaluated
mesh, then keep only the cross sections needed to meet the positional tolerance.
This export-only rig leaves the original animator controls intact.
"""

from itertools import pairwise

import bpy
import numpy as np
from mathutils import Matrix, Vector

SIDES = 48
TOLERANCE = 0.00083


def loops(obj, graph):
    data = obj.evaluated_get(graph).data
    raw = np.empty(3 * len(data.vertices), np.float32)
    data.vertices.foreach_get("co", raw)
    return raw[3:-3].reshape(-1, SIDES, 3).astype("d")


def unit(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)


def rigid_motion(points):
    # Recover the basis from two perpendicular diameters, including at the caps.
    q = SIDES // 4
    x = unit(points[:, :, 0] - points[:, :, 2 * q])
    z = unit(np.cross(x, points[:, :, q] - points[:, :, 3 * q]))
    axes = np.stack((x, np.cross(z, x), z), axis=-1)
    rotations = np.einsum("tnij,nkj->tnik", axes, axes[0])
    means = points.mean(axis=2)
    translation = means - np.einsum("tnij,nj->tni", rotations, means[0])
    return np.concatenate((rotations, translation[:, :, :, None]), axis=-1)


def simplify(xyz, transforms):
    rest = xyz[0]
    hom = np.concatenate([rest, np.ones((*rest.shape[:-1], 1))], axis=-1)

    def split(a, b):
        if b - a == 1:
            return [a]
        u = (np.arange(a + 1, b) - a) / (b - a)
        approx = (
            transforms[:, a, None] * (1 - u)[None, :, None, None]
            + transforms[:, b, None] * u[None, :, None, None]
        )
        projected = np.einsum("tnij,nvj->tnvi", approx, hom[a + 1 : b])
        error = np.linalg.norm(projected - xyz[:, a + 1 : b], axis=-1).max(axis=(0, 2))
        if np.max(error) < TOLERANCE:
            return [a]
        k = a + 1 + int(np.argmax(error))
        return split(a, k) + split(k, b)

    last = len(rest) - 1
    return split(0, last) + [last]


def bake(scene, src, parts):
    frames = list(range(scene.frame_start, scene.frame_end + 1))
    axes = {"Head": [], "North": [], "South": []}
    bends = {"Arm": [], "Leg": []}
    for ob in parts:
        ob.modifiers.remove(ob.modifiers[-1])
    for frame in frames:
        scene.frame_set(frame)
        graph = bpy.context.evaluated_depsgraph_get()
        pose = src.evaluated_get(graph).pose
        for name, keys in axes.items():
            b = pose.bones[name]
            keys.append(b.matrix @ b.bone.matrix_local.inverted())
        bends["Arm"].append(loops(parts[1], graph))
        bends["Leg"].append(loops(parts[2], graph))
    scene.frame_set(1)
    for ob in parts:
        ob.vertex_groups.clear()
    bindings = {}
    for idx, name in [(0, "Head"), (3, "North"), (4, "South")]:
        v = parts[idx]
        v.vertex_groups.new(name=name).add(list(range(len(v.data.vertices))), 1, "REPLACE")
        bindings[name] = (src.data.bones[name].head_local.copy(), axes[name])
    for idx, part in [(1, "Arm"), (2, "Leg")]:
        ob = parts[idx]
        xyz = np.array(bends[part])
        mats = rigid_motion(xyz)
        knots = simplify(xyz, mats)
        print(part, "baked joints", len(knots))
        groups = {}
        mid = xyz.shape[1] // 2
        for k in knots:
            side = "L" if k > mid else "R"
            name = f"{part}.{abs(k - mid):03d}.{side}" if k != mid else part + ".Center"
            groups[k] = ob.vertex_groups.new(name=name)
            center = Vector(xyz[0, k].mean(axis=0))
            bindings[name] = (center, [Matrix(m).to_4x4() for m in mats[:, k]])
        # The two poles share the transforms of their closest loops.
        groups[knots[0]].add([0], 1, "REPLACE")
        groups[knots[-1]].add([len(ob.data.vertices) - 1], 1, "REPLACE")
        for a, b in pairwise(knots):
            for k in range(a, b + 1):
                inds = list(range(1 + SIDES * k, 1 + SIDES * (k + 1)))
                if k < b:
                    groups[a].add(inds, (b - k) / (b - a), "REPLACE")
                if k > a:
                    groups[b].add(inds, (k - a) / (b - a), "REPLACE")
    arm = bpy.data.armatures.new("Orbit")
    take = bpy.data.objects.new("Orbit • Hello", arm)
    scene.collection.objects.link(take)
    bpy.ops.object.select_all(action="DESELECT")
    take.select_set(True)
    bpy.context.view_layer.objects.active = take
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (center, _) in bindings.items():
        bone = arm.edit_bones.new(name)
        bone.head = center
        bone.tail = center + Vector((0, 0.08, 0))
        bone.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    for name, (center, keys) in bindings.items():
        b = take.pose.bones[name]
        b.rotation_mode = "QUATERNION"
        prev = None
        for f, m in zip(frames, keys, strict=True):
            _, quat, scale = m.decompose()
            if prev is not None:
                quat.make_compatible(prev)
            prev = quat.copy()
            b.location = m @ center - center
            b.rotation_quaternion = quat
            b.scale = scale if name == "Head" else (1, 1, 1)
            b.keyframe_insert(data_path="location", frame=f, group=name)
            b.keyframe_insert(data_path="rotation_quaternion", frame=f, group=name)
            if name == "Head":
                b.keyframe_insert(data_path="scale", frame=f, group=name)
    for ob in parts:
        ob.parent = take
        ob.modifiers[0].object = take
        ob.modifiers[0].use_deform_preserve_volume = False
    take.animation_data.action.name = "Hello"
    scene.frame_set(1)
    return take
