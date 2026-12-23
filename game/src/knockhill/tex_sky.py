"""Broken cumulus over Fife, marched through a 3D noise field.  1024 x 1024: upper half azimuth 0-180 deg from north through east, lower half 180-360;
rows from the horizon (top) to the zenith, elevation = 90*(.35 v + .65 v^2).  R sunlight in the cloud, G opacity, B sky light in the cloud."""
import numpy as np,cv2,sys
from scipy.ndimage import map_coordinates,zoom
sys.path.insert(0,'.')
AZ,EL=np.radians(222),np.radians(29); SUN=np.array([np.sin(AZ)*np.cos(EL),np.sin(EL),-np.cos(AZ)*np.cos(EL)])
def tile(n,cells,seed):
    r=np.random.default_rng(seed).standard_normal((cells,)*3).astype(np.float32); g=np.arange(n)*cells/n; return map_coordinates(r,np.meshgrid(g,g,g,indexing='ij'),order=3,mode='grid-wrap').astype(np.float32)
def worley(n,cells,seed):
    from scipy.spatial import cKDTree
    r=np.random.default_rng(seed); p=(np.stack(np.meshgrid(*[np.arange(cells)]*3,indexing='ij'),-1).reshape(-1,3)+r.random((cells**3,3)))/cells; g=np.stack(np.meshgrid(*[(np.arange(n)+.5)/n]*3,indexing='ij'),-1).reshape(-1,3); return 1-np.clip(cKDTree(p,boxsize=1.0000001).query(g,workers=2)[0].reshape(n,n,n)*cells,0,1).astype(np.float32)
N=96; base=sum(tile(N,c,3+c)*a for c,a in((9,1.),(18,.55),(36,.3))); base/=base.std(); W1=worley(N,7,1)*.6+worley(N,14,2)*.4; W2=worley(N,9,5)*.55+worley(N,19,6)*.45
BASE,TOP=850.,2150.; ROT=np.array([[.79,0,.61],[0,1,0],[-.61,0,.79]])
def smp(F,P,scale): q=(P/scale%1.)*N; return map_coordinates(F,[q[...,0].ravel(),q[...,1].ravel(),q[...,2].ravel()],order=1,mode='grid-wrap').reshape(P.shape[:-1])
def dens(P,cov=.62,fine=True):
    h=np.clip((P[...,1]-BASE)/(TOP-BASE),0,1); Q=P@ROT; b=smp(base,P*[1,.9,1],23500.)*.52+(smp(W1,P,3300.)*.62+smp(W1,Q,4730.)*.62)*1.02-.60; prof=np.clip(h/.07,0,1)*np.clip((1-h)/.75,0,1)**.7
    d=b-cov-.55*h+.25*(1-h); d=d*prof
    if fine: d=d-.34*(1-smp(W2,P,760.))*(.4+.6*h)
    return np.clip(d*2.6,0,1)
if __name__=='__main__':
    w,h=1024,512; out=np.zeros((1024,1024,3),np.float32); ST=44
    for half in(0,1):
        az=np.radians(180*(half+(np.arange(w)+.5)/w)); v=(np.arange(h)+.5)/h; el=np.radians(90*(.35*v+.65*v*v)); A,E=np.meshgrid(az,el); Dv=np.stack([np.sin(A)*np.cos(E),np.sin(E),-np.cos(A)*np.cos(E)],-1)
        for y0 in range(0,h,64):
            d=Dv[y0:y0+64]; sy=np.maximum(d[...,1],.012); Re=6.4e6; f=lambda H:(-Re*sy+np.sqrt((Re*sy)**2+2*Re*H)); a=f(BASE); b=np.minimum(f(TOP),a+9000); T=np.ones(d.shape[:2],np.float32); Ls=np.zeros_like(T); La=np.zeros_like(T); jit=np.random.default_rng(y0+half).random(d.shape[:2]); st=(b-a)/ST
            for i in range(ST):
                t=a+(i+jit)*st; P=d*t[...,None]; P=P+np.stack([0*t,t*t/(2*Re),0*t],-1); live=T>.02
                if not live.any(): break
                q=P[live]; e=dens(q); s=e>0
                if not s.any(): continue
                tau=np.zeros(s.sum())
                for k,ds in((60,120),(200,190),(430,300),(800,460)): tau+=dens(q[s]+SUN*k,fine=k<300)*ds
                hh=np.clip((q[s][:,1]-BASE)/(TOP-BASE),0,1); c=(d[live][s]@SUN); ph=.55+.9*np.clip(c,0,1)**6+.35*np.clip(c,0,1)**60
                be=np.exp(-tau*.0085); sun=(be*.75+np.exp(-tau*.0016)*.32)*ph*(1-.6*np.exp(-e[s]*st[live][s]*.02)); amb=.42+.58*hh
                a_=1-np.exp(-e[s]*np.minimum(st[live][s],320)*.016); Tl=T[live]; z=np.zeros(len(q)); z[s]=a_; L1=np.zeros(len(q)); L1[s]=sun*a_; L2=np.zeros(len(q)); L2[s]=amb*a_; ls=Ls[live]; ls+=Tl*L1; Ls[live]=ls; la=La[live]; la+=Tl*L2; La[live]=la; T[live]=Tl*(1-z)
            al=1-T; o=np.stack([Ls/np.maximum(al,1e-3),al,La/np.maximum(al,1e-3)],-1); out[half*512+y0:half*512+y0+64]=o
        print('half',half,flush=True)
    # fill colour under clear sky so that filtering stays clean, light smoothing of the march noise
    al=out[...,1:2]; W=cv2.GaussianBlur(al,(0,0),6)[...,None]; F=cv2.GaussianBlur(out*al,(0,0),6)/np.maximum(W,1e-3); out[...,[0,2]]=np.where(al>.04,out[...,[0,2]],np.where(W>1e-3,F[...,[0,2]],[.8,.8])); out=out.astype(np.float32); g=cv2.GaussianBlur(out[...,1],(0,0),3.2); g=np.clip((g-.07)/.26,0,1); out[...,1]*=g*g*(3-2*g); out=cv2.bilateralFilter(cv2.bilateralFilter(out,7,.16,2.2),5,.10,1.4); print('cover',al.mean(),out.max((0,1)),np.percentile(out[...,0][al[...,0]>.5],[5,50,95]))
    from PIL import Image; Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(sys.argv[1],quality=88,subsampling=0,optimize=True)
    # preview
    s=out; g=np.linspace(0,1,512)[:,None,None]; sky=np.array([.62,.80,1.0])*(1-g**.5)+np.array([.13,.28,.62])*g**.5; pv=np.vstack([np.flipud((sky*(1-s[k:k+512,:,1:2])+s[k:k+512,:,1:2]*(s[k:k+512,:,:1]*np.array([2.3,2.15,1.95])+s[k:k+512,:,2:]*np.array([.42,.50,.62])))) for k in(0,512)]); x=pv*1.05/.6; pv=np.clip((x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081),0,1)**(1/2.2); cv2.imwrite(sys.argv[2],(pv[...,::-1]*255).astype(np.uint8))
