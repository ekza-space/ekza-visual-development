"""Geometry and pose QA. Run on the take, without re-saving it."""

from collections import defaultdict
from itertools import combinations

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def check(scene, rig, pieces):
    scene.frame_set(1)
    if rig.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    assert len(pieces) == 5
    print(
        "Rig:", len(rig.pose.bones), "Controls:", sum(b.custom_shape is not None for b in rig.pose.bones)
    )
    assert all(c.is_valid for p in rig.pose.bones for c in p.constraints)
    for ob in pieces:
        mesh = ob.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        print(
            ob.name,
            len(mesh.vertices),
            len(mesh.polygons),
            "vol",
            bm.calc_volume(signed=True),
            "edge min",
            min(e.calc_length() for e in bm.edges),
        )
        assert bm.calc_volume(signed=True) > 0.01
        assert not any(not e.is_manifold for e in bm.edges)
        assert min(f.calc_area() for f in bm.faces) > 1e-11
        assert max(abs(sum(w.weight for w in v.groups) - 1) for v in mesh.vertices) < 1e-5
        assert max(len(v.groups) for v in mesh.vertices) <= 4
        assert all(a.name in rig.data.bones for a in ob.vertex_groups)
        bm.free()
        for m in ob.modifiers:
            if m.type == "SUBSURF":
                m.show_viewport = False
    first = []
    collisions = defaultdict(list)
    flat = defaultdict(list)
    gaps = defaultdict(list)
    for frame in range(1, scene.frame_end + 1):
        scene.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        bvh = []
        kd = []
        pts = []
        for k, ob in enumerate(pieces):
            o = ob.evaluated_get(dg)
            mesh = o.data
            v = np.empty(len(mesh.vertices) * 3, dtype="f")
            mesh.vertices.foreach_get("co", v)
            v = v.reshape((-1, 3))
            assert np.isfinite(v).all()
            assert np.abs(v[:, [0, 2]]).max() < 6.27
            if frame == 1:
                first.append(v)
            if frame == scene.frame_end:
                print("LOOP", ob.name, np.abs(first[k] - v).max())
                assert np.abs(first[k] - v).max() < 0.0002
            tree = BVHTree.FromObject(ob, dg)
            bvh.append(tree)
            if (k in (1, 2)) or frame == 1:
                hits = tree.overlap(tree)
                for a, b in hits:
                    if a >= b:
                        continue
                    va, vb = mesh.polygons[a].vertices, mesh.polygons[b].vertices
                    if set(va).isdisjoint(vb):
                        collisions[k, k].append((frame, a, b))
                        break
            # Camera-plane clearances sampled from the skin vertices, in design pixels.
            vv = [(x, 0, z) for x, y, z in v]
            tr = KDTree(len(vv))
            for j, q in enumerate(vv):
                tr.insert(q, j)
            tr.balance()
            kd.append(tr)
            pts.append(vv)
        for i, j in combinations(range(len(bvh)), 2):
            if bvh[i].overlap(bvh[j]):
                collisions[i, j].append(frame)
            if (i, j) in [(0, 2), (2, 3), (2, 4)] and frame % 4:
                continue
            gap = min(kd[j].find(q)[2] for q in pts[i][::5]) * 100
            gaps[i, j].append((round(gap, 1), frame))
            if gap < 3:
                flat[i, j].append(frame)
    print("3D intersections:", dict(collisions))
    print("Projected contacts:", dict(flat))
    print("Minimum projected distances:", [(pair, min(arr)) for pair, arr in gaps.items()])
    assert not collisions
    print("QA OK")


if __name__ == "__main__":
    s = next(s for s in bpy.data.scenes if s.name.startswith("02"))
    bpy.context.window.scene = s
    rig = next(o for o in s.objects if o.type == "ARMATURE")
    check(
        s,
        rig,
        sorted([o for o in s.objects if o.type == "MESH" and o.parent == rig], key=lambda o: o.name),
    )
