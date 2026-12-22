"""Straight-on clay pictures for the size sheet, 2 px per mm: ortho.py file.blend outdir"""
import bpy,sys,os,time
f,out=sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=f); s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=24; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; r.film_transparent=True; r.image_settings.color_mode='RGBA'
bpy.data.objects['Studio cyclorama'].visible_camera=False
m=bpy.data.materials.new('clay'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.34,.36,.39,1); b.inputs['Roughness'].default_value=.6; s.view_layers[0].material_override=m
from mathutils import Euler; P=1.5707963
for n,loc,rot,w in (('front',(0,-4,.55),(P,0,0),.8),('side',(4,-.12,.55),(P,0,P),.8),('back',(0,4,.55),(P,0,2*P),.8)):
    cd=bpy.data.cameras.new(n); cd.type='ORTHO'; H=1.16; cd.ortho_scale=max(w,H); o=bpy.data.objects.new(n,cd); s.collection.objects.link(o); o.location=loc; o.rotation_euler=Euler(rot); s.camera=o; r.resolution_x=round(w*2000); r.resolution_y=round(H*2000); r.filepath=os.path.join(os.path.abspath(out),n+'.png'); t=time.time(); bpy.ops.render.render(write_still=True); print('ORTHO',n,round(time.time()-t,1),flush=True)
