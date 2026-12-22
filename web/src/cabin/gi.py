"""Stored light for the cabin.  For every vertex: how much of each part of the outside reaches it, straight and after bounces.
The outside is described in the car's own axes by three bands (land below -1.5 deg, low sky with hills and buildings to 18 deg, high sky), each with 1, cos and sin of the bearing (0 = ahead, + = car left):
nine numbers.  The sun is drawn live with shadows; only its bounce light is stored, as 1, cos, sin of the sun's bearing.  The viewer multiplies these with what stands round the car at that moment.
Units: received light / pi, for an outside of radiance 1 (glass tint is applied in the viewer)."""
import numpy as np,json,os
from concurrent.futures import ProcessPoolExecutor
SUNY=.48481; NAZ=16; RAYS=int(os.environ.get('RAYS',160)); LOWB,MID=np.sin(np.radians(-1.5)),np.sin(np.radians(18)); HERE=os.path.dirname(os.path.abspath(__file__))
def fib(n): i=np.arange(n)+.5; r=np.sqrt(i/n); t=np.pi*(1+5**.5)*i; return np.stack([r*np.cos(t),r*np.sin(t),np.sqrt(1-r*r)],1)
def ball(n): i=np.arange(n)+.5; y=1-2*i/n; r=np.sqrt(1-y*y); t=np.pi*(1+5**.5)*i; return np.stack([r*np.cos(t),y,r*np.sin(t)],1)
def basis(d):
    """nine numbers for each direction (three.js axes: y up, z ahead, x car left)"""
    c=np.sqrt(np.maximum(1-d[:,1]**2,1e-9)); u=np.stack([np.ones(len(d)),d[:,2]/c,d[:,0]/c],1); b=np.stack([d[:,1]<LOWB,(d[:,1]>=LOWB)&(d[:,1]<MID),d[:,1]>=MID],1); return (b[:,:,None]*u[:,None,:]).reshape(len(d),9)
SAZ=np.arange(NAZ)/NAZ*2*np.pi; SDIR=np.stack([np.sin(SAZ)*np.sqrt(1-SUNY**2),np.full(NAZ,SUNY),np.cos(SAZ)*np.sqrt(1-SUNY**2)],1); SH=np.stack([np.ones(NAZ),2*np.cos(SAZ),2*np.sin(SAZ)],0)/NAZ
_R={}
def caster(fn):
    if fn not in _R:
        from trimesh.ray.ray_pyembree import _EmbreeWrap as E; o=np.load(fn); _R[fn]=E(o['V'],o['F'],100/np.linalg.norm(np.ptp(o['V'],0)))
    return _R[fn]
def frame(N):
    s=np.where(N[:,2]>=0,1.,-1.); q=-1/(s+N[:,2]); b=N[:,0]*N[:,1]*q; return np.stack([1+s*N[:,0]**2*q,s*b,-s*N[:,0]],1),np.stack([b,s+N[:,1]**2*q,-N[:,1]],1)
def gather(a):
    P,N,fn,seed=a; R=caster(fn); n=len(P); A,B=frame(N); ph=np.random.default_rng(seed).random(n)*2*np.pi; c,s=np.cos(ph)[:,None],np.sin(ph)[:,None]; A,B=A*c+B*s,B*c-A*s; O=P+N*.0022; T=np.zeros((n,9),'f4'); near=np.zeros(n); hit=np.empty((n,RAYS),'i4')
    for j,d in enumerate(fib(RAYS)):
        dr=A*d[0]+B*d[1]+N*d[2]; h=R.run(O,dr,output=1); k=h['primID']; hit[:,j]=k; m=k<0; t=np.where(m,np.inf,h['tfar']/R.scale); near+=np.clip(t/.35,0,1)**.6
        if m.any(): T[m]+=basis(dr[m])
    S=np.zeros((n,NAZ),'f4')
    for j,d in enumerate(SDIR):
        c=N@d; k=np.flatnonzero(c>0)
        if len(k): S[k,j]=c[k]*(R.run(O[k],np.repeat(d[None],len(k),0),query='OCCLUDED')<0)
    return T/RAYS,near/RAYS,hit,S@SH.T.astype('f4')
def spread(X,w,F,n,it=3,k=.55):
    """evens out sampling noise along each surface"""
    E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; E=np.r_[E,E[:,::-1]]; from scipy.sparse import coo_matrix; M=coo_matrix((np.ones(len(E),'f4'),(E[:,0],E[:,1])),shape=(n,n)).tocsr(); M.data[:]=1; g=np.maximum(np.asarray(M.sum(1)).ravel(),1e-9)[:,None]; has=(g>1e-6)
    for _ in range(it): X=np.where(has,(1-k)*X+k*(M@X)/g,X)
    return X
