import numpy as np,trimesh; from shade import *; from scipy.optimize import least_squares
g=trimesh.load('../../assets/seat_lo.glb',process=False); names={}
VV=[]
for n in g.graph.nodes_geometry:
    T,k=g.graph[n]; m=g.geometry[k]; v=np.asarray(m.vertices,float)/65535; v=v@T[:3,:3].T+T[:3,3]; v=np.stack([v[:,0],-v[:,2],v[:,1]],1)*1000; mt=m.visual.material.name if hasattr(m.visual,'material') else '?'; names.setdefault(mt,[]).append(v)
print({k:sum(map(len,v)) for k,v in names.items()})
S=None
for k in names:
    if 'satin' in k or 'trim' in k or 'bezel' in k: print(k,np.concatenate(names[k]).min(0).round(),np.concatenate(names[k]).max(0).round())
S=np.concatenate(names['satin']); c=np.array(J['cams']['F']); Rm_=R.from_rotvec(c[:3])
def prj(X): q=Rm_.apply(X-c[3:6]); return np.stack([750+c[6]*q[:,0]/q[:,2],c[7]+c[6]*q[:,1]/q[:,2]],1)
piv=np.array([0,60,280.])
def pose(X,dy,dz,rec,sx,dx=0): a=np.radians(rec); y,z=X[:,1]-piv[1],X[:,2]-piv[2]; return np.stack([X[:,0]+sx*371+dx,piv[1]+np.cos(a)*y+np.sin(a)*z+dy,piv[2]-np.sin(a)*y+np.cos(a)*z+dz],1)
def soft(v,s): w=np.exp((v-v.max())*s) ; return (v*w).sum()/w.sum()
T={-1:dict(u=957*1.25,uc=1100*1.25,t=457*1.25,b=561*1.25),1:dict(u=333*1.25,uc=150*1.25,t=427*1.25,b=521*1.25)}
def feat(p,sx):
    q=prj(pose(S,*p[:3],sx,p[3] if len(p)>3 else 0)); u=-sx*0+ (soft(-q[:,0],2)*-1 if sx<0 else soft(q[:,0],2)); uc=T[sx]['uc']; w=np.exp(-((q[:,0]-uc)/12)**2); i=w>.05
    if i.sum()<3: return np.array([u,0,0])
    return np.array([u,-soft(-q[i,1],1),soft(q[i,1],1)])
for sx in (-1,1):
    t=T[sx]; tgt=np.array([t['u'],t['t'],t['b']]); best=None
    for d0 in (0,60,120): 
        f=lambda p:np.r_[feat(p,sx)-tgt,(p[2]-0)/3]; r=least_squares(f,[d0,0,0],diff_step=1e-3,x_scale=[30,30,2]); best=r if best is None or r.cost<best.cost else best
    print('passenger' if sx<0 else 'driver',best.x.round(1),feat(best.x,sx)-tgt,best.cost)
