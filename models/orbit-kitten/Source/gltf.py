"""Write the authored FK keys with identity rest rotations. All output is self-contained.
Blender (mm design coordinates, -Y forward) -> glTF / VRM 1.0 (metres, +Z forward).
"""
def map3(ps):
    return np.asarray(ps,dtype=np.float64)[...,[0,2,1]]*[1.,1.,-1.]

def unit3(norms):
    lens=np.linalg.norm(norms,axis=-1,keepdims=True)
    return np.where(lens<1e-12,[0.,1.,0.],norms/np.maximum(lens,1e-12))

def tangent4(p,n,uv,f):
    a,b,c=p[f].transpose(1,0,2)
    u,v,w=uv[f].transpose(1,0,2)
    x,y=v-u,w-u
    det=x[:,0]*y[:,1]-x[:,1]*y[:,0]
    inv=np.zeros((len(det),1))
    keep=np.abs(det)>1e-12
    inv[keep,0]=1./det[keep]
    dt=((b-a)*y[:,1,None]-(c-a)*x[:,1,None])*inv
    db=((c-a)*x[:,0,None]-(b-a)*y[:,0,None])*inv
    t=np.zeros_like(p);bitan=np.zeros_like(p)
    for colidx in f.T:
        np.add.at(t,colidx,dt)
        np.add.at(bitan,colidx,db)
    t-=n*(t*n).sum(axis=-1,keepdims=True)
    fallback=np.cross(n,np.where(abs(n[:,1,None])<.9,[0.,1.,0.],[1.,0.,0.]))
    t=unit3(np.where(np.linalg.norm(t,axis=1,keepdims=True)<1e-10,fallback,t))
    w=np.where((np.cross(n,t)*bitan).sum(axis=1)<0,-1.,1.)
    return np.column_stack((t,w))

