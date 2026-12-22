"""The Scottish public laser survey (flown 21 May 2018 = phase 4, 31 July 2020 = phase 5) in the model's local frame.
Cut-outs made by data/survey_cut.py: raw points, 50 cm bare ground (DTM) and surface (DSM), OSGB metres, heights above Ordnance Datum."""
from geo import *
from geo import _samp
LID=os.environ.get('LIDAR',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../refs/lidar/'))
OSG=Transformer.from_crs(4326,27700,always_xy=True); IOSG=Transformer.from_crs(27700,4326,always_xy=True)
# PROJ without the OSTN15 grid is 0.25 m / 0.69 m out here, the same to 5 mm over the whole site (checked with convertbng, which reproduces the Ordnance Survey's worked example to 1 mm)
DE,DN=-.250,.692
# what is left between the survey and the OpenStreetMap shapes, solved on the ground (fit_frame.py); moves the survey into the frame of the model
FR=np.load(KH+'frame.npy') if os.path.exists(KH+'frame.npy') else np.zeros(3)      # dx, dz, turn (rad) about the origin
def from_osgb(E,N):
    lo,la=IOSG.transform(np.asarray(E,float)-DE,np.asarray(N,float)-DN); x,z=to_local(lo,la); c,s=np.cos(FR[2]),np.sin(FR[2]); return x*c-z*s+FR[0],x*s+z*c+FR[1]
def to_osgb(x,z):
    x=np.asarray(x,float)-FR[0]; z=np.asarray(z,float)-FR[1]; c,s=np.cos(FR[2]),np.sin(FR[2]); E,N=OSG.transform(*to_ll(x*c+z*s,-x*s+z*c)); return E+DE,N+DN
_g={}
def grid(k,ph=5):
    if (k,ph) not in _g: d=np.load(f'{LID}{k}_{ph}.npz'); _g[k,ph]=(d['H'],d['org'])
    return _g[k,ph]
def height(x,z,k='dtm',ph=5,interp=cv2.INTER_LINEAR):
    """metres above Ordnance Datum"""
    H,(X0,Y1,r)=grid(k,ph); E,N=to_osgb(x,z); return _samp(H,(E-X0)/r-.5,(Y1-N)/r-.5,interp)
def _affine(E,N):
    """from_osgb for millions of points: a quadratic through a small grid, good to 1 mm over the site"""
    a,b=[v.ravel() for v in np.meshgrid(np.linspace(305400,307600,7),np.linspace(693100,694900,7))]; f=lambda e,n:(lambda u,v:[1+0*u,u,v,u*u,u*v,v*v])((e-306500)/1000,(n-694000)/1000); M=np.stack(f(a,b),1); X=np.stack(from_osgb(a,b),1); c=np.linalg.lstsq(M,X,rcond=None)[0]; assert np.abs(M@c-X).max()<2e-3; t=f(E,N); return [sum(t[i]*c[i,j] for i in range(6)) for j in(0,1)]
_p={}
def points(ph=5):
    """dict: x, z local, H height, I intensity, c class (2 ground), rn/nr return number / number of returns, src flight line and scanner, a scan angle"""
    if ph not in _p: d=np.load(f'{LID}points_p{ph}.npz'); q={k:d[k] for k in d.files}; q['x'],q['z']=_affine(q.pop('E'),q.pop('N')); _p[ph]=q
    return _p[ph]
def terrain(x,z):
    """bare ground above Ordnance Datum for the wider land: the 0.5 m cut-out, then the survey at 4 m out to about 3.5 km, then the old terrain tiles; no steps between them"""
    if 'res' not in _g:
        g=np.arange(-4200,4201,10.); X,Z=np.meshgrid(g,g); H,(X0,Y1,r)=grid('wide'); E,N=to_osgb(X,Z); w=_samp(np.where(np.isnan(H),-9e5,H),(E-X0)/r-.5,(Y1-N)/r-.5); t=dem(X,Z,13); ok=(w>0)&(E<309990)&(N>690010); d=np.where(ok,w-t,0).astype(np.float32); o=ok.astype(np.float32)
        a=cv2.GaussianBlur(d,(0,0),12.); b=cv2.GaussianBlur(o,(0,0),12.); f=np.where(ok,d,a/np.maximum(b,.25)); q=np.clip((3900-np.hypot(X,Z))/900,0,1); _g['res']=(f*q*q*(3-2*q)).astype(np.float32)
    x=np.asarray(x,float); z=np.asarray(z,float); r=np.hypot(x,z); u=np.clip((r-5500)/1300,0,1); f=dem(x,z,13)*(1-u)+dem(x,z,11)*u+_samp(_g['res'],(x+4200)/10,(z+4200)/10)*(r<4100)
    E,N=to_osgb(x,z); e=np.minimum(np.minimum(E-305420,307580-E),np.minimum(N-693120,694880-N)); w=np.clip(e/120,0,1); return np.where(w>0,height(x,z)*w+f*(1-w),f)
STRIP={(4,11058):.021,(4,11059):.038,(4,11060):.009,(4,21059):.021,(4,21060):-.014,(5,11374):.014,(5,11375):-.005,(5,11376):0.,(5,11377):-.042,(5,21374):.013,(5,21375):-.020,(5,21376):-.024}      # how far each flight strip sits above the mean of both surveys on the asphalt
def lap_points(C,L,wide,ph=(5,4)):
    """survey points within `wide` metres of the closed line C, in lap coordinates: s, lateral (+ = driver's left), height, intensity (asphalt = 1000), class, last return, phase, number of returns"""
    from scipy.spatial import cKDTree; from track import nrm
    T,N=nrm(C); n=len(C); ds=L/n; K_=cKDTree(C); out=[]
    for p in ph:
        q=points(p); m=(q['x']>C[:,0].min()-wide)&(q['x']<C[:,0].max()+wide)&(q['z']>C[:,1].min()-wide)&(q['z']<C[:,1].max()+wide); X=np.stack([q['x'][m],q['z'][m]],1); d,i=K_.query(X,distance_upper_bound=wide,workers=2); g=d<wide; i=i[g]; r=X[g]-C[i]; t=lambda k:q[k][m][g]; lat=(r*N[i]).sum(1); I=t('I').astype(np.float32); H=t('H').astype(np.float64); src=t('src')
        for a in np.unique(src):
            k=src==a; road=k&(np.abs(lat)<2.5)&(t('rn')==t('nr')); I[k]*=1000/np.median(I[road]) if road.sum()>400 else np.nan; H[k]-=STRIP.get((p,int(a)),0)
        out.append(np.stack([((i+(r*T[i]).sum(1)/ds)*ds)%L,lat,H,I,t('c'),t('rn')==t('nr'),np.full(len(i),p),t('nr')],1).astype(np.float32))
    o=np.concatenate(out); return o[np.isfinite(o[:,3])]
