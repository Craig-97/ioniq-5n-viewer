"""Path-traced pictures of the scanned trees for the page's tree cards: eight bearings each, lit by our sun and by our sky apart.
tree_shots.py GLTF OBJECT|- OUTPREFIX WIDTH_PER_HEIGHT TURN   -> OUTPREFIX_sun_i.exr, _sky_i.exr (i = bearing of the camera as seen from the tree, 45 deg steps from north, clockwise)"""
import bpy,sys,math,time,os,numpy as np
from mathutils import Vector
f,name,out,asp,turn=sys.argv[-5:]; asp=float(asp); t0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); sc=bpy.context.scene
if name.startswith('CLUMP'):          # many scanned tufts of long grass, grown together
    import random; q=random.Random(int(name[5:])); src=[o for o in bpy.data.objects if o.type=='MESH' and '_tall' in o.name]; low=[o for o in bpy.data.objects if o.type=='MESH' and '_mid' in o.name]; new=[]
    for k in range(46):
        s=q.choice(src if k%5 else low); c=s.copy(); c.data=s.data.copy(); r=.36*math.sqrt(q.random()); a=q.random()*6.283; c.rotation_mode='XYZ'; c.location=(r*math.cos(a)*1.25,r*math.sin(a),0); c.rotation_euler=(q.uniform(-.2,.2),q.uniform(-.2,.2),q.random()*6.283); z=q.uniform(.7,1.3)*(1-.5*r/.36*q.random()); c.scale=(z,z,z*1.15); sc.collection.objects.link(c); new.append(c)
    bpy.context.view_layer.update()
    for o in bpy.context.selected_objects: o.select_set(False)
    for c in new: c.select_set(True)
    bpy.context.view_layer.objects.active=new[0]; bpy.ops.object.join(); new[0].name='clump'; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); name='clump'
ob=[o for o in bpy.data.objects if o.type=='MESH' and (name=='-' or o.name.startswith(name))][0]
for o in list(bpy.data.objects):
    if o is not ob: bpy.data.objects.remove(o)
ob.location=(0,0,0); ob.rotation_euler=(ob.rotation_euler.x,0,math.radians(float(turn))) if ob.rotation_mode!='QUATERNION' else (0,0,0)
if ob.rotation_mode=='QUATERNION': ob.rotation_mode='XYZ'; ob.rotation_euler=(0,0,math.radians(float(turn)))
bpy.context.view_layer.update(); c=np.array([ob.matrix_world@Vector(v) for v in ob.bound_box]); lo,hi=c.min(0),c.max(0); ctr=(lo+hi)/2; H=hi[2]; print('size',(hi-lo).round(2))
for m in ob.data.materials:          # leaves let light through
    nt=m.node_tree; p=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; print(m.name,m.blend_method if hasattr(m,'blend_method') else '')
    if any(k in m.name for k in('leaves','twig','grass')):
        src=p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None; out_=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.38; hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.15; hs.inputs['Value'].default_value=1.35
        if src: nt.links.new(src,hs.inputs['Color']); nt.links.new(hs.outputs[0],tr.inputs['Color'])
        nt.links.new(p.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2])
        al=p.inputs['Alpha']
        if al.links: a_=al.links[0].from_socket; tp=nt.nodes.new('ShaderNodeBsdfTransparent'); m2=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(a_,m2.inputs[0]); nt.links.new(tp.outputs[0],m2.inputs[1]); nt.links.new(mx.outputs[0],m2.inputs[2]); nt.links.new(m2.outputs[0],out_.inputs['Surface'])
        else: nt.links.new(mx.outputs[0],out_.inputs['Surface'])
        p.inputs['Roughness'].default_value=.6
g=bpy.data.meshes.new('g'); g.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('g',g); sc.collection.objects.link(go); gm=bpy.data.materials.new('g'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.07,.10,.035,1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1; g.materials.append(gm); go.visible_camera=False
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.sensor_fit='VERTICAL'; cam.data.ortho_scale=H*1.02; cam.data.clip_end=500
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sc.collection.objects.link(sun); sun.data.angle=.0093; S=Vector((-0.58523,-0.64997,0.48481)); sun.rotation_euler=S.to_track_quat('Z','Y').to_euler(); sun.data.color=(1,2.24/2.62,1.72/2.62); sun.data.energy=2.62*math.pi
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.47,.58,.77,1)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=int(os.environ.get('SPP',48)); cy.use_denoising=False; cy.max_bounces=6; cy.transparent_max_bounces=32; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS',3)); sc.render.film_transparent=True; sc.render.resolution_y=512; sc.render.resolution_x=256; sc.render.pixel_aspect_x=asp*2; sc.render.use_persistent_data=True; cam.data.sensor_fit='VERTICAL'
sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.render.image_settings.color_mode='RGBA'
if asp*2<1: sc.render.pixel_aspect_x=1; sc.render.pixel_aspect_y=1/(asp*2)
# x east, y north (three.js: -z).  bearing i: the camera stands to the north, north-east, east ... of the tree
for mode in('sun','sky'):
    sun.hide_render=mode=='sky'; bg.inputs[1].default_value=0 if mode=='sun' else 1.
    for i in [int(x) for x in os.environ.get('SIDES','0,1,2,3,4,5,6,7').split(',')]:
        a=math.radians(45*i); d=Vector((math.sin(a),math.cos(a),.05)).normalized(); cam.location=Vector((ctr[0],ctr[1],H*.51))+d*100; cam.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sc.render.filepath=f'{out}_{mode}_{i}.exr'; bpy.ops.render.render(write_still=True)
    print(mode,'%.0f s'%(time.time()-t0),flush=True)
