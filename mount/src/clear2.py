"""Camera at the ends of its pan and tilt against the seat it sits on, and against the driver, the driver's seat and the console."""
import numpy as np,trimesh,pickle,json,sys; from kin import *; from mframe import *
from trimesh.proximity import closest_point
F=json.load(open('frame.json')); A=np.array(F['A']); b=np.array(F['b'])
part=lambda n:trimesh.load(f'stl/{n}.stl'); C=part('camera'); rng=2
Xc=np.vstack([C.vertices,trimesh.sample.sample_surface(C,1500,seed=2)[0]])
SS=pickle.load(open('seatS.pkl','rb')); 
def near(V,F): return trimesh.Trimesh(V,F,process=False)
seat=trimesh.util.concatenate([near(*v[:2]) for v in SS.values()]) ; c=seat.triangles_center; keep=(c[:,2]>-60)&(c[:,0]>60); seat=trimesh.Trimesh(seat.vertices,seat.faces[keep],process=False); seat.remove_unreferenced_vertices()
seat=trimesh.Trimesh(S2M(seat.vertices),seat.faces,process=False)
w=[]
job=sys.argv[1]
hs={'a':(-18,-9,0),'b':(9,18,27),'c':(36,45,54)}[job]
for h in hs:
  for ext in (0,60):
    for pan in (-90,-60,-30,0,30,60,90):
      for tilt in (-45,0,45):
        P=pose(h=h,ext=ext,pan=pan,tilt=tilt); X=trimesh.transform_points(Xc[::2],P['camera']); 
        if X[:,0].min()>170+0: pass
        d=closest_point(seat,X)[1].min(); w.append((round(float(d),1),h,ext,pan,tilt))
w.sort(); print(job,'camera to seat, closest five:',w[:5])
