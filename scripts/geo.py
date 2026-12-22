"""Build every surface of the seat at 1:1 from the solved 3D seam curves.  Units mm.
Frames: 'S' = backrest seat frame (x, rearward y, up z), 'L' = cushion level frame (x, rearward y, up z). Output = world (X outboard, Y rearward, Z up from floor)."""
import os,numpy as np,pickle,sys
from scipy.ndimage import gaussian_filter1d,gaussian_filter
from scipy.interpolate import RBFInterpolator,PchipInterpolator
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
import curves as cu
from side import S as rayS,B as rayB,sb,cb_,s as s25px
from rays import ats
C,CAM,_=pickle.load(open('../refs/curves.pkl','rb')); CC,CM,_T,phi,J0=pickle.load(open('../refs/cushion.pkl','rb')); _,DS=pickle.load(open('../refs/s25.pkl','rb')); LOGO=pickle.load(open('../refs/logo.pkl','rb')); _CB=pickle.load(open('../refs/cutba.pkl','rb')); C={**C,'tr':_CB['C']['tr'],'rt':_CB['C']['rt']}
Rp=Rot.from_euler('x',phi); TILT=Rot.from_euler('x',-6,degrees=True); FLOOR=-190.
def toW(X,fr):
    X=np.asarray(X,float); sh=X.shape; X=X.reshape(-1,3)
    if fr=='S': X=Rp.apply(X-J0)
    if fr in 'SL': X=TILT.apply(X)-[0,0,FLOOR]
    return X.reshape(sh)
def S2L(X): return Rp.apply(np.atleast_2d(X)-J0)
def L2S(X): return Rp.inv().apply(np.atleast_2d(X))+J0
MESH=[]; PATH={}
def add(name,G,mat,fr,uv=None,mirror=True,attr=None,closed_u=False,flip=False):
    """G (nu,nv,3) grid"""
    nu,nv=G.shape[:2]; idx=np.arange(nu*nv).reshape(nu,nv); a=idx if not closed_u else np.r_[idx,idx[:1]]
    q=np.stack([a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]],-1).reshape(-1,4)
    if flip: q=q[:,::-1]
    if uv is None:
        du=np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1); dv=np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0); uv=np.stack(np.meshgrid(np.r_[0,np.cumsum(du)],np.r_[0,np.cumsum(dv)],indexing='ij'),-1)
    for m in ((1,-1) if mirror else (1,)):
        V=toW(G*[m,1,1],fr).reshape(-1,3); U=uv.reshape(-1,2)*([m,1] if m<0 else [1,1])+([0,0] if m>0 else [1000.5,0])
        MESH.append(dict(name=name+('' if not mirror else ('_out' if m>0 else '_in')),v=V,f=q if m>0 else q[:,::-1],uv=U,mat=mat,attr=None if attr is None else attr.reshape(-1)))
def ev(P,t): P=np.asarray(P); return cu.basis(len(P),np.atleast_1d(t))@P
def crv(n,fr='S',N=800): return ev(C[n] if fr=='S' else CC[n],np.linspace(0,1,N))
def alen(P): return np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
def rs(P,n=None,step=None):
    s=alen(P); n=n or max(4,int(s[-1]/step)+1); t=np.linspace(0,s[-1],n); return np.stack([np.interp(t,s,P[:,i]) for i in range(P.shape[1])],1)
def spl(pts,n=300,k=None):
    p=np.array(pts,float); s=alen(p); f=PchipInterpolator(s,p); return rs(f(np.linspace(0,s[-1],1500)),n)
def sm(P,sig):
    if sig<=0: return P
    Q=np.concatenate([2*P[:1]-P[1:int(4*sig)+2][::-1],P,2*P[-1:]-P[-int(4*sig)-2:-1][::-1]]); k=int(4*sig)+1; return gaussian_filter1d(Q,sig,axis=0)[k:-k]
def nearest(P,q): return int(np.argmin(np.linalg.norm(P-np.asarray(q),axis=1)))
def match(A,B,step=2.6,lam=.6,n=None):
    A=rs(A,n=n,step=None if n else step); n=len(A); K=6; m=n*K; Bf=rs(B,n=m); r=(m-1)/(n-1); cost=((A[:,None]-Bf[None])**2).sum(2)/100; mx=int(K*4)
    D=np.full((n,m),np.inf); D[0,0]=0; bk=np.zeros((n,m),int)
    for i in range(1,n):
        best=np.full(m,np.inf); bj=np.zeros(m,int)
        for d in range(0,mx+1):
            c=np.full(m,np.inf); c[d:]=D[i-1,:m-d]+lam*(d/r-1)**2; w=c<best; best[w]=c[w]; bj[w]=d
        D[i]=best+cost[i]; bk[i]=bj
    j=m-1; J=[j]
    for i in range(n-1,0,-1): j-=bk[i,j]; J.append(j)
    J=np.array(J[::-1],float); s=max(2,n/45); J=np.interp(np.arange(n),np.arange(n),J); e=np.linspace(0,m-1,n); J=sm((J-e)[:,None],s)[:,0]; w=np.minimum(1,np.minimum(np.arange(n),n-1-np.arange(n))/(2*s)); J=np.maximum.accumulate(np.clip(J*w+e,0,m-1)); return A,np.stack([np.interp(J,np.arange(m),Bf[:,k]) for k in range(3)],1)
E=np.array([0,.5,1.1,1.8,2.6,3.5,4.5,5.5,6.6,8.2,10.5])
def vsamp(w,ni,l=True,r=True):
    """per-row v (0..1) with fixed-mm samples next to the seams"""
    w=np.maximum(w,1e-3); k=np.minimum(1,w*.42/E[-1]); L=E[None]*k[:,None]/w[:,None]; ll=L if l else np.zeros((len(w),1)); rr=1-L[:,::-1] if r else np.ones((len(w),1))
    a=ll[:,-1:]; b=rr[:,:1]; mid=a+(b-a)*np.linspace(0,1,ni+2)[1:-1][None]; return np.concatenate([ll,mid,rr],1)
def noise2(U,scale,seed,amp):
    rng=np.random.default_rng(seed); o=np.zeros(U.shape[:-1])
    for i in range(14): k=rng.normal(size=2); k/=np.linalg.norm(k); f=2*np.pi/(scale*rng.uniform(.7,1.6)); o+=np.sin((U@k)*f+rng.uniform(0,6.28))
    return o*amp/np.sqrt(7)
def normals(G,out):
    du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); n=np.cross(du,dv); l=np.linalg.norm(n,axis=2,keepdims=True); n=n/np.maximum(l,1e-9)
    if (n*np.asarray(out,float)).sum(2).mean()<0: n=-n
    n=np.stack([gaussian_filter(n[...,i],(3,1.5),mode='nearest') for i in range(3)],-1); return n/np.linalg.norm(n,axis=2,keepdims=True)
