# gt.py CAPDIR SITE OUT [samples] : the same cabin, light and cameras in Cycles (light paths followed properly); writes linear pictures
import bpy,sys,json,numpy as np,math,os
from mathutils import Matrix,Vector
cap,site,out=sys.argv[1:4]; spp=int(sys.argv[4]) if len(sys.argv)>4 else 96; TINT=float(os.environ.get('TINT','.74')); only=os.environ.get('VIEWS')
C=json.load(open(cap+'/cap.json')); MT=json.load(open(cap+'/mats.json'))['M']; hand=-1 if C['hand']=='right' else 1
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
B=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))     # three -> blender
def load(f):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); return [o for o in bpy.data.objects if o not in a]
def put(o,M): o.matrix_world=B@M@B.inverted()@o.matrix_world
cab=load(site+'/assets/cabin.glb'); WX=.3716
by={}
for o in cab: by[o.name.split('.')[0]]=o
for n,o in by.items():
    if n in('driver','hands','shoes','arm_u','arm_l'): bpy.data.objects.remove(o); continue
    if n in('wheel','rim'): put(o,Matrix.Translation((hand*(.371+WX),0,0)))
    elif n=='centre': put(o,Matrix.Translation((hand*.371,0,0)))
    else: put(o,Matrix.Translation((hand*.371,0,0))@Matrix.Diagonal((hand,1,1,1)))
seat=load(site+'/assets/seat.glb'); oth=load(site+'/assets/seat_lo.glb')
for o in oth: put(o,Matrix.Translation((hand*2*.371,0,.07)))
# materials
sm={v:k for k,v in {}.items()}
SEAT=dict(leather=((.0225,.023,.0245),.5),leather_rear=((.017,.017,.018),.55),alcantara=((.02,.0205,.022),.95),alcantara_plain=((.02,.0205,.022),.95),felt=((.012,.012,.0125),1),satin=((.27,.275,.29),.33),gloss=((.005,.005,.0056),.14),plate=((.0075,.0075,.0085),.2),badge=((.74,.75,.77),.34),plastic=((.0135,.0137,.0142),.55),steel=((.028,.028,.03),.36),press_red=((.8,.045,.018),.36),thread_blue=((.27,.52,.8),.55),thread_dark=((.03,.031,.034),.6),logo_white=((.6,.6,.6),.3),logo_red=((.6,.01,.015),.3))
gone=[]; seen={}
for m in list(bpy.data.materials):
    n=m.name.split('.')[0]; q=MT.get('c:'+n); isseat=any(m.name==s.material.name for o in seat+oth for s in o.material_slots if s.material); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial')
    if not isseat and (n in('glass','mirror') or n.startswith('dec') or (q and q['transparent'])):
        t=nt.nodes.new('ShaderNodeBsdfTransparent' if n!='mirror' else 'ShaderNodeBsdfGlossy'); nt.links.new(t.outputs[0],o_.inputs[0]); gone.append(n); continue
    b=nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0],o_.inputs[0]); met=0; em=None
    if isseat and n in SEAT: col,r=SEAT[n]; met=1 if n=='satin' else .55 if n=='badge' else .35 if n=='steel' else 0
    elif q:
        col=q.get('color') or (.02,)*3; r=.6 if q.get('rough') is None else q['rough']; met=q.get('metal') or 0
        if q.get('map'): col=[a*c for a,c in zip(col,q['map'])]
        if q.get('rmap'): r*=q['rmap'][1]
        r=.4+(r-.4)*.65 if r>.4 else r
        if q.get('emissive') and max(q['emissive'])>0 and q.get('ei'): em=[a*(q['emap'][i] if q.get('emap') else 1)*q['ei'] for i,a in enumerate(q['emissive'])]
    else: col,r=(.02,)*3,.6; seen[n]=1
    b.inputs['Base Color'].default_value=(*[max(0,min(1,c)) for c in col],1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=met
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=1
print('left out',sorted(set(gone))[:9],'unknown',list(seen)[:9])
# light: what the car stands in, seen through tinted glass
a=np.fromfile(cap+'/sky.f32','f4').reshape(256,512,4)[...,:3]*TINT      # row 0 = straight down; dir = (sin a cos e, sin e, -cos a cos e)
H,W=256,512; v,u=np.mgrid[0:H,0:W]; el=((v+.5)/H-.5)*np.pi; az=((u+.5)/W-.5)*2*np.pi     # blender: u=.5 -> -Y? direction = (-cos?..): build by sampling
# Blender equirectangular: u = atan2(y,-x)/(2pi)+.5, v = asin(z)/pi+.5  -> for each pixel, its direction
th=((u+.5)/W-.5)*2*np.pi; bx=np.cos(th)*np.cos(el); by_=-np.sin(th)*np.cos(el); bz=np.sin(el); tx,ty,tz=bx,bz,-by_
aa=np.arctan2(tx,-tz); ee=np.arcsin(np.clip(ty,-1,1)); import cv2; img=cv2.remap(a,((aa/(2*np.pi)+.5)*W-.5).astype('f4'),((ee/np.pi+.5)*H-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
im=bpy.data.images.new('sky',W,H,float_buffer=True,is_data=True); im.pixels.foreach_set(np.dstack([img,np.ones((H,W),'f4')]).ravel().astype('f4')); im.pack()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; e=w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image=im; w.node_tree.links.new(e.outputs[0],w.node_tree.nodes['Background'].inputs[0]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512
s=C['sun']; L=bpy.data.lights.new('sun','SUN'); L.energy=1; L.color=[c*TINT*math.pi for c in (2.62,2.24,1.72)]; L.angle=math.radians(.53); lo=bpy.data.objects.new('sun',L); sc.collection.objects.link(lo); d=Vector((s[0],-s[2],s[1])).normalized(); lo.rotation_euler=d.to_track_quat('Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=4; sc.cycles.glossy_bounces=3; sc.cycles.transparent_max_bounces=16; sc.cycles.caustics_reflective=False; sc.cycles.sample_clamp_indirect=3; sc.render.threads_mode='FIXED'; sc.render.threads=2
sc.render.resolution_x,sc.render.resolution_y=C['PW'],C['PH']; sc.render.film_transparent=True; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'
for i,vw in enumerate(C['views']):
    if only and str(i) not in only: continue
    ey,tg,fov=vw.split('>'); ey=Vector([float(q)/1000 for q in ey.split(',')]); tg=Vector([float(q)/1000 for q in tg.split(',')])   # seat axes are blender's own: x, y rearward, z up
    c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.angle=math.radians(float(fov)); c.clip_start=.02; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); co.location=ey; co.rotation_euler=(tg-ey).to_track_quat('-Z','Y').to_euler(); sc.camera=co
    sc.render.filepath=f'{out}/g{i}.exr'; bpy.ops.render.render(write_still=True)
