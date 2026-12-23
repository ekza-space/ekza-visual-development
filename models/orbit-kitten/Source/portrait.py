"""Render the selected hero pose with alpha, for use in a layout."""
import bpy, pathlib
s=bpy.context.scene
s.frame_set(58)
s.render.image_settings.color_mode='RGBA'
s.render.film_transparent=True
s.render.resolution_x=s.render.resolution_y=1536
s.cycles.samples=32
s.camera.data.ortho_scale=1.12
s.camera.location.z+=.125
for o in s.objects:
    if o.type=='MESH' and not o.parent:o.hide_render=True
s.render.filepath=str(pathlib.Path(bpy.data.filepath).parent/'Source'/'Pose-Alpha.png')
bpy.ops.render.render(write_still=True)
