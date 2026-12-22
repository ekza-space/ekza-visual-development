"""Embedded, procedurally lit studio for the logo. No background assets required."""

import math
from math import pi

import bpy
import numpy as np


def packed(name, rgb):
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(name, width=w, height=h, float_buffer=True, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[:, :, :3] = rgb
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    # Half-float EXR keeps the highlight range without storing full-float lighting plates.
    import os

    path = os.path.abspath("work/" + name)
    settings = bpy.context.scene.render.image_settings
    settings.file_format = "OPEN_EXR"
    settings.color_mode = "RGB"
    settings.color_depth = "16"
    settings.exr_codec = "PIZ"
    im.save_render(path)
    bpy.data.images.remove(im)
    im = bpy.data.images.load(path, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    im.pack()
    im.filepath = "//Lights/" + name
    os.unlink(path)
    settings.file_format = "PNG"
    settings.color_mode = "RGBA"
    settings.color_depth = "8"
    return im


def softboxes(w=1536):
    # Spherical coordinates, studio lights arranged around a polished sphere.
    h = w // 2
    u = np.arange(w, dtype="f")[None, :]
    v = np.arange(h, dtype="f")[:, None]
    a = (0.5 - (u + 0.5) / w) * (2 * pi)
    b = ((v + 0.5) / h - 0.5) * pi
    rx, ry, rz = np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)
    f = np.sqrt(np.maximum(0.000001, (1 - ry) * 0.5))
    x = rx / (2 * f)
    z = rz / (2 * f)
    light = np.zeros((h, w, 3), np.float32)

    def add(m, color):
        for i, c in enumerate(color):
            light[:, :, i] += m * c

    def beam(cx, cz, sx, sz, angle=0, p=1):
        co = math.cos(math.radians(angle))
        si = math.sin(math.radians(angle))
        s = ((x - cx) * co + (z - cz) * si) / sx
        t = ((z - cz) * co - (x - cx) * si) / sz
        return np.exp(-np.power(s * s + t * t, p))

    def line(center, sigma):
        return np.exp(-(((f - center) / sigma) ** 2))

    add(1, (0.051, 0.052, 0.108))
    add(beam(0.165, 0.18, 0.82, 0.747), (0.25, 0.293, 0.412))
    add(beam(0.39, 0.45, 0.56, 0.49, -26), (0.29, 0.267, 0.30))
    add(beam(0.53, 0.46, 0.36, 0.275, -35), (0.427, 0.378, 0.45))
    add(beam(0.53, 0.47, 0.17, 0.14, -43, 1.5), (0.88, 0.848, 0.88))
    add(beam(-0.58, 0.51, 0.56, 0.26, 48), (0.235, 0.46, 0.61))
    add(beam(-0.565, 0.502, 0.393, 0.138, 48, 1.4), (0.75, 1.42, 1.81))
    add(beam(-0.580, 0.525, 0.29, 0.047, 48, 2.5), (1.7, 2.0, 2.0))
    add(beam(-0.44, -0.72, 0.42, 0.128, -32), (0.399, 0.49, 0.64))
    add(beam(-0.47, -0.715, 0.20, 0.057, -31, 1.3), (0.72, 0.79, 0.94))
    add(beam(0.56, -0.66, 0.37, 0.16, 37), (0.25, 0.123, 0.32))
    add(beam(0.625, -0.665, 0.24, 0.058, 43, 1.3), (1.6, 0.57, 1.72))
    add(beam(0.91, 0.18, 0.23, 0.055, -77), (0.42, 0.34, 0.56))
    add(beam(0.16, -0.84, 0.53, 0.074, 13), (0.13, 0.12, 0.20))
    # Angular caustic bands and narrow glints from the edge of the large cards.
    add(line(0.363, 0.05), (0.14, 0.17, 0.22))
    add(line(0.156, 0.040), (0.072, 0.083, 0.15))
    add(line(0.30, 0.017), (0.059, 0.068, 0.093))
    add(beam(-0.13, 0.70, 0.97, 0.074, 11), (0.12, 0.129, 0.18))
    add(beam(0.595, 0.457, 0.615, 0.108, -43), (0.14, 0.15, 0.20))
    add(beam(-0.50, -0.417, 0.50, 0.286, -39), (0.088, 0.101, 0.138))
    add(beam(-0.22, -0.654, 0.547, 0.064, 23), (0.076, 0.085, 0.14))
    add(beam(0.73, -0.39, 0.303, 0.162, 34), (0.192, 0.16, 0.24))
    add(line(0.254, 0.14), (0.025, 0.023, 0.035))
    add(line(0.094, 0.096), (0.905, 1.08, 1.25))
    add(line(0.386, 0.012), (0.33, 0.31, 0.435))
    add(line(0.34, 0.106) * beam(-0.67, 0.60, 0.92, 0.32, 48), (0.29, 0.51, 0.64))
    add(line(0.30, 0.094) * beam(0.685, 0.65, 0.72, 0.30, -45), (0.32, 0.33, 0.48))
    add(line(0.30, 0.091) * beam(0.65, -0.67, 0.57, 0.28, 43), (0.42, 0.16, 0.49))
    # A soft boundary between two reflected flags, crossing the domes.
    add(
        (0.5 + 0.5 * np.tanh(110 * (z + 0.38 + 0.38 * x - 0.57 * x * x)))
        * beam(0.44, -0.23, 0.68, 0.55),
        (0.095, 0.095, 0.12),
    )
    # Each accent is masked separately in the material by world-space position.
    accent = np.zeros_like(light)
    base = light
    light = accent
    add(beam(-0.785, 0.565, 0.74, 0.225, 51), (0.02, 0.98, 1.84))
    add(beam(-0.671, 0.675, 0.55, 0.096, 45), (0.055, 5.45, 7.91))
    add(beam(-0.885, 0.24, 0.40, 0.23, 70), (0.02, 0.37, 0.83))
    light[:, :, 0] = 0
    add(beam(0.734, -0.55, 0.76, 0.235, 54), (0.88, 0.022, 1.06))
    add(beam(0.708, -0.625, 0.58, 0.088, 51), (2.06, 0.195, 3.19))
    add(beam(0.826, -0.12, 0.43, 0.19, 73), (0.48, 0.054, 0.7))
    # Narrow strip boxes wrap around the lower limbs.
    strip = light = np.zeros_like(base)
    add(beam(0.158, -0.355, 0.205, 0.231, -22), (0.55, 0.551, 0.593))
    add(beam(-0.389, -0.283, 0.232, 0.316, -17), (0.33, 0.367, 0.435))
    add(beam(-0.31, -0.337, 0.052, 0.237, -6), (0.193, 0.184, 0.231))
    add(beam(0.697, -0.474, 0.102, 0.228, -49), (0.391, 0.38, 0.44))
    add(beam(0.218, 0.756, 0.315, 0.089, -13), (0.38, 0.36, 0.45))
    add(beam(-0.856, 0.277, 0.276, 0.052, 70), (0.56, 0.64, 0.71))
    add(beam(-0.26, -0.78, 0.32, 0.076, 11), (0.37, 0.421, 0.548))
    add(beam(0.753, 0.19, 0.087, 0.46, -19), (0.23, 0.215, 0.28))
    return (
        packed("Studio • Silk.exr", base),
        packed("Studio • Prisms.exr", accent),
        packed("Studio • Strips.exr", strip),
    )


def backdrop(n=1536):
    # Film coordinates. Soft pools of colour with three pin lights.
    u = (np.arange(n, dtype="f")[None, :] + 0.5) / n * 1254
    v = 1254 - u.T
    bg = np.zeros((n, n, 3), np.float32)

    def add(m, col):
        for i, c in enumerate(col):
            bg[:, :, i] += c * m

    def wash(x, y, a, b, angle=0):
        co = math.cos(math.radians(angle))
        si = math.sin(math.radians(angle))
        return np.exp(
            -((((u - x) * co + (v - y) * si) / a) ** 2) - (((v - y) * co - (u - x) * si) / b) ** 2
        )

    add(1, (0.00020, 0.00023, 0.004))
    add(wash(351, 414, 385, 520, -35), (0.0001, 0.0032, 0.011))
    add(wash(281, 217, 348, 130, -37), (0.00095, 0.013, 0.068))
    add(wash(369, 183, 153, 59, -36), (0.001, 0.18, 0.335))
    add(wash(940, 722, 333, 470, 20), (0.005, 0.001, 0.023))
    add(wash(855, 1023, 275, 115, -28), (0.038, 0.0025, 0.100))
    add(wash(938, 535, 285, 55, -40), (0.0066, 0.001, 0.029))
    add(wash(1030, 269, 343, 133, 44), (0.0036, 0.0039, 0.027))
    add(wash(260, 1050, 447, 134, 37), (0.0011, 0.0042, 0.031))
    add(wash(245, 1016, 307, 41, 39), (0.00055, 0.012, 0.088))
    for x, y, tint in [
        (154, 139, (0.37, 0.76, 1)),
        (1097, 246, (0.46, 0.6, 1)),
        (1078, 1058, (0.59, 0.49, 1)),
    ]:
        add(wash(x, y, 15, 15) * 0.021 + wash(x, y, 5, 5) * 0.19, tint)
        add(
            (wash(x, y, 1.4, 1.4) * 1.93 + wash(x, y, 0.45, 5.5) * 0.69 + wash(x, y, 5.5, 0.45) * 0.69),
            tint,
        )
    return packed("Stage • Twilight.exr", bg)


class Graph:
    def __init__(self, tree):
        self.t = tree
        tree.nodes.clear()

    def node(self, kind, x, y, title="", **kw):
        n = self.t.nodes.new(kind)
        n.location = (x, y)
        n.label = title
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def to(self, value, target, key):
        if isinstance(value, bpy.types.NodeSocket):
            self.t.links.new(value, target.inputs[key])
        else:
            target.inputs[key].default_value = value

    def mix(self, op, x, y, a, b, fac=1, title=""):
        n = self.node("ShaderNodeMixRGB", x, y, title, blend_type=op)
        self.to(fac, n, 0)
        self.to(a, n, 1)
        self.to(b, n, 2)
        return n.outputs[0]

    def env(self, img, x, y, vec=None):
        n = self.node("ShaderNodeTexEnvironment", x, y, img.name, image=img, interpolation="Linear")
        if vec is not None:
            self.to(vec, n, "Vector")
        return n.outputs[0]


def studio(scene):
    base, accent, strip = softboxes()
    wo = bpy.data.worlds.new("01   /   Studio + sky")
    wo.use_nodes = True
    scene.world = wo
    g = Graph(wo.node_tree)
    env = g.env(base, -770, 320)
    bg = g.node("ShaderNodeBackground", -360, 320, "Ambient reflections")
    g.to(env, bg, "Color")
    g.to(0.63, bg, 1)
    uv = g.node("ShaderNodeTexCoord", -960, -100)
    stars = g.node("ShaderNodeTexImage", -700, -75, "Camera only", image=backdrop(), extension="EXTEND")
    g.to(uv.outputs["Window"], stars, "Vector")
    sky = g.node("ShaderNodeBackground", -360, -75, "Night")
    g.to(stars.outputs[0], sky, 0)
    path = g.node("ShaderNodeLightPath", -365, 653)
    mix = g.node("ShaderNodeMixShader", -100, 315)
    g.to(path.outputs["Is Camera Ray"], mix, 0)
    g.to(bg.outputs[0], mix, 1)
    g.to(sky.outputs[0], mix, 2)
    out = g.node("ShaderNodeOutputWorld", 130, 315)
    g.to(mix.outputs[0], out, 0)
    mat = bpy.data.materials.new("Pearl   /   Dichroic silver")
    mat.diffuse_color = (0.47, 0.64, 0.92, 1)
    mat.roughness = 0.2
    mat.metallic = 0.65
    mat.use_nodes = True
    g = Graph(mat.node_tree)
    geom = g.node("ShaderNodeNewGeometry", -1460, 115)
    refl = g.node("ShaderNodeVectorMath", -1210, 560, "Incoming light", operation="SCALE")
    g.to(geom.outputs["Incoming"], refl, 0)
    g.to(-1.0, refl, "Scale")
    mirror = g.node("ShaderNodeVectorMath", -1000, 420, "Mirror", operation="REFLECT")
    g.to(refl.outputs[0], mirror, 0)
    g.to(geom.outputs["Normal"], mirror, 1)
    offset = g.node("ShaderNodeVectorMath", -740, 420, "Light box distance", operation="MULTIPLY_ADD")
    g.to(geom.outputs["Position"], offset, 0)
    g.to((0.037, 0.005, 0.037), offset, 1)
    g.to(mirror.outputs[0], offset, 2)
    vc = offset.outputs[0]
    key = g.env(base, -490, 530, vc)
    prism = g.env(accent, -490, 240, vc)
    dot = g.node(
        "ShaderNodeVectorMath", -1180, -130, "Diagonal • cyan to orchid", operation="DOT_PRODUCT"
    )
    g.to(geom.outputs["Position"], dot, 0)
    g.to((0.125, 0, -0.065), dot, 1)
    ramp = g.node("ShaderNodeValToRGB", -740, -105, "Titanium")
    adj = g.node("ShaderNodeMath", -960, -140, operation="ADD")
    g.to(dot.outputs[1], adj, 0)
    g.to(0.5, adj, 1)
    g.to(adj.outputs[0], ramp, 0)
    rr = ramp.color_ramp
    rr.elements[0].color = (0.558, 0.84, 1.14, 1)
    rr.elements[1].color = (1.09, 0.68, 1.15, 1)
    rr.elements.new(0.51).color = (0.91, 0.95, 1.08, 1)
    paint = g.mix("MULTIPLY", -120, 540, key, ramp.outputs[0], 1, "Pearlescent base")
    gate = g.node("ShaderNodeVectorMath", -740, -490, "Side of dome", operation="DOT_PRODUCT")
    g.to(geom.outputs["Normal"], gate, 0)
    g.to((-0.8, 0, 0.6), gate, 1)
    gate2 = g.node("ShaderNodeMath", -480, -490, operation="MULTIPLY")
    g.to(dot.outputs[1], gate2, 0)
    g.to(gate.outputs[1], gate2, 1)
    scale = g.node("ShaderNodeMath", -255, -330, operation="MULTIPLY_ADD", use_clamp=True)
    g.to(gate2.outputs[0], scale, 0)
    g.to(-2.0, scale, 1)
    g.to(0.11, scale, 2)
    light = g.mix("ADD", 140, 470, paint, prism, scale.outputs[0], "Rim level")
    parallax = g.node("ShaderNodeVectorMath", -750, 814, "Softbox distance", operation="MULTIPLY_ADD")
    g.to(geom.outputs["Position"], parallax, 0)
    g.to((-0.271, 0.03, 0.318), parallax, 1)
    g.to(mirror.outputs[0], parallax, 2)
    box = g.env(strip, -490, 830, parallax.outputs[0])
    height = g.node("ShaderNodeSeparateXYZ", -1030, 1090, "Position")
    g.to(geom.outputs["Position"], height, 0)
    fade = g.node(
        "ShaderNodeMath", -450, 1040, "Strip strength", operation="MULTIPLY_ADD", use_clamp=True
    )
    g.to(height.outputs[2], fade, 0)
    g.to(-0.31, fade, 1)
    g.to(0.27, fade, 2)
    final = g.mix("ADD", 140, 765, light, box, fade.outputs[0], "Softbox")
    emit = g.node("ShaderNodeEmission", 385, 470, "Silk reflection")
    profile = g.node("ShaderNodeLayerWeight", -95, 1110, "Profile")
    rim = g.node("ShaderNodeValToRGB", 220, 1110, "Edge polish")
    g.to(profile.outputs["Facing"], rim, 0)

    def band(ramp, u, v):
        e = ramp.elements.new(u)
        e.color = (v, v, v, 1)

    rr = rim.color_ramp
    rr.elements[0].color = (1.0, 1.0, 1.0, 1)
    rr.elements[1].color = (2.0, 2.0, 2.0, 1)
    for u, v in [(0.28, 0.945), (0.56, 0.823), (0.65, 0.68), (0.715, 0.97), (0.81, 0.51), (0.929, 1.23)]:
        band(rr, u, v)
    sheen = g.mix("MULTIPLY", 443, 794, final, rim.outputs[0], 1, "Grazing reflections")
    g.to(sheen, emit, 0)
    pbr = g.node("ShaderNodeBsdfPrincipled", 345, 155, "Local reflections")
    g.to((0.54, 0.638, 0.90, 1), pbr, "Base Color")
    g.to(0.8, pbr, "Metallic")
    g.to(0.175, pbr, "Roughness")
    g.to(0.36, pbr, "Coat Weight")
    m = g.node("ShaderNodeMixShader", 642, 478, "Physical reflection amount")
    g.to(0.095, m, 0)
    g.to(emit.outputs[0], m, 1)
    g.to(pbr.outputs[0], m, 2)
    out = g.node("ShaderNodeOutputMaterial", 877, 480)
    g.to(m.outputs[0], out, 0)
    halo = mat.copy()
    halo.name = "Halo   /   Anodized silver"

    def part(name):
        return next(n for n in halo.node_tree.nodes if n.label == name)

    part("Light box distance").inputs[1].default_value = (0.058, 0.012, 0.061)
    part("Softbox distance").inputs[1].default_value = (0.084, 0.046, 0.083)
    part("Strip strength").inputs[1].default_value = -0.044
    part("Strip strength").inputs[2].default_value = 0.27
    part("Silk reflection").inputs[1].default_value = 0.95
    part("Diagonal • cyan to orchid").inputs[1].default_value = (0.12, 0, -0.086)
    for e, k in zip(
        part("Edge polish").color_ramp.elements, [0.56, 0.915, 1.00, 0.62, 1.16, 0.65, 1.36, 1.85]
    ):
        e.color = (k, k, k, 1)
    # Extra angled strip lights along the rim. Reflections follow the tube through a turn.
    g.t = halo.node_tree
    geom = next(n for n in g.t.nodes if n.type == "NEW_GEOMETRY")
    shine = g.node("ShaderNodeVectorMath", -754, 1370, "Overhead panel", operation="DOT_PRODUCT")
    g.to(geom.outputs["Normal"], shine, 0)
    g.to((-0.10, -0.78, 0.62), shine, 1)
    card = g.node("ShaderNodeValToRGB", -400, 1490, "Ribbon card")
    g.to(shine.outputs[1], card, 0)
    cr = card.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].color = (0, 0, 0, 1)
    cr.elements[1].color = (0.28, 0.32, 0.56, 1)
    for u, v in [(0.721, 0), (0.867, 0.17), (0.93, 0.42), (0.966, 0.92), (0.983, 0.51)]:
        e = cr.elements.new(u)
        e.color = (v * 0.67, v * 0.88, v * 1.23, 1)
    light = part("Silk reflection")
    addition = g.mix(
        "ADD", 715, 987, light.inputs[0].links[0].from_socket, card.outputs[0], 0.81, "Silver lining"
    )
    g.to(addition, light, 0)
    return mat, halo


def glow(scene):
    tree = bpy.data.node_groups.new("Finish   /   Halation", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    g = Graph(tree)
    start = g.node("CompositorNodeRLayers", -510, 220)
    last = start.outputs[0]
    for i, (size, power, threshold) in enumerate([(0.43, 0.67, 0.948), (0.755, 0.52, 0.959)]):
        n = g.node("CompositorNodeGlare", -205 + i * 260, 220, "Pearl" if i == 0 else "Atmosphere")
        g.to(last, n, 0)
        g.to("Fog Glow", n, "Type")
        g.to("High", n, "Quality")
        g.to(size, n, "Size")
        g.to(power, n, "Strength")
        g.to(threshold, n, "Threshold")
        g.to(1.48, n, "Saturation")
        last = n.outputs[0]
    end = g.node("NodeGroupOutput", 335, 220)
    g.to(last, end, 0)
