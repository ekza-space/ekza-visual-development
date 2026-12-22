"""Reopen the deliverable, exercise its controls, and check the portable take against it."""

import json
import struct
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree

root = Path(bpy.data.filepath).parent
assert len(bpy.data.scenes) == 2
assert bpy.context.mode == "POSE"
assert len(bpy.data.images) == 4 and all(i.packed_file and i.size[0] for i in bpy.data.images)
rig = bpy.context.object
assert rig.animation_data is None
assert all(c.is_valid for p in rig.pose.bones for c in p.constraints)
ctrl = [p for p in rig.pose.bones if p.custom_shape]
assert len(ctrl) == 16
assert all(not p.hide and any(c.is_visible for c in p.bone.collections) for p in ctrl)
assert all(c.is_visible == (i < 4) for i, c in enumerate(rig.data.collections))
sc = bpy.context.scene
pieces = sorted((o for o in sc.objects if o.type == "MESH" and o.parent == rig), key=lambda ob: ob.name)
assert len(pieces) == 5
assert all(o.modifiers[0].object == rig for o in pieces)


def points(ob, eval=True):
    mesh = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if eval else ob.data
    pts = np.empty(3 * len(mesh.vertices), np.float32)
    mesh.vertices.foreach_get("co", pts)
    return pts.reshape(-1, 3)[:, [0, 2, 1]] * np.array([1, 1, -1])


base = [points(o) for o in pieces]
for p in ctrl:
    p.location = Vector((0.23, 0.1, 0.16))
    bpy.context.view_layer.update()
    motion = [np.linalg.norm(points(o) - v, axis=1).max() for o, v in zip(pieces, base)]
    print("Pose", p.name, np.round(motion, 3))
    assert max(motion) > 0.09
    if p.name in ("Head", "North", "South", "Character", "Body", "Master") or "." in p.name:
        idx = {
            "Head": [0],
            "North": [3],
            "South": [4],
            "Character": [0, 1, 2],
            "Body": [0, 1, 2],
            "Master": [0, 1, 2, 3, 4],
        }.get(p.name, [1] if p.name.startswith(("Hand", "Elbow")) else [2])
        assert np.where(np.array(motion) > 0.001)[0].tolist() == idx
    p.location = Vector()
    bpy.context.view_layer.update()

# Validate all accessors, numerical values, joint references and sampled motion.
with open(root / "Orbit.glb", "rb") as f:
    magic, version, size, n, kind = struct.unpack("<4sIII4s", f.read(20))
    assert (magic, version, kind) == (b"glTF", 2, b"JSON")
    doc = json.loads(f.read(n))
    chunk_len, kind = struct.unpack("<I4s", f.read(8))
    buf = f.read()
    assert len(buf) == chunk_len and size == f.tell()
assert len(doc["meshes"]) == 5 and len(doc["skins"]) == len(doc["animations"]) == 1


def acc(i):
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    tp = {5126: "<f4", 5121: "u1", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
    w = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    count = a["count"]
    arr = np.frombuffer(
        buf, dtype=tp, count=count * w, offset=a.get("byteOffset", 0) + v.get("byteOffset", 0)
    ).reshape(count, w)
    return arr


for i in range(len(doc["accessors"])):
    assert np.isfinite(acc(i)).all()
skin = doc["skins"][0]
joints = skin["joints"]
bind = acc(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
assert 5 < len(joints) <= 255
print("Joints", len(joints))
s = next(s for s in bpy.data.scenes if s.name.startswith("02"))
bpy.context.window.scene = s
pieces = sorted(
    (o for o in s.objects if o.type == "MESH" and o.parent and o.parent.type == "ARMATURE"),
    key=lambda ob: ob.name,
)
ref = []
for ob, mesh in zip(pieces, doc["meshes"]):
    ob.modifiers[-1].show_viewport = False
    assert ob.modifiers[0].use_deform_preserve_volume
    pr = mesh["primitives"][0]
    attrs = {k: acc(i) for k, i in pr["attributes"].items()}
    v = attrs["POSITION"]
    assert np.max(acc(pr["indices"])) < len(v)
    assert np.allclose(np.linalg.norm(attrs["NORMAL"], axis=1), 1, atol=0.0001)
    assert len({len(a) for a in attrs.values()}) == 1
    assert np.allclose(attrs["WEIGHTS_0"].sum(axis=1), 1, atol=0.0001)
    assert attrs["JOINTS_0"].max() < len(joints)
    assert np.ptp(attrs["COLOR_0"][:, 0]) > 0
    pts = points(ob, False)
    tr = KDTree(len(pts))
    for k, q in enumerate(pts):
        tr.insert(q, k)
    tr.balance()
    order = np.array([tr.find(q)[1] for q in v])
    assert np.abs(v - pts[order]).max() < 1.0e-5
    ref.append((np.c_[v, np.ones(len(v))], attrs["WEIGHTS_0"], attrs["JOINTS_0"], order))

action = doc["animations"][0]
for frame in range(1, 97):
    s.frame_set(frame)
    nod = [o.copy() for o in doc["nodes"]]
    for ch in action["channels"]:
        target = ch["target"]
        sam = action["samplers"][ch["sampler"]]
        time = acc(sam["input"]).ravel()
        idx = np.argmin(np.abs(time - (frame - 1) / 30))
        nod[target["node"]][target["path"]] = acc(sam["output"])[idx]
    world = {}

    def recurse(i, parent, nod=nod, world=world):
        node = nod[i]
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        t = Vector(node.get("translation", [0, 0, 0]))
        r = Quaternion((w, x, y, z))
        scale = Vector(node.get("scale", [1, 1, 1]))
        world[i] = parent @ Matrix.LocRotScale(t, r, scale)
        for j in node.get("children", []):
            recurse(j, world[i])

    for i in doc["scenes"][0]["nodes"]:
        recurse(i, Matrix.Identity(4))
    poses = np.array([np.array(world[i]) for i in joints])
    skin_matrices = np.einsum("nij,njk->nik", poses, bind)
    worst = 0
    for (pos, w, j, order), ob in zip(ref, pieces):
        m = np.einsum("nw,nwij->nij", w, skin_matrices[j])
        xyz = np.einsum("nij,nj->ni", m, pos)[:, :3]
        error = np.linalg.norm(xyz - points(ob)[order], axis=1).max()
        worst = max(worst, error)
    print("GLB", frame, "max vertex error in design pixels", round(worst * 100, 5))
    assert worst < 0.001
print("Both scenes and GLB passed.")
