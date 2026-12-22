"""joint fit: cameras + nodes + 3D spline curves to marks and traces of all photos"""
import json,sys,numpy as np; from scipy.optimize import least_squares; from scipy.sparse import coo_matrix; from scipy.interpolate import BSpline; from scipy.spatial.transform import Rotation as Ro; from scipy.spatial import cKDTree
import ph; from curves import CV; import ba
def basis(n,m,deg=3):
    d=min(deg,n-1); t=np.r_[np.zeros(d),np.linspace(0,1,n-d+1),np.ones(d)]; u=np.linspace(0,1,m); return BSpline.design_matrix(np.clip(u,0,1-1e-9),t,d).toarray()
NS=48
def cam(C,P,J=False):
    """P (n,3), C (n,10) -> px and jacobians"""
    R=Ro.from_rotvec(C[:,:3]).as_matrix(); q=np.einsum('nij,nj->ni',R,P-C[:,3:6]); u=q[:,:2]/q[:,2:]; r2=(u*u).sum(1,keepdims=True); b=1+C[:,9:10]*r2; px=C[:,[8,7]]+C[:,6:7]*u*b
    if not J: return px
    # d px / d q
    n=len(P); du=np.zeros((n,2,3)); iz=1/q[:,2]; du[:,0,0]=iz; du[:,1,1]=iz; du[:,0,2]=-u[:,0]*iz; du[:,1,2]=-u[:,1]*iz
    B=np.zeros((n,2,2)); k=C[:,9]; B[:,0,0]=b[:,0]+2*k*u[:,0]**2; B[:,1,1]=b[:,0]+2*k*u[:,1]**2; B[:,0,1]=B[:,1,0]=2*k*u[:,0]*u[:,1]; Jq=C[:,6,None,None]*np.einsum('nij,njk->nik',B,du)
    JP=np.einsum('nij,njk->nik',Jq,R); JC=np.zeros((n,2,10)); JC[:,:,3:6]=-JP
    # left perturbation -> use numeric for rotvec
    for j in range(3):
        D=C.copy(); D[:,j]+=1e-6; q2=np.einsum('nij,nj->ni',Ro.from_rotvec(D[:,:3]).as_matrix(),P-C[:,3:6]); JC[:,:,j]=np.einsum('nij,nj->ni',Jq,(q2-q)/1e-6)
    JC[:,:,6]=u*b; JC[:,1,7]=1; JC[:,0,8]=1; JC[:,:,9]=C[:,6:7]*u*r2
    return px,JP,JC