def panel(name,A,B,mat,fr,out,ni=14,dome=0.,p=2.,r=2.2,exp=2.,l=True,rr=True,st=(),mirror=True,step=2.6,lam=.6,uvmode=None,matched=False,fan=0.,hf=None,uvref=None,hem=False,flange=4.,wr=.22,seed=0,center=None,n=None,upf=None,tuck=0,near=()):
    """Upholstery panel stretched between seams A and B with padding dome, seam pinch, stitch dimples and hidden seam allowance."""
    if not matched: A,B=match(A,B,step,lam,n)
    w=np.linalg.norm(B-A,axis=1); v=vsamp(w,ni,l,rr); G=A[:,None]+(B-A)[:,None]*v[...,None]
    if fan:
        de=np.minimum(v if l else 9,1-v if rr else 9)*w[:,None]; al0=alen(G[:,G.shape[1]//2]); end=np.minimum(al0,al0[-1]-al0)[:,None]; want=np.clip(np.minimum(de*fan,end*.5),0,34); st_=al0[-1]/(len(al0)-1); lev=[0,4,9,18,34]; Gs=[G]+[gaussian_filter1d(G,q/st_,axis=0,mode='nearest') for q in lev[1:]]; o=np.zeros_like(G)
        for i_ in range(len(lev)-1): f_=np.clip((want-lev[i_])/(lev[i_+1]-lev[i_]),0,1)[...,None]; o=o+(Gs[i_+1]-Gs[i_])*f_
        G=G+o
    if hf:  # smooth height field for the base surface, membrane (inflated-skin) crown for the padding
        F,D,T_=hf; tt=T_(G[...,2]); dA,dB=v*w[:,None],(1-v)*w[:,None]; g0=F(G[...,0],G[...,2]); rA=A[:,1:2]-g0[:,:1]; rB=B[:,1:2]-g0[:,-1:]; G=G.copy(); G[...,1]=G[...,1]*(1-tt)+tt*(g0+rA*np.exp(-dA/6)+rB*np.exp(-dB/6))
    if mirror and abs(A[0,0])<1e-6 and abs(B[0,0])<1e-6:  # panel crosses the centre line: make it run through level, no peak
        k_=40; X_=np.concatenate([G[1:k_][::-1]*[-1,1,1],G]); X_=gaussian_filter1d(X_,9,axis=0)[k_-1:]; w_=np.clip(1-np.arange(len(G))/32,0,1); w_=(w_*w_*(3-2*w_))[:,None,None]; G=G*(1-w_)+X_*w_; G[0,:,0]=0; A=np.where((np.arange(len(A))<32)[:,None],G[:,0],A); B=np.where((np.arange(len(B))<32)[:,None],G[:,-1],B)
    nr=normals(G,out); on_=(np.abs(A[:,0])<1e-6)&(np.abs(B[:,0])<1e-6)&(np.abs(A-B).sum(1)>1)
    if mirror and on_.any(): nr[on_,:,0]=0; nr/=np.linalg.norm(nr,axis=2,keepdims=True)
    s=np.linspace(0,1,len(A)); dm=dome(s) if callable(dome) else np.full(len(A),dome); ex=exp(s) if callable(exp) else np.full(len(A),exp); prof=1-np.abs(2*v-1)**ex[:,None]
    if not l: prof=1-np.abs(v)**ex[:,None]
    if not rr: prof=1-np.abs(1-v)**ex[:,None]
    d=np.where(l,v*w[:,None],1e3); d=np.minimum(d,np.where(rr,(1-v)*w[:,None],1e3)); pp=p*np.minimum(1,w/12)[:,None]; crown=dm[:,None]*prof if not hf else dm[:,None]*prof*(1-tt)+tt*D(G[...,0],G[...,2]); h=crown+pp*(1-np.exp(-d/r))
    for side in st: ds=(v if side=='l' else 1-v)*w[:,None]; h-=.55*np.exp(-((ds-(np.interp(-A[:,2],[-260,-200,-150,-110,-60,-10,30],[3.0,3.15,4.,4.5,3.8,3.15,3.0])[:,None] if side in near else 4.5))/.9)**2)
    U=np.stack([alen(G[:,G.shape[1]//2])[:,None]+0*v,np.where(True,v*w[:,None],0)],-1);
    if uvref=='A': U=np.stack([np.broadcast_to(alen(A)[:,None],v.shape),v*w[:,None]],-1)
    if uvref=='B': U=np.stack([np.broadcast_to(alen(B)[:,None],v.shape),(v-1)*w[:,None]],-1)
    if wr: h+=noise2(U,45,seed,wr)*(1-np.exp(-d/8))
    if upf is not None: h=h+upf(G,v,w)
    if tuck: al_=alen(G[:,G.shape[1]//2]); q=np.clip(((al_-tuck) if tuck>0 else al_[-1]-al_+tuck+1)/15,0,1); q=np.sqrt(1-(1-q)**2)[:,None]; base=dm[:,None]*prof*(name in('insert_centre','insert_side')); h=base+(h-base)*q  # upholstery rolls under the trim edge
    G2=G+nr*h[...,None]
    if uvmode=='front': # x-surface arclength from the centre line / running height
        U=np.stack([G[...,0],np.broadcast_to(alen(center)[:,None] if center is not None else alen(G[:,0])[:,None],v.shape)],-1)
    c=G2;
    wd=np.interp(-A[:,2],[-260,-200,-150,-110,-60,-10,30],[.45,.6,1.5,2.,1.3,.6,.45])[:,None]   # the pair runs wider round the shoulder: 9 to 12 mm apart
    at_=lambda a,b,side:(lambda k:np.where(k<1,G2[:,a]*(1-k)+G2[:,b]*k,G2[:,b]*(2-k)+G2[:,b+(1 if a>0 else -1)]*(k-1)))(np.clip(wd,0,2)) if side in near else G2[:,6 if a>0 else -7]
    if l: PATH[name+'_l']=(at_(4,5,'l'),nr[:,6],fr); c=np.concatenate([(G2[:,:1]-nr[:,:1]*flange),c],1); U=np.concatenate([U[:,:1]-uvx(U[:,2:3]-U[:,:1])*flange,U],1)
    if rr: PATH[name+'_r']=(at_(-5,-6,'r'),nr[:,-7],fr); c=np.concatenate([c,(G2[:,-1:]-nr[:,-1:]*flange)],1); U=np.concatenate([U,U[:,-1:]+uvx(U[:,-1:]-U[:,-3:-2])*flange],1)
    if hem in('start','both'):  # leading edge turned in behind the neighbouring panel
        ne=np.concatenate([nr[:1,:1]]*int(l)+[nr[:1]]+[nr[:1,-1:]]*int(rr),1); fw=uvx(c[:1]-c[2:3]); c=np.concatenate([c[:1]-ne*24+fw*2.5,c[:1]-ne*5+fw*2.5,c[:1]-ne*1.4+fw*1.5,c],0); U=np.concatenate([U[:1]-[q,0] for q in (25,6,2)]+[U],0); nr=np.concatenate([nr[:1]]*3+[nr],0)
    if hem in(True,'both'):  # lower edge turned in, so the cover reads as stuffed, not as a sheet
        ne=np.concatenate([nr[-1:,:1]]*int(l)+[nr[-1:]]+[nr[-1:,-1:]]*int(rr),1); c=np.concatenate([c,c[-1:]-ne*1.2+[0,0,-1.6],c[-1:]-ne*4+[0,0,-2.4],c[-1:]-ne*22+[0,0,-2]],0); U=np.concatenate([U]+[U[-1:]+[q,0] for q in (2,5,23)],0); nr=np.concatenate([nr]+[nr[-1:]]*3,0)
    g=np.cross(np.gradient(c,axis=0),np.gradient(c,axis=1)); flip=(g[:,2:-2]*np.concatenate([nr[:,:1]]*int(l)+[nr]+[nr[:,-1:]]*int(rr),1)[:,2:-2]).sum(2).mean()<0
    add(name,c,mat,fr,uv=U,mirror=mirror,flip=flip); return G2,nr
def uvx(d): return d/np.maximum(np.linalg.norm(d,axis=-1,keepdims=True),1e-6)
def pw(xs,ys): f=PchipInterpolator(xs,ys); return lambda s:f(np.clip(s,xs[0],xs[-1]))
# ======================================================= BACKREST (frame S)
def ext(P,z,keep=.35):
    P=P[P[:,2]>z] if P[-1,2]<z else P; d=P[-1]-P[nearest(P,P[-1]+[0,0,60])]; d=d/abs(d[2]); d=np.array([d[0]*keep,d[1]*keep,-1.]); L=P[-1,2]-z; return np.r_[P,P[-1]+d*np.linspace(0,L,40)[1:,None]] if L>1 else P
cr=sm(crv('cr'),14); ds=sm(crv('ds'),14); hp=sm(crv('hp'),8); bg=sm(crv('bg'),8); tr=crv('tr'); rt=crv('rt'); ins=sm(crv('ins'),12); ch=sm(crv('ch'),12); sh=crv('sh'); kp=sm(crv('kp'),6); sw=crv('sw'); dbx=crv('dbx'); be=sm(crv('be'),20)
if os.path.exists('../refs/dsfix.npy'):     # outer seam moved to where two photos show its blue stitching (dsfit.py)
    _q=np.load('../refs/dsfix.npy'); ds=sm(ds+np.stack([np.interp(-ds[:,2],-_q[:,0],_q[:,i],0,0) for i in (1,2,3)],1),4)
for q in (cr,ds,hp,bg,tr,rt,be): q[0,0]=0
tr[-1,0]=0; rt[-1,0]=0
ZB=-561.
srL=[(1290,600),(1000,920),(720,1310),(600,1500),(545,1700),(530,1900),(530,1960)]; srp=ats(CAM['B56'],sb(srL),1267,x=240.)
bgu=bg[:np.argmax(bg[:,2]<-128)]; sr=spl(np.r_[bgu[::60],[bgu[-1]],[p for p in srp if p[2]<-165]],500); isr=nearest(sr,kp[0]); kp=kp+(sr[isr]-kp[0])*np.exp(-(alen(kp)/32)**1.4)[:,None]; kp[0]=sr[isr]
cr_,ds_,ins_,ch_,sr_=ext(cr,ZB),ext(ds,ZB),ext(ins,ZB),ext(ch,ZB),ext(sr,ZB)
if __name__=='__main__':
    print('backrest curves ready; sr:',np.round(srp).tolist())
isc=nearest(cr_,sh[-1]); _z=sh[:,2]; _h=side0=hp[np.argmax(hp[:,0]>70):]; _hx=np.interp(-_z,-_h[:,2],_h[:,0]); _hy=np.interp(-_z,-_h[:,2],_h[:,1]); _c=cr_[(cr_[:,2]>40)]; _cx=np.interp(-_z,-_c[:,2],_c[:,0]); _cy=np.interp(-_z,-_c[:,2],_c[:,1])
_q=np.clip((sh[:,0]-_hx)/(_cx-_hx),0,1); _y=_hy+(_cy-_hy)*_q; _w=1-(1-np.clip((_z-_z[0])/26,0,1))**2.5; sh[:,1]=(tr[its0:=nearest(tr,sh[0]),1]+1)*(1-_w)+_y*_w; sh=sm(sh,10); sh[-1]=cr_[isc]
cr_sh=cr_[isc:].copy(); shr=sh[::-1].copy(); shr[0]=cr_sh[0]
its=nearest(tr,sh[0]); iti=nearest(tr[len(tr)//2:],ins[0])+len(tr)//2
# headrest centre: Coons patch
t45=np.gradient(hp,axis=0); ic=int(np.argmax(-t45[:,2]>.8*t45[:,0])); top=hp[:ic+1]; side_=hp[ic:]; ith=nearest(tr[:len(tr)//2],hp[-1]); bot=tr[:ith+1].copy(); bot[-1]=hp[-1]
def coons():
    nu=100; T=rs(top,60); Bt=rs(bot,60); T=np.r_[T[::-1]*[-1,1,1],T[1:]]; Bt=np.r_[Bt[::-1]*[-1,1,1],Bt[1:]]; Rr=rs(side_,nu); Lr=Rr*[-1,1,1]; wd=np.full(nu,140.); v=vsamp(wd,40)[0]; e=E/200; u=np.r_[e,np.linspace(e[-1],1,nu-len(e)+1)[1:]]
    f=lambda P,t:np.stack([np.interp(t,np.linspace(0,1,len(P)),P[:,i]) for i in range(3)],1)
    TT,BB,LL,RR=f(T,v),f(Bt,v),f(Lr,u),f(Rr,u); U,V=np.meshgrid(u,v,indexing='ij'); U=U[...,None]; V=V[...,None]
    G=(1-U)*TT[None]+U*BB[None]+(1-V)*LL[:,None]+V*RR[:,None]-((1-U)*(1-V)*TT[0]+(1-U)*V*TT[-1]+U*(1-V)*BB[0]+U*V*BB[-1])
    n=normals(G,(0,-1,0)); w=np.linalg.norm(G[:,-1]-G[:,0],axis=1)[:,None]; H=np.linalg.norm(G[-1]-G[0],axis=1)[None]; dd=np.minimum(np.minimum(V[...,0]*w,(1-V[...,0])*w),U[...,0]*H)
    h=7*(1-(2*V[...,0]-1)**2)*(1-(1-np.minimum(U[...,0]*1.6,1))**2)+2.2*(1-np.exp(-dd/2.4)); UV=np.stack([G[...,0],-G[...,2]],-1); h=h+noise2(UV,60,3,.2)*(1-np.exp(-dd/10)); qb=np.clip((1-U[...,0])*H/16,0,1); h=h*np.sqrt(1-(1-qb)**2)-1.2*(1-qb)**2; G2=G+n*h[...,None]
    fl=np.concatenate([G2[:1]-n[:1]*4,G2,G2[-1:]+[0,11,-4.5]],0); nn=np.concatenate([n[:1],n,n[-1:]],0); fl=np.concatenate([fl[:,:1]-nn[:,:1]*4,fl,fl[:,-1:]-nn[:,-1:]*4],1); UV=np.pad(UV,((1,1),(1,1),(0,0)),'edge')
    g=np.cross(np.gradient(fl,axis=0),np.gradient(fl,axis=1)); add('headrest_centre',fl,'leather','S',uv=UV,mirror=False,flip=g[5:-5,5:-5,1].mean()>0)
def around(rin,outer,n):
    """pair the opening's edge with the panel's outer seam by landmarks, so no panel line can ever cross the opening"""
    ir=int(np.argmax(rin[:,0])); near=lambda P,lo,hi,x,z:lo+int(np.argmin((P[lo:hi,0]-x)**2+(P[lo:hi,2]-z)**2)); so,sr__=alen(outer),alen(rin); L=len(rin); O=len(outer)
    io=near(outer,0,O,246,-53); ik=near(outer,0,O,243,-131); PR=[(0,48,0,261),(60,48.4,66,231),(105,47,107,128),(137,40,150,75),(159,32,193,35),(177,9,233,0),(180.5,-9,246,-53),(177.5,-19,243,-105),(171,-22,226,-138),(158,-23,205,-147),(140,-23,190,-154),(118,-22.8,179,-164),(92,-23,172,-176),(60,-23,168,-188),(0,-23,167,-199)]
    a=[];b=[];la=lb=0
    for x,z,X,Z in PR: la=near(rin,la,L,x,z); lb=near(outer,lb,O,X,Z); a.append(la); b.append(lb)
    a[0]=b[0]=0; a[-1]=L-1; b[-1]=O-1; sa,sb_=sr__[a],so[b]; q=PchipInterpolator(sa,sb_); d=np.gradient(q(np.linspace(0,sa[-1],2000)),sa[-1]/1999); dens_=np.cumsum(1+.35*np.clip(d,0,8)); t=np.interp(np.linspace(dens_[0],dens_[-1],n),dens_,np.linspace(0,sa[-1],2000)); T=q(t); f=lambda P,s,t:np.stack([np.interp(t,s,P[:,k]) for k in range(3)],1)
    return f(rin,sr__,t),f(outer,so,T)
def membrane(poly,amp,q=.62,h=1.5):
    """height of a skin inflated inside a closed outline (x,z): solves lap u = -1, u=0 on the outline"""
    from matplotlib.path import Path; import scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.interpolate import RegularGridInterpolator
    lo=poly.min(0)-3*h; hi=poly.max(0)+3*h; gx=np.arange(lo[0],hi[0],h); gz=np.arange(lo[1],hi[1],h); X,Z=np.meshgrid(gx,gz,indexing='ij'); I=Path(poly).contains_points(np.c_[X.ravel(),Z.ravel()]).reshape(X.shape); I[0]=I[-1]=False; I[:,0]=I[:,-1]=False
    k=-np.ones(X.shape,int); k[I]=np.arange(I.sum()); r,c,d=[np.arange(I.sum())],[np.arange(I.sum())],[np.full(I.sum(),4.)]
    for ax,st in ((0,1),(0,-1),(1,1),(1,-1)): nb=np.roll(k,st,ax)[I]; o=nb>=0; r.append(np.where(o)[0]); c.append(nb[o]); d.append(-np.ones(o.sum()))
    u=np.zeros(X.shape); u[I]=spsolve(sp.csr_matrix((np.concatenate(d),(np.concatenate(r),np.concatenate(c)))),np.full(I.sum(),h*h)); f=RegularGridInterpolator((gx,gz),gaussian_filter1d(gaussian_filter1d(u,1.,axis=0),1.,axis=1),bounds_error=False,fill_value=0.); m=u.max(); return lambda x,z:amp*(np.maximum(f(np.stack([x,z],-1)),0)/m)**q
def backrest():
    coons()
    def rollin(P,e,L=11.):   # last L mm curl rearwards onto the trim edge, then pass behind the lip
        al=alen(P); q=np.clip((al-al[-1]+L)/L,0,1); w=1-np.sqrt(np.maximum(1-q**2,0)); d=np.asarray(e)-P[-1]; P=P+np.c_[0*w,w*d[1],(q**2)*d[2]]; t=np.linspace(0,1,5)[1:,None]; return np.r_[P,P[-1]+t*[0,7,.3]]
    e1=tr[ith]+[0,1.0,.4]; e2=tr[its]+[0,1.0,.4]
    hs=hp[(hp[:,2]<275)&(hp[:,0]>30)]; cs_=cr_[(cr_[:,2]<292)&(cr_[:,2]>-150)]; ti=tr[its:iti]+[0,1.,0]; is_=ins_[ins_[:,2]>-150]; P=np.concatenate([rs(q,n) for q,n in ((hs[alen(hs)<alen(hs)[-1]-12],60),(cs_,110),(ti,70),(is_,40),(sh[(sh[:,2]>75)&(sh[:,2]<125)],8))]); fF=RBFInterpolator(P[:,[0,2]],P[:,1],kernel='thin_plate_spline',smoothing=2.); F=lambda x,z:fF(np.c_[np.ravel(x),np.ravel(z)]).reshape(np.shape(x))
    ss=lambda q:(lambda t:t*t*(3-2*t))(np.clip(q,0,1)); ph=np.r_[hp[ic:],sh,cr_[:isc][::-1]][:,[0,2]]; pb=np.r_[shr,tr[its:iti],ins_[ins_[:,2]>-330],cr_sh[cr_sh[:,2]>-330][::-1]][:,[0,2]]; Dh=membrane(ph,4.,.7); Db=membrane(pb,8.5,.8)
    panel('headrest_side',rollin(rs(hp,500),e1),rollin(rs(np.r_[cr_[:isc],sh[::-1]],500),e2),'leather','S',(0,-1,0),ni=16,dome=pw([0,.3,.7,1],[3,4,6,3]),st=('l',),p=1.8,seed=1,tuck=-8.5,fan=1.2,hf=(F,Dh,lambda z:ss((250-z)/60)*ss((z-50)/14)),uvref='A')
    inner=np.r_[shr,tr[its:iti],ins_]; panel('bolster_inner',inner,cr_sh,'leather','S',(-.3,-1,0),ni=30,dome=pw([0,.12,.25,.45,.7,1],[1,2.5,5,10,9,3]),p=1.8,seed=2,fan=1.2,hf=(F,Db,lambda z:ss((z+125)/60)),uvref='B')
    panel('bolster_crest',cr_,ds_,'leather','S',(0,-1,0),ni=16,dome=pw([0,.15,.4,.7,1],[4,5,7,8,5]),st=('l','r'),near=('r',),p=2.4,r=1.8,seed=4,hem=True)
    dbt=cKDTree(rs(np.r_[dbx,dbx[-1:]+(dbx[-1:]-dbx[-40:-39])*1.5],400)); panel('bolster_side',ds_,sr_,'leather','S',(.6,.2,.3),near=('l',),step=1.3,upf=lambda G,v,w:(lambda d:.5-2.0*np.exp(-(d/1.7)**2)-.5*np.exp(-(d/9)**2)*0-.5)(dbt.query(G.reshape(-1,3))[0].reshape(G.shape[:2])),ni=22,dome=pw([0,.2,.5,1],[5,6,6,5]),st=('l',),p=2.4,r=1.8,seed=5,hem=True)
    a=np.r_[tr[iti:][::1],]; # insert, tops tucked under the trim
    up=lambda P,q:np.r_[[np.array(q,float)],P]
    chT=up(ch_,ch_[0]+[0,10,5]); insT=up(ins_,ins_[0]+[0,10,5])
    A,B=match(chT,insT,2.6); cen=np.c_[np.zeros(len(A)),A[:,1:]]
    panel('insert_side',A,B,'alcantara','S',(0,-1,0),ni=12,dome=lambda s_:np.interp(s_*alen(cen)[-1],[0,10,45,110],[-3.4,-3.0,1.,3.5]),p=2.2,r=2.6,uvmode='front',center=cen,matched=True,seed=6,wr=.12,tuck=10.5)
    ytr=lambda s:np.interp(s*alen(cen)[-1],[0,9,30,70,140,230,1000],[-4.8,-5.2,-5.0,-3.4,-.4,2.5,2.5])
    panel('insert_centre',A*[-1,1,1],A,'alcantara','S',(0,-1,0),ni=48,dome=ytr,p=2.2,r=2.6,uvmode='front',center=cen,matched=True,mirror=False,seed=7,wr=.14,tuck=10.5)
    # ------------- rear shell: O-grid between trim and outer seam, depth from thin-plate interpolation
    ikb=nearest(be,kp[-1]); kpe=kp.copy(); kpe[-1]=be[ikb]; outer=np.r_[sr[:isr],kpe,be[:ikb][::-1]]; outer[0,0]=0; outer[-1,0]=0
    lo=(outer[:,2]<-195)&(outer[:,0]>150); ikp=int(np.argmax(lo)); ico=int(np.argmax(outer[:,0]*(outer[:,2]<-500)-outer[:,2]*.2*(outer[:,2]<-500))); nA=400
    A,B=around(rt,outer[:ikp+1],nA); wA=np.linalg.norm((B-A)[:,[0,2]],axis=1); vA=vsamp(wA,64,l=False); XA=A[:,None,[0,2]]+(B-A)[:,None,[0,2]]*vA[...,None]
    # below the opening: four-sided patch centre line / last fan line / corner seam / bottom edge
    nB=170; tb=np.r_[np.linspace(0,1-9/345,nB),1-np.array([7,5.4,4,2.8,1.8,1,.4,0])/345]; v0=vA[-1]; f1=lambda P,t:(lambda a_:np.stack([np.interp(t*a_[-1],a_,P[:,k]) for k in range(P.shape[1])],1))(alen(P))
    Tp=XA[-1]; Rg=f1(outer[ikp:ico+1][:,[0,2]],tb); Bm=f1(outer[ico:][::-1][:,[0,2]],v0); Lf=np.c_[0*tb,Tp[0,1]+(Bm[0,1]-Tp[0,1])*tb]; U_=tb[:,None,None]; V_=v0[None,:,None]
    XB=(1-U_)*Tp[None]+U_*Bm[None]+(1-V_)*Lf[:,None]+V_*Rg[:,None]-((1-U_)*(1-V_)*Tp[0]+(1-U_)*V_*Tp[-1]+U_*(1-V_)*Bm[0]+U_*V_*Bm[-1])
    XZ=np.concatenate([XA,XB[1:]],0); nT=len(XZ)
    swp=rs(sw,20); pts=[rs(rt,60),rs(outer,140),swp[swp[:,2]<-60]]; P=np.concatenate(pts); P=np.r_[P,P[P[:,0]>1]*[-1,1,1]]; _,k=np.unique(np.round(P[:,[0,2]]/3),axis=0,return_index=True); P=P[k]; f=RBFInterpolator(P[:,[0,2]],P[:,1],kernel='thin_plate_spline',smoothing=.5); Q=XZ.reshape(-1,2); Y=f(Q)
    od=rs(outer,3000); rd_=rs(rt,2000); dO,kO=cKDTree(od[:,[0,2]]).query(Q); dI,kI=cKDTree(rd_[:,[0,2]]).query(Q); Y+=(od[kO,1]-f(od[:,[0,2]])[kO])*np.exp(-dO/14)+(rd_[kI,1]-f(rd_[:,[0,2]])[kI])*np.exp(-dI/14)
    x,z=Q.T; swd=rs(sw,200); xs=np.interp(-z,-swd[:,2],swd[:,0]); on=(z<-20)&(z>-420); e=x-xs; fade=np.clip((-45-z)/70,0,1)*np.clip((z+400)/110,0,1)*np.clip(dO/25,0,1); ridge=2.6*np.exp(-(e/9)**2)-5.5*np.where(e>0,np.exp(-e/60)*(1-np.exp(-(e/14)**2)),0); Y+=np.where(on,ridge*fade,0)
    # recessed knee area with arched upper edge (x half width 150, crown z=-222)
    zz=-222-95*(np.abs(x)/150)**2.6; rd=np.clip((zz-z)/42,0,1); rd=rd*rd*(3-2*rd); lat=1-np.clip((np.abs(x)-150)/28,0,1); low=np.clip((z+553)/90,0,1); Y-=13*rd*lat**2*(.35+.65*low)
    G=np.stack([Q[:,0],Y,Q[:,1]],1).reshape(nT,-1,3); nr=normals(G,(0,1,0)); nr[nA:,0,0]=0; nr/=np.linalg.norm(nr,axis=2,keepdims=True); d=dO.reshape(nT,-1); h=1.7*(1-np.exp(-d/1.7)); UV=np.stack([G[...,0],G[...,2]],-1); h+=noise2(UV,70,9,.07)*(1-np.exp(-d/10)); G2=G+nr*h[...,None]; G2[nA:,0,0]=0
    # lay the grain along the true surface: walk out from the middle column with real 3-D lengths
    m_=G2.shape[1]//2; dU=np.diff(np.stack([G2[...,0],G2[...,2]],-1),axis=1); L3=np.linalg.norm(np.diff(G2,axis=1),axis=2); L2=np.maximum(np.linalg.norm(dU,axis=2),1e-6); dU=dU*np.clip(L3/L2,1,8)[...,None]; UV=np.zeros(G2.shape[:2]+(2,)); UV[:,m_]=G2[:,m_][:,[0,2]]; UV[:,m_+1:]=UV[:,m_:m_+1]+np.cumsum(dU[:,m_:],1); UV[:,:m_]=UV[:,m_:m_+1]-np.cumsum(dU[:,:m_][:,::-1],1)[:,::-1]
    fl=G2[:,:1]-nr[:,:1]*np.where(np.arange(nT)<nA,6.,0.)[:,None,None]; c=np.concatenate([fl,G2,G2[:,-1:]-nr[:,-1:]*4],1); UV=np.concatenate([UV[:,:1]-uvx(UV[:,3:4]-UV[:,:1])*np.where(np.arange(nT)<nA,6.,0.)[:,None,None],UV,UV[:,-1:]+uvx(UV[:,-1:]-UV[:,-4:-3])*4],1)
    c=np.concatenate([c,c[-1:]-np.pad(nr,((0,0),(1,1),(0,0)),'edge')[-1:]*4],0); UV=np.concatenate([UV,UV[-1:]+[0,-4]],0); g=np.cross(np.gradient(c,axis=0),np.gradient(c,axis=1))[...,1].mean(); add('rear_shell',c,'leather_rear','S',uv=UV,flip=g<0)
    # corner panel between kp seam and side strip
    ik=sr_[isr:]; kpd=ext(kpe,ZB); panel('rear_corner',kpd,ik,'leather_rear','S',(.7,.7,0),ni=26,dome=pw([0,.1,.2,.4,.8,1],[0,1,5,13,15,10]),p=1.7,r=1.7,exp=2.2,seed=10,lam=.3,hem=True)
    # felt / carpet skirt below the leather edge
    b0=rs(be,90); b1=b0*[.985,1,1]+[0,-8,-13]; b2=b0*[.95,1,1]+[0,-42,-34]; b3=b0*[.92,1,1]+[0,-95,-36]; add('felt_skirt',np.stack([b0+[0,-3,3],b0+[0,1.5,0],b1,(b1+b2)/2+[0,6,-4],b2,b3],1),'felt','S',flip=True)
    # shoulder cross seam (stitched) as a path on the side panel
    q=rs(dbx,30); PATH['dbx']=(q,None,'S')
# ======================================================= CUT-OUT TRIM (frame S)
def rounded(P,n=5):
    P=np.asarray(P); out=[]; m=P.shape[1]; t=np.linspace(0,m-1,(m-1)*n+1); s=np.arange(m); f=PchipInterpolator(s,P,axis=1); return f(t)
def trim():
    import cutgeo; cutgeo.build(add)
def logo():
    import mapbox_earcut as ec
    o=LOGO['out'].copy();
    def fil(P,n=6):  # keep corners, smooth the two swooshes
        return P
    sw1=PchipInterpolator(np.arange(2,10),o[2:10])(np.linspace(2,9,40)); sw2=PchipInterpolator(np.arange(20,29),o[20:29])(np.linspace(20,28,48)); out=np.r_[o[:2],sw1,o[10:20],sw2,o[29:]]
    red=LOGO['red'].copy(); red[2:]=red[2:]; blk=LOGO['blk'].copy(); x0=red[:,0]
    red=np.array([(2.55,24.7),(6.3,24.7),(3.35,17.6),(2.4,15.7),(1.2,14.6),(-.2,14.2),(-1.55,14.9)]); red=np.r_[red[:2],PchipInterpolator(np.arange(5),red[2:])(np.linspace(0,4,14))]
    def ext_(P,y0,y1,mat,name,mirrorx=False,scale=1.,cx=0.,cz=0.):
        P=(P-[cx,cz])*scale+[cx,cz]; P=P*([-1,1] if mirrorx else [1,1]);
        if mirrorx: P=P[::-1]
        n=len(P); tri=np.asarray(ec.triangulate_float64(P,np.array([n],dtype=np.uint32))).reshape(-1,3); lean=.068*P[:,1] if y0>20 else 0*P[:,1]; V=np.r_[np.c_[P[:,0],y0+lean,P[:,1]],np.c_[P[:,0],y1+lean,P[:,1]]]; k=np.arange(n); q=np.stack([k,(k+1)%n,(k+1)%n+n,k+n],1); f=[list(t) for t in tri]+[list(a) for a in q]
        MESH.append(dict(name=name,v=toW(V,'S'),f=f,uv=np.c_[V[:,0],V[:,2]],mat=mat,attr=None,flat=True))
    # the badge reads correctly from the front (viewer's +x is seat -x mirrored by viewing direction => coordinates are already in the front view)
    ext_(out,-1.4,1,'logo_white','N_front_white'); ext_(red,-1.75,1,'logo_red','N_front_red'); ext_(blk,-1.75,1,'logo_black','N_front_black')
    ext_(out,43.4,42,'badge','N_rear_badge',True); ext_(red,43.7,42,'badge_red','N_rear_red',True); ext_(blk,43.7,42,'gloss','N_rear_black',True)
# ======================================================= CUSHION (frame L: x, rear y, up z)
def cushion():
    lv=lambda n:S2L(crv(n,'C')); cc=sm(ev(DS['cc'],np.linspace(0,1,800)),25); cd=sm(ev(DS['cd'],np.linspace(0,1,800)),30); cu_=sm(ev(DS['cu'],np.linspace(0,1,800)),30); cp=sm(ev(DS['cp'],np.linspace(0,1,400)),15); ci=sm(lv('ci'),25); cs=sm(lv('cs'),20); cl=sm(lv('cl'),20); ff=sm(lv('ff'),20)
    ct=rs(np.array([(0,-120,1.5),(50,-119,1.2),(91,-116.5,-1),(130,-110,1.5),(166,-100,3)],float),200)
    ics=nearest(cs,ct[nearest(ct,(91,-116,-1))]); cs=cs[:ics+1]; cl=np.r_[cs[-1:],cl[8:]]; j=nearest(ci,ct[-1]);
    cp0=cc[0].copy(); ff=ff+(ci[0]-ff[0])*np.exp(-alen(ff)/30)[:,None]
    def blend(P,q,L): return P+(np.asarray(q)-P[0])*np.exp(-(alen(P)/L)**1.5)[:,None]
    cp=blend(cp,cc[0],25); cd=cd[nearest(cd,(238,-452,90)):]; cd=blend(cd,cp[nearest(cp,(203,-465,64))],75); cu_=cu_[nearest(cu_,(215,-462,28)):]; cu_=blend(cu_,cp[nearest(cp,(206,-473,24))],60)
    def back(P,y,z,x=None):  # carry a curve on rearwards, under the backrest
        q=P[-1]; e=np.array([q[0] if x is None else x,y,z],float); t=np.linspace(0,1,40)[1:,None]; return np.r_[P,q+(e-q)*t]
    cc_=back(cc,70,14,150); cd_=back(cd,70,20,172); cu_=back(cu_,60,-20,215); ci_=back(ci,75,-2,150); cl_=back(cl,75,2,82)
    cb=spl([tuple(cp[-1]),(236,-420,5),(254,-360,10),(258,-300,8),(258,-240,4),(256,-170,2),(250,-90,-6),(230,-10,-20),(205,60,-30)],500)
    down=lambda P,z:np.r_[P,P[-1]+np.array([[.02*k,.12*k,-k] for k in np.linspace(0,P[-1,2]-z,30)[1:]])]
    def under(P,z,back,p=1.7,dx=0.): k=np.linspace(0,1,40)[1:]; D=P[-1,2]-z; return np.r_[P,np.c_[P[-1,0]+dx*k,P[-1,1]+back*k**p,P[-1,2]-D*k]]
    ffd=under(ff,-95,36,1.6,-3); cpd=under(cp,-95,27,1.25,0)
    # ---- centre insert incl. front roll
    A=np.r_[cs[::-1],ci[:nearest(ci,cs[0])][::-1],ffd]; A=sm(rs(A,900),10); B=A.copy(); A,_=match(A,A,2.6); s=alen(A); sF=s[nearest(A,(186,-424,83))]; L=s[-1]; yv=A[:,1];
    dome=lambda q:np.interp(q*L,[0,60,150,sF-90,sF-35,sF,sF+30,sF+62,sF+100,sF+140,L],[1,2,4,11,17,17,6,1,2,8,11]); ex=lambda q:np.interp(q*L,[0,150,sF-60,sF,sF+60,L],[2,2.4,3.6,5,3.4,2.2])
    cen=np.c_[0*s,A[:,1:]]; panel('cushion_centre',A*[-1,1,1],A,'alcantara','L',(0,-.3,1),ni=56,dome=dome,exp=ex,p=2.2,r=2.6,uvmode='front',center=cen,matched=True,mirror=False,seed=21,wr=.5,hem='start')
    PATH['_front']=(A,None,'L')
    i0=nearest(ci_,cs[0]); a,b=cs[::-1],ci_[i0:j+1][::-1]; aa,bb=match(np.r_[a],np.r_[b],2.6); panel('cushion_insert_side',aa,bb,'alcantara','L',(0,0,1),ni=14,dome=pw([0,.5,1],[3,3.5,1]),p=2.2,r=2.6,uvmode='front',matched=True,center=None,seed=22,wr=.4)
    a,b=match(cl_,ci_[j:],2.6); g=np.linspace(0,1,len(a)); panel('cushion_rear_side',a,b,'alcantara','L',(0,0,1),ni=12,dome=2.5,p=2.2,r=2.6,uvmode='front',matched=True,seed=23,wr=.3); panel('cushion_rear_centre',a*[-1,1,1],a,'alcantara','L',(0,0,1),ni=40,dome=3,p=2.2,r=2.6,uvmode='front',matched=True,mirror=False,seed=24,wr=.4,hem='start')
    # ---- bolsters
    panel('cushion_bolster_inner',ci_,cc_,'leather','L',(-1,0,.6),ni=26,dome=pw([0,.15,.5,.8,1],[2,6,8,5,3]),p=2.2,seed=25,hem='start'); panel('cushion_bolster_crest',cc_,cd_,'leather','L',(.1,0,1),ni=16,dome=pw([0,.1,.5,.85,1],[2,6,8,6,3]),st=('l','r'),p=2.4,r=1.8,seed=26,hem='start')
    panel('cushion_side_upper',cd_,cu_,'leather','L',(1,0,.2),ni=18,dome=pw([0,.1,.5,1],[3,7,8,5]),st=('l',),p=2.4,r=1.8,seed=27,hem='start'); panel('cushion_side_lower',cu_,cb,'leather','L',(1,0,0),ni=14,dome=pw([0,.1,.5,1],[2,5,6,4]),p=2.,r=2.4,seed=28,hem='start')
    panel('cushion_front_gusset',ffd,cpd,'alcantara','L',(.6,-1,0),ni=8,dome=3,p=1.6,r=2.2,seed=29,wr=.2)
    _t=np.linspace(0,1,len(cb))[:,None]; _d0=cpd[-1]+[0,0,2]-cb[0]; lo=cb+_d0[None]*(1-_t)+np.array([[-16,0,-34]])*_t; panel('cushion_under_side',cb,lo,'alcantara_plain','L',(1,0,0),ni=10,dome=2.5,p=1.6,seed=30,wr=.15,hem='start'); panel('cushion_front_return',cpd[nearest(cpd,cb[0]):],np.r_[lo[:1]*0+cb[:1]+[-1,2,-1],lo[:1]],'alcantara_plain','L',(1,-.4,0),ni=6,dome=0,p=.4,seed=31,wr=0) if False else None
    PATH['cs']=(cs,None,'L'); PATH['ct']=(ct,None,'L'); return dict(cc=cc_,cd=cd_,cu=cu_,cb=cb)
# ======================================================= HARD PARTS (frame L)
def loft(rings,n=1): return np.asarray(rings,float)
def rrect(P,r,n=6):
    """closed polygon with rounded corners"""
    P=np.asarray(P,float); m=len(P); o=[]; r=np.broadcast_to(r,m)
    for i in range(m):
        a,b,c=P[i-1],P[i],P[(i+1)%m]; u=(a-b)/np.linalg.norm(a-b); v=(c-b)/np.linalg.norm(c-b); ang=np.arccos(np.clip(u@v,-1,1)); d=min(r[i]/np.tan(ang/2),.48*np.linalg.norm(a-b),.48*np.linalg.norm(c-b)); p0,p1=b+u*d,b+v*d
        for t in np.linspace(0,1,n): o.append((1-t)**2*p0+2*t*(1-t)*b+t*t*p1)
    return np.array(o)
def slab(name,poly,x0,x1,mat,edge=3.,mirror=False,dish=0.,inboard=False,fr='L',steps=5,sg=1):
    """extruded side plate in the (y,z) plane with a rounded outer edge; x0 inner, x1 outer face"""
    P=np.asarray(poly,float); P=rs(np.r_[P,P[:1]],240)[:-1]; c=P.mean(0); T=np.roll(P,-1,0)-np.roll(P,1,0); N=np.stack([T[:,1],-T[:,0]],1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    if ((P-c)*N).sum(1).mean()<0: N=-N
    rings=[np.c_[np.full(len(P),x0),P]]
    for a in np.linspace(0,np.pi/2,steps): rings.append(np.c_[np.full(len(P),x1-edge+edge*np.sin(a)),P-N*edge*(1-np.cos(a))])
    Q=P-N*edge; k=[.85,.6,.35,.12,.0]
    for t in k: rings.append(np.c_[np.full(len(P),x1-dish*(1-t)),c+(Q-c)*t])
    G=np.stack(rings,1)*[sg,1,1]; add(name,G,mat,fr,mirror=mirror,closed_u=True,flip=(sg<0))
def hard():
    X=272.; f=lambda p,x:rayS(p,x)[:,1:];
    ry=np.array([-442,-428,-400,-370,-330,-290,-250,-210,-175,-140,-100,-62,-38,-10,20,45,66,82,92]); rz=np.array([-16,0,12,12,13,17,21,25,29,38,55,75,97,120,130,128,116,98,70])
    by=ry; bz=np.interp(ry,[-442,-428,-415,-400,-385,-361,-337,-306,-273,-242,-211,-182,-153,-127,-60,20,66,82,92],[-26,-30,-42,-62,-82,-97,-106,-111,-113,-111,-108,-103,-98,-92,-86,-80,-66,-40,20]);
    xt=np.interp(ry,[-442,-428,-410,-385,-340,60,80,92],[214,236,252,264,X,X,X-4,X-16])
    y=np.unique(np.r_[np.linspace(-442,-400,20),np.linspace(-400,60,130),np.linspace(60,92,16)]); s_=lambda v:gaussian_filter1d(PchipInterpolator(ry,v)(y),1.6,mode='nearest'); rz_,bz_,xt_=s_(rz),s_(bz),s_(xt); H=rz_-bz_; rr=np.minimum(9,H*.35)
    rings=[]
    for i in range(len(y)):
        a=np.linspace(0,np.pi/2,8); r=rr[i]; k_=min(1,H[i]/45); q=[(xt_[i]-34*k_,rz_[i]-16*k_),(xt_[i]-26*k_,rz_[i]-3*k_)]+[(xt_[i]-r-6*k_+(r+4*k_)*np.sin(t),rz_[i]-r+r*np.cos(t)) for t in a]; n=22
        for t in np.linspace(0,1,n+1)[1:]: z=rz_[i]-r+(bz_[i]+4*k_-(rz_[i]-r))*t; q.append((xt_[i]+k_*(-2-3*t**2+2.0*np.sin(np.pi*t)),z))
        q+=[(xt_[i]-8*k_,bz_[i]+.5),(xt_[i]-16*k_,bz_[i]+1.5)]; rings.append([(a_,y[i],b_) for a_,b_ in q])
    G=np.array(rings)
    # shallow finger recess below the height lever
    rec=[(-325,-26),(-290,-42),(-240,-40),(-205,-44),(-190,-60),(-200,-78),(-250,-84),(-300,-78),(-330,-60)]; from matplotlib.path import Path
    G2=G.copy(); yy,zz=G[...,1],G[...,2]; dd=np.hypot((yy+255)/72,(zz+52)/28); G2[...,0]-=9*np.clip(1.15-dd,0,1)**.8*(G[...,0]>258)*np.clip((zz+88)/20,0,1); G=G2
    g=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1))[:,12:28,0].mean(); add('valance_outboard',G,'plastic','L',mirror=False,flip=g<0)
    Gi=G.copy(); Gi=np.array(rings)*[-1,1,1]; add('valance_inboard',Gi,'plastic','L',mirror=False,flip=g>0)
    # height lever + round cap
    lv=[(-336,-3),(-322,-1),(-285,5),(-247,8),(-205,11),(-165,14),(-150,2),(-168,-12),(-205,-14),(-247,-20),(-290,-28),(-318,-26),(-334,-16)]; slab('height_lever',rrect(lv,[8,10,30,40,40,10,8,10,30,40,30,10,8],5),262,287,'plastic',edge=7,dish=1.5)
    t=np.linspace(0,2*np.pi,97)[:-1]; slab('lever_cap',np.c_[-152+29.5*np.cos(t),-46+29.5*np.sin(t)],262,281,'plastic',edge=2.2);
    for nm,p in dict(icon_seat=[(-168,-44),(-164,-54),(-150,-55),(-150,-52),(-161.5,-51),(-165.5,-43)],icon_back=[(-150,-55),(-147,-54),(-139,-38),(-142,-37),(-150,-51)]).items(): slab(nm,rrect(p,.8,3),280,281.6,'plastic_lt',edge=.4)
    # recline lever
    rl=[(-150,40),(-118,50),(-93,58),(-60,70),(-48,68),(-40,48),(-36,28),(-46,14),(-94,-2),(-140,-6),(-156,8)]; slab('recline_lever',rrect(rl,[14,30,30,14,6,12,12,14,40,20,14],5),260,284,'plastic',edge=6,dish=2)
    # rails (world horizontal) and seat brackets
    def box(nm,x0,x1,y0,y1,z0,z1,mat,e=1.5,fr='W'):
        P=rrect([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],e,4); G=[]
        for yv,k in ((y0,.0),(y0,.9),(y0+e,1),(y1-e,1),(y1,.9),(y1,0)): c=P.mean(0); G.append(np.c_[c[0]+(P[:,0]-c[0])*k,np.full(len(P),yv),c[1]+(P[:,1]-c[1])*k])
        add(nm,np.array(G).transpose(1,0,2),mat,fr,mirror=False,closed_u=True)
    for sg,tag in ((1,'out'),(-1,'in')):
        c=205*sg; lo,hi=sorted((c-19,c+19)); box('rail_lower_'+tag,lo,hi,-430,215,0,17,'steel'); box('rail_upper_'+tag,c-12.5,c+12.5,-385,190,14,38,'steel_dark'); box('rail_foot_f_'+tag,c-26,c+26,-448,-385,-4,24,'plastic',5); box('rail_foot_r_'+tag,c-26,c+26,180,240,-4,26,'plastic',5)
        for yv in (-300,60): box(f'bracket_{tag}_{yv}',c-4+22*sg,c+4+22*sg,yv-24,yv+24,30,150,'steel_dark',2)
    box('base_pan',-190,190,-395,110,104,122,'steel_dark',5); box('cross_tube_f',-200,200,-318,-294,58,82,'steel_dark',10); box('cross_tube_r',-200,200,48,72,58,82,'steel_dark',10)
    # closed underside of the backrest (hidden in the car, approximated): felt-covered pan just inside the leather hem
    P=rrect([(-226,-182),(-190,-196),(190,-196),(226,-182),(222,-120),(178,-84),(-178,-84),(-222,-120)],[25,30,30,25,40,30,30,40],8); c_=P.mean(0); G=[]
    for z_,k_ in ((-545,.955),(-552,.97),(-561,.965),(-569,.94),(-574,.90),(-576,.80),(-576.5,.0)): G.append(np.c_[c_+(P-c_)*k_,np.full(len(P),z_)])
    add('base_underside',np.array(G).transpose(1,0,2),'felt','S',mirror=False,closed_u=True,flip=True)
    # airbag cover on the outboard side of the backrest (frame S)
    srd=rs(sr_[isr:],400); zz=np.linspace(-172,-444,80); fy=np.interp(-zz,-srd[:,2],srd[:,1])+3; ry=np.interp(-zz,[170,300,442],[-53,-72,-93]); hgt=np.interp(-zz,[172,190,420,444],[.45,1,1,.6]); G=[]
    for i,z in enumerate(zz):
        a,b=fy[i],ry[i]; W=b-a; o=19*hgt[i]; prof=[(238,0),(247,.0),(238+o*.62,.03),(238+o*.9,.10),(238+o,.2),(238+o*1.02,.33),(238+o*.98,.42),(238+o*.98,.425),(238+o*.90,.43),(238+o*.90,.435),(238+o*.92,.445),(238+o*.93,.6),(238+o*.9,.8),(238+o*.78,.93),(238+o*.5,1.0),(236,1.01)]
        G.append([(x,a+W*t,z) for x,t in prof])
    G=np.array(G); c=G.mean((0,1)); cap=lambda R,dz:np.stack([R*0+[238,R[:,1].mean(),R[0,2]+dz],np.c_[238+(R[:,0]-238)*.7,R[:,1].mean()+(R[:,1]-R[:,1].mean())*.93,R[:,2]+dz*.8]]); G=np.concatenate([cap(G[0],5),G,cap(G[-1],-5)[::-1]]); g=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1))[10:-10,4:12,0].mean(); add('airbag_cover',G,'plastic','S',mirror=False,flip=g<0)
    # buckle, inboard
    def buckle():
        ax=Rot.from_euler('x',-26,degrees=True); W,D=17.,11.5; z=[0,.5,3,60,66,68]; k=[.0,.93,1,1,.96,.9]; P=rrect([(-D,-W),(D,-W),(D,W),(-D,W)],4,6); G=np.array([np.c_[P[:,0]*kk,P[:,1]*kk,np.full(len(P),zz)] for zz,kk in zip(z,k)]).transpose(1,0,2); o=np.array([-292,-78,42.]); f=lambda G:ax.apply(G.reshape(-1,3)).reshape(G.shape)+o; add('buckle_body',f(G),'plastic','L',mirror=False,closed_u=True,flip=True)
        P=rrect([(-D+1.5,-W+1.5),(D-1.5,-W+1.5),(D-1.5,W-1.5),(-D+1.5,W-1.5)],3,6); G=np.array([np.c_[P[:,0]*kk,P[:,1]*kk,np.full(len(P),zz)] for zz,kk in zip((66,70,71.4,71.8,71.8),(1,1,.94,.6,0))]).transpose(1,0,2); add('buckle_button',f(G),'press_red','L',mirror=False,closed_u=True,flip=True)
        P=rrect([(-3.5,-14),(3.5,-14),(3.5,14),(-3.5,14)],2,4); G=np.array([np.c_[P,np.full(len(P),zz)] for zz in (2,-40,-90,-120)]).transpose(1,0,2); add('buckle_stalk',f(G),'webbing','L',mirror=False,closed_u=True)
    buckle()
# ======================================================= STITCHES
def stitches(key,mat,pitch=5.1,L=3.7,rad=.46,s0=0,s1=None,mirror=True,lift=.18,off=None,seed=0):
    P,N,fr=PATH[key];
    if N is None: return
    P=sm(P,2); N=sm(N,3); N/=np.linalg.norm(N,axis=1)[:,None]; s=alen(P); s1=s[-1] if s1 is None else s1; c=np.arange(s0+pitch/2,s1-pitch/2,pitch); rng=np.random.default_rng(seed); c=c+rng.normal(0,.12,len(c)); f=lambda A,t:np.stack([np.interp(t,s,A[:,i]) for i in range(3)],-1)
    m=9; k=8; t=np.linspace(-1,1,m); u=c[:,None]+t[None]*L/2; ctr=f(P,u); n=f(N,u); tan=f(np.gradient(P,s,axis=0),u); tan/=np.linalg.norm(tan,axis=2,keepdims=True); b=np.cross(tan,n); b/=np.linalg.norm(b,axis=2,keepdims=True)
    prof=np.sqrt(np.clip(1-np.abs(t)**6,0,1)); prof[[0,-1]]=.35; sk=t*.32; ctr=ctr+n*(lift+rad*.55-1.0*np.abs(t)**4)[None,:,None]+b*(sk+rng.normal(0,.08,(len(c),1)))[...,None]
    a=np.arange(k)/k*2*np.pi; R=rad*prof[None,:,None,None]*(np.cos(a)[None,None,:,None]*b[:,:,None]*1.12+np.sin(a)[None,None,:,None]*n[:,:,None]*.9); V=(ctr[:,:,None]+R); ns=len(c)
    i=np.arange(m*k).reshape(m,k); q=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4); F=(q[None]+(np.arange(ns)*m*k)[:,None,None]).reshape(-1,4); uv=np.stack(np.broadcast_arrays((u[:,:,None]),a[None,None]*rad),-1).reshape(-1,2)
    for mm in ((1,-1) if mirror else (1,)): MESH.append(dict(name='st_'+key+('_o' if mm>0 else '_i'),v=toW(V.reshape(-1,3)*[mm,1,1],fr),f=F if mm>0 else F[:,::-1],uv=uv,mat=mat,attr=None))
def allst():
    for k in ('bolster_crest_r','bolster_side_l','cushion_bolster_crest_r','cushion_side_upper_l'): stitches(k,'thread_blue',L=4.2,rad=.6,seed=len(k))
    for k in ('bolster_crest_l','cushion_bolster_crest_l'): stitches(k,'thread_dark',pitch=4.7,L=3.4,rad=.36)
    stitches('headrest_side_l','thread_dark',pitch=4.7,L=3.4,rad=.36)
def weld(names):
    """join mirrored halves on the centre line so shading runs straight through"""
    for nm in names:
        a=next(m for m in MESH if m['name']==nm+'_out'); b=next(m for m in MESH if m['name']==nm+'_in'); n=len(a['v']); on=np.abs(a['v'][:,0])<1e-6; mp=np.arange(n)+n; mp[on]=np.where(on)[0]; f=np.r_[a['f'],mp[b['f']]]; ub=b['uv']-[1000.5,0]; keep=np.ones(2*n,bool); keep[n:][on]=False; ix=np.cumsum(keep)-1
        v=np.r_[a['v'],b['v']][keep]; q=ix[f]; c=np.where(np.abs(v[:,0])<1e-6)[0]; _,k,inv=np.unique(np.round(v[c],3),axis=0,return_index=True,return_inverse=True); r=np.arange(len(v)); r[c]=c[k][inv.ravel()]; q=r[q]   # coincident centre-line points become one
        fs=[]
        for t in ([0,1,2,3],): fs=q[:,t]
        quad=(np.diff(np.sort(fs,1),axis=1)>0).all(1); tri=[]
        for w in fs[~quad]:
            u=[w[i] for i in range(4) if w[i]!=w[i-1]]
            if len(set(u))==3: tri.append(u)
        F=[list(map(int,w)) for w in fs[quad]]+[list(map(int,u)) for u in tri]; used=np.zeros(len(v),bool); used[np.array([i for w in F for i in w])]=True; jx=np.cumsum(used)-1; F=[[int(jx[i]) for i in w] for w in F]
        m=dict(a,name=nm,v=v[used],f=F,uv=np.r_[a['uv'],ub][keep][used],attr=None if a['attr'] is None else np.r_[a['attr'],b['attr']][keep][used]); i=next(k for k,x in enumerate(MESH) if x is a); MESH[i]=m; MESH[:]=[x for x in MESH if x is not b]
def build():
    backrest(); trim(); logo(); cushion(); hard(); weld(['rear_shell','bolster_crest','bolster_side','headrest_side','trim_front','trim_rear','centre_block','felt_skirt']); allst(); return MESH
if __name__=='__main__':
    import time; t=time.time(); build(); V=np.concatenate([m['v'] for m in MESH]); print('%d meshes %.2fM verts %.1fs'%(len(MESH),len(V)/1e6,time.time()-t)); print('bbox',np.round(V.min(0)),np.round(V.max(0)))
    for m in MESH:
        if not m['name'].startswith('st_'): print(m['name'],len(m['v']),np.round(m['v'].min(0)).tolist(),np.round(m['v'].max(0)).tolist(),'nan!' if np.isnan(m['v']).any() else '')
    pickle.dump(MESH,open('../refs/mesh.pkl','wb'),protocol=4)
