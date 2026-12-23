"""Orbit Kitten. Rebuild in Blender 5 from the archived Orbit meshes."""
import bpy, bmesh, sys, pathlib, math, json, struct, os, random
from math import sin,cos,tan,sqrt,pi,exp,radians,atan2,acos,asin
from mathutils import Vector,Matrix,Euler,Quaternion
import numpy as np
D=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(D))
A=D.parent
os.chdir(A)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='Orbit • Kitten'
s.render.fps=30
s.frame_start=1
s.frame_end=120
s.render.resolution_x=1200
s.render.resolution_y=900
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.engine='CYCLES'
s.cycles.samples=10
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.cycles.transparent_max_bounces=3
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.16
s.world=bpy.data.worlds.new('Violet fill')
s.world.color=(.25,.29,.43)
V=Vector
def vec(p):return V(p)*.001
def clamp(v):return min(1.,max(0.,v))
def smooth(a,b,v):
    r=clamp((v-a)/(b-a));return r*r*(3-2*r)
def power(a,n):return math.copysign(abs(a)**n,a)
def col(hex):
    if not isinstance(hex,str): return V(hex)
    return V([((v/255+.055)/1.055)**2.4 if v>10 else v/(255*12.92) for v in bytes.fromhex(hex)])
def collection(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
rigc=collection('01   Motion')
base=collection('02   Orbit • forms')
face=collection('03   Expression')
clothes=collection('04   Knit')
studio=collection('05   Lighting • preview only')
fibre=collection('06   Soft fibres • render only')
origin={}
with bpy.data.libraries.load(str(A.parent/'orbit/Orbit-Rig.blend'),link=False) as (src,dst):
    dst.meshes=[k for k in src.meshes if k.endswith(('Pearl','Arms','Legs'))]
for m in dst.meshes:
    origin[m.name.split()[-1]]=([tuple(v.co) for v in m.vertices],[tuple(f.vertices) for f in m.polygons])
    bpy.data.meshes.remove(m)
assert [len(origin[k][0]) for k in ['Pearl','Arms','Legs']]==[3762,7634,8402]
bpy.ops.outliner.orphans_purge(do_recursive=True)
bones={}
def joint(name,parent,pos,tip,hum=True):
    bones[name]=(parent,V(pos),V(tip),hum)
joint('hips',None,(0,0,269),(0,0,340))
joint('spine','hips',(0,0,340),(0,0,427))
joint('chest','spine',(0,0,427),(0,0,510))
joint('neck','chest',(0,0,510),(0,0,553))
joint('head','neck',(0,0,553),(0,0,854))
for d,side in [(-1,'right'),(1,'left')]:
    def add(label,parent,p,q,hum=True):joint(side+label,side+parent if parent[0].isupper() else parent,(p[0]*d,*p[1:]),(q[0]*d,*q[1:]),hum)
    add('Shoulder','chest',(60,0,473),(140,0,473))
    add('UpperArm','Shoulder',(140,0,473),(246,0,473))
    add('LowerArm','UpperArm',(246,0,473),(334,0,473))
    add('Hand','LowerArm',(334,0,473),(390,0,473))
    add('UpperLeg','hips',(104,0,269),(105,-7,162))
    add('LowerLeg','UpperLeg',(105,-7,162),(105,0,78))
    add('Foot','LowerLeg',(105,0,78),(105,-51,48))
    add('Ear','head',(130,1,808),(160,5,929),False)
    add('Lid','head',(84,-180,714),(84,-210,714),False)
    add('Cord','chest',(51,-159,485),(77,-176,391),False)
joint('tongue','head',(0,-157,666),(0,-200,615),False)
arm=bpy.data.armatures.new('Orbit FK')
rig=bpy.data.objects.new('Orbit | animator',arm);rigc.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);rig.show_in_front=True
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,p,q,_) in bones.items():
    bone=arm.edit_bones.new(name);bone.head=vec(p);bone.tail=vec(q)
    if parent: bone.parent=arm.edit_bones[parent]
    bone.use_connect=False
bpy.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL'
for k,b in arm.bones.items():
    b.color.palette='THEME04' if k.startswith('right') else ('THEME03' if k.startswith('left') else 'THEME09')
