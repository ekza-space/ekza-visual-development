# Authored FK poses. All channels are expressed in the unrolled rest frame.
poses=[
# frame   chest roll, head roll, head yaw, nod, L arm incline, R arm incline, leg spread, crouch, air, tail, wave
 (1,   -2,   5, -6,  -1, 52, 48,  3,  3, 0, 0,0),
 (12,   2,  -6,  4,  -4, 45, 46,  3,  6, 0, 3,0),
 (20,   4, -11,  9,   1, 47, 42,  3,  2, 0, 1,0),
 (30,   2,  -3,  4,  -2, 50, 46,  3,  5, 0,-3,0),
 (35,   0,   1,  1,  -4, 42, 41,  3,  2, 0,-2,0),
 (42,  -2,   5, -5,  10, 55, 51,  3, 27, 0, 9,0),
 (45,  -1,   0,  0,  -4, 27, 32,  3,  2, 0, 3,0),
 (50,   0,  -8,  9,  -7, -5,  6, 27,  0,.71, 6,0),
 (56,   4, -15, 13,  -4, -9,  1, 42,  0,1,   0,0),
 (60,   4, -14, 14,  -3,-10, -1, 44,  0,1,  -4,0),
 (66,   2,  -5,  5,   5,  5,  6, 22,  0,.58,-8,0),
 (71,   0,  -2,  0,   2, 21, 20,  3,  2, 0,-6,0),
 (74,  -1,   4, -2,  10, 42, 38,  3, 26, 0,-7,0),
 (79,  -3,   7, -7,  -3, 56, 49,  3,  4, 0, 5,0),
 (86,  -2,  -4, -4,  -2, 34, 47,  3,  6, 0, 0,0),
 (94,  -4,   8,  6,  -1,-13, 48,  3,  2, 0, 4,1),
 (98,  -4,   8,  6,  -2, -4, 47,  3,  2, 0, 2,.64),
 (103, -4,   8,  5,  -1,-13, 49,  3,  2, 0, 3,1),
 (107, -3,   5,  2,   1, -5, 48,  3,  2, 0, 0,.66),
 (115,  0,   1, -3,  -1, 46, 45,  3,  5, 0, 0,0),
 (121, -2,   5, -6,  -1, 52, 48,  3,  3, 0, 0,0)]
def interpolate(f):
    for p,q in zip(poses,poses[1:]):
        if f<=q[0]:
            t=smooth(p[0],q[0],f)
            return [p[i]+(q[i]-p[i])*t for i in range(1,len(p))]
def qdegrees(x,y,z):return Euler(tuple(radians(k) for k in (x,y,z)),'XYZ').to_quaternion()
def getpose(f):
    cr,tilt,yaw,nod,la,ra,spread,squat,air,lag,wave=interpolate(f)
    blink=max(0,1-min(abs(f-fr) for fr in [16,42,75,111])/2.6)
    scales={};dq={}
    dq['hips']=qdegrees(0,0,0)
    dq['spine']=qdegrees(.15*squat,cr*.45,0)
    dq['chest']=qdegrees(.14*squat,cr*.55,-air*7)
    dq['neck']=qdegrees(-.09*squat,0,0)
    dq['head']=qdegrees(nod-.29*squat,tilt-cr,yaw+7*air)
    dq['tongue']=qdegrees(lag*1.7+3*sin(2*pi*(f-1)/30),0,0)
    for d,k in [(-1,'right'),(1,'left')]:
        dq[k+'Ear']=qdegrees(lag*.9,d*(lag+blink*5),0)
        dq[k+'Cord']=qdegrees(-5-abs(lag)*1.06-3*air,-d*(air*14+lag*.73),0)
        scales[k+'Lid']=(1+.03*blink,1-.809*blink,1-.885*blink)
        up=la if d==1 else ra
        w=wave if d==1 else 0
        dq[k+'Shoulder']=qdegrees(0,d*up*.07,-d*3)
        dq[k+'UpperArm']=qdegrees(0,d*up*.93,-d*(8+air*d*12+w*12))
        bend=(31 if d==1 else 5)*air+w*44
        dq[k+'LowerArm']=qdegrees(0,-d*bend,-d*(14-10*air))
        dq[k+'Hand']=qdegrees(0,-d*(w*7+air*2),0)
        dq[k+'UpperLeg']=qdegrees(-squat-air*d*32,-d*spread,0)
        dq[k+'LowerLeg']=qdegrees(squat*2+air*(22 if d==-1 else 11),0,0)
        dq[k+'Foot']=qdegrees(-squat+7*air,0,0)
    # Feet are rounded. Measure support of the skinned sole for every contact frame.
    mat={}
    for k,(par,p,_,_) in bones.items():
        R=dq.get(k,Quaternion()).to_matrix().to_4x4()
        mat[k]=(mat[par] if par else Matrix.Identity(4))@Matrix.Translation(p)@R@Matrix.Translation(-p)
    zmin=1e6
    if not 45<f<71:
        for i in range(0,len(legpts),4):
            v=legpts[i]
            if v[2]>99:continue
            p=V(v)
            zmin=min(zmin,sum((mat[k]@p).z*val for k,val in legs(*v).items()))
        dz=-zmin
    else:
        # A time remap slows the apex. Hips have a continuous parabolic flight path.
        t=(f-58)/13
        tau=t*(.63+.37*t*t)
        dz=173*(1-tau*tau)
    return dq,scales,V((0,0,dz))
keys={}
for f in range(1,122):
    dq,scales,off=getpose(f);keys[f]=(dq,scales,off)
    for k,b in rig.pose.bones.items():
        ori=b.bone.matrix_local.to_quaternion()
        b.rotation_mode='QUATERNION'
        b.rotation_quaternion=ori.inverted()@dq.get(k,Quaternion())@ori
        if k in dq:b.keyframe_insert('rotation_quaternion',frame=f,group=k)
        if k=='hips':
            b.location=ori.inverted()@(off*.001)
            b.keyframe_insert('location',frame=f,group=k)
        if k in scales:
            b.scale=(ori.inverted().to_matrix()@Matrix.Diagonal(V(scales[k]))@ori.to_matrix()).to_scale()
            b.keyframe_insert('scale',frame=f,group=k)
rig.animation_data.action.name='Orbit • Hop and hello'
for f,txt in [(1,'Hello'),(42,'Gather'),(45,'Launch'),(58,'One Drop'),(71,'Touchdown'),(74,'Cushion'),(94,'Wave'),(121,'Loop')]:
    s.timeline_markers.new(txt,frame=f)
s.frame_set(1)
