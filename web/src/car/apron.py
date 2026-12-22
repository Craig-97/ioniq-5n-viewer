"""strip between the cabin's dash and the foot of the windscreen (the cabin stops about 13 cm short of the glass): behind the printed border, same for both hands -> p_apron.pkl"""
import numpy as np,pickle; from scipy.interpolate import make_smoothing_spline as SP; from kit import grid; from chk import read
D=np.load('dash_pts.npy'); D=D[D[:,3]<5]; T=np.array([0,-1673+40,44+35.]); car,_=read('car.glb'); Vg=car['glass_out','x_glass_f'][0]; Vg=np.stack([Vg[:,0],-Vg[:,2],Vg[:,1]],1)*1000-T
D=np.r_[D,D*[-1,1,1,1]]; xs=np.linspace(0,730,38); yf=[];zf=[];gy=[];gz=[]
for x in xs:
    q=D[abs(D[:,0]-x)<10]; ya=q[q[:,3]!=3]; h=np.unique(np.round(ya[:,1]),return_counts=False); a=D[(abs(D[:,0]-x)<10)&(D[:,3]!=3)]; f1=a[:,1].min(); yf.append(f1)
# front edge of the shorter side, both hands together
yf=[max(D[(D[:,0]>x-10)&(D[:,0]<x+10)&(np.arange(len(D))<len(D)//2)][:,1].min(),D[(D[:,0]>x-10)&(D[:,0]<x+10)&(np.arange(len(D))>=len(D)//2)][:,1].min()) for x in xs]
s=lambda v,l:SP(np.r_[-xs[:0:-1],xs],np.r_[np.asarray(v)[:0:-1],v],lam=l)
ye=s(yf,3e5)(xs)+16
for x,y in zip(xs,ye): q=D[(abs(D[:,0]-x)<12)&(abs(D[:,1]-y)<14)]; zf.append(q[:,2].max() if len(q) else np.nan)
zf=np.array(zf); zf[np.isnan(zf)]=np.interp(xs[np.isnan(zf)],xs[~np.isnan(zf)],zf[~np.isnan(zf)]); ze=s(zf,1e5)(xs); ze+=max(0,(zf-ze).max())*.5+1.
for x in xs: g=Vg[abs(Vg[:,0]-x)<30]; i=g[:,1].argmin(); gy.append(g[i,1]); gz.append(g[i,2])
gy,gz=s(gy,1e5)(xs)+16,s(gz,1e5)(xs)+2; R=[]
for t in (0,0,.05,.15,.3,.5,.7,.85,.95,1.): R.append(np.stack([xs/.988,ye+(gy-ye)*t,ze+(gz-ze)*t*(1+.2*(1-t))],1))
R[0]=R[0]+[0,3,-14]; R=np.array(R)
import trimesh; gl=trimesh.Trimesh(Vg/[.988,1,1],car['glass_out','x_glass_f'][2],process=False); q=R.reshape(-1,3); l,r,_=gl.ray.intersects_location(np.c_[q[:,:2],np.full(len(q),2000.)],np.tile([0,0,-1.],(len(q),1)),multiple_hits=False); h=np.full(len(q),1e4); h[r]=l[:,2]; print('under the glass by',(h-q[:,2])[h<1e4].min().round(1)); q[:,2]=np.minimum(q[:,2],h-6); R=q.reshape(R.shape); V,F=grid(R); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if n[:,2].sum()>0 else F[:,::-1]
V2=V*[-1,1,1]; pickle.dump([('shell','x_apron',np.r_[V,V2],np.r_[F,F[:,::-1]+len(V)],None,None,45)],open('p_apron.pkl','wb')); print(np.c_[xs,ye,ze,gy,gz][::5].round(0))
