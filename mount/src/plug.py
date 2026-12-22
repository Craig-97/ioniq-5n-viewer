"""Outlines of the front and rear wedge plugs at several depths, from the measured duct (duct.npy) -> N points + inward normals."""
import numpy as np; from shapely.geometry import Polygon,box,LineString,Point
T=np.load('duct.npy'); ws=np.arange(-78,12,2.); th=np.radians(np.arange(0,360,3)); N=32
def sect(w,uin,span=1.0,cap=70,rc=7.):
    """largest outline that stays inside the duct for w-span..w+span, cut off at u=uin, corner radius rc (before pad gap)"""
    P=None
    for q in np.linspace(w-span,w+span,3):
        r=np.array([np.interp(q,ws,T[:,j]) for j in range(len(th))]); r=np.where(np.isnan(r),cap,np.minimum(r,cap)); p=Polygon(np.c_[r*np.cos(th),r*np.sin(th)]).buffer(0); P=p if P is None else P.intersection(p)
    P=P.intersection(box(uin,-90,200,90)); P=P.buffer(-rc).buffer(rc); return P if P.geom_type=='Polygon' else max(P.geoms,key=lambda g:g.area)
def pts(P,n=N,k=.55):
    """n points spread by arc length and turning angle together (denser in corners), starting on the outboard side (v=0); plus outward normals"""
    q=np.array(P.exterior.coords)[:-1]; q=q if P.exterior.is_ccw else q[::-1]; L=P.exterior.length; R=P.exterior; ccw=R.is_ccw
    g=R.intersection(LineString([(0,0),(200,0)])); s0=R.project(g if g.geom_type=='Point' else list(g.geoms)[-1]); M=1200; s=(s0+np.arange(M+1)/M*L*(1 if ccw else -1))%L; X=np.array([R.interpolate(x).coords[0] for x in s])
    from scipy.ndimage import gaussian_filter1d as gf; X=gf(X[:-1],5,axis=0,mode='wrap'); d=np.roll(X,-1,0)-X; a=np.unwrap(np.arctan2(d[:,1],d[:,0])); tr=np.abs(np.diff(np.r_[a,a[0]+2*np.pi])); w=(1-k)*np.linalg.norm(d,axis=1)/np.linalg.norm(d,axis=1).sum()+k*tr/tr.sum(); c=np.r_[0,np.cumsum(w)]/w.sum(); XX=np.r_[X,X[:1]]
    t=np.linspace(0,1,n,endpoint=False); Y=np.c_[np.interp(t,c,XX[:,0]),np.interp(t,c,XX[:,1])]; D=np.c_[np.interp(t,c,np.r_[gf(d[:,0],8,mode='wrap'),0*d[:1,0]+gf(d[:,0],8,mode='wrap')[0]]),np.interp(t,c,np.r_[gf(d[:,1],8,mode='wrap'),gf(d[:,1],8,mode='wrap')[0]])]; n_=np.c_[D[:,1],-D[:,0]]; return Y,n_/np.linalg.norm(n_,axis=1)[:,None]
FW=[-62.,-56.,-51.,-46.]; RW=[-3.,-7.,-12.,-18.]
if __name__=='__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(22,10))
    for a,W,u0 in ((ax[0],FW,-46),(ax[1],RW,-47)):
        for w in W:
            P=sect(w,u0); X,n=pts(P); a.plot(*P.exterior.xy,lw=1,c='.6'); a.plot(*np.r_[X,X[:1]].T,'.-',label=f'w={w}'); a.quiver(*X.T,*n.T,scale=60,width=.001); print(w,X.min(0).round(1),X.max(0).round(1))
        a.set_aspect('equal'); a.grid(alpha=.4); a.legend()
    plt.tight_layout(); plt.savefig('/tmp/claude-0/s/702872811153/scratchpad/m/plug.png',dpi=60)
