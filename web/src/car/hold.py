"""cameras of the photos kept out of the fit: only the camera is solved, the car stays as it is"""
import json,sys,numpy as np,fit,ph; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(precision=1,suppress=True,linewidth=200)
X=json.load(open('fit.json'))['X']
def nd(n): return np.array(X[n.lstrip('-')])*[-1 if n[0]=='-' else 1,1,1]
def look(e,t):
    z=np.array(t,float)-e; z/=np.linalg.norm(z); x=np.cross(z,[0,0,1.]); x/=np.linalg.norm(x); return Ro.from_matrix(np.stack([x,np.cross(z,x),z])).as_rotvec()
def solve(k,M,starts,kpr=.02,cp=25):
    H=ph.size(k)[1]*750/ph.size(k)[0]; P=np.array([nd(n) for n in M]); Q=np.array(list(M.values()),float); best=None
    f=lambda c:np.r_[((fit.cam(np.repeat(c[None],len(P),0),P)-Q)).ravel(),(c[7]-H)/cp,(c[8]-750)/cp,c[9]/kpr]
    for e in starts:
        for fl in (1500,2500,4000):
            e_=np.array(e,float); c0=np.r_[look(e_,(0,1300,300)),e_,fl,H,750,0]
            try: s=least_squares(f,c0,x_scale=np.r_[.01,.01,.01,100,100,100,100,5,5,.01],loss='soft_l1',max_nfev=300)
            except Exception: continue
            if best is None or s.cost<best.cost: best=s
    c=best.x; e=np.linalg.norm(fit.cam(np.repeat(c[None],len(P),0),P)-Q,axis=1); return c,dict(zip(M,e))
R=dict(U11={'wf':(532,813),'wr':(891,820),'rgB':(982,630),'-rgB':(1237,630),'dmT':(736,656),'drT':(893,638),'tgT':(998,668),'antT':(1001,531)},
 O10={'-wf':(611,780),'-wr':(277,745),'-dmT':(448,571),'-drT':(323,564),'antT':(522,452),'lampR':(1106,661),'-lampR':(673,659)},
 B315={'-wf':(609,739),'-wr':(320,636),'-dmT':(463,502),'-drT':(353,489),'antT':(522,385),'lampR':(1036,635),'-lampR':(640,644)})
ST=dict(U11=[(4500,9000,500),(6000,10000,800)],O10=[(-4500,-6500,600),(-6500,-6500,600)],B315=[(-4500,-6000,1500),(-3500,-7000,2000)])
if __name__=='__main__':
    out={}
    for k in R: c,e=solve(k,R[k],ST[k]); out[k]=c.tolist(); print(k,c[3:7],c[7:],{n:round(float(v),1) for n,v in e.items()})
    json.dump(out,open('hold0.json','w'))
