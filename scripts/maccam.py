"""Solve cameras of the three cut-out macros (K25, U30 front; U51 rear) from the solved outline curves + N badge."""
import numpy as np,pickle,curves as cu,grid
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
from PIL import Image
import cv2
C,CAM,_=pickle.load(open('../refs/curves.pkl','rb')); LG=pickle.load(open('../refs/logo.pkl','rb'))['out']
def full(n): X=cu.basis(len(C[n]),np.linspace(0,1,400))@C[n]; return np.r_[X[::-1]*[-1,1,1],X] 
def dens(p,n=120): p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,d[-1],n); return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
TF=dict(K25=(100,380,1.2),U30=(480,440,1370/1500),U51=(420,360,1480/1500)); Hh=dict(K25=1267,U30=1267,U51=1267)
u_=lambda v,p:np.array(p,float)*TF[v][2]+TF[v][:2]
fl=lambda i:[LG[i][0],-1.4,LG[i][1]]; P={}; 
P['K25']=[(fl(0),(722,259)),(fl(1),(757,170)),(fl(15),(863,153)),(fl(16),(917,150)),(fl(18),(952,157)),(fl(19),(912,256)),(fl(29),(770,258)),([-58.8,0,0],(612,284)),([-65.1,0,31.5],(586,149))]
P['U30']=[(fl(0),(613,300)),(fl(1),(650,228)),(fl(15),(745,257)),(fl(16),(793,285)),(fl(18),(823,303)),(fl(19),(777,382)),(fl(29),(652,320)),([-58.8,0,0],(527,270)),([-65.1,0,31.5],(515,152)),([58.8,0,0],(945,485)),([65.1,0,31.5],(990,352))]
P['U51']=[([29.9,47.9,4.4],(860,478)),([20.6,47.9,26.4],(902,352)),([-26.3,47,27],(1075,268)),([-16.6,48,4.4],(1035,395)),([17.6,48,4.5],(908,458)),([-18.4,46.6,29],(1050,272)),([-6.5,46.6,29],(1005,297))]
OL=dict(K25=('tr',[(1400,50),(1250,42),(1100,45),(950,52),(800,62),(650,75),(540,85),(440,95),(350,110),(250,137),(170,170),(130,190),(100,225),(70,270),(50,310),(48,335),(60,360),(85,378),(110,382),(200,378),(350,370),(500,365),(700,360),(900,360),(1100,363),(1300,366),(1490,370)]),
U30=('tr',[(1200,905),(1150,850),(1050,760),(950,675),(850,605),(750,540),(650,478),(550,420),(450,368),(350,325),(250,297),(160,280),(90,274),(55,250),(42,215),(60,160),(90,100),(130,75),(190,55),(250,46),(310,46),(370,55),(410,72),(435,90),(500,118),(600,162),(750,228),(900,290),(1000,325),(1110,370),(1150,395),(1220,450),(1290,520),(1350,600),(1400,680),(1440,770),(1460,830),(1465,900)]),
U51=('rt',[(46,810),(60,700),(90,620),(130,570),(200,528),(300,480),(450,420),(600,370),(800,310),(1000,240),(1180,150),(1250,90),(1320,55),(1380,40),(1410,40),(1412,90),(1400,180),(1390,240),(1330,320),(1250,400),(1150,455),(1000,530),(850,610),(700,690),(550,760),(400,815),(250,862),(170,875),(110,878),(70,865),(48,840),(46,810)]))
def solve(v,crop):
    X=np.array([a for a,_ in P[v]],float); uv=u_(v,[b for _,b in P[v]]); n,ol=OL[v]; ol=dens(u_(v,ol),160); L=full(n); best=None
    pr=lambda x,Y:cu.project(np.r_[x[0]*1000,x[1:4],x[4:7]*100,x[7],x[8:10]*100],Y,Hh[v])
    def res(x,wc=.5):
        u=pr(x,L); d,i=cKDTree(u).query(ol); return np.r_[(pr(x,X)-uv).ravel()*1.,((u[i]-ol)*wc).ravel(),(x[0]-2.4)*1.,x[7]*8,x[8:10]*(3 if crop else 40)]
    for f0 in (1300,1900,2600,4000):
        K=np.array([[f0,0,950],[0,f0,Hh[v]/2],[0,0,1]],float); ok,r,t=cv2.solvePnP(X,uv,K,None,flags=cv2.SOLVEPNP_SQPNP); 
        if not ok: continue
        x0=np.r_[f0/1000,r.ravel(),t.ravel()/100,0,0,0]; o=least_squares(res,x0,loss='soft_l1',f_scale=3,x_scale='jac',max_nfev=200)
        if best is None or o.cost<best.cost: best=o
    x=best.x; c=np.r_[x[0]*1000,x[1:4],x[4:7]*100,x[7],x[8:10]*100]; R=Rot.from_rotvec(c[1:4]).as_matrix(); u=cu.project(c,L,Hh[v]); d,_=cKDTree(u).query(ol); e=np.hypot(*(cu.project(c,X,Hh[v])-uv).T)
    dep=(cu.project(c,X[:1],Hh[v]),); q=(X@R.T+c[4:7])[:,2].mean(); print(v,'f %.0f k1 %.3f pp %s eye %s px/mm %.2f'%(c[0],c[7],np.round(c[8:]),np.round(-R.T@c[4:7]),c[0]/q),'| outline med %.2f p90 %.2f px | points'%(np.median(d),np.percentile(d,90)),np.round(e,1)); return c
if __name__=='__main__':
    for v in TF: print(v,Image.open(grid.R+grid.V[v]).size)
    M={v:solve(v,crop=(v!='K25')) for v in TF}; pickle.dump(M,open('../refs/maccam.pkl','wb'))
