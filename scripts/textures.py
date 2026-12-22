"""Bake seamless real-scale material tiles (mm-true): leather front, leather rear, perforated Alcantara.  -> ../out/textures/*.png"""
import numpy as np,sys
from scipy.spatial import cKDTree
from PIL import Image
OUT='../out/textures/'
def fnoise(n,m,lx,ly,rng,beta=0.):  # periodic band-limited noise; correlation lengths lx,ly in px
    fy=np.fft.fftfreq(n)[:,None]; fx=np.fft.rfftfreq(m)[None]; H=np.exp(-((fx*lx)**2+(fy*ly)**2)*np.pi**2/2); a=np.fft.irfft2(np.fft.rfft2(rng.normal(size=(n,m)))*H,s=(n,m)); return a/a.std()
def pebbles(W,Hh,nx,ny,size,aniso,rng,warp=.35,k=3,wall=.30):
    """smooth cellular pebbles: size = mean width mm, height = size/aniso; returns 0..1 height"""
    N=int(W*Hh/(size*size/aniso)); 
    # blue-noise style points on the torus (relaxed) in stretched space
    B=np.array([W,Hh*aniso]); P=rng.random((N,2))*B
    for _ in range(6):
        t=cKDTree(P,boxsize=B); d,i=t.query(P,k=7); v=P[:,None]-P[i[:,1:]]; v-=np.round(v/B)*B; r=np.linalg.norm(v,axis=2,keepdims=True); P=(P+.16*size*(v/r*np.clip(1.05-r/size,0,1)).sum(1))%B
    y,x=np.meshgrid((np.arange(ny)+.5)/ny*Hh,(np.arange(nx)+.5)/nx*W,indexing='ij'); s=nx/W
    x=x+warp*size*fnoise(ny,nx,size*s*1.3,size*s*1.3,rng); y=y+warp*size/aniso*fnoise(ny,nx,size*s*1.3,size*s*1.3,rng)
    q=np.stack([x%W,(y*aniso)%(Hh*aniso)],-1).reshape(-1,2); d,_=cKDTree(P,boxsize=B).query(q,k=k,workers=2); d/=size; e=d[:,1]-d[:,0]   # distance to the cell wall
    h=1-np.exp(-(e/wall)**1.3); dome=1-.8*np.clip(d[:,0],0,1)**2; return (h*dome).reshape(ny,nx)
def normal(h,mmx,mmy):  # h in mm
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*mmx); gy=-(np.roll(h,-1,0)-np.roll(h,1,0))/(2*mmy); n=np.stack([-gx,-gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=2,keepdims=True); return n
def sv(name,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(OUT+name,compress_level=3)
def leather(name,size,aniso,amp,col,rough,seed,T=80.,n=2048,warp=.35,wall=.30):
    r=np.random.default_rng(seed); a=pebbles(T,T,n,n,size,aniso,r,warp,wall=wall); b=pebbles(T,T,n,n,size*.52,aniso,r); s=n/T; por=fnoise(n,n,.16*s,.16*s,r); big=fnoise(n,n,9*s,9*s,r)
    h=.74*a+.26*b*(.4+.6*a)+.020*por; h=h*(1+.10*big); sv(name+'_normal.png',normal(h*amp,T/n,T/n)*.5+.5); m=np.clip(a*.75+b*.25,0,1); ro=rough[1]+(rough[0]-rough[1])*m+.02*big; c=np.array(col)[None,None]*(.72+.28*m)[...,None]*(1+.05*big)[...,None]
    sv(name+'_roughness.png',np.repeat(ro[...,None],3,2)); sv(name+'_basecolor.png',srgb(c)); print(name,'rms slope %.3f'%np.sqrt(((np.gradient(h*amp)[0]/(T/n))**2).mean()))
def srgb(c): return np.where(c<.0031308,12.92*c,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def alcantara(T=(84.,75.),n=(2352,2100),px=4.2,py=3.75,dia=1.0):
    r=np.random.default_rng(5); nx,ny=n; W,H=T; s=nx/W; y,x=np.meshgrid((np.arange(ny)+.5)/ny*H,(np.arange(nx)+.5)/nx*W,indexing='ij')
    nap=.6*fnoise(ny,nx,.28*s,.20*s,r)+.4*fnoise(ny,nx,.75*s,.5*s,r); d=np.full(x.shape,9.)
    for o in (0,.5): fx=((x/px+o)%1-.5)*px; fy=((y/py+o)%1-.5)*py; d=np.minimum(d,np.hypot(fx,fy))
    d=d+.045*nap; R=dia/2; hole=1/(1+np.exp((d-R)/.035)); rim=np.exp(-np.clip(d-R,0,9)/.30); mo=fnoise(ny,nx,9*s,6*s,r); h=.035*nap-.10*rim*(1-hole)-.55*hole
    h2=.035*nap-.10*rim-.20*hole; sv('alcantara_normal.png',normal(h2,W/nx,H/ny)*.5+.5); c=np.array((.0215,.0218,.0226))*(1+.20*np.clip(nap,-2,2)[...,None]*.6+.07*mo[...,None])*(1-.45*rim[...,None]); c=c*(1-hole[...,None])+.0012*hole[...,None]; sv('alcantara_basecolor.png',srgb(c)); sv('alcantara_holes.png',np.repeat(hole[...,None],3,2))
    c=np.array((.0215,.0218,.0226))*(1+.12*np.clip(nap,-2,2)[...,None]+.07*mo[...,None]); sv('alcantara_plain_basecolor.png',srgb(c)); sv('alcantara_plain_normal.png',normal(.035*nap,W/nx,H/ny)*.5+.5)
J=dict(front=lambda:leather('leather',.8,1.15,.030,(.0125,.0127,.0135),(.36,.52),1,warp=.22,wall=.62),rear=lambda:leather('leather_rear',1.9,1.45,.15,(.0125,.0127,.0135),(.36,.54),2,warp=.24,wall=.55),alc=alcantara)
if __name__=='__main__': J[sys.argv[1]]()