class Fit:
    def __init__(s,M,T,X,C,use,V,cpr=40,kpr=.02,sm=.6,st=.4,sr=6.,freecam=True,hard=()):
        s.M,s.T,s.use=M,T,use; s.cpr,s.kpr,s.sm,s.st,s.sr=cpr,kpr,sm,st,sr; s.hard=hard; s.freecam=freecam
        nn={k:0 for k in X}; s.names=list(X); s.nix={n:i for i,n in enumerate(s.names)}; s.C=np.array([C[p] for p in use],float); s.X=np.array([X[n] for n in s.names],float); s.cv=[c for c in CV if c in V]; s.V={c:np.array(V[c],float) for c in s.cv}
        s.H=np.array([ph.size(p)[1]*750/ph.size(p)[0] for p in use])
        # layout: nodes, inner ctrl points, cameras
        s.o={}; k=3*len(s.names)
        for c in s.cv: s.o[c]=k; k+=3*(len(s.V[c])-2)
        s.oc=k; s.n=k+10*len(use); s.B={c:basis(len(s.V[c]),NS) for c in s.cv}
        s.obs=[(ci,s.nix[n.lstrip('-')],-1. if n[0]=='-' else 1.,*M[p][n]) for ci,p in enumerate(use) for n in M[p] if n.lstrip('-') in s.nix]
        s.tr=[(ci,c.lstrip('-'),-1. if c[0]=='-' else 1.,np.array(T[p][c])) for ci,p in enumerate(use) for c in T.get(p,{}) if c.lstrip('-') in s.cv]
        s.tan=[]
        for ci,c,sg,q in s.tr: t=np.gradient(np.stack([np.convolve(np.pad(q[:,i],3,mode='edge'),np.ones(7)/7,'valid') for i in range(2)],1) if len(q)>8 else q,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; s.tan.append((cKDTree(q),np.stack([-t[:,1],t[:,0]],1)))
    def pack(s): return np.concatenate([s.X.ravel()]+[s.V[c][1:-1].ravel() for c in s.cv]+[s.C.ravel()])
    def ctrl(s,q,c):
        a,b=[s.nix[n] for n in (CV[c][1][0],CV[c][1][-1])]; n=len(s.V[c]); return np.vstack([q[3*a:3*a+3],q[s.o[c]:s.o[c]+3*(n-2)].reshape(-1,3),q[3*b:3*b+3]])
    def cols(s,c):
        a,b=[s.nix[n] for n in (CV[c][1][0],CV[c][1][-1])]; n=len(s.V[c]); return np.r_[3*a,s.o[c]+3*np.arange(n-2),3*b]
    def lin(s,q):
        r=[];I=[];J=[];W=[];k=0; Cc=q[s.oc:].reshape(-1,10); s.stat={}
        def add(res,cols,vals,w):
            nonlocal k
            m=len(res); r.append(res*w); I.append(np.repeat(np.arange(k,k+m),cols.shape[1])); J.append(cols.ravel()); W.append((vals*w[:,None]).ravel()); k+=m
        def rob(e,f): return 1/np.sqrt(1+(e/f)**2)
        O=np.array(s.obs); ci=O[:,0].astype(int); pi=O[:,1].astype(int); sg=O[:,2]; P=q[:3*len(s.names)].reshape(-1,3)[pi]*np.c_[sg,np.ones((len(sg),2))]; px,JP,JC=cam(Cc[ci],P,True); JP[:,:,0]*=sg[:,None]; e=px-O[:,3:5]; en=np.linalg.norm(e,axis=1); s.em=(ci,pi,sg,en); w=rob(en/s.sm,2.)/s.sm; hd=np.array([(s.use[int(a)],s.names[int(b)]) in s.hard for a,b in zip(ci,pi)]); w=np.where(hd,1/s.sm,w)
        for d in range(2): add(e[:,d],np.c_[3*pi[:,None]+np.arange(3),s.oc+10*ci[:,None]+np.arange(10)],np.c_[JP[:,d],JC[:,d]],w)
        s.et=[]
        for (ci,c,sg,tq),(kd,nr) in zip(s.tr,s.tan):
            B=s.B[c]; V=s.ctrl(q,c); P=(B@V)*[sg,1,1]; cc=np.repeat(Cc[ci][None],len(P),0); px,JP,JC=cam(cc,P,True); JP[:,:,0]*=sg; d,i=kd.query(px); n=nr[i]; e=((px-tq[i])*n).sum(1); along=np.abs((px-tq[i])@np.array([1,0])*n[:,1]-(px-tq[i])@np.array([0,1])*n[:,0]); ok=(d<12)&~(((i==0)|(i==len(tq)-1))&(along>.8)); s.et.append((ci,c,sg,np.sqrt((e[ok]**2).mean()) if ok.any() else np.nan,np.abs(e[ok]).max() if ok.any() else np.nan,ok.mean())); w=rob(e/s.st,2.5)/s.st*ok*np.sqrt(len(tq)/NS/3).clip(.3,1.5)
            Jn=np.einsum('nij,ni->nj',JP,n); Jc=np.einsum('nij,ni->nj',JC,n); co=s.cols(c); vals=np.concatenate([B[:,:,None]*Jn[:,None,:]],0).reshape(len(P),-1); cl=np.repeat((co[:,None]+np.arange(3)).ravel()[None],len(P),0); add(e,np.c_[cl,np.repeat((s.oc+10*ci+np.arange(10))[None],len(P),0)],np.c_[vals,Jc],w)
        for c in s.cv:   # smoothness: third differences (second where few points)
            V=s.ctrl(q,c); n=len(V); co=s.cols(c); D=np.diff(np.eye(n),3 if n>5 else 2,axis=0) if n>2 else np.zeros((0,n)); 
            if not len(D): continue
            L=np.linalg.norm(V[-1]-V[0]); sg=(.012 if n>5 else .03)*L/ (1+0*n)
            for ax in range(3): add(D@V[:,ax],np.repeat((co+ax)[None],len(D),0),D,np.full(len(D),1/sg))
        # gauge and known sizes
        X=q[:3*len(s.names)].reshape(-1,3); nx=s.nix; one=lambda *t:(np.array([[a for a,_ in t]]),np.array([[v for _,v in t]],float))
        for (n,ax,v,sg) in [('wf',1,0,.3),('wf',2,0,.3),('wr',1,3000,.3),('wr',2,0,.3)]: a,b=one((3*nx[n]+ax,1)); add(np.array([X[nx[n],ax]-v]),a,b,np.array([1/sg]))
        for n in ba.CTR&set(nx): a,b=one((3*nx[n],1)); add(np.array([X[nx[n],0]]),a,b,np.array([1/1.5]))
        for a_,b_,ax,v,sg in ba.KN:
            if a_ in nx: a,b=one((3*nx[a_]+ax,2)); add(np.array([2*X[nx[a_],ax]-v]),a,b,np.array([1/sg]))
        for i in range(len(s.use)):
            for j,v,sg in ((7,s.H[i],s.cpr),(8,750,s.cpr*.6),(9,0,s.kpr)): a,b=one((s.oc+10*i+j,1)); add(np.array([Cc[i,j]-v]),a,b,np.array([1/(sg if s.freecam else 1e-6)]))
        return np.concatenate(r),coo_matrix((np.concatenate(W),(np.concatenate(I),np.concatenate(J))),shape=(k,s.n)).tocsr()
    def solve(s,it=25,verbose=1):
        from scipy.sparse.linalg import spsolve; from scipy.sparse import diags
        q=s.pack(); lam=1e-3; r,J=s.lin(q); f=(r*r).sum()
        for _ in range(it):
            A=(J.T@J).tocsc(); g=J.T@r; dg=A.diagonal()+1e-9
            d=spsolve(A+diags(dg*lam+1e-9),-g)
            if not s.freecam: d[s.oc:]=0
            q2=q+d; r2,J2=s.lin(q2); f2=(r2*r2).sum()
            if f2<f*1.02: dn=f-f2; q,r,J,f=q2,r2,J2,f2; lam=max(lam*.3,1e-7)
            else: lam*=10
            if lam>1e6: break
        if verbose: print('cost %.1f lam %.1e'%(f,lam))
        s.lin(q); s.X=q[:3*len(s.names)].reshape(-1,3).copy(); Vn={c:s.ctrl(q,c) for c in s.cv}; s.V=Vn; s.C=q[s.oc:].reshape(-1,10).copy()
        if verbose: s.report()
        return s
    def report(s,w=4):
        ci,pi,sg,en=s.em
        for i,p in enumerate(s.use):
            m=ci==i; t=[x for x in s.et if x[0]==i]; c=s.C[i]; bad=sorted(t,key=lambda x:-np.nan_to_num(x[3]))[:w]
            print(f'{p:5s} marks {m.sum():2d} med {np.median(en[m]) if m.any() else 0:.2f} | curves {len(t):2d} rms med {np.nanmedian([x[3] for x in t]) if t else 0:.2f} | f {c[6]:.0f} c {c[8]-750:.0f} {c[7]-s.H[i]:.0f} k {c[9]:.3f} |',[(('-' if x[2]<0 else '')+x[1],round(float(x[3]),2)) for x in bad],[(('-' if sg[j]<0 else '')+s.names[pi[j]],round(float(en[j]),1)) for j in np.where(m)[0][np.argsort(-en[m])[:w]]])
    def dump(s,f): json.dump({'X':dict(zip(s.names,s.X.tolist())),'C':dict(zip(s.use,s.C.tolist())),'V':{c:s.V[c].tolist() for c in s.cv}},open(f,'w'))
def initV(X,c):
    ty,ns,n=CV[c]; P=np.array([X[k] for k in ns if k in X]); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,u[-1],n); return np.stack([np.interp(t,u,P[:,i]) for i in range(3)],1)
def reV(V,n):
    """spline points for another count"""
    if len(V)==n: return V
    P=basis(len(V),200)@V; B=basis(n,200); W=np.ones(200); W[[0,-1]]=50; return np.linalg.lstsq(B*W[:,None],P*W[:,None],rcond=None)[0]
