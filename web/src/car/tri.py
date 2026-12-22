import json,numpy as np,ba,fit
from scipy.optimize import least_squares
D=json.load(open('fit.json')); C=D['C']
def tri(m):
    """m = {photo: (u,v)} (key '-S02' = the mirrored point) -> point, worst px"""
    ks=[k.lstrip('-') for k in m]; sg=[-1 if k[0]=='-' else 1 for k in m]; q=np.array(list(m.values()),float); c=np.array([C[k] for k in ks]); M=np.array([[s,1,1] for s in sg])
    f=lambda p:(fit.cam(c,p*M)-q).ravel(); A=[];b=[]
    for k,s,x in zip(ks,sg,q):
        o,d=ba.rays(C[k],x[None]); d=d[0]/np.linalg.norm(d[0]); Q=np.eye(3)-np.outer(d,d); A.append(Q*np.array([s,1,1])); b.append(Q@o)
    p=np.linalg.lstsq(np.vstack(A),np.concatenate(b),rcond=None)[0]; r=least_squares(f,p,loss='soft_l1'); return r.x,np.abs(f(r.x)).max()
def table(T):
    R={}
    for n,m in T.items(): p,e=tri(m); R[n]=p.round(1).tolist(); print('%-7s (%.0f,%.0f,%.0f) %.1f px'%(n,*p,e), end=' | ')
    print(); return R