mats={}; matinfo={}; images={}
def image(key,norm=False):
    name=key+('-n' if norm else '')+'.png'
    if name not in images:
        i=bpy.data.images.load(str(D/'tex'/name));i.pack()
        i.filepath='//Source/tex/'+name
        if norm:i.colorspace_settings.name='Non-Color'
        images[name]=i
    return images[name]
def material(k,hex,r=.5,tex=None,emit=0.0,soft=0.0,coat=0.0,relief=.66):
    c=col(hex);matinfo[k]=(c,r,tex,emit,coat,relief)
    m=bpy.data.materials.new(k);m.use_nodes=True;m.diffuse_color=(*c,1)
    tr=m.node_tree
    def node(t,x,y):
        nd=tr.nodes.new(t);nd.location=(x,y);return nd
    bs=tr.nodes.get('Principled BSDF');bs.location=(0,300)
    tr.nodes['Material Output'].location=(360,300)
    bs.inputs['Roughness'].default_value=r
    bs.inputs['Sheen Weight'].default_value=soft
    bs.inputs['Sheen Roughness'].default_value=.56
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=max(.08,r*.65)
    bs.inputs['Emission Color'].default_value=(*c,1)
    bs.inputs['Emission Strength'].default_value=emit
    if k=='Citrine':
        bs.inputs['Transmission Weight'].default_value=.19
        bs.inputs['Subsurface Weight'].default_value=.12
        bs.inputs['Subsurface Scale'].default_value=.028
    attr=node('ShaderNodeVertexColor',-990,230);attr.layer_name='Tint'
    f=node('ShaderNodeMixRGB',-600,350);f.blend_type='MULTIPLY';f.inputs[0].default_value=1
    tr.links.new(attr.outputs['Color'],f.inputs[1]);f.inputs[2].default_value=(*c,1)
    last=f
    if tex:
        t=node('ShaderNodeTexImage',-980,-10);t.image=image(tex)
        pat=node('ShaderNodeMixRGB',-370,330);pat.blend_type='MULTIPLY';pat.inputs[0].default_value=1
        tr.links.new(f.outputs[0],pat.inputs[1]);tr.links.new(t.outputs[0],pat.inputs[2]);last=pat
        n=node('ShaderNodeTexImage',-620,-150);n.image=image(tex,True)
        nm=node('ShaderNodeNormalMap',-335,-30);nm.inputs[0].default_value=relief
        tr.links.new(n.outputs[0],nm.inputs[1]);tr.links.new(nm.outputs[0],bs.inputs['Normal'])
    tr.links.new(last.outputs[0],bs.inputs['Base Color']);mats[k]=m
material('Cream','ffe9ce',.69,'plush',soft=.28,relief=.45)
material('Velvet','ff9689',.64,'plush',soft=.2,relief=.4)
material('Muzzle','fff0d8',.68,'plush',soft=.26,relief=.34)
material('Citrine','ff9e1d',.2,emit=.155,coat=.43)
material('Lavender','b28adf',.76,'knit',soft=.23,relief=.72)
material('Cable','c5a1ef',.69,'knit',soft=.22,relief=.60)
material('Rib','a47ad9',.77,'rib',soft=.2,relief=.76)
material('Laces','d5b3ff',.64,'knit',soft=.18)
material('Coffee','482229',.39,coat=.1)
material('Obsidian','221221',.225,coat=.22)
material('Gleam','fffaff',.23,emit=.95)
material('Rose','f66e7e',.32,coat=.12)
material('Tongue','ff8292',.39,coat=.1)
material('Cherry','b93650',.49)
material('Smile','741f34',.5)
material('Ice','fff1b1',.24,emit=.27)
specs=[]
def mix(a,b,t):
    if t<.00001:return {a:1}
    if t>.99999:return {b:1}
    return {a:1-t,b:t}
def torso(x,y,z):
    if z<344:return mix('hips','spine',smooth(265,344,z))
    return mix('spine','chest',smooth(344,452,z))
def arms(x,y,z):
    a=abs(x);b='left' if x>=0 else 'right'
    if a<93:return mix('chest',b+'Shoulder',smooth(55,93,a))
    if a<197:return mix(b+'Shoulder',b+'UpperArm',smooth(99,187,a))
    if a<287:return mix(b+'UpperArm',b+'LowerArm',smooth(205,287,a))
    return mix(b+'LowerArm',b+'Hand',smooth(314,370,a))
