import sys,pickle,numpy as np; from mframe import *; from kin import *; from scipy.spatial import cKDTree
S=pickle.load(open('seatS.pkl','rb')); skip=('cushion','rail','base','cross','valance','bracket','height','lever','recline','buckle','icon')
V=[]
for k,(v,f) in S.items():
    if k.startswith(skip): continue
    m=trimesh.Trimesh(S2M(v.astype(float)),f,process=False); c=m.triangles_center; near=np.linalg.norm(c-[0,-25,0],axis=1); 
    for r0,r1,den in ((0,95,1.2),(95,330,.12)):
        s=(near>=r0)&(near<r1)
        if s.any(): q=trimesh.Trimesh(m.vertices,m.faces[s],process=False); V.append(q.sample(int(q.area*den)+1,seed=2))
V=np.concatenate(V); K=cKDTree(V); print(len(V),'seat samples')
rng=np.random.default_rng(0); parts={}
for n in ('front_plate','rear_plate','front_pad','rear_pad','arm','slider','clamp_bar','head','fork','camera','knob'):
    m=trimesh.load(f'stl/{n}.stl'); parts[n]=np.r_[m.sample(12000,seed=1),m.vertices[:6000]]
def gap(n,M):
    p=parts[n]@M[:3,:3].T+M[:3,3]; d,i=K.query(p,distance_upper_bound=60,workers=2); j=d.argmin(); return (d[j],p[j]) if np.isfinite(d[j]) else (99,None)
P=pose()
for n in ('front_plate','rear_plate','front_pad','rear_pad'):
    g,p=gap(n,P[n]); print(n,'min gap %.1f'%g,p.round(0))
worst={}
for h in range(-18,55,9):
    for e in (0,30,60):
        P=pose(h,e)
        for n in ('arm','slider','clamp_bar','head','fork','camera','knob'):
            g,p=gap(n,P[n]); 
            if g<worst.get(n,(99,))[0]: worst[n]=(g,h,e,p.round(0))
for n,w in worst.items(): print(n,'closest %.1f mm at height %d deg, extension %d'%w[:3],w[3])
