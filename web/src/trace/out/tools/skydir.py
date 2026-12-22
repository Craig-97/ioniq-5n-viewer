# skydir.py CAPDIR GT.PY
# which way round does Cycles hang the surroundings that gt.py builds? look at bare sky in known directions, compare with the captured numbers
import os,bpy,numpy as np,math,re,sys
from mathutils import Vector
cap=sys.argv[1]; TINT=1.
src=open(sys.argv[2]).read().split('\n'); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
i=[k for k,l in enumerate(src) if l.startswith('a=np.fromfile(cap')][0]; j=[k for k,l in enumerate(src) if l.startswith('s=C[')][0]
import os; os.environ.setdefault('TINT','1')
exec('\n'.join(src[i:j]).replace("w=bpy","w=bpy"))
A=np.fromfile(cap+'/sky.f32','f4').reshape(256,512,4)[...,:3]
def expect(d): # three axes
    az=math.atan2(d.x,-d.z); el_=math.asin(d.y); y=int((el_/math.pi+.5)*256); x=int((az/(2*math.pi)+.5)*512); return np.array([A[min(255,max(0,y+q)),(x+p)%512] for q in range(-3,4) for p in range(-3,4)]).mean(0)
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.resolution_x=sc.render.resolution_y=16; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='32'
c=bpy.data.cameras.new('c'); c.angle=math.radians(5); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
for az in (-150,-105,-60,-20,20,60,105,150):
    a=math.radians(az); e=math.radians(25); d=Vector((math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e))); b=Vector((d.x,-d.z,d.y))
    co.rotation_euler=b.to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.join(cap,'_sd.exr'); bpy.ops.render.render(write_still=True)
    q=bpy.data.images.load(sc.render.filepath,check_existing=False); q.colorspace_settings.name='Non-Color'; g=np.array(q.pixels[:]).reshape(-1,4)[:,:3].mean(0)
    print('DIR az %4d  captured %s  Cycles sees %s  captured at the opposite side %s'%(az,np.round(expect(d),2),np.round(g,2),np.round(expect(Vector((-d.x,d.y,-d.z))),2)))
