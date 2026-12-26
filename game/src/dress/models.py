"""Scanned objects for paddock, car park and woods (Poly Haven, CC0): each thinned to three levels, one material picture 512 across per material.
models.py MODELDIR OUTDIR          writes parts OUTDIR/<name>.npz ; pack.py puts them together
Run one process per few names:  models.py MODELDIR OUTDIR name name ..."""
import bpy,sys,os,json,numpy as np
D,O=sys.argv[1:3]; NAMES=sys.argv[3:]
# triangles near, middle, far
N=dict(default=(3500,900,160),metal_tool_chest=(5200,1300,200),tool_cart=(6000,1500,220),concrete_road_barrier=(2600,500,90),covered_car=(6500,1800,300),outdoor_table_chair_set_01=(5000,1500,280),planter_box_01=(3500,1100,220),shrub_02=(9000,2600,500),shrub_03=(7000,2200,450),shrub_04=(9000,2600,500),fern_02=(3000,1000,250),rock_moss_set_01=(6000,1400,240),rock_07=(2600,600,90),tree_stump_01=(3500,800,120),dry_branches_medium_01=(4500,1400,260),celandine_01=(5000,1500,300),dandelion_01=(5000,1500,300),shrub_sorrel_01=(3319,1200,300),street_lamp_01=(3500,900,160),water_manhole_cover=(900,250,60),WetFloorSign_01=(228,120,60),trashbag=(3000,700,120),modular_electric_cables=(6000,1800,300))
def one(m):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{D}/{m}/m.gltf'); L=[o for o in bpy.context.scene.objects if o.type=='MESH']
    G=json.load(open(f'{D}/{m}/m.gltf')); 
    # a set of variants laid side by side: every one becomes a model of its own
    split=m in('shrub_02','shrub_03','shrub_04','fern_02','rock_moss_set_01','dry_branches_medium_01','celandine_01','dandelion_01','shrub_sorrel_01','modular_electric_cables','modular_metal_gutter','plastic_crate_01','security_camera_02','rock_07') and len(L)>1
    groups=[[o] for o in sorted(L,key=lambda o:o.name)] if split else [L]
    for gi,g in enumerate(groups[:6]):
        name=m+(f'.{gi}' if split else ''); lods=[]
        for l,n in enumerate(N.get(m,N['default'])):
            bpy.ops.object.select_all(action='DESELECT'); C=[]
            for o in g: c=o.copy(); c.data=o.data.copy(); bpy.context.collection.objects.link(c); c.select_set(True); C.append(c)
            bpy.context.view_layer.objects.active=C[0]
            if len(C)>1: bpy.ops.object.join()
            c=bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
            t=sum(len(p.vertices)-2 for p in c.data.polygons)
            if t>n: d=c.modifiers.new('d','DECIMATE'); d.ratio=n/t; d.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
            me=c.data; me.calc_loop_triangles(); T=me.loop_triangles; k=len(T); li=np.empty(k*3,'i4'); T.foreach_get('loops',li); vi=np.empty(k*3,'i4'); T.foreach_get('vertices',vi); mi=np.empty(k,'i4'); T.foreach_get('material_index',mi); co=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(len(me.loops)*3,'f4'); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); uv=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
            mats=[(s.material.name if s.material else '') for s in c.material_slots]; P=co[vi][:,[0,2,1]]*[1,1,-1]; Nn=no[li][:,[0,2,1]]*[1,1,-1]; U=uv[li]*[1,-1]+[0,1]; lods.append((P,Nn,U,np.repeat(mi,3),mats)); bpy.data.objects.remove(c)
        lo=lods[0][0].min(0); hi=lods[0][0].max(0); off=np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2]) if split or m in('covered_car',) else np.array([0,min(lo[1],0) if lo[1]<-.3 else lo[1],0]); r={}
        for l,(P,Nn,U,mi,mats) in enumerate(lods): r.update({f'P{l}':P-off,f'N{l}':Nn,f'U{l}':U,f'M{l}':mi})
        np.savez(f'{O}/{name}.npz',mats=json.dumps(lods[0][4]),**r); print(name,[len(x[0])//3 for x in lods],np.round(hi-lo,2),lods[0][4],flush=True)
    im={}
    for q in G['materials']:
        tx=lambda t:G['images'][G['textures'][t['index']]['source']]['uri'] if t else None; p=q.get('pbrMetallicRoughness',{}); im[q['name']]=dict(c=tx(p.get('baseColorTexture')),r=tx(p.get('metallicRoughnessTexture')),n=tx(q.get('normalTexture')),alpha=q.get('alphaMode','OPAQUE'),two=q.get('doubleSided',False),f=p.get('baseColorFactor'),me=p.get('metallicFactor',1),ro=p.get('roughnessFactor',1))
    json.dump(im,open(f'{O}/{m}.json','w'))
for m in NAMES:
    try: one(m)
    except Exception as e: print('!!',m,repr(e)[:200],flush=True)
