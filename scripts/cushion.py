"""Cushion: cameras of S13/U55/U56 from the dash displays, cushion seam curves in the backrest frame via the refined B56 camera."""
import numpy as np, pickle, cv2, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import traces, curves as cu, ba2
# ---------- display mm map from S13
s=.28; q=lambda x,y:(1040+s*x,340+s*y); L=lambda x,y:(640+440/1500*x,330+440/1500*y); r=lambda x,y:(1330+x*.086667,340+y*.086667)
M=dict(wl=(-49.5,16.1),wr=(8.7,16.1),knR=(23.4,-2.8),tkR=(13.3,-2.8),knL=(-64.4,-3.0),tkL=(-54.8,-3.1),circC=(36.1,35.3),lapL=(35.9,-18.6),txN=(-69,35.5))
S13=dict(wl=q(513,244),wr=q(755,247),knR=q(813,326),tkR=q(775,324),knL=q(450,324),tkL=q(491,324),circC=q(866,165),lapL=q(861,391),txN=q(432,163))
H,_=cv2.findHomography(np.float32([S13[k] for k in M]),np.float32([M[k] for k in M]))
f_=lambda p:cv2.perspectiveTransform(np.float32([[p]]),H)[0,0]
S13ex=dict(uL=(1078.4,392.1),uR=(1116.2,392.1),nTR=r(430,622),nBR=r(248,1005),nwTR=r(530,678),nBL=q(927,306)); S13cl=dict(lv=L(620,316),zero=L(618,367),mot=L(148,228),bat=L(143,418),frb=L(110,303),gL=L(388,440),lim=L(358,330))
for k,p in S13ex.items(): M[k]=tuple(f_(p))
Mc={k:f_(p) for k,p in S13cl.items()}
a=lambda x,y:(740+.24*x,180+.24*y); b=lambda x,y:(1100+.306667*x,240+.306667*y); c=lambda x,y:(920+.173333*x,290+.173333*y); d=lambda x,y:(1160+.226667*x,310+.226667*y)
U56=dict(wl=a(496,319),wr=a(722,344),knR=a(779,452),tkR=a(740,447),knL=a(440,407),tkL=a(476,411),circC=a(830,255),lapL=a(831,545),txN=a(418,211),uL=a(164,212),uR=a(279,226),nTR=a(1145,322),nBR=a(1087,470),nwTR=a(1182,349),nBL=a(893,443))
U55=dict(knR=c(781,596),lapL=c(818,703),uL=c(243,328),uR=c(347,340),nTR=c(1150,425),nBR=c(1075,605),nwTR=c(1180,453),nBL=c(893,578))
U56c=dict(lv=b(697,304),zero=b(689,367),mot=b(206,150),bat=b(188,356),frb=b(162,219),gL=b(437,445)); U55c=dict(lv=d(725,497),mot=d(267,326),bat=d(224,580),frb=d(216,415))
Hh=dict(S13=1267,U55=1268,U56=1268)
def pr(cam,X,h): return cu.project(cam,X,h)
def solve():
    def cams(x): return {v:np.r_[x[1+7*i]*1000,x[2+7*i:5+7*i],x[5+7*i:8+7*i]*1000,0,0,0] for i,v in enumerate(('S13','U55','U56'))}
    def res(x,full=False):
        Cm=cams(x); sh=x[0]*1000; out=[]; rep={}
        for v,(D,Dc) in dict(S13=({**S13,**S13ex},S13cl),U55=(U55,U55c),U56=(U56,U56c)).items():
            X=np.array([[M[k][0],0,M[k][1]] for k in D]+[[Mc[k][0]+(0 if v=='S13' else sh),0,Mc[k][1]] for k in Dc]); uv=np.array(list(D.values())+list(Dc.values())); e=pr(Cm[v],X,Hh[v])-uv; out.append(e.ravel()); rep[v]=np.round(np.hypot(*e.T),1)
        return (np.concatenate(out),rep) if full else np.r_[np.concatenate(out),(x[1]-1.5)*.3]
    x0=[.70]
    for v,f0,(D,Dc) in (('S13',1500,({**S13,**S13ex},S13cl)),('U55',1500,(U55,U55c)),('U56',1300,(U56,U56c))):
        X=np.array([[M[k][0],0,M[k][1]] for k in D]+[[Mc[k][0]+(0 if v=='S13' else 700),0,Mc[k][1]] for k in Dc],float); uv=np.array(list(D.values())+list(Dc.values()),float); K=np.array([[f0,0,950],[0,f0,Hh[v]/2],[0,0,1]],float)
        ok,rv,t=cv2.solvePnP(X,uv,K,None,flags=cv2.SOLVEPNP_IPPE); ok,rv,t=cv2.solvePnP(X,uv,K,None,rv,t,True); x0+=[f0/1000,*rv.ravel(),*(t.ravel()/1000)]
    o=least_squares(res,x0,loss='soft_l1',f_scale=.7,x_scale='jac',max_nfev=500); rr,rep=res(o.x,True); print('cluster shift %.0f'%(o.x[0]*1000)); 
    for v,cm in cams(o.x).items(): R=Rot.from_rotvec(cm[1:4]).as_matrix(); print(v,'f %.0f eye'%cm[0],np.round(-R.T@cm[4:7]),rep[v])
    return cams(o.x)
if __name__=='__main__': solve()
