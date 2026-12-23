"""Finished road against the raw survey points.  measure.py CIRCUIT.BIN [ORIGIN.npy]   (origin of that build; default: the present one)
Every asphalt point of both flights (no strip corrections, nothing fitted) is compared with the triangle of the road mesh above or below it."""
import sys,struct,json
from layout import *
from scipy.spatial import Delaunay
def load(path):
    b=open(path,'rb').read(); a,c=struct.unpack('<II',b[4:12]); H=json.loads(b[12:12+a]); o=12+a; return H,lambda t,e:np.frombuffer(b,t,e[1],o+e[0])
def verts(H,arr,m): lo,ex=np.array(H['q']['lo']),np.array(H['q']['ext']); return arr('<u2',m['pos']).reshape(-1,3)/65535*ex+lo
def surface(H,arr,mat='road',keep=None):
    """list of triangles (n,3,3)"""
    T=[]
    for m in H['meshes']:
        if m['mat']==mat: V=verts(H,arr,m); F=arr('<u4' if m['i32'] else '<u2',m['idx']).reshape(-1,3); q=arr('<f4',m['track']).reshape(-1,4) if mat=='road' else None; F=F if q is None or not keep else F[(q[F][:,:,3]<.5).all(1)]; T.append(V[F])
    return np.concatenate(T)
def onto(T,P):
    """height of the triangles T at the points P (x,z); nan where there is none"""
    out=np.full(len(P),np.nan); A,B,C_=T[:,0],T[:,1],T[:,2]; c=T[:,:,[0,2]].mean(1); r=np.hypot(*(T[:,:,[0,2]]-c[:,None]).transpose(2,0,1)).max(1); K_=cKDTree(c); 
    for k_ in range(1,17):
        todo=np.where(np.isnan(out))[0]
        if not len(todo): break
        _,j=K_.query(P[todo],k=k_ if k_==1 else [k_]); j=j.ravel(); a,b,c1=A[j],B[j],C_[j]; d=(b[:,2]-c1[:,2])*(a[:,0]-c1[:,0])+(c1[:,0]-b[:,0])*(a[:,2]-c1[:,2]); d=np.where(np.abs(d)<1e-9,1e-9,d); p=P[todo]; u=((b[:,2]-c1[:,2])*(p[:,0]-c1[:,0])+(c1[:,0]-b[:,0])*(p[:,1]-c1[:,2]))/d; v=((c1[:,2]-a[:,2])*(p[:,0]-c1[:,0])+(a[:,0]-c1[:,0])*(p[:,1]-c1[:,2]))/d; w=1-u-v; ok=(u>-1e-4)&(v>-1e-4)&(w>-1e-4); out[todo[ok]]=(u*a[:,1]+v*b[:,1]+w*c1[:,1])[ok]
    return out
if __name__=='__main__':
    H,arr=load(sys.argv[1]); T=surface(H,arr,keep=True); org=np.load(sys.argv[2]) if len(sys.argv)>2 else np.array([E0,N0,Y0]); off=np.array([(org[0]-E0)/K,-(org[1]-N0)/K]); R={}
    for ph in(5,4):
        q=points(ph); X=np.stack([q['x'],q['z']],1); m=(np.abs(X-[45,190])<520).all(1)&(q['rn']==q['nr'])&(q['nr']==1); X=X[m]; h=q['H'][m]; c_=q['c'][m]; s,l,d=frenet(X); m=(np.abs(l)<col(hw,s)-.15)&(d<13); br=np.abs(s-BRIDGE_S)<5; m&=~br; X,h,s,l,c_=X[m],h[m],s[m],l[m],c_[m]; y=onto(T,X-off)+org[2]; ok=~np.isnan(y); e=y-h; car=(e<-.25)&(c_!=2); print('flight',{5:2020,4:2018}[ph],'left out: points of vehicles standing or driving on the road (0.25 m or more above it, not classed as ground):',int(car.sum()),'round s =',sorted(set((s[car]//25*25).astype(int).tolist()))); off_=int((~ok).sum()); ok&=~car; print('  points with no road mesh under them:',off_); R[ph]=(s,l,e,ok)
    def rep(n_,sel):
        for ph in(5,4,0):
            e=np.concatenate([R[p][2][R[p][3]&sel(R[p][0],R[p][1])] for p in((ph,) if ph else(5,4))]); s=np.concatenate([R[p][0][R[p][3]&sel(R[p][0],R[p][1])] for p in((ph,) if ph else(5,4))]); a=np.abs(e); i=a.argmax(); print(f'{n_:12s}',{5:'flight 2020',4:'flight 2018',0:'both       '}[ph],f'points {len(e):6d}  mean {e.mean():+.3f}  mean size {a.mean():.3f}  95 % {np.percentile(a,95):.3f}  99.9 % {np.percentile(a,99.9):.3f}  worst {a[i]:.3f} at s={s[i]:.0f}')
    rep('whole lap',lambda s,l:s>-1); rep('chicane',lambda s,l:(s>670)&(s<800))
    s=np.concatenate([R[p][0][R[p][3]] for p in R]); e=np.concatenate([R[p][2][R[p][3]] for p in R]); l=np.concatenate([R[p][1][R[p][3]] for p in R]); c=(s//2).astype(int)*20+((l+10)//2).astype(int); u,inv,ct=np.unique(c,return_inverse=True,return_counts=True); me=np.bincount(inv,weights=e)/ct; g=ct>=8; a=np.abs(me[g]); o=a.argsort()[::-1][:6]; print('patches of 2 x 2 m averaged over both flights: 95 %',np.percentile(a,95).round(3),'worst',[(int(u[g][i]//20*2),int(u[g][i]%20*2-9),float(a[i].round(3))) for i in o])
