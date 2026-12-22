"""photocam.py file.blend outdir spp view[,view]: render through the solved photo cameras and put next to / blended with the photo."""
import sys,os,numpy as np,pickle,time
sys.argv,ARG=sys.argv[:1],sys.argv[1:]
import geo,grid
from scipy.spatial.transform import Rotation as Rot
_CB=pickle.load(open('../refs/cutba.pkl','rb'))['CAM']
A=(geo.TILT*geo.Rp).as_matrix(); b=-A@geo.J0-[0,0,geo.FLOOR]; Hh=dict(K28=1267,B56=1267,S12=1267,G=1425,U57R=1268,U57L=1268,K54L=1267,S13=1267,K25=1267,U30=1267,U51=1267)
BOX=dict(S12s=(1440,60,1740,500),S12z=(1420,0,1860,520),B56z=(480,880,1160,1267),B56y=(1150,60,1650,620),Gz=(740,300,1260,760),K25z=(130,470,880,860),U30z=(500,460,980,730),U51z=(440,740,1200,1240),U51y=(1480,380,1840,800),K25=(100,400,1500,900),U30=(480,440,1850,1267),U51=(420,360,1900,1267),U57w=(1180,380,1660,560),B56=(480,0,1900,1267),K28=(0,300,1000,1267),S12=(600,0,1900,1267),G=(200,300,1500,1425),U57R=(900,0,1900,1268),S13=(330,930,1300,1267),K54L=(1000,60,1600,620))
def setcam(bpy,scn,v,box,W):
    v0=v; v={'U57w':'U57R'}.get(v,v).rstrip('zys'); c={**geo.CAM,**_CB,'S13':geo.CM['S13']}[v]; R=Rot.from_rotvec(c[1:4]).as_matrix(); ctr=A@(-R.T@c[4:7])+b; Rw=(A@R.T); M=np.eye(4); M[:3,0]=Rw[:,0]; M[:3,1]=-Rw[:,1]; M[:3,2]=-Rw[:,2]; M[:3,3]=ctr*1e-3
    cd=bpy.data.cameras.new('photo_'+v); o=bpy.data.objects.new('photo_'+v,cd); scn.collection.objects.link(o); from mathutils import Matrix; o.matrix_world=Matrix(M.tolist()); x0,y0,x1,y1=box; w=x1-x0; cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=c[0]/w*36; cd.shift_x=-((950+c[8])-(x0+x1)/2)/w; cd.shift_y=((Hh.get(v,1267)/2+c[9])-(y0+y1)/2)/w; cd.clip_start=.01; return o
if __name__=='__main__':
    import bpy; from PIL import Image
    f,out,spp,views=ARG[:4]; W=int(ARG[4]) if len(ARG)>4 else 800; os.makedirs(out,exist_ok=True); bpy.ops.wm.open_mainfile(filepath=f); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=int(spp); s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.render.film_transparent=True; s.render.use_persistent_data=False
    bpy.data.objects['Studio cyclorama'].visible_camera=False; root=next(o for o in s.objects if o.type=='EMPTY')
    if 'only' in ARG: pass
    for v in views.split(','):
        bx=BOX[v]; o=setcam(bpy,s,v,bx,W); root.scale=(-1,1,1) if v[:3]=='U57' else (1,1,1); s.camera=o; s.render.resolution_x=W; s.render.resolution_y=round(W*(bx[3]-bx[1])/(bx[2]-bx[0])); s.render.filepath=os.path.abspath(f'{out}/{v}.png'); s.render.image_settings.color_mode='RGBA'; t=time.time(); bpy.ops.render.render(write_still=True)
        r=Image.open(s.render.filepath); ph=grid.small({'U57R':'U57','U57w':'U57','K54L':'K54'}.get(v,v).rstrip('zys')); S=ph.width/1900; ph=ph.crop([int(q*S) for q in bx]).resize(r.size,Image.LANCZOS); bgd=Image.new('RGB',r.size,(150,150,150)); bgd.paste(r,(0,0),r); ov=ph.copy(); m=r.split()[3].point(lambda a:a//2); ov.paste(r.convert('RGB'),(0,0),m)
        sh=Image.new('RGB',(r.width*3,r.height)); [sh.paste(i,(k*r.width,0)) for k,i in enumerate((ph,bgd,ov))]; sh.save(f'{out}/cmp_{v}.jpg',quality=90); print('CMP',v,'%.1fs'%(time.time()-t),flush=True)