def export(format):
    buf=bytearray();views=[];accessors=[];nodes=[];roots=[]
    vrma=format=='vrma'
    vrm=format=='vrm'
    g=dict(asset={'version':'2.0','generator':'EKZA / Orbit Kitten 1.0'},
           bufferViews=views,accessors=accessors,nodes=nodes,
           scenes=[dict(name='Orbit Kitten',nodes=roots)],scene=0)
    def view(b,target=None):
        while len(buf)%4:buf.append(0)
        v={'buffer':0,'byteOffset':len(buf),'byteLength':len(b)}
        if target:v['target']=target
        views.append(v);buf.extend(b)
        return len(views)-1
    def acc(data,ty,dtype='<f4',target=None,bounds=False,norm=False):
        data=np.asarray(data,dtype=dtype).reshape((-1,{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[ty]))
        assert np.isfinite(data).all()
        info=dict(bufferView=view(data.tobytes(),target),componentType={'<f4':5126,'<u2':5123,'u1':5121}[dtype],type=ty,count=len(data))
        if bounds:info.update(min=data.min(axis=0).tolist(),max=data.max(axis=0).tolist())
        if norm:info['normalized']=True
        accessors.append(info)
        return len(accessors)-1
    boneid={};human={};inverse=[]
    for k,(par,p,tip,hum) in bones.items():
        if vrma and not hum:continue
        i=len(nodes);boneid[k]=i
        if hum:human[k]={'node':i}
        if par:
            nodes[boneid[par]].setdefault('children',[]).append(i)
        else:roots.append(i)
        loc=map3(p-bones[par][1] if par else p)*.001
        nodes.append(dict(name=k,translation=loc.tolist()))
        mat=np.eye(4)
        mat[:3,3]=-map3(p)*.001
        inverse.append(mat.T.flatten())
    textureids={}
    def embed(name):
        f=D/'tex'/(name+'.png')
        images=g.setdefault('images',[])
        images.append(dict(name=name,mimeType='image/png',bufferView=view(f.read_bytes())))
        return len(images)-1
    def texid(name):
        if name not in textureids:
            textures=g.setdefault('textures',[])
            textureids[name]=len(textures)
            textures.append(dict(source=embed(name)))
        return textureids[name]
    if not vrma:
        g['skins']=[dict(joints=list(boneid.values()),inverseBindMatrices=acc(inverse,'MAT4'),name='Orbit FK',skeleton=boneid['hips'])]
        roots.append(len(nodes));nodes.append(dict(name='Orbit Kitten',skin=0,mesh=0))
        primitives=[];materials=[]
        g['meshes']=[dict(name='Orbit Kitten',primitives=primitives)]
        g['materials']=materials
        for m,(color,r,tex,emit,coat,relief) in matinfo.items():
            P=[];N=[];J=[];W=[];F=[];UV=[];C=[]
            for name,mat,points,tri,normals,weights,tints,uv in specs:
                if m!=mat:continue
                F.append(np.array(tri,dtype=np.int64)+len(P))
                P.extend(points);N.extend(normals);C.extend(tints)
                if tex:
                    assert uv is not None,name
                    UV.extend(uv)
                for w in weights:
                    assert 1<=len(w)<=4 and abs(sum(w.values())-1)<1e-6
                    J.append([boneid[b] for b in w]+[0]*(4-len(w)))
                    W.append(list(w.values())+[0.]*(4-len(w)))
            if not P:continue
            assert len(P)<65535
            pos=map3(P)*.001;normals=unit3(map3(N))
            indices=np.concatenate(F)
            attrs={'POSITION':acc(pos,'VEC3',target=34962,bounds=True),'NORMAL':acc(normals,'VEC3',target=34962),
                   'JOINTS_0':acc(J,'VEC4','u1',34962),'WEIGHTS_0':acc(W,'VEC4',target=34962)}
            if np.min(C)<.9999:
                rgba=np.column_stack([C,np.ones(len(C))])
                attrs['COLOR_0']=acc(np.clip(np.rint(rgba*255),0,255),'VEC4','u1',34962,norm=True)
            pbr=dict(baseColorFactor=[*color,1],metallicFactor=0,roughnessFactor=r)
            mat={'name':m,'pbrMetallicRoughness':pbr}
            if tex:
                uv=np.asarray(UV)*[1.,-1.]+[0.,1.]
                attrs['TEXCOORD_0']=acc(uv,'VEC2',target=34962)
                attrs['TANGENT']=acc(tangent4(pos,normals,uv,indices),'VEC4',target=34962)
                pbr['baseColorTexture']=dict(index=texid(tex))
                mat['normalTexture']=dict(index=texid(tex+'-n'),scale=relief)
            if emit:mat['emissiveFactor']=[v*emit for v in color]
            primitives.append(dict(attributes=attrs,indices=acc(indices,'SCALAR','<u2',34963),material=len(materials)))
            materials.append(mat)
    if not vrm:
        frames=acc([(i-1)/30 for i in keys],'SCALAR',bounds=True)
        channels=[];samplers=[]
        g['animations']=[dict(name='Hop and Hello | Loop',channels=channels,samplers=samplers)]
        def track(k,path,values):
            out=np.asarray(values)
            assert np.allclose(out[0],out[-1],atol=1e-6),(k,path)
            if not np.any(abs(out[0]-out)>1e-7) and k!='hips':return
            channels.append(dict(sampler=len(samplers),target=dict(node=boneid[k],path=path)))
            samplers.append(dict(input=frames,output=acc(out,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        track('hips','translation',[map3(bones['hips'][1]+off)*.001 for _,_,off in keys.values()])
        for k in boneid:
            if k in keys[1][0]:
                quats=[r[k].normalized() for r,_,_ in keys.values()]
                track(k,'rotation',[(q.x,q.z,-q.y,q.w) for q in quats])
            if k in keys[1][1]:
                track(k,'scale',[[sc[k][0],sc[k][2],sc[k][1]] for _,sc,_ in keys.values()])
    if vrm or vrma:
        ext='VRMC_vrm_animation' if vrma else 'VRMC_vrm'
        props={'specVersion':'1.0','humanoid':{'humanBones':human}}
        if vrm:
            props['meta']=dict(name='Orbit Kitten',version='1.0',authors=['EKZA'],
                licenseUrl='https://vrm.dev/licenses/1.0/',thumbnailImage=embed('thumbnail'),
                avatarPermission='onlyAuthor',commercialUsage='personalNonProfit',
                modification='prohibited',allowRedistribution=False,creditNotation='required')
        g['extensionsUsed']=[ext]
        g['extensions']={ext:props}
    while len(buf)%4:buf.append(0)
    g['buffers']=[dict(byteLength=len(buf))]
    js=json.dumps(g,allow_nan=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    header=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')
    data=header+js+struct.pack('<I4s',len(buf),b'BIN\x00')+buf
    out=A/(('Hop-and-Hello' if vrma else 'Orbit-Kitten')+'.'+format)
    out.write_bytes(data)
    print(out.name,len(data),'bytes',len(boneid),'bones')
if 'export' in args:
    export('glb')
    if 'humanoid' in args:
        export('vrm')
        export('vrma')
