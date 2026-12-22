"""The left hand closed round the real rim: a distance field of the wheel, then joint angles found by least squares. The right hand is its mirror image (the wheel is symmetric).
Wheel frame: x left, u up along the rim's plane, f away from the driver, metres, origin in the wheel's centre."""
from pose import *
from scipy.ndimage import label,map_coordinates
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
RWH=np.stack([[1,0,0],[0,np.cos(np.radians(23)),np.sin(np.radians(23))],-AXLE],1)          # columns: x, u, f in D
LO=np.array([.05,-.12,-.10]); HI=np.array([.29,.14,.10]); ST=.0015
def field():
    f=K+'/rimsdf.npz'
    if os.path.exists(f): return np.load(f)['d']
    import trimesh; z=np.load(K+'/rim.npz'); V=(z['V']-WC)@RWH; T=trimesh.Trimesh(V,z['F'],process=False); c=T.triangles_center; k=((c>LO-.02)&(c<HI+.02)).all(1); T.update_faces(k); p,_=trimesh.sample.sample_surface(T,900000,seed=1); g=[np.arange(a,b,ST) for a,b in zip(LO,HI)]; G=np.stack(np.meshgrid(*g,indexing='ij'),-1)
    d,_=cKDTree(p).query(G.reshape(-1,3),workers=2); d=d.reshape(G.shape[:3]); lab,n=label(d>.0013); out=lab==lab[-1,-1,-1]; d=np.where(out,d,-d); np.savez(f,d=d.astype('f4')); return d
class Rim:
    def __init__(s): s.d=field().astype(float)
    def __call__(s,P): q=(P-LO)/ST; return map_coordinates(s.d,np.clip(q,0,np.array(s.d.shape)-1).T,order=1)
FI=[2,3,4,5]
class Hand:
    """left hand of the body; parameters x: wrist place(3), turn(3), [spread, mcp, pip, dip] for 4 fingers, thumb turn (3), thumb mid, thumb tip, cup"""
    def __init__(s,B):
        s.B=B; bs=[b for b in B.B if b.endswith('.L') and (b.startswith('finger') or b.startswith('metacarpal') or b=='wrist.L')]; s.bs=bs; w=B.W[:,[B.ix[b] for b in bs]]; s.v=np.where(w.sum(1)>.35)[0]; s.vw=w[s.v]/w[s.v].sum(1)[:,None]; s.V=B.V[s.v]
        h=B.h; s.p0=h['wrist.L']; mid=(h['finger3-1.L']+h['finger4-1.L'])/2; d=nz(mid-s.p0); lat=h['finger2-1.L']-h['finger5-1.L']; lat=nz(lat-d*(lat@d)); s.n=np.cross(d,lat); s.d,s.lat=d,lat; s.R0=np.stack([d,lat,s.n],1)       # d: wrist to knuckles, lat: toward the thumb, n: out of the palm
        s.ax={}; 
        for k in FI:
            for j in (1,2,3): b=f'finger{k}-{j}.L'; t=nz(B.t[b]-h[b]); a=nz(s.lat-t*(s.lat@t)); s.ax[b]=(a if np.cross(a,t)@s.n>0 else -a,t)
        for j in (1,2,3): b=f'finger1-{j}.L'; s.ax[b]=nz(B.t[b]-h[b])
        s.hinge=s.hinge_()
    def turns(s,x):
        """bone turns from rest (D), wrist place"""
        G={}; Rw=Ro.from_rotvec(x[3:6]).as_matrix(); G['wrist.L']=Rw; cup=x[27]
        for m in (1,2,3,4): a=np.cross(s.lat,s.n)*0+s.d; G[f'metacarpal{m}.L']=Rw@rodr(nz(s.lat),0.)@rodr(s.d,(m-2.5)*cup*.5)
        for i,k in enumerate(FI):
            sp,f1,f2,f3=x[6+4*i:10+4*i]; R=G[f'metacarpal{k-1}.L']
            a1,_=s.ax[f'finger{k}-1.L']; R=R@rodr(s.n,sp)@rodr(a1,f1); G[f'finger{k}-1.L']=R; R=R@rodr(s.ax[f'finger{k}-2.L'][0],f2); G[f'finger{k}-2.L']=R; R=R@rodr(s.ax[f'finger{k}-3.L'][0],f3); G[f'finger{k}-3.L']=R
        R=Rw@Ro.from_rotvec(x[22:25]).as_matrix(); G['finger1-1.L']=R; t2=s.ax['finger1-2.L']; ha=s.hinge; R=R@rodr(ha,x[25]); G['finger1-2.L']=R; R=R@rodr(ha,x[26]); G['finger1-3.L']=R; return G
    def hinge_(s):
        t1,t2=s.ax['finger1-1.L'],s.ax['finger1-3.L']; c=np.cross(s.ax['finger1-2.L'],nz(s.n*.35-s.lat*1.)); return nz(c)
    def skin(s,x):
        G=s.turns(x); B=s.B; P={'wrist.L':x[:3]}; M=np.zeros((len(s.bs),3,3)); T=np.zeros((len(s.bs),3))
        for i,b in enumerate(s.bs):
            p=B.par[b]
            if b!='wrist.L': P[b]=P[p]+G[p]@(B.h[b]-B.h[p])
            M[i]=G[b]; T[i]=P[b]-G[b]@B.h[b]
        s.P=P; A=(s.vw@M.reshape(-1,9)).reshape(-1,3,3); return (A@s.V[:,:,None])[...,0]+s.vw@T
