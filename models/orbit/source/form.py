"""Cross sections in the 1254 unit design grid. Front is -Y."""

from math import cos, pi, sin

import bmesh
import bpy
from mathutils import Vector

S = 0.01


def xyz(u, v, d=0):
    return Vector(((u - 627) * S, d * S, (627 - v) * S))


def bez(a, b, c, d, t):
    x = 1 - t
    return a * (x * x * x) + b * (3 * x * x * t) + c * (3 * x * t * t) + d * (t * t * t)


def curve(pts, t):
    return bez(*[Vector(p) for p in pts], t)


def cuts(n):
    return [j / n for j in range(n + 1)]


def center(side, part, t):
    a, b = profile(side, part, t)
    return (a + b) * 0.5


def profile(side, part, t):
    # Paired outlines share a parameter so the quad strips follow the turning silhouette.
    if part == "Arm":
        if side < 0:
            a = [(623, 466.5), (449, 466.5), (311, 581), (299.6, 745.5)]
            b = [(623, 595.0), (515, 595.0), (443, 663.8), (431.2, 763.6)]
        else:
            a = [(623, 466.5), (794, 466.5), (925.3, 591.8), (935.8, 746.8)]
            b = [(623, 595.0), (727.4, 595.0), (794, 668.8), (807.7, 764.4)]
        return curve(a, t), curve(b, t)
    if t < 0.45:
        s = t / 0.45
        a = curve(
            [
                (621, 623.1),
                (621 + side * 87, 623.1),
                (621 + side * 153.4, 686),
                (621 + side * 153.4, 769),
            ],
            s,
        )
        b = curve(
            [
                (621, 743.6),
                (621 + side * 13.8, 743.6),
                (621 + side * 22.7, 754),
                (621 + side * 22.7, 769),
            ],
            s,
        )
    else:
        s = (t - 0.45) / 0.55
        a = Vector((621 + side * 153.4, 769 + 170 * s))
        b = Vector((621 + side * 22.7, 769 + 170 * s))
    return a, b


def orbit_profile(side, top, t):
    if top:
        a = ((618, 89.6), (326, 89.6), (87.7, 327.0), (87.7, 616.8))
        b = ((618, 138.2), (352, 138.2), (120, 362), (120, 678))
        c = (a[3], (87.7, 702.0), (113.8, 786.7), (147, 849))
        d = (b[3], (120, 742), (129.3, 795.7), c[3])
        split = 0.76
    else:
        a = ((618, 1139.8), (369, 1139.8), (139.5, 942), (139.5, 718))
        b = ((618, 1089.4), (395, 1089.4), (154.3, 886.5), (154.3, 649.3))
        c = (a[3], (139.5, 687), (145.7, 651.7), (155.5, 626.4))
        d = (b[3], (154.3, 641.3), (154.8, 634.1), c[3])
        split = 0.885
    if t < split:
        outer, inner = curve(a, t / split), curve(b, t / split)
    else:
        s = (t - split) / (1 - split)
        outer, inner = curve(c, s), curve(d, s)
    if side > 0:
        outer.x = 1236 - outer.x
        inner.x = 1236 - inner.x
    return outer, inner


def shell(name, rows, ns, col, mat, rig, sub=1):
    """Closed quad loft with triangle fans at the two poles. Store longitudinal skin weights."""
    verts = []
    faces = []
    weights = []
    prev = None
    for origin, ax, depth, groups in rows:
        r = len(verts)
        if ax.length < 0.00001:
            verts.append(tuple(origin))
        else:
            for k in range(ns):
                a = k * 2 * pi / ns
                v = origin + ax * cos(a)
                v.y += depth * sin(a)
                verts.append(tuple(v))
        weights.extend([groups] * (len(verts) - r))
        if prev is not None:
            for k in range(ns):
                adjacent = (k + 1) % ns
                if r - prev == 1:
                    faces.append((prev, r + k, r + adjacent))
                elif len(verts) - r == 1:
                    faces.append((prev + k, r, prev + adjacent))
                else:
                    faces.append((prev + k, r + k, r + adjacent, prev + adjacent))
        prev = r
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    me.materials.append(mat)
    if rig:
        obj.parent = rig
        groups = {}
        for j, ww in enumerate(weights):
            for bone, w in ww.items():
                if w < 1e-6:
                    continue
                if bone not in groups:
                    groups[bone] = obj.vertex_groups.new(name=bone)
                groups[bone].add([j], w, "REPLACE")
        mod = obj.modifiers.new("01   •   Skin", "ARMATURE")
        mod.object = rig
        mod.use_deform_preserve_volume = True
    if sub:
        mod = obj.modifiers.new("02   •   Finish", "SUBSURF")
        mod.levels = 1
        mod.render_levels = sub
    obj.hide_select = True
    return obj


def make_logo(col, orb, mat, rig=None, skin=None):
    pieces = []
    rows = []
    for t in cuts(48):
        a = t * pi
        rows.append(
            (
                xyz(624.8, 334.7 - 115.1 * cos(a), -5),
                Vector((1.178 * sin(a), 0, 0)),
                1.143 * sin(a),
                {"Head": 1},
            )
        )
    pieces.append(shell("01   /   Pearl", rows, 80, col, mat, rig))
    for name, part in [("02   /   Arms", "Arm"), ("03   /   Legs", "Leg")]:
        rows = []
        for side in [-1, 1]:
            branch = []
            ts = (
                cuts(64)
                if part == "Arm"
                else [x * 0.45 for x in cuts(40)] + [0.45 + 0.55 * x for x in cuts(32)[1:]]
            )
            for t in ts:
                a, b = profile(side, part, t)
                p = (a + b) * 0.5
                ax = xyz(*a) - xyz(*p)
                h = ax.length
                ww = skin(part, side, t) if skin else {}
                branch.append((xyz(*p), ax, h * 0.975, ww))
            # Caps turn slightly towards vertical, smoothly closing with a round pole.
            tangent = Vector((ax.z * side, 0, -ax.x * side)).normalized()
            for k in range(1, 17):
                a = (pi * 0.5) * k / 16
                delta = tangent * (h * 1.018 * sin(a))
                cap = skin(part, side, 1 + a * 0.16) if skin else {}
                branch.append((xyz(*p) + delta, ax * cos(a), h * 0.975 * cos(a), cap))
            rows += branch[::-1] if side < 0 else branch[1:]
        pieces.append(shell(name, rows, 48, col, mat, rig))
    for top, name, bone in [(True, "04   /   North", "North"), (False, "05   /   South", "South")]:
        rows = []
        for side in [-1, 1]:
            branch = []
            for t in cuts(148 if top else 128):
                a, b = orbit_profile(side, top, t)
                p = (a + b) * 0.5
                # The distance measured along the normal gives the true local thickness.
                e, f = orbit_profile(side, top, min(1, t + 0.0008))
                g, h = orbit_profile(side, top, max(0, t - 0.0008))
                tan = (e + f - g - h).normalized()
                rad = abs((a - b).cross(tan)) * 0.5
                center_y = 8 + 10 * t * t if top else -6 - 12 * t * t
                branch.append((xyz(*p, center_y), xyz(*a) - xyz(*p), rad * 0.011, {bone: 1}))
            rows += branch[::-1] if side < 0 else branch[1:]
        pieces.append(shell(name, rows, 36, orb, mat, rig))
    return pieces