def legs(x,y,z):
    b='left' if x>=0 else 'right'
    if z>215:return mix('hips',b+'UpperLeg',smooth(312,215,z)*smooth(24,87,abs(x)))
    if z>118:return mix(b+'UpperLeg',b+'LowerLeg',smooth(215,118,z))
    return mix(b+'LowerLeg',b+'Foot',smooth(118,12,z))
def mesh(name,points,faces,mat,weight,group,uv=None,tint=None):
    me=bpy.data.meshes.new(name);me.from_pydata([vec(v) for v in points],[],faces)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # Recessed open patches must face the front even though they are concave.
    bm.normal_update()
    if mat=='Velvet' and sum(f.normal.y for f in bm.faces)>0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    me.update();me.polygons.foreach_set('use_smooth',[True]*len(faces))
    ob=bpy.data.objects.new(name,me);group.objects.link(ob);ob.parent=rig
    me.materials.append(mats[mat])
    c=[tuple(tint(*v)) for v in points] if callable(tint) else [tint or (1,1,1)]*len(points)
    attr=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',np.array([(*v,1.) for v in c],'f').ravel())
    if uv is not None:
        layer=me.uv_layers.new(name='Yarn')
        layer.data.foreach_set('uv',np.array([uv[l.vertex_index] for l in me.loops],'f').ravel())
    weights=[weight(*p) for p in points] if callable(weight) else [{weight:1.}]*len(points)
    for i,entry in enumerate(weights):
        for n,val in entry.items():
            g=ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)
            g.add([i],float(val),'REPLACE')
    mod=ob.modifiers.new('Orbit FK','ARMATURE');mod.object=rig
    me.calc_loop_triangles()
    tri=[tuple(t.vertices) for t in me.loop_triangles]
    specs.append((name,mat,points,tri,[tuple(v.normal) for v in me.vertices],weights,c,uv))
    return ob

def sheet(name,mat,w,group,fn,n,m,repeat=(1,1),tint=None,cap=False):
    ps=[];uv=[];faces=[]
    for j in range(m+1):
        for i in range(n+1):
            u,v=i/n,j/m
            ps.append(tuple(fn(u*2*pi,v)));uv.append((u*repeat[0],v*repeat[1]))
            if i*j:
                b=len(ps)-1;faces.append((b-n-2,b-n-1,b,b-1))
    if cap:
        faces.append(tuple(range(n)))
        faces.append(tuple(m*(n+1)+k for k in range(n)))
    return mesh(name,ps,faces,mat,w,group,uv,tint)
def ball(name,pos,r,mat,weight,group=face,tilt=0,n=32,m=18,tint=None,shape=None,repeat=(1,1)):
    rot=Matrix.Rotation(tilt,3,'Y')
    def at(t,v):
        a=(v-.5)*(pi-.002);p=V((cos(a)*sin(t),-cos(a)*cos(t),sin(a)))
        if shape:p=V(shape(*p))
        return V(pos)+rot@V([i*j for i,j in zip(p,r)])
    return sheet(name,mat,weight,group,at,n,m,repeat,tint,True)
def tube(name,mat,w,fn,radius,group=clothes,n=10,m=22,repeat=(.35,2),seed=(0,1,0),tint=None):
    frames=[]
    for i in range(m+1):
        t=i/m
        p=V(fn(t));axis=(V(fn(min(1,t+.0002)))-V(fn(max(0,t-.0002)))).normalized()
        u=axis.cross(V(seed)).normalized()
        if u.length<.01:u=axis.cross(V((1,0,0))).normalized()
        v=axis.cross(u).normalized()
        frames.append((p,u,v,radius(t) if callable(radius) else radius))
    def at(a,t):
        p,u,v,r=frames[round(t*m)]
        return p+(u*cos(a)+v*sin(a))*r
    return sheet(name,mat,w,group,at,n,m,repeat,tint,True)
