"""Export the seat only (no studio) as a GLB in metres, 1:1.  Trim's painted satin edge becomes its own material; textures are shrunk to 1024 px."""
import bpy,sys,numpy as np,os
src,dst=[os.path.abspath(p) for p in sys.argv[-2:]]; bpy.ops.wm.open_mainfile(filepath=src); root=next(o for o in bpy.context.scene.objects if o.type=='EMPTY')
def flat(name,col,metal,rough): m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=col; b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; return m
sat,blk=flat('Trim satin chrome',(.27,.275,.29,1),1.,.33),flat('Trim gloss black',(.004,.004,.0045,1),0.,.14)
for o in bpy.context.scene.objects:
    o.select_set(o==root or o.parent==root)
    if o.parent==root and o.name.startswith('trim_front'):
        me=o.data; a=np.empty(len(me.vertices),'f'); me.attributes['satin'].data.foreach_get('value',a); me.materials.clear(); me.materials.append(blk); me.materials.append(sat); me.polygons.foreach_set('material_index',np.array([int(np.mean(a[list(p.vertices)])>.5) for p in me.polygons],'i')); me.update()
for i in bpy.data.images:
    if i.size[0]>1024: i.scale(1024,round(1024*i.size[1]/i.size[0]))
kw=dict(filepath=dst,export_format='GLB',use_selection=True,export_apply=True,export_cameras=False,export_lights=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=90,export_attributes=False,export_animations=False)
try: bpy.ops.export_scene.gltf(**kw,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=5,export_draco_position_quantization=16); print('draco ok')
except Exception as e: print('draco failed',str(e)[-200:]); bpy.ops.export_scene.gltf(**kw)
print('GLB',os.path.getsize(dst)/1e6,'MB')
