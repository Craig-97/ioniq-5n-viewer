"""render.py file.blend outdir W H spp view[,view] [clay] [threads]"""
import bpy,sys,time,os
f,out,W,H,spp,views=sys.argv[1:7]; clay='clay' in sys.argv; thr=next((int(a[1:]) for a in sys.argv if a[0]=='t' and a[1:].isdigit()),0)
bpy.ops.wm.open_mainfile(filepath=f); s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=int(spp); c.use_adaptive_sampling=True; c.adaptive_threshold=.02 if int(spp)<100 else .008; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=7; c.glossy_bounces=4; c.diffuse_bounces=3; c.sample_clamp_indirect=6; r.resolution_x=int(W); r.resolution_y=int(H); r.resolution_percentage=100; r.image_settings.file_format='PNG'; r.use_persistent_data=True
if thr: r.threads_mode='FIXED'; r.threads=thr
if clay:
    m=bpy.data.materials.new('clay'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.45,.45,.45,1); b.inputs['Roughness'].default_value=.45; s.view_layers[0].material_override=m
os.makedirs(out,exist_ok=True)
for v in views.split(','):
    t=time.time(); s.camera=bpy.data.objects[v]; r.filepath=os.path.join(os.path.abspath(out),v+'.png'); bpy.ops.render.render(write_still=True); print('RENDER',v,'%.1fs'%(time.time()-t),flush=True)