def quad(p,q,r,t):return V(p)*(1-t)**2+V(q)*2*t*(1-t)+V(r)*t*t
# Retain original topology for the three logo meshes, including the hemispherical caps.
def amber(x,y,z):
    a=abs(x)
    f=smooth(0,1,(z-105)/160) if z<390 else 1-smooth(292,375,a)
    val=1-.42*f
    return (val, (.67+.31*abs(y)/79)*val, .72*val)
v,fs=origin['Legs']
legpts=[]
for x,y,z in v:
    z=(z+3.785)*114.5
    legpts.append(((x+.06)*119,y*121,max(0.,z)))
logoLegs=mesh('Orbit 03 • Legs',legpts,fs,'Citrine',legs,base,tint=amber)
v,fs=origin['Arms'];armpts=[]
for idx,(x,y,z) in enumerate(v):
    if idx in (0,len(v)-1):
        armpts.append(((-1 if idx==0 else 1)*422,0,473));continue
    k=1+(idx-1)//48;part=abs(k-80);d=-1 if k<80 else 1
    start=1+(k-1)*48
    p=V(v[start]);q=V(v[start+24]);r=(p-q).length*.5
    delta=(p+q)*.5
    theta=(idx-1)%48*2*pi/48
    xx=365*part/64 if part<=64 else 365+57*sin((part-64)*pi/32)
    armpts.append((d*xx,y*91.2,473+cos(theta)*r*89))
logoArms=mesh('Orbit 02 • Arms',armpts,fs,'Citrine',arms,base,tint=amber)
v,fs=origin['Pearl']
def radius(t):return max(0,1-abs(t)**2.22)**.5
def headxy(t):return (223*radius(t)*(1-.097*t+.013*cos(5*t)),181*radius(t)*(1-.063*t))
def front(x,z):
    t=(z-693)/179;rx,ry=headxy(t)
    return -ry*sqrt(max(.01,1-(x/max(1,rx))**2))-13
def blush(x,y,z):
    a=abs(x);frontness=smooth(0,99,-y)
    g=frontness*exp(-((a-143)**2/1940+(z-663)**2/955))
    f=frontness*exp(-((a-84)**2/890+(z-714)**2/905))
    shade=1-.18*smooth(590,510,z)
    return (shade*(1-.34*f),shade*(1-.745*g-.49*f),shade*(1-.57*g-.44*f))
points=[]
for x,y,z in v:
    u=(z-2.923)/1.151;rx,ry=headxy(u);c=max(.0001,sqrt(max(0,1-u*u)))
    points.append((rx*(x+.022)/(1.178*c),-13+ry*(y+.05)/(1.143*c),693+179*u))
head=mesh('Orbit 01 • Pearl',points,fs,'Cream','head',base,uv=[(atan2(x,-y-13)*1.42,z/130) for x,y,z in points],tint=blush)
for ob in [head,logoArms,logoLegs]:ob['Orbit source']='Orbit-Rig.blend  |  '+ob.name

for d,side in [(-1,'right'),(1,'left')]:
    # A padded triangular ear with a recessed rose centre.
    outline=[(50,813),(59,848),(88,884),(122,917),(149,936),(163,937),(175,931),(186,906),(197,865),(201,826),(197,790),(180,770),(133,777),(83,790)]
    def earpoint(a):
        t=a/(2*pi)*len(outline);i=math.floor(t);t-=i
        p,q,r,f=[V(outline[j%len(outline)]) for j in [i-1,i,i+1,i+2]]
        return q+.5*t*((r-p)+(2*p-5*q+4*r-f)*t+(3*q-p-3*r+f)*t*t)
    def earweight(x,y,z):return mix('head',side+'Ear',smooth(782,847,z))
    def ear(key,mat,rings,tint=None):
        def at(a,t):
            k,depth=rings[round(t*(len(rings)-1))]
            x,z=earpoint(a)
            x=145+(x-145)*k;z=846+(z-846)*k
            return d*x,depth+.18*(x-146),z
        sheet(side+' • '+key,mat,earweight,face,at,56,len(rings)-1,(3,1),tint)
    ear('Felt','Cream',[(.003,67),(.32,63),(.72,51),(.94,30),(1,4),(.97,-16),(.89,-32),(.77,-37),(.67,-32),(.602,-21),(.58,-13)])
    ear('Petal','Velvet',[(.611,-22),(.555,-14),(.46,-9),(.26,-7),(.002,-6)],lambda x,y,z: (1.,.58+.42*clamp((z-815)/90),.73))
    x=84*d;z=714;y=front(x,z)
    ew=side+'Lid'
    ball(side+' • cocoa eyelid',(x,y-2,z),(27.15,19,26.75), 'Coffee',ew)
    ball(side+' • glass eye',(x,y-7,z+1.9),(23.9,18.8,22.7),'Obsidian',ew)
    ball(side+' • key glint',(x-7,y-24,z+10),(3.6,2.45,3.85),'Gleam',ew,n=16,m=10)
    ball(side+' • pin light',(x+10,y-23,z-5),(1.8,1.8,1.8),'Gleam',ew,n=12,m=8)
    ball(side+' • cream muzzle',(d*26,-190,683),(36,24,25.7),'Muzzle','head',tilt=-.29*d,n=40,m=22)
