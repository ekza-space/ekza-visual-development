import os
from pathlib import Path

import bpy
from puppet import create_rig

TITLE = "Orbit-Rig"


def desk(rig):
    # Easy to pose straight away, with the animation controls in front of the mesh.
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.select_all(action="DESELECT")
    for area in bpy.context.screen.areas:
        space = area.spaces.active
        if area.type == "VIEW_3D":
            sh = space.shading
            sh.type = "SOLID"
            sh.light = "MATCAP"
            sh.studio_light = "pearl.exr"
            sh.color_type = "MATERIAL"
            sh.show_object_outline = False
            sh.background_type = "VIEWPORT"
            sh.background_color = (0.012, 0.017, 0.051)
            ov = space.overlay
            for key in [
                "show_floor",
                "show_ortho_grid",
                "show_cursor",
                "show_axis_x",
                "show_axis_y",
                "show_axis_z",
                "show_object_origins",
                "show_relationship_lines",
                "show_extras",
                "show_outline_selected",
                "show_fade_inactive",
            ]:
                setattr(ov, key, False)
            ov.show_bones = True
            ov.show_overlays = True
            space.region_3d.view_distance = 12.1
            space.region_3d.view_perspective = "CAMERA"
            space.region_3d.view_camera_zoom = 0.0
            space.lock_camera = False
            space.show_region_ui = False
        elif area.type == "OUTLINER":
            space.show_restrict_column_select = True
        elif area.type == "PROPERTIES":
            space.context = "DATA"
    bpy.context.view_layer.update()


def master(motion, rig, pieces, stage, widgets, configure, collection, cam):
    motion.name = "02   /   Hello"
    motion.render.filepath = "//Renders/Hello-"
    motion.frame_set(1)
    motion.sync_mode = "FRAME_DROP"
    for n in motion.compositing_node_group.nodes:
        if n.type == "R_LAYERS":
            n.scene = motion
    text = bpy.data.texts.new("START HERE  •  Как анимировать")
    text.write(Path("Guide.md").read_text(encoding="utf8"))
    # Independent pose, shared topology and surfacing.
    scene = bpy.data.scenes.new("01   /   Rig")
    configure(scene)
    scene.name = "01   /   Rig"
    scene.world = motion.world
    scene.frame_end = 120
    scene.compositing_node_group = motion.compositing_node_group.copy()
    for n in scene.compositing_node_group.nodes:
        if n.type == "R_LAYERS":
            n.scene = scene
    bpy.context.window.scene = scene
    main = collection("01   /   LOGO", scene.collection)
    char = collection("Character", main)
    orb = collection("Orbits", main)
    cam(scene, collection("02   /   CAMERA", scene.collection))
    scene.collection.children.link(widgets)
    blank = create_rig(main, widgets)
    blank.name = "RIG   /   Orbit"
    rig.name = "DEMO   /   Orbit"
    for k, src in enumerate(pieces):
        ob = src.copy()
        ob.parent = blank
        ob.modifiers[0].object = blank
        ob.name = src.name.replace("   /   ", "  •  ")
        (char if k < 3 else orb).objects.link(ob)
    scene.frame_set(1)
    desk(blank)
    for a in bpy.context.screen.areas:
        if a.type == "VIEW_3D":
            a.spaces.active.camera = scene.camera
    # Verify that the file carries its own light maps.
    assert all(i.packed_file for i in bpy.data.images)
    print([(i.name, i.size[:], bool(i.packed_file)) for i in bpy.data.images])
    bpy.ops.wm.save_as_mainfile(
        filepath=os.path.abspath(TITLE + ".blend"), compress=True, relative_remap=False
    )
    print("Saved two scenes. Active:", bpy.context.scene.name, "mode:", bpy.context.mode)


def portable(s, rig, parts):
    from bake import bake

    rig = bake(s, rig, parts)
    s.frame_set(1)
    # A simple PBR fallback for glTF. Only geometry, the deform skeleton and the take travel.
    pbr = bpy.data.materials.new("Iridescent silver")
    pbr.use_nodes = True
    n = next(n for n in pbr.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    n.inputs["Metallic"].default_value = 0.53
    n.inputs["Roughness"].default_value = 0.24
    n.inputs["Coat Weight"].default_value = 0.34
    n.inputs["Coat Roughness"].default_value = 0.145
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    for ob in parts:
        ob.hide_select = False
        ob.select_set(True)
        ob.data.materials[0] = pbr
        attrib = ob.data.color_attributes.new(name="Pearlescence", type="BYTE_COLOR", domain="POINT")
        for i, v in enumerate(ob.data.vertices):
            x, _, z = v.co
            t = max(-1.0, min(1.0, (x - z * 0.48) * 0.27))
            ice = max(0, -t)
            violet = max(0, t)
            col = (0.625 - 0.38 * ice + 0.154 * violet, 0.695 + 0.168 * ice - 0.298 * violet, 0.97, 1.0)
            attrib.data[i].color = col
        ob.data.color_attributes.active_color = attrib
    bpy.context.view_layer.objects.active = rig
    bpy.context.view_layer.update()
    result = bpy.ops.export_scene.gltf(
        filepath=os.path.abspath("Orbit.glb"),
        export_format="GLB",
        export_current_frame=False,
        use_selection=True,
        export_def_bones=True,
        export_skins=True,
        export_animations=True,
        export_animation_mode="ACTIVE_ACTIONS",
        export_frame_range=True,
        export_force_sampling=True,
        export_vertex_color="ACTIVE",
        export_anim_slide_to_zero=True,
        export_rest_position_armature=True,
        export_texcoords=False,
        export_tangents=False,
        export_yup=True,
        export_leaf_bone=False,
        export_cameras=False,
        export_optimize_animation_size=True,
        export_optimize_animation_keep_anim_armature=True,
    )
    assert "FINISHED" in result
