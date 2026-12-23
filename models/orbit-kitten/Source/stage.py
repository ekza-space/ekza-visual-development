def camera(loc,target,scale):
    cam=bpy.data.cameras.new('Portrait • 74mm')
    cam.type='ORTHO';cam.ortho_scale=scale;cam.clip_start=.01
    o=bpy.data.objects.new('Portrait',cam);studio.objects.link(o)
    o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
    return o
def light(name,loc,size,energy,color,target=(0,0,.56),h=None):
    a=bpy.data.lights.new(name,'AREA');a.shape='DISK' if h is None else 'RECTANGLE';a.size=size
    if h:a.size_y=h
    a.energy=energy;a.color=color
    ob=bpy.data.objects.new(name,a);studio.objects.link(ob);ob.location=loc
    ob.rotation_euler=(V(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def stagemat(key,basecolor,rough=.65,emit=0):
    mat=bpy.data.materials.new(key);mat.use_nodes=True
    pr=mat.node_tree.nodes['Principled BSDF'];pr.inputs['Base Color'].default_value=(*col(basecolor),1)
    pr.inputs['Roughness'].default_value=rough
    pr.inputs['Emission Color'].default_value=(*col(basecolor),1)
    pr.inputs['Emission Strength'].default_value=emit
    return mat
def move_studio(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    studio.objects.link(o)
light('Key • apricot',(1.06,-1.3,1.91),1.12,48,(1,.727,.593))
light('Fill • periwinkle',(-1.48,-1.2,.87),1.26,34,(.52,.63,1))
light('Edge • aqua',(-.92,.75,1.05),.60,54,(.17,.74,1),h=1.4)
light('Hair • peach',(.88,.42,1.39),.58,53,(1,.48,.32),h=1.3)
light('Window',(0,-.65,2.33),1.27,23,(1,.95,.9))
# Seamless curved sweep.
prof=[(-6,0),(.61,0)]+[(.61+1.45*sin(pi/2*i/48),1.45-1.45*cos(pi/2*i/48))for i in range(1,49)]+[(2.06,6)]
me=bpy.data.meshes.new('Sweep')
me.from_pydata([(x,y,z-.0012) for y,z in prof for x in [-12,12]],[],[(j,j+1,j+3,j+2) for j in range(0,len(prof)*2-2,2)])
me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('Sweep',me);studio.objects.link(o)
floor=stagemat('Indigo studio','111f4b',.44,.15)
me.materials.append(floor)
for rad,thick,strength in [(.483,.0018,4.1),(.502,.00068,1.25)]:
    bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=thick,major_segments=144,minor_segments=8,location=(0,0,.001))
    o=bpy.context.object;move_studio(o);o.name='Orbit  /  stage line';o.data.materials.append(stagemat('Horizon','42deff',.29,strength))
if 'turn' in args:
    cam=camera((1.97,-2.42,1.08),(0,0,.562),1.755)
else: cam=camera((-.27,-3,.98),(0,0,.568),1.74)
if 'save' in args:
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    s.frame_set(1)
    s.render.filepath='//QA/Frame-'
    s.render.resolution_x=1920;s.render.resolution_y=1440
    s.cycles.samples=36
    studio.hide_select=True
    for ob in [*studio.objects,*fibre.objects]:ob.hide_set(True)
    rig.show_in_front=False
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sv=area.spaces.active;sv.region_3d.view_distance=1.68;sv.region_3d.view_location=V((0,0,.48))
            sv.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sv.region_3d.view_perspective='ORTHO'
            sv.shading.type='SOLID';sv.shading.color_type='MATERIAL';sv.shading.show_cavity=True;sv.overlay.show_floor=False;sv.overlay.show_relationship_lines=False;sv.overlay.show_axis_x=False;sv.overlay.show_axis_y=False;sv.overlay.show_cursor=False
    bpy.ops.wm.save_as_mainfile(filepath=str(A/'Orbit-Kitten.blend'),compress=True)
for item in args:
    if not item.startswith('frame='):continue
    _,f,name,w,sp=item.split('=')
    s.frame_set(int(f));s.cycles.samples=int(sp)
    s.render.resolution_x=int(w);s.render.resolution_y=int(w)*3//4
    s.render.filepath=str(A/(name+'.png'))
    bpy.ops.render.render(write_still=True)

if 'icon' in args:
    cam.data.ortho_scale=1.054
    cam.location.z+=.088
    s.render.resolution_x=s.render.resolution_y=1024
    s.frame_set(56);s.cycles.samples=16;s.render.filepath=str(D/'tex'/'thumbnail.png')
    bpy.ops.render.render(write_still=True)
    cam.location.z-=.088;cam.data.ortho_scale=1.74
if 'film' in args:
    (A/'tmp'/'anim').mkdir(parents=True,exist_ok=True)
    s.render.resolution_x=1088;s.render.resolution_y=816
    s.cycles.samples=10
    s.render.filepath=str(A/'tmp'/'anim'/'F-')
    bpy.ops.render.render(animation=True)
