"""Camera of S25 from the cushion seams, then valance / lever / knob / rail positions by ray casting on the side."""
import pickle,numpy as np,curves as cu
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
CC,CM,T,phi,J0=pickle.load(open('../refs/cushion.pkl','rb')); Rp=Rot.from_euler('x',phi)
lev=lambda X:(lambda q:np.c_[q[:,0],-q[:,1],q[:,2]])(Rp.apply(np.atleast_2d(X)-J0))
s=lambda p:np.array([(1180+.48*a,.48*b) for a,b in p],float)
def dens(p,n=60): p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,d[-1],n); return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
TR=dict(cc=[(330,15),(460,35),(570,60),(690,90),(800,125),(900,160),(1000,210),(1090,270),(1180,340),(1280,405),(1380,480),(1495,585)],
cd=[(210,100),(370,143),(520,180),(710,237),(905,315),(1030,385),(1145,462),(1245,545),(1345,635),(1450,728)],
cu=[(145,235),(200,290),(300,330),(440,370),(560,400),(680,435),(800,485),(920,550),(1040,625),(1160,720),(1290,830),(1400,920),(1500,1005)],
cb=[(135,330),(200,420),(290,500),(400,565),(560,640),(700,705),(850,790),(1000,860),(1200,935),(1500,1030)],
cp=[(330,15),(270,40),(215,85),(165,160),(145,235),(135,330)])
TR={k:dens(s(v)) for k,v in TR.items()}; H=1267
L={k:lev(cu.basis(len(C),np.linspace(0,1,300))@C) for k,C in CC.items()}
L={k:np.c_[v[:,0],-v[:,1],v[:,2]] for k,v in L.items()} # x, rearward, up
def cam(eye,tgt,f): 
    z=tgt-eye; z=z/np.linalg.norm(z); x=np.cross(z,[0,0,1.]); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.stack([x,y,z]); return np.r_[f/1000,Rot.from_matrix(R).as_rotvec(),-R@eye/1000]
pr=lambda x,X:cu.project(np.r_[x[0]*1000,x[1:4],x[4:7]*1000,0,0,0],X,H)
def res(x,wk=.15,fsc=None):
    o=[]
    for k,p in TR.items():
        u=pr(x,L[k]); d,i=cKDTree(u).query(p); w=1 if k in('cc','cd') else wk; o.append(((u[i]-p)*w).ravel())
    # end anchors: front ends of cc/cd
    o.append((pr(x,L['cc'][:1])-s([(330,15)])).ravel()*.5); o.append([(x[0]-1.5)*4]); return np.concatenate(o)
if __name__=='__main__':
    best=None; rng=np.random.default_rng(0)
    for i in range(24):
        eye=np.array([rng.uniform(600,1300),-rng.uniform(500,1300),rng.uniform(300,1000)]); x0=cam(eye,np.array([250,-250,0.]),rng.uniform(1200,2600))
        try: o=least_squares(res,x0,loss='soft_l1',f_scale=5,max_nfev=60,x_scale='jac')
        except Exception: continue
        if best is None or o.cost<best.cost: best=o
    o=least_squares(res,best.x,loss='soft_l1',f_scale=2,max_nfev=300); x=o.x; R=Rot.from_rotvec(x[1:4]).as_matrix(); print('cost',o.cost,'f',x[0]*1000,'eye',np.round(-R.T@x[4:7]*1000))
    for k,p in TR.items(): u=pr(x,L[k]); d,_=cKDTree(u).query(p); print(k,'med %.1f p90 %.1f'%(np.median(d),np.percentile(d,90)))
    np.save('../refs/s25.npy',x)
