"""The opening must be clear: shoot a dense grid of rays through both windows (rear->front) and report what blocks them, and where."""
import numpy as np,pickle,trimesh,geo,cutgeo as cg
M=pickle.load(open('../refs/mesh.pkl','rb')); names=[];V=[];F=[];o=0;T=[]
for m in M:
    f=np.asarray(m['f']) if not isinstance(m['f'],list) else None
    if f is None or f.shape[1]!=4: continue
    f=np.r_[f[:,[0,1,2]],f[:,[0,2,3]]]; V.append(m['v']);F.append(f+o);T+=[len(names)]*len(f);names.append(m['name']);o+=len(m['v'])
tm=trimesh.Trimesh(np.concatenate(V),np.concatenate(F),process=False); T=np.array(T)
# throat polygon = intersection of the measured loops, shrunk 1.5 mm
from shapely.geometry import Polygon,Point
P=None
for L in (cg.T3,cg.G4,cg.R5,cg.R6): q=Polygon(np.r_[L[:,[0,2]],(L[:,[0,2]]*[-1,1])[::-1]]).buffer(0); P=q if P is None else P.intersection(q)
P=P.buffer(-1.5); xs=np.arange(-172,173,3.); zs=np.arange(-10,40,2.); g=np.array([(x,z) for x in xs for z in zs if P.contains(Point(x,z)) and abs(x)>71])
A=geo.toW(np.c_[g[:,0],np.full(len(g),120.),g[:,1]],'S'); B=geo.toW(np.c_[g[:,0],np.full(len(g),-120.),g[:,1]],'S'); d=B-A; loc,ir,it=tm.ray.intersects_location(A,d/np.linalg.norm(d,axis=1)[:,None]); k=np.linalg.norm(loc-A[ir],axis=1)<240; blocked=np.unique(ir[k]); print('rays through the two windows:',len(g),'| blocked:',len(blocked))
import collections; print(collections.Counter(names[T[i]] for i in it[k]).most_common(8))
