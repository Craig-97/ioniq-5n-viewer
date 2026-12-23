"""Looks at the drivable surface of the pit lane: places without ground, ground showing above the lane, steps. pit_check.py [circuit.bin]"""
import sys; sys.argv=['x','../../assets/circuit.bin' if len(sys.argv)<2 else sys.argv[1]]
import warnings; warnings.filterwarnings('ignore')
from measure import *; import pit
from trimesh.ray.ray_pyembree import _EmbreeWrap as E
H,arr=load(sys.argv[1]); TR=surface(H,arr,'road'); TG=surface(H,arr,'ground')
def mk(T): V=T.reshape(-1,3); return E(V,np.arange(len(V)).reshape(-1,3),1.)
RR,RG=mk(TR),mk(TG)
def hits(R,P):
    h=R.run(np.c_[P[:,0],np.full(len(P),100.),P[:,1]].astype('f4'),np.repeat(np.array([[0,-1,0]],'f4'),len(P),0),output=1); y=100-h['tfar']/R.scale; y[h['primID']<0]=np.nan; return y
r=np.random.default_rng(1); q=pit.region().buffer(3.); shapely.prepare(q); x0,y0,x1,y1=q.bounds; P=r.uniform([x0,y0],[x1,y1],(3000000,2)); P=P[shapely.contains_xy(q,P[:,0],P[:,1])]
a,b=hits(RR,P),hits(RG,P); none=np.isnan(a)&np.isnan(b); both=~np.isnan(a)&~np.isnan(b); s,l,_=frenet(P); print('samples',len(P),'no surface',none.sum(),'both',both.sum(),'ground above road',(both&(b>a)).sum())
for n_,k in(('none',none),('both',both&(b>a+.005))):
    if k.any(): i=np.where(k)[0][:12]; print(n_,np.c_[s[i],l[i],(b-a)[i]].round(2).tolist())
P=r.uniform([45-505,190-505],[45+505,190+505],(4000000,2)); a,b=hits(RR,P),hits(RG,P); none=np.isnan(a)&np.isnan(b); s,l,_=frenet(P[none]); print('whole square: no surface',none.sum(),np.c_[s,l][:20].round(1).tolist())
# steps over 10 cm along the lane and across the apron
def y_of(p): return np.fmax(hits(RR,p),hits(RG,p))
u,la,C_,Y,w=pit.lane(); worst=0
for off in np.arange(-1.2,1.3,.4):
    uu=np.arange(pit.U0,pit.U1,.05); l_=np.interp(uu,u,la)+off; p=pit.P2(uu,l_); y=y_of(p); d2=np.abs(y[2:]-2*y[1:-1]+y[:-2]); worst=max(worst,np.nanmax(d2)); 
print('largest kink over 5 cm along the lane, m',worst.round(4))
uu=np.arange(1976,L+80,.7); ll=np.arange(8.4,18.6,.05); G=y_of(np.stack([pit.P2(np.full(len(ll),v),ll) for v in uu]).reshape(-1,2)).reshape(len(uu),-1); d2=np.abs(G[:,2:]-2*G[:,1:-1]+G[:,:-2]); print('across the apron',np.nanmax(d2).round(4))