ball('Laugh',(0,-186,655),(47,14,34),'Smile','head',shape=lambda x,y,z:(x*(1+.13*z),y,z))
ball('Raspberry',(0,-199,644),(31,16,32.5),'Tongue','tongue',shape=lambda x,y,z:(x*(1+.077*z),y+.13*exp(-72*x*x)*smooth(-.88,.2,z)+.15*z,z),n=44,m=24)
tube('Dimple','Cherry','tongue',lambda t:(0,-208-4.7*sin(.86*pi*t),664-39*t),lambda t:1.7*(1-.9*t),face,n=7,m=14,seed=(1,0,0))
ball('Rose nose',(0,-210,706),(22.5,13.8,14.5),'Rose','head',shape=lambda x,y,z:(x*(.98+.39*z),y,z),n=40,m=22)
ball('Nose highlight',(-6,-222,712),(5.1,1.1,1.65),'Ice','head',tilt=-.12,n=14,m=8)
# Central amber form is hidden inside the sweater except at the neckline and the chest window.
ball('Amber collar',(0,0,515),(118,118,85),'Citrine','neck',base,n=40,m=20)
def profile(t,p):
    u=clamp(t)*(len(p)-1);j=min(int(u),len(p)-2);u-=j
    a,b,c,d=[V(p[max(0,min(k,len(p)-1))]) for k in (j-1,j,j+1,j+2)]
    return b+.5*u*((c-a)+(2*a-5*b+4*c-d)*u+(3*b-a-3*c+d)*u*u)
def shape_body(a,t,edges):
    r,z=profile(t,edges)
    k=.86+.03*sin(t*pi)
    r+=3.4*sin(a*6.0+t*2.6)+2.4*sin(11*a+t*4)+1.65*sin(t*15-a*2)
    return (r*sin(a),-r*k*cos(a),z-4*cos(2*a)+3.5*sin(3*a+t*4))
sheet('Hoodie • merino','Lavender',torso,clothes,lambda a,t:shape_body(a,t,[(129,241),(169,250),(193,283),(197,317),(191,360),(177,412),(172,456),(157,483),(120,500),(68,504)]),96,42,(8.5,2.62),lambda x,y,z: (1-.34*smooth(440,510,z),)*3,True)
def hem(a,t):
    r,z=profile(t,[(140,250),(173,219),(186,217),(196,226),(198,253),(193,266),(171,275)])
    r+=1.75*cos(56*a)+3.5*sin(6*a)
    return (r*sin(a),-r*.865*cos(a),z+6.5*sin(3*a)+3*cos(4*a))
sheet('Hoodie • welt','Rib',torso,clothes,hem,168,13,(3.5,.63))
# Back hood and rolled cowl.
ball('Hood • fold',(0,109,487),(198,105,84),'Lavender','chest',clothes,n=52,m=26,repeat=(6,2.5))
def cowl(a,t):
    r,z=profile(t,[(31,0),(28,15),(18,28),(1,33),(-22,27),(-32,5),(-26,-17),(-6,-30),(14,-26),(27,-14),(31,0)])
    h=511-50*exp(-((min(a,2*pi-a))/.53)**1.55)+14*(1-cos(a))
    return (sin(a)*(160+r),-cos(a)*(140+r),h+z)