def solve(B,verbose=0):
    f=K+'/grip.npy'; H=Hand(B)
    if os.path.exists(f) and not os.environ.get('REGRIP'): return H,np.load(f)
    rim=Rim(); from look import vn
    N=vn(B.V,B.F)[H.v]; own=np.array([H.bs[i] for i in H.vw.argmax(1)]); palm=N@H.n>.35; seg={b:np.where((own==b)&palm)[0] for b in H.bs if b.startswith('finger')}
    # palm pad under the knuckles, and the ball of the thumb
    q=(H.V-H.p0)@H.R0; pad=np.where(palm&(q[:,0]>.055)&(q[:,0]<.10)&~np.char.startswith(own.astype(str),'finger1'))[0]; TH=nz([-.18,.30,.93]); LA=np.array([.0,1,-.2]); LA=nz(LA-TH*(LA@TH)); NP=np.cross(TH,LA)
    R1=np.stack([TH,LA,NP],1)@H.R0.T; x0=np.zeros(28); x0[:3]=[.205,-.028,-.062]; x0[3:6]=Ro.from_matrix(R1).as_rotvec(); 
    for i in range(4): x0[6+4*i:10+4*i]=[[.10,0,-.05,-.12][i],.75,.9,.5]
    x0[22:25]=0; x0[27]=.12; pri=x0.copy(); ps=np.r_[[.02]*3,[.20]*3,np.tile([.10,.5,.45,.35],4),[.45]*3,.5,.5,.12]
    sm=lambda d:(d*np.exp(-d/.0025)).sum()/np.exp(-d/.0025).sum(); want=.0022
    def res(x):
        P=H.skin(x); d=rim(P); r=[np.maximum(want-d,0)*700/8]
        c=[]
        for b,i in seg.items():
            m=d[i]; m=np.clip(m,-.01,.05); w=(1.2 if b.startswith('finger1') else 1.); c.append(w*(sm(m)-want)*400)
        c.append((sm(np.clip(d[pad],-.01,.05))-want)*900)
        lim=[]
        for i in range(4): sp,a,b_,c_=x[6+4*i:10+4*i]; lim+=[max(0,-a)*8,max(0,a-1.5)*8,max(0,-b_)*8,max(0,b_-1.8)*8,max(0,-c_)*8,max(0,c_-1.2)*8,(c_-.6*b_)*1.2]
        # thumb tip lies on top of the hook, pointing inward
        t=P[tip].mean(0); lim+=[(t[0]-.128)*60,(t[1]-.046)*60,(t[2]+.012)*60]
        return np.concatenate([r[0],c,lim,(x-pri)/ps*.55])
    tipb=(own=='finger1-3.L'); e=(H.V-B.h['finger1-3.L'])@H.ax['finger1-3.L']; tip=np.where(tipb&(e>np.quantile(e[tipb],.6)))[0]
    s=least_squares(res,x0,method='trf',max_nfev=120,diff_step=1e-4,x_scale=ps,verbose=verbose); x=s.x; d=rim(H.skin(x)); print('grip cost',round(s.cost,2),'deepest',round(d.min()*1000,1),'mm; gaps mm',{b[6:9]:round(float(d[i].min()*1000),1) for b,i in seg.items()}); np.save(f,x); return H,x
def quats(M): return Ro.from_matrix(M).as_quat()
if __name__=='__main__':
    from look import *; os.environ['REGRIP']='1'; B=Body(); H,x=solve(B,1); P=H.skin(x); print(np.round(x[:6],3)); print(np.round(np.degrees(x[6:28]),0)); keep=np.zeros(len(B.V),bool); keep[H.v]=True; m=np.full(len(B.V),-1); m[H.v]=np.arange(len(H.v)); F=m[B.F[keep[B.F].all(1)]]
    z=np.load(K+'/rim.npz'); R=((z['V']-WC)@RWH,z['F'],(.12,.12,.13)); hc=(.75,.55,.45); c=np.array([.165,0,.01]); E=[(0,.0,.5),(.35,.1,.35),(-.4,.15,.3),(.45,.0,-.1),(0.05,.1,-.5),(-.3,-.25,-.35)]
    save(W+'/pics/grip.jpg',[shade([(P,F,hc),R],c+np.array(e),c,30,(700,700),sun=(.4,1,.8)) for e in E],3)