def solve(parts,albedo,seats,tmp,jobs=3,bounces=3,log=print):
    """parts: {key: (P,N,F, blocks light?)} in three.js metres; seats: [(V,F,albedo)].  Returns {key: (near, T9, B3)} and the grid of light for things that move."""
    Ps,Ns,Fs,rho,own,off=[],[],[],[],{},0; blocks=[]
    for k,(P,N,F,bl) in parts.items(): own[k]=(off,len(P)); Ps.append(P); Ns.append(N); Fs.append(F+off); rho.append(np.full(len(F),albedo(k))); blocks.append(np.full(len(F),bl)); off+=len(P)
    from glbw import normals
    for V,F,al in seats: Ps.append(V); Ns.append(normals(V,F)); Fs.append(F+off); rho.append(np.full(len(F),al)); blocks.append(np.ones(len(F),bool)); off+=len(V)
    P,N,F,rho,bl=map(np.concatenate,(Ps,Ns,Fs,rho,blocks)); N=N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; _,first,u=np.unique(np.round(np.c_[P*2e3,N*4]).astype(np.int64),axis=0,return_index=True,return_inverse=True); u=u.ravel(); UP,UN,UF=P[first],N[first],u[F]; n=len(UP); fn=tmp+'/gi_scene.npz'; np.savez(fn,V=P,F=F[bl]); BF,br=UF[bl],rho[bl]
    log(n,'points,',bl.sum(),'blocking triangles'); step=16000; J=[(UP[i:i+step],UN[i:i+step],fn,i) for i in range(0,n,step)]
    with ProcessPoolExecutor(jobs) as p: R=list(p.map(gather,J))
    T0,near,hit,S=(np.concatenate([r[i] for r in R]) for i in range(4)); T0=spread(T0,None,UF,n); near=spread(near[:,None],None,UF,n)[:,0]; X0=np.c_[T0,np.zeros((n,3),'f4')]; X=X0.copy()
    for b in range(bounces):
        src=X.copy(); src[:,9:]+=S; Q=np.r_[(src[BF].mean(1)*br[:,None]).astype('f4'),np.zeros((1,12),'f4')]; Y=np.empty_like(X)
        for i in range(0,n,4000): Y[i:i+4000]=Q[hit[i:i+4000]].sum(1)/RAYS           # -1 is the row of zeros: open sky
        X=X0+spread(Y,None,UF,n)
    src=X.copy(); src[:,9:]+=S; Q=np.r_[(src[BF].mean(1)*br[:,None]).astype('f4'),np.zeros((1,12),'f4')]
    out={k:(near[u[a:a+m]],X[u[a:a+m],:9],X[u[a:a+m],9:]) for k,(a,m) in own.items()}
    return out,grid(fn,Q,log)
LO=np.array([-.80,.08,-1.16]); STEP=.08; DIM=np.array([21,17,34])
def grid(fn,Q,log):
    """light through every point of the cabin's air: mean and direction, for seats, people, wheel and camera mount"""
    R=caster(fn); g=np.stack(np.meshgrid(*[LO[i]+STEP*np.arange(DIM[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3); D=ball(400); n=len(g); C=np.zeros((n,4,12),'f4'); close=np.zeros(n); back=np.zeros(n)
    for d in D:
        dr=np.repeat(d[None],n,0); h=R.run(g,dr,output=1); k=h['primID']; m=k<0; r=Q[k].copy(); r[m,:9]=basis(d[None])[0]; C[:,0]+=r
        for a in range(3): C[:,1+a]+=r*(3*d[a])
        t=np.where(m,9,h['tfar']/R.scale); close+=t<.05; back+=(~m)&((h['Ng']@d)>0)
    C/=len(D); v=C[:,0,[0,3,6]].sum(1); back/=len(D); log('points behind surfaces: %d by facing, %d by darkness'%((back>.3).sum(),(v<.002).sum())); np.save(os.path.dirname(fn)+'/probe.npy',np.c_[g,back,v,close/len(D)]); bad=(close/len(D)>.55)|(back>.3)|(v<.0012); C=C.reshape(*DIM,48); bad=bad.reshape(*DIM); W=(~bad).astype('f4')
    for _ in range(5):      # points inside solid things borrow from their neighbours
        num=np.zeros_like(C); den=np.zeros(DIM,'f4')
        for ax in range(3):
            for s in (1,-1): z=np.roll(C*W[...,None],s,ax); w=np.roll(W,s,ax); i=[slice(None)]*3; i[ax]=0 if s==1 else -1; w[tuple(i)]=0; z[tuple(i)]=0; num+=z; den+=w
        f=(W==0)&(den>0); C[f]=num[f]/den[f][:,None]; W[f]=1
    log('grid',DIM,'points inside solids',int(bad.sum())); return C.reshape(*DIM,4,12)
def pack(near,X,B):
    """-> COLOR_0 (near, three band strengths), _pa, _pb (bearings), _pd (sun's bounce)"""
    s=lambda a:np.round(np.sqrt(np.clip(a,0,1))*255).astype('u1'); d=np.maximum(X[:,[0,3,6]],1e-6); r=np.clip(X[:,[1,2,4,5,7,8]]/np.repeat(d,2,1),-1,1); b=np.clip(B[:,1:]/np.maximum(B[:,:1],1e-7)/2,-1,1); q=np.round(np.c_[r,b]*127).astype('i1')
    return np.c_[np.round(np.clip(near,0,1)*255).astype('u1'),s(d)],q[:,:4],q[:,4:],np.round(np.sqrt(np.clip(B[:,0]/.25,0,1))*65535).astype('<u2')
def savegrid(C,path):
    c0=C[:,:,:,0]; s=np.round(np.sqrt(np.clip(c0,0,1))*255).astype('u1'); r=np.round(np.clip(C[:,:,:,1:]/np.maximum(c0[:,:,:,None],1e-6)/3,-1,1)*127).astype('i1'); open(path,'wb').write(np.array([*DIM,0],'<i4').tobytes()+np.array([*LO,STEP],'<f4').tobytes()+s.tobytes()+r.tobytes())
