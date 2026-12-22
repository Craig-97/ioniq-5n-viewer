"""Cut-out bundle: outer outlines (front tr, rear rt) + macro cameras K25,U30,U51 against the already solved cameras."""
import numpy as np,pickle,sys,curves as cu,grid
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,median_filter,map_coordinates,gaussian_filter1d
from PIL import Image
Hh=dict(cu.Hh,K25=1267,U30=1267,U51=1267); _im={}
def img(v):
    k=v if v in grid.V else {'U57R':'U57','K54L':'K54'}[v]
    if k not in _im:
        im=Image.open(grid.R+grid.V[k]).convert('L'); W=3800; im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS); _im[k]=np.log(np.asarray(im).astype(float)/255+.02)
    return _im[k]
def dens(p,st=4.):
    p=np.array(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,d[-1],max(8,int(d[-1]/st))); return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
def snap(v,p,r=4.,sig=1.):
    p=dens(p); I=gaussian_filter(img(v),sig); q=np.c_[gaussian_filter1d(p[:,0],2,mode='nearest'),gaussian_filter1d(p[:,1],2,mode='nearest')]; t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; o=np.linspace(-r,r,int(8*r)+1); X=q[:,None]+n[:,None]*o[None,:,None]
    a=map_coordinates(I,[X[...,1]*2,X[...,0]*2],order=1,mode='nearest'); g=np.abs(np.gradient(a,axis=1))*np.exp(-(o/r)**2); g=gaussian_filter(g,(2,.5)); k=np.argmax(g,1); return q+n*median_filter(o[k],7)[:,None]
