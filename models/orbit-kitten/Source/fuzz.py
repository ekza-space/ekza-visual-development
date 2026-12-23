# Short coat, sampled on the real surface. Thin tapered ribbons follow the FK bones.
# Only the knit and plush normal maps travel to real-time clients.
def soft_coat():
    rng=np.random.default_rng(2091)
    def unit(x):return x/np.maximum(1e-11,np.linalg.norm(x,axis=1,keepdims=True))
    wool=bpy.data.materials.new('Peach silk')
    wool.use_nodes=True
    tr=wool.node_tree
    bs=tr.nodes['Principled BSDF']
    attr=tr.nodes.new('ShaderNodeVertexColor');attr.layer_name='Fluff';attr.location=(-330,210)
    tr.links.new(attr.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.72
    bs.inputs['Sheen Weight'].default_value=.215
    for name,key,pts,faces,norm,wt,cols,uv in specs:
        if key not in ('Cream','Velvet','Muzzle'):continue
        pts=np.asarray(pts)
        it=np.asarray(faces)
        a,b,c=pts[it].transpose(1,0,2)
        areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        count=round(np.sum(areas)*.123)
        idx=it[rng.choice(len(it),size=count,p=areas/areas.sum())]
        mix=rng.exponential(size=(count,3,1))
        mix/=mix.sum(axis=1,keepdims=True)
        def interp(arr):return (np.asarray(arr)[idx]*mix).sum(axis=1)
        base=interp(pts)
        normal=unit(interp(norm))
        across=unit(np.cross(normal,rng.normal(size=(count,3))))
        down=np.stack((base[:,0]/360,-.06*np.ones(count),np.full(count,-.74)),axis=-1)
        displace=rng.normal(0,.29,(count,3))+down
        displace-=normal*(normal*displace).sum(axis=1,keepdims=True)
        extent=6.45 if key=='Cream' else 3.89
        axis=unit(normal+displace)
        tip=base+axis*extent*rng.uniform(.59,1.36,(count,1))
        spread=across*rng.uniform(.2,.43,(count,1))
        root=base-.89*normal
        positions=np.stack((root-spread,root+spread,tip),axis=1).reshape(-1,3)*.001
        me=bpy.data.meshes.new('Nap • '+name)
        me.from_pydata(positions.tolist(),[],np.arange(count*3).reshape(-1,3).tolist())
        me.materials.append(wool);me.polygons.foreach_set('use_smooth',np.ones(count,'?'))
        me.normals_split_custom_set_from_vertices(unit(normal+.18*displace).repeat(3,axis=0).tolist())
        rgb=interp(cols)*np.array(matinfo[key][0])*rng.uniform(.82,1.015,(count,1))
        color=me.color_attributes.new(name='Fluff',type='FLOAT_COLOR',domain='POINT')
        color.data.foreach_set('color',np.column_stack((rgb,np.ones(count))).repeat(3,axis=0).astype('f').ravel())
        obj=bpy.data.objects.new(me.name,me);fibre.objects.link(obj)
        obj.parent=rig;obj.visible_shadow=False;obj.visible_diffuse=False
        if name.endswith(('Felt','Petal')):
            # Bin the weight field into 101 fine steps for the little ear flick.
            w=np.array([e.get(name.split()[0]+'Ear',0.) for e in wt])
            f=np.rint((w[idx]*mix[:,:,0]).sum(axis=1)*100).astype(int).repeat(3)
            h=obj.vertex_groups.new(name='head')
            e=obj.vertex_groups.new(name=name.split()[0]+'Ear')
            for n in np.unique(f):
                subset=np.where(f==n)[0].tolist()
                if n:hval=n/100;e.add(subset,float(hval),'REPLACE')
                if n<100:h.add(subset,float(1-n/100),'REPLACE')
        else:obj.vertex_groups.new(name='head').add(list(range(count*3)),1.,'REPLACE')
        obj.modifiers.new('Orbit FK','ARMATURE').object=rig
        obj.hide_set(True)
if any(a in ('save','film','icon') or a.startswith('frame=') for a in args) and 'simple' not in args:
    soft_coat()
