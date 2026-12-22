"""MakeHuman's CC0 body (average man, 1.78 m) and a small skeleton on it. A pose is one turn (3x3, from rest to world) for each bone; joints follow down the chain."""
from common import *
from scipy.sparse import csr_matrix
from scipy.spatial.transform import Rotation as Ro
HEIGHT=1.78
class Body:
    def __init__(s):
        V,F,G=obj(); target('caucasian-male-young',V,1.); target('universal-male-young-averagemuscle-averageweight',V,1.); target('universal-male-young-maxmuscle-averageweight',V,.18)
        n=13380; k=HEIGHT/(V[:n,1].max()-V[:n,1].min()); V=V*k; s.Q=np.array([f for f,g in zip(F,G) if g=='body']); s.J={}; R=json.load(open(MH+'/default.mhskel')); jt={a:V[i].mean(0) for a,i in R['joints'].items()}
        s.V=V[:n]; s.B=[]; s.par={}; s.h={}; s.t={}
        def add(b):
            if b in s.par: return
            p=R['bones'][b]['parent']; 
            if p: add(p)
            s.par[b]=p; s.h[b]=jt[R['bones'][b]['head']]; s.t[b]=jt[R['bones'][b]['tail']]; s.B.append(b)
        for b in R['bones']: add(b)
        W_=json.load(open(MH+'/default_weights.mhw'))['weights']; ix={b:i for i,b in enumerate(s.B)}; r,c,w=[],[],[]
        for b,L in W_.items():
            for v,x in L:
                if v<n: r.append(v); c.append(ix[b]); w.append(x)
        M=np.zeros((n,len(s.B))); M[r,c]=w; s.W=M/(M.sum(1)[:,None]+1e-20); s.ix=ix; s.F=np.concatenate([s.Q[:,[0,1,2]],s.Q[:,[0,2,3]]])
    def pose(s,G,root):
        """G: {bone: 3x3 turn}; a bone without one follows its parent. root: where the root's head goes. Returns R (n,3,3), P (n,3)"""
        R=np.zeros((len(s.B),3,3)); P=np.zeros((len(s.B),3))
        for i,b in enumerate(s.B):
            p=s.par[b]; j=s.ix[p] if p else None; P[i]=root if p is None else P[j]+R[j]@(s.h[b]-s.h[p]); R[i]=G[b] if b in G else (np.eye(3) if p is None else R[j])
        return R,P
    def skin(s,R,P,V=None,W=None):
        V=s.V if V is None else V; W=s.W if W is None else W; H=np.array([s.h[b] for b in s.B]); T=P-np.einsum('bij,bj->bi',R,H); M=np.einsum('vb,bij->vij',W,R); return np.einsum('vij,vj->vi',M,V)+W@T
def subdiv(V,Q,A=None):
    """one Catmull-Clark step on quads; A: more numbers per vertex carried along linearly"""
    E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]); q=np.sort(E,1); u,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel(); n,m,e=len(V),len(Q),len(u); cnt=np.bincount(inv,minlength=e); fe=np.tile(np.arange(m),4)
    def run(X,smooth):
        f=X[Q].mean(1); mid=X[u].mean(1)
        if not smooth: return np.concatenate([X,mid,f])
        s=np.zeros((e,X.shape[1])); np.add.at(s,inv,f[fe]); ed=np.where((cnt==2)[:,None],(X[u].sum(1)+s)/4,mid)
        val=np.bincount(Q.ravel(),minlength=n); Fm=np.zeros_like(X); np.add.at(Fm,Q.ravel(),np.repeat(f,4,0)); Fm/=np.maximum(val,1)[:,None]; Rm=np.zeros_like(X); nE=np.bincount(u.ravel(),minlength=n); np.add.at(Rm,u.ravel(),np.repeat(mid,2,0)); Rm/=np.maximum(nE,1)[:,None]
        k=np.maximum(nE,1)[:,None]; v=(Fm+2*Rm+(k-3)*X)/k; b=np.zeros(n,bool); be=u[cnt==1]; b[be.ravel()]=True
        if len(be): Bm=np.zeros_like(X); np.add.at(Bm,be.ravel(),np.repeat(X[be].mean(1),2,0)); v[b]=.5*X[b]+.25*Bm[b]
        v[val==0]=X[val==0]; return np.concatenate([v,ed,f])
    i=np.arange(m); ei=inv.reshape(4,m)+n; c=n+e+i; Q2=np.concatenate([np.stack([Q[:,k],ei[k],c,ei[k-1]],1) for k in range(4)]); return run(V,True),Q2,(None if A is None else run(A,False))
