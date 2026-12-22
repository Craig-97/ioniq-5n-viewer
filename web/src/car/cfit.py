"""3D curve through hand read lines in several photos"""
import numpy as np,fit; from tri import D,C,tri,table; from scipy.optimize import least_squares
from skin import resamp
def ext(q,e=60):
    q=np.array(q,float); a=q[0]-q[1]; b=q[-1]-q[-2]; return np.vstack([q[0]+a/np.linalg.norm(a)*e,q,q[-1]+b/np.linalg.norm(b)*e])
def segd(p,q):
    a,b=q[:-1],q[1:]; ab=b-a; t=np.clip(((p[:,None]-a)*ab).sum(2)/np.maximum((ab**2).sum(1),1e-9),0,1); c=a+t[...,None]*ab; d=p[:,None]-c; k=(d**2).sum(2).argmin(1); return d[np.arange(len(p)),k]
def cfit(L,P0,n=7,pri=.02,sm=.4,m=40,name='',fixed={},ax=0,wax=1.,sil=()):
    """L {photo or -photo: line [(u,v)..] or (line,(lo,hi))}: only samples whose first guess has lo<=coordinate ax<=hi are held to that line"""
    B=fit.basis(n,m); G=resamp(np.array(P0,float),n=m); V0=np.linalg.lstsq(B,G,rcond=None)[0]; W=[]
    for k,q in L.items():
        rg=(-1e9,1e9)
        if isinstance(q,tuple): q,rg=q
        i=np.where((G[:,ax]>=rg[0])&(G[:,ax]<=rg[1]))[0]; W.append((np.array(C[k.lstrip('-')]),np.array([-1 if k[0]=='-' else 1,1,1.]),ext(q),i))
    def px(P): return [segd(fit.cam(np.repeat(c[None],len(i),0),P[i]*M),q) for c,M,q,i in W]
    def f(v,full=False):
        V=v.reshape(n,3); P=B@V; d=px(P)
        if full: return [np.sqrt((e**2).sum(1).mean()) for e in d],P
        r=[np.sqrt(2*(np.sqrt(1+(e**2).sum(1)/2)-1))*3/np.sqrt(m) for e in d]
        r.append(((V-V0)*np.where(np.arange(3)==ax,wax,pri)).ravel()); r.append((np.diff(V,3,axis=0)*sm/50).ravel())
        for k,want in sil: u=fit.cam(np.repeat(np.array(C[k.lstrip('-')])[None],m,0),P*[-1 if k[0]=='-' else 1,1,1.])[:,0]; sg=-1 if k=='S34' else 1; r.append(np.array([(sg*np.log(np.exp(sg*(u-u.mean())*4).sum())/4+u.mean()-want+sg*.5)*2.]))
        for i,p in fixed.items(): r.append((P[i]-p)*2)
        return np.concatenate(r)
    s=least_squares(f,V0.ravel(),max_nfev=80); e,P=f(s.x,True); SP=[(k,fit.cam(np.repeat(np.array(C[k.lstrip('-')])[None],m,0),P*[-1 if k[0]=='-' else 1,1,1.])[:,0]) for k,_ in sil]; print(name,'sil',' '.join('%s %.1f/%.1f'%(k,u.min() if k=='S34' else u.max(),w) for (k,u),(_,w) in zip(SP,sil)),'px',' '.join('%s %.1f'%(k,x) for k,x in zip(L,e)),'|',' '.join('(%d,%d,%d)'%tuple(p) for p in P[::(m-1)//6].round())); return P