LG=pickle.load(open('../refs/logo.pkl','rb'))['out']; IX=[0,1,15,16,18,19,29]
crop=lambda x0,y0,s:(lambda p:np.array(p,float)*s+[x0,y0])
zK=crop(130,470,730/1500); xK=crop(100,380,1.2); xU=crop(480,440,1370/1500); zU=crop(510,460,470/1500); xR=crop(420,360,1480/1500); yN=crop(1240,600,.26908); zA=crop(440,760,740/1500); zB=crop(1500,380,340/1500); zS=crop(1015,415,325/1500); zG=crop(985,620,200/1500); z7=crop(1430,420,195/1500); yG=crop(1040,625,.0900*1.553); yS=crop(1200,455,145/1500*1.553); yC=crop(940,760,240/1500*1.553)
OL={'K25':('tr',np.r_[xK([(1400,50),(1250,42),(1100,45),(950,52),(800,62)]),zK([(1290,17),(1100,38),(965,52),(840,72),(720,98),(600,130),(470,168),(350,213),(270,253),(230,285),(200,325),(170,380),(130,450),(90,520),(67,570),(55,620),(60,660),(80,700),(105,725),(130,738)]),xK([(200,378),(350,370),(500,365),(700,360),(900,360),(1100,363),(1300,366),(1490,370)])]),
'U30':('tr',np.r_[xU([(1200,905),(1150,850),(1050,760),(950,675),(850,605),(750,540),(650,478),(550,420),(450,368),(350,325),(250,297)]),zU([(420,775),(300,755),(200,742),(130,722),(80,685),(40,635),(22,570),(30,500),(70,400),(120,290),(150,230),(200,190),(300,140),(420,100),(560,75),(700,67),(850,72),(960,85),(1030,110),(1100,150),(1160,195)]),xU([(500,118),(600,162),(750,228),(900,290),(1000,325),(1110,370),(1150,395),(1220,450),(1290,520),(1350,600),(1400,680),(1440,770),(1460,830),(1465,900)])]),
'U51':('rt',np.r_[zA([(60,770),(75,680),(105,590),(140,500),(180,430),(250,370),(350,310),(480,240),(600,180),(750,110),(900,45),(990,5)]),xR([(560,381),(700,340),(850,293),(1000,238),(1100,190)]),zB([(130,650),(300,575),(500,460),(700,345),(850,240),(1000,155),(1130,100),(1250,82),(1330,80),(1380,110),(1392,200),(1385,300)])]),}
OL['U51b']=('rt',np.r_[zB([(1300,1000),(1200,1130),(1050,1270),(900,1390),(780,1480)]),]); OL['U51c']=('rt',np.r_[xR([(1150,460),(1000,532),(850,612),(700,692)]),zA([(1420,570),(1250,635),(1050,690),(850,765),(650,830),(450,890),(330,922),(250,943),(190,945),(130,935),(80,900),(55,850),(50,790)])])
PT={'K25':[xK([p])[0] for p in [(722,259),(757,170),(863,153),(917,150),(952,157),(912,256),(770,258)]],'U30':[xU([p])[0] for p in [(613,300),(650,228),(745,257),(793,285),(823,303),(777,382),(652,320)]],'U51':[yN([p])[0] for p in np.array([(103,858),(252,408),(635,182),(787,110),(880,98),(752,557),(278,782)])*1.553*1.0]}
PT['U51']=[np.array(p)*260/966+[1240,600] for p in [(103,858),(252,408),(635,182),(787,110),(880,98),(752,557),(278,782)]]
PL={'K25':([-58.8,0,0],xK([(612,284)])[0]),'U30':([-58.8,0,0],xU([(527,270)])[0])}
if __name__=='__main__':
    C,CAM,_=pickle.load(open('../refs/curves.pkl','rb')); M=pickle.load(open('../refs/maccam.pkl','rb')); T=pickle.load(open('../refs/traces.pkl','rb'))
    Td=[(v,c,p,0) for v,c,s,p in T if c in('tr','rt')]+[(k[:3],c,snap(k[:3],p),1) for k,(c,p) in OL.items()]
    MV=['K25','U30','U51']; B=cu.basis(14,np.linspace(0,1,260)); S=np.array([1,.01,.01,.01,1,1,1,.01,1,1]); f0=dict(K25=1788,U30=1900,U51=1900)
    def full(c): X=B@c; return np.r_[X[::-1]*[-1,1,1],X]
    def un(x): return dict(tr=x[:42].reshape(14,3),rt=x[42:84].reshape(14,3)),{v:x[84+10*i:94+10*i]*S*[100,1,1,1,1,1,1,1,1,1] for i,v in enumerate(MV)},x[114:117]
    PP=float(sys.argv[1]) if len(sys.argv)>1 else 30.
    def bad(X): return X
    def res(x,full_=False):
        c,m,rb=un(x); L={k:full(v) for k,v in c.items()}; r=[]; st={}
        for v,cn,p,mac in Td:
            cam=m[v] if v in m else CAM[v]; X=L[cn]; u=cu.project(cam,X,Hh[v]); d,k=cKDTree(u).query(p); a=np.clip(k-1,0,None); b=np.clip(k+1,None,len(u)-1); t=u[b]-u[a]; t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; e=((u[k]-p)@np.zeros(2)) if 0 else (u[k]-p)[:,0]*-t[:,1]+(u[k]-p)[:,1]*t[:,0]; w=np.sqrt(60/len(p))*(1. if mac else 1.); r.append(e*w); st.setdefault((v,cn),[]).append(np.abs(e))
        for v in MV:
            X=np.c_[LG[IX,0],np.full(7,-1.4),LG[IX,1]] if v!='U51' else np.c_[-LG[IX,0]*rb[2],np.full(7,rb[0]*10),(LG[IX,1]-15)*rb[2]+15+rb[1]]
            e=cu.project(m[v],X,Hh[v])-PT[v]; r.append(e.ravel()*2); st[(v,'N')]=[np.hypot(*e.T)]
            if v in PL: e=cu.project(m[v],np.array([PL[v][0]],float),Hh[v])[0]-PL[v][1]; r.append(e); st[(v,'P')]=[np.hypot(*e[:,None])]
            r.append(np.r_[(m[v][0]-f0[v])/400,m[v][7]/.03,m[v][8:]/PP])
        for k,q in c.items():
            r.append(.25*np.diff(q,2,axis=0).ravel()*.4); r.append(.25*np.diff(q,3,axis=0).ravel()); r.append(100*np.r_[q[0,0],q[-1,0],q[1,1:]-q[0,1:],q[-2,1:]-q[-1,1:]]); r.append(((q-C[k])*[.05,.02,.05]).ravel())
        r.append([(rb[0]-4.65)*3,(rb[1]-1.2),(rb[2]-1)*50])
        return st if full_ else np.concatenate([np.ravel(a) for a in r])
    x0=np.r_[C['tr'].ravel(),C['rt'].ravel(),np.concatenate([np.r_[M[v][:8],0,0]/S/[100,1,1,1,1,1,1,1,1,1] for v in MV]),4.65,1.2,1.]
    # re-pose U51 with centred principal point from badge + outline seeds
    import cv2
    for i,v in enumerate(MV):
        X=np.c_[LG[IX,0],np.full(7,-1.4),LG[IX,1]] if v!='U51' else np.c_[-LG[IX,0],np.full(7,46.5),LG[IX,1]+1.2]; K=np.array([[f0[v],0,950],[0,f0[v],Hh[v]/2],[0,0,1]],float); best=None
        n,ob=OL[v]; Lx=full(C[n])
        ok,rs_,ts_,_e=cv2.solvePnPGeneric(X,np.array(PT[v]),K,None,flags=cv2.SOLVEPNP_IPPE if 0 else cv2.SOLVEPNP_SQPNP)
        for r_,t_ in zip(rs_,ts_):
            c=np.r_[f0[v],r_.ravel(),t_.ravel(),0,0,0]; pr=dens(ob); f=lambda q:np.r_[(cu.project(np.r_[c[0],q,0,0,0],X,Hh[v])-PT[v]).ravel()*2,cKDTree(cu.project(np.r_[c[0],q,0,0,0],Lx,Hh[v])).query(pr)[0]*.4]; o=least_squares(f,c[1:7],x_scale=[.01]*3+[1]*3,loss='soft_l1',f_scale=4)
            if best is None or o.cost<best[0]: best=(o.cost,np.r_[c[0],o.x,0,0,0])
        print(v,'init cost',round(best[0],1)); x0[84+10*i:94+10*i]=best[1]/S/[100,1,1,1,1,1,1,1,1,1]
    o=least_squares(res,x0,loss='soft_l1',f_scale=1.5,max_nfev=25); c,m,rb=un(o.x)
    for k,s in res(o.x,True).items(): s=np.concatenate(s); print(k,'%.2f / %.1f'%(np.median(s),np.percentile(s,90)),end=' | ')
    print('\nrear badge',rb)
    from scipy.spatial.transform import Rotation as Rot
    for v in MV: R=Rot.from_rotvec(m[v][1:4]).as_matrix(); e=-R.T@m[v][4:7]; print(v,'f%.0f k%.3f pp %.0f %.0f'%(m[v][0],*m[v][7:]),'eye',np.round(e),'px/mm %.2f'%(m[v][0]/(R[2]@np.array([0,0,15])+m[v][6])))
    for k in c: d=np.linalg.norm(B@c[k]-B@C[k],axis=1); print(k,'moved mm med %.1f max %.1f'%(np.median(d),d.max())); print(np.round((cu.basis(14,np.linspace(0,1,17))@c[k]),1).tolist())
    pickle.dump(dict(C=c,CAM={**CAM,**m},rb=rb),open('../refs/cut.pkl','wb'))
