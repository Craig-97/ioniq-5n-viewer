"""bundle adjustment of the outside photos. frame here: x left, y rear (front wheel centre = 0), z up (wheel centre = 0), mm"""
import json,sys,numpy as np,cv2; from scipy.optimize import least_squares; from scipy.sparse import lil_matrix; from scipy.spatial.transform import Rotation as Ro
M=json.load(open('marks.json')); import ph
# known sizes: (a,b,axis,value,sigma); b None = full width between a and its mirror
KN=[('plT',None,0,520,2),('plB',None,0,520,2),('rpT',None,0,520,2),('rpB',None,0,520,2),('wf',None,0,1667+2*70,12),('wr',None,0,1672+2*70,12)]
CTR={'bnFc','bnRc','rfc','dk0c','dk1c','dk2c','antT','orTf','orBf','brB','oRt','oRb','fogT','fogB','HcC','HrC'}
def run(M,use,init=None,verbose=1,fixk=True,sig=.6,fs=2.,cpr=25,kpr=.02):
    names=sorted({n.lstrip('-') for p in use for n in M[p]}); ix={n:i for i,n in enumerate(names)}; cnt={n:sum((n in M[p])+('-'+n in M[p]) for p in use) for n in names}
    H={p:ph.size(p)[1]*1500/ph.size(p)[0] for p in use}; obs=[(ci,ix[n.lstrip('-')],-1. if n[0]=='-' else 1.,*M[p][n]) for ci,p in enumerate(use) for n in M[p] if cnt[n.lstrip('-')]>1]
    O=np.array(obs); ci=O[:,0].astype(int); pi=O[:,1].astype(int); sg=O[:,2]; uv=O[:,3:5]; N=len(names); K=len(use)
    X0,C0=init; X=np.array([X0[n] for n in names],float); C=np.array([C0[p] for p in use],float)
    ctr=np.array([n in CTR for n in names]); hc=np.array([[ (H[p])/2,750] for p in use])
    def unpack(q): return q[:3*N].reshape(-1,3),q[3*N:].reshape(-1,10)
    def pr(X,C):
        P=X[pi].copy(); P[:,0]*=sg; c=C[ci]; q=Ro.from_rotvec(c[:,:3]).apply(P-c[:,3:6]); u=q[:,:2]/q[:,2:]; r2=(u*u).sum(1,keepdims=True); return c[:,[8,7]]+c[:,6:7]*u*(1+c[:,9:10]*r2)
    wf,wr=ix.get('wf'),ix.get('wr')
    kn=[(a,b,d,v,s) for a,b,d,v,s in KN if (a in ix) and (b is None or b in ix)]
    def known(X): return np.array([((X[ix[a],d]*(2 if b is None else 1)-(0 if b is None else X[ix[b],d]))-v)/s for a,b,d,v,s in kn])
    def fun(q):
        X,C=unpack(q); r=((pr(X,C)-uv)/sig).ravel(); w=np.array([X[wf,1],X[wf,2],X[wr,1]-3000,X[wr,2],(X[wr,0]-X[wf,0]-0)/8])*2
        return np.r_[r,w,X[ctr,0]/1.5,((C[:,7:9]-hc)/np.array([cpr*2.5,cpr])).ravel(),C[:,9]/kpr,known(X)]
    m=len(O)*2+5+ctr.sum()+3*K+len(kn); S=lil_matrix((m,3*N+10*K),dtype=int); r=np.arange(len(O))
    for d in range(2):
        for j in range(3): S[2*r+d,3*pi+j]=1
        for j in range(10): S[2*r+d,3*N+10*ci+j]=1
    b=len(O)*2; S[b:b+5,[3*wf,3*wf+1,3*wf+2,3*wr,3*wr+1,3*wr+2]]=1; b+=5
    for i in np.where(ctr)[0]: S[b,3*i]=1; b+=1
    for k in range(K): S[b,3*N+10*k+7]=1; S[b+1,3*N+10*k+8]=1; b+=2
    for k in range(K): S[b,3*N+10*k+9]=1; b+=1
    for a,bb,d,v,sg_ in kn:
        S[b,3*ix[a]+d]=1
        if bb: S[b,3*ix[bb]+d]=1
        b+=1
    xs=np.r_[np.full(3*N,100.),np.tile([.01,.01,.01,100,100,100,100,10,10,.03],K)]
    q=least_squares(fun,np.r_[X.ravel(),C.ravel()],jac_sparsity=S,x_scale=xs,loss='soft_l1',f_scale=fs,max_nfev=300,method='trf').x
    X,C=unpack(q); e=np.linalg.norm(pr(X,C)-uv,axis=1)
    if verbose:
        for k,p in enumerate(use): s=ci==k; print(p,'n',s.sum(),'med %.2f rms %.2f max %.2f'%(np.median(e[s]),(e[s]**2).mean()**.5,e[s].max()),'f %.0f c %.0f %.0f k %.3f'%(C[k,6],C[k,8]-750,C[k,7]-hc[k,0],C[k,9]),'pos',C[k,3:6].round(), 'worst',[(names[pi[j]] if sg[j]>0 else '-'+names[pi[j]],round(e[j],1)) for j in np.where(s)[0][np.argsort(-e[s])[:5]]])
    return dict(zip(names,X.tolist())),dict(zip(use,C.tolist())),e