sheet('Hood • rolled collar','Cable','chest',clothes,cowl,96,24,(7.0,1.5))
for d,side in [(-1,'right'),(1,'left')]:
    def sleeve(a,t):
        x,r=profile(t,[(79,43),(98,68),(135,77),(168,76),(198,72),(229,70),(256,72),(285,73),(313,69),(325,50)])
        r+=1.95*sin(3*a+20*t)+1.6*cos(6*a+2*t)
        return (d*x,-r*cos(a),473+r*sin(a))
    sheet(side+' • sleeve','Lavender',arms,clothes,sleeve,48,34,(3.8,2.2),cap=True)
    def cuff(a,t):
        x,r=profile(t,[(294,58),(297,68),(309,73),(338,72),(346,65),(344,52),(338,48)])
        r+=1.5*cos(26*a)
        return (d*x,-r*cos(a),473+r*sin(a))
    sheet(side+' • rib cuff','Rib',arms,clothes,cuff,78,12,(1.625,.48))
    # Twin raised plaits in the fabric, individually skinned.
    for ph in (0,pi):
        def armCable(t):
            a=.63+.108*sin(t*4*pi+ph)
            r=73+3*cos(t*4*pi+ph)
            return (d*(143+159*t),-r*cos(a),473+r*sin(a))
        tube(side+' • twist sleeve','Cable',arms,armCable,7.6,m=39,n=8,repeat=(.42,1.57),seed=(0,0,1))
        def braid(t):
            x=112+12*sin(4.5*pi*t+ph)-31*t
            r=196-32*t*t
            return (d*x,-.89*sqrt(r*r-x*x)-3.7*cos(4.5*pi*t+ph)-4+17*(1-smooth(0,.08,t)),248+t*220)
        tube(side+' • twist front','Cable',torso,braid,11,m=48,n=10,repeat=(.57,1.66))
    def cord(t):
        return quad((d*50,-159,485),(d*57,-194,456),(d*79,-196,384),t)
    w=side+'Cord'
    tube(side+' • drawstring','Laces',w,cord,8.6,n=12,m=16,repeat=(.38,1.27),seed=(1,0,0))
    ball(side+' • knot',cord(1),(15,14,17),'Laces',w,clothes,n=20,m=14,repeat=(.75,.84))
    tube(side+' • knot band','Cable',w,lambda t:V(cord(1))+V((13.8*cos(t*2*pi),14*sin(t*2*pi),3.6*sin(2*pi*t))),4.7,n=8,m=24,repeat=(.33,.88),seed=(0,0,1))
# Arched chest window, honey glass and a little ribbed kangaroo pocket.
ball('Drop • sunstone',(0,-159,390),(43,22,45),'Citrine',torso,clothes,n=36,m=21)
tube('Drop • knitted piping','Cable',torso,lambda t:(49*cos(t*pi),-160+8*sin(pi*t),374+62*sin(t*pi)),8,n=12,m=32,repeat=(.45,1.27),seed=(0,1,0))
def pocket(a,t):
    x,r,z=profile(t,[(71,19,279),(101,21,292),(104,22,316),(88,22,346),(61,17,379),(58,11,386)])
    return x*sin(a),-169-r*cos(a)+22*sin(a)**2,z
sheet('Hoodie • pocket','Lavender',torso,clothes,pocket,48,18,(3.6,.99),cap=True)
tube('Pocket • lip','Cable',torso,lambda t:((t-.5)*114,-182+14*(2*t-1)**2,383+1.6*cos(t*2*pi)),6.2,m=21,n=10,repeat=(.27,1.1))
for d,side in [(-1,'right'),(1,'left')]:
    tube(side+' • pocket opening','Rib',torso,lambda t:quad((d*59,-164,383),(d*85,-169,337),(d*104,-151,321),t),7.3,n=10,m=16,repeat=(.25,.68))

def run(src):
    exec(compile((D/src).read_text(),str(D/src),'exec'),globals())
print('geometry',len(specs),sum(len(r[2]) for r in specs),'vertices',sum(len(r[3]) for r in specs),'triangles')
for key in ['motion.py','gltf.py','fuzz.py','stage.py']:
    if (D/key).is_file():run(key)
