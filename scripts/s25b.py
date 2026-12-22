"""Joint: S25 camera + outer-side curves cu, cb, cp, front of cd (B56 + S25), then side hardware on the solved side surface."""
import pickle,numpy as np,curves as cu
from s25 import *
x=np.load('../refs/s25.npy'); CB=CM['B56']
s2l=lambda X:(lambda q:np.c_[q[:,0],q[:,1],q[:,2]])(Rp.apply(np.atleast_2d(X)-J0))   # seat -> blender level (x, rear, up)
l2s=lambda X:Rp.inv().apply(np.atleast_2d(X))+J0
names=['cc','cd','cu','cb','cp']; N={k:len(CC[k]) for k in names}; C0={k:s2l(CC[k]) for k in names}; Bd={k:cu.basis(N[k],np.linspace(0,1,250)) for k in names}
TB={k:[(sd,p) for v,c,sd,p in T if v=='B56' and c==k] for k in names}; TS=[(sd,p,c) for v,c,sd,p in T if v=='S13' and c in names]
sw=dict(cc=(.05,.05,.05),cd=(.05,.05,.05),cu=(.004,.02,.02),cb=(.004,.02,.02),cp=(.02,.02,.02))
def un(z): 
    o=7; D={}
    for k in names: D[k]=z[o:o+3*N[k]].reshape(-1,3); o+=3*N[k]
    return z[:7],D
def f(z,full=False):
    cs,D=un(z); out=[]; st={}
    for k in names:
        X=Bd[k]@D[k]; u=pr(cs,X); d,i=cKDTree(u).query(TR[k]); out.append(((u[i]-TR[k])*.5).ravel()); st[k]=[np.median(d)]
        Xs=l2s(X)
        for sd,p in TB[k]:
            u=cu.project(CB,Xs*[sd,1,1],H); d,i=cKDTree(u).query(p); e=u[i]-p; q=np.gradient(u,axis=0)[i]; q/=np.linalg.norm(q,axis=1)[:,None]+1e-9; en=(i>0)&(i<249); e[en]-=(e[en]*q[en]).sum(1)[:,None]*q[en]; out.append((e*.7)[::4].ravel()); st[k].append(np.median(d))
        for sd,p,c in TS:
            if c==k: u=cu.project(CM['S13'],Xs*[sd,1,1],H); d,i=cKDTree(u).query(p); e=u[i]-p; out.append((e*.7)[::4].ravel()); st[k].append(np.median(d))
        out.append(((D[k]-C0[k])*sw[k]).ravel()); out.append((np.diff(D[k],3,axis=0)*.03).ravel())
    out.append([(cs[0]-2.6)*2])
    return (np.concatenate(out),st) if full else np.concatenate(out)
z0=np.r_[x,*[C0[k].ravel() for k in names]]
o=least_squares(f,z0,loss='soft_l1',f_scale=1.5,x_scale='jac',max_nfev=60); cs,D=un(o.x); print(o.nfev,'f',cs[0]*1000,{k:np.round(v,1).tolist() for k,v in f(o.x,True)[1].items()})
R=Rot.from_rotvec(cs[1:4]).as_matrix(); print('eye',np.round(-R.T@cs[4:7]*1000))
for k in names: print(k,' '.join('(%.0f,%.0f,%.0f)'%tuple(a) for a in cu.basis(N[k],np.linspace(0,1,9))@D[k]))
pickle.dump((cs,D),open('../refs/s25.pkl','wb'))