def start(M,use):
    A=M['S34']; s=4.04; w=A['wf']; X={n:[900.,(p[0]-w[0])*s,(w[1]-p[1])*s] for n,p in A.items()}; X['rfC']=[560,X['scT'][1]+15,X['scT'][2]+15]; F=M['S02']
    for n,x in {'wf':860,'wr':865,'scT':600,'rfC':560,'bonP':800,'bonJ':900,'bonF':940,'lampR':860,'lampF':780,'faT':700,'faB':850,'fbT':890,'lipR':900,'spJ':560,'spRb':640,'spRt':600,'rgB':640,'tgT':760,'drT':760,'dfT':800,'dmT':800,'qB':880,'qK':870}.items(): X[n][0]=x
    z=lambda v:(541.8-v)*2.52+X['lampR'][2]; yf=-760
    for n,p in F.items():
        k=n.lstrip('-')
        if k not in X: X[k]=[abs(p[0]-756.6)*2.52,yf,z(p[1])]
    X['lipS'][1]=-800
    zr=lambda v:(516-v)*2.15*1.0+300
    for n,p in M['G5'].items():
        k=n.lstrip('-')
        if k not in X: X[k]=[abs(p[0]-750.6)*3.05/1.35,3780,(500-p[1])*2.2+480]
    X['antT']=[0,2950,1230]; X['brT'][1]=3400; X['brB'][1]=3450
    for n in CTR&set(X): X[n][0]=0
    C={}
    for p in use:
        ns=[n for n in M[p] if n.lstrip('-') in X]; P=np.array([X[n.lstrip('-')] for n in ns]); P=P*np.array([[-1 if n[0]=='-' else 1,1,1] for n in ns]); uv=np.array([M[p][n] for n in ns]); h=ph.size(p)[1]*750/ph.size(p)[0]; best=None
        for f in (1500,2000,2500,3200):
            ok,r,t=cv2.solvePnP(P,uv,np.array([[f,0,750],[0,f,h],[0,0,1.]]),None,flags=cv2.SOLVEPNP_EPNP); ok,r,t=cv2.solvePnP(P,uv,np.array([[f,0,750],[0,f,h],[0,0,1.]]),None,r,t,True)
            e=np.median(np.linalg.norm(cv2.projectPoints(P,r,t,np.array([[f,0,750],[0,f,h],[0,0,1.]]),None)[0][:,0]-uv,axis=1)); Rm=cv2.Rodrigues(r)[0]; pos=(-Rm.T@t).ravel()
            if t[2]>0 and (best is None or e<best[0]): best=(e,[*r.ravel(),*pos,f,h,750,0.])
        C[p]=best[1]; print('pnp',p,round(best[0],1),np.round(best[1][3:7]))
    return X,C
def rays(c,uv):
    c=np.array(c); u=(np.atleast_2d(uv)-c[[8,7]])/c[6]; d=Ro.from_rotvec(c[:3]).inv().apply(np.c_[u,np.ones(len(u))]); return c[3:6],d/np.linalg.norm(d,axis=1,keepdims=True)
def tri(M,C,n):
    A=np.zeros((3,3)); b=np.zeros(3)
    for p in C:
        for nn,s in ((n,1.),('-'+n,-1.)):
            if nn in M[p]:
                o,d=rays(C[p],M[p][nn]); o=o*[s,1,1]; d=d[0]*[s,1,1]; Q=np.eye(3)-np.outer(d,d); A+=Q; b+=Q@o
    return np.linalg.lstsq(A,b,rcond=1e-6)[0]
def fill(M,C,X,use):
    for p in use:
        for n in M[p]:
            k=n.lstrip('-')
            if k not in X: X[k]=tri(M,C,k).tolist()
if __name__=='__main__':
    use=['S34','S55b','S02','G5','S01','S43','S40']; X,C=start(M,use); fill(M,C,X,use)
    M['S40'].pop('-wf',0)
    X,C,e=run(M,use,(X,C),0,fs=50.); X,C,e=run(M,use,(X,C),fs=1.5)
    json.dump({'X':X,'C':C},open('ba.json','w')); 
    for n in sorted(X): print(n,np.round(X[n]).astype(int).tolist(),end='  ')
