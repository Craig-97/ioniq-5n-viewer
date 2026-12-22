"""Shared geography: local metres (x east, z south, y up above the start line), terrain tiles, Sentinel-2 stack, Overture shapes."""
import numpy as np,cv2,glob,re,pickle,os,shapely
from pyproj import Transformer
KH=os.environ.get('KH','/tmp/claude-0/s/702872811153/scratchpad/w_track/kh/')
UTM=Transformer.from_crs(4326,32630,always_xy=True); INV=Transformer.from_crs(32630,4326,always_xy=True)
K=.99961                      # UTM scale factor here
E0,N0=468516.,6220700.        # provisional origin; track.py moves it to the start line (origin.npy)
if os.path.exists(KH+'origin.npy'): E0,N0,Y0=np.load(KH+'origin.npy')
else: Y0=0.
def to_local(lon,lat): e,n=UTM.transform(lon,lat); return (np.asarray(e)-E0)/K,-(np.asarray(n)-N0)/K
def to_ll(x,z): return INV.transform(np.asarray(x)*K+E0,N0-np.asarray(z)*K)
MAP=np.array([-1.9,.1])           # OpenStreetMap shapes lie 1.9 m east of the laser survey here (lap line and 25 buildings agree, no turn); left over after the move: 0.4 m median, 1.0 m at 90 %
def local_geom(wkb_or_wkt):
    g=shapely.from_wkb(wkb_or_wkt) if isinstance(wkb_or_wkt,(bytes,bytearray)) else shapely.from_wkt(wkb_or_wkt)
    return shapely.transform(shapely.force_2d(g),lambda c:np.stack(to_local(c[:,0],c[:,1]),1)+MAP)
_m={}
def _mosaic(z):
    if z in _m: return _m[z]
    F=[(int(a),int(b),f) for f in glob.glob(KH+f'terr/{z}_*.png') for a,b in [re.findall(r'_(\d+)_(\d+)\.png',f)[0]]]
    x0=min(f[0] for f in F); y0=min(f[1] for f in F); x1=max(f[0] for f in F); y1=max(f[1] for f in F); H=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    for x,y,f in F: i=cv2.imread(f)[...,::-1].astype(np.float32); H[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=i[...,0]*256+i[...,1]+i[...,2]/256-32768
    if z==15: H=cv2.GaussianBlur(H,(0,0),3.)     # 2.7 m pixels over ~30 m data
    _m[z]=(H,x0,y0); return _m[z]
def _samp(I,px,py,interp=cv2.INTER_LINEAR):
    s=np.broadcast_shapes(np.shape(px),np.shape(py)); px=np.asarray(px,np.float32).reshape(-1); py=np.asarray(py,np.float32).reshape(-1); n=len(px); w=min(n,8192); h=-(-n//w); pad=h*w-n
    P=np.pad(px,(0,pad)).reshape(h,w); Q=np.pad(py,(0,pad)).reshape(h,w); o=cv2.remap(I,P,Q,interp,borderMode=cv2.BORDER_REPLICATE); return np.reshape(o.reshape(h*w,*o.shape[2:])[:n],(*s,*o.shape[2:]))
def dem(x,z,zoom=15):
    """height above sea level, m"""
    H,x0,y0=_mosaic(zoom); lo,la=to_ll(x,z); n=2**zoom
    return _samp(H,((lo+180)/360*n-x0)*256-.5,((1-np.arcsinh(np.tan(np.radians(la)))/np.pi)/2*n-y0)*256-.5)
_s={}
def sat(x,z,interp=cv2.INTER_CUBIC,sm=0):
    """surface reflectance R,G,B,NIR (0..1), median of clear summer scenes"""
    if sm not in _s:
        d=np.load(KH+'s2/stack.npz'); M=np.median(d['A'].astype(np.float32),0).transpose(1,2,0).copy()/10000; _s[sm]=(cv2.GaussianBlur(M,(0,0),sm) if sm else M,d['org'])
    M,o=_s[sm]; e=np.asarray(x)*K+E0; n=N0-np.asarray(z)*K; return _samp(M,(e-o[0])/10-.5,(o[1]-n)/10-.5,interp)
def rows(k): return pickle.load(open(KH+f'ovt/{k}.pkl','rb'))
