import bpy,sys,time
t=time.time(); f=sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
for o in bpy.data.objects:
    if o.type=='MESH': print(o.name,len(o.data.polygons),[round(x,2) for x in o.dimensions],[round(x,2) for x in o.matrix_world.translation],[m.name for m in o.data.materials],o.parent and o.parent.name)
print('%.0f s'%(time.time()-t)); bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/702872811153/scratchpad/w_gfx/trees/'+f.split('/')[-1].split('.')[0]+'.blend')
