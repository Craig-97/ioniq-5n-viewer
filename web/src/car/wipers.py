"""two beam blades with arms, parked, left-hand-drive layout -> p_wipers.pkl (node wipers)"""
import pickle; from kit import *; import _w; LIFT=8.; Z=lambda P:_w.Z(P)+LIFT
from scipy.interpolate import CubicSpline
D=pickle.load(open('wip1.pkl','rb'))
def nrm(P): x,y=P[:,0],P[:,1]; e=2.; Q=lambda a,b:Z(np.stack([a,b,0*a],1)); return unit(np.stack([-(Q(x+e,y)-Q(x-e,y))/2/e,-(Q(x,y+e)-Q(x,y-e))/2/e,1+0*x],1))
def line(P,n,k=2):
    c=[np.polyfit(P[:,0],P[:,1],k)]; x=np.linspace(P[0,0],P[-1,0],n); y=np.polyval(c[0],x); return np.stack([x,y,Z(np.stack([x,y,0*x],1))],1)
def sweep(C,N,prof,sc=None,cap=True,hs=None):
    """profile (across, up) along C; across = N x T"""
    T=unit(np.gradient(C,axis=0)); U=unit(np.cross(N,T)); prof=np.asarray(prof,float); R=[]
    for i in range(len(C)): s=1 if sc is None else sc[i]; s=np.broadcast_to(s,2); R.append(C[i]+prof[:,[0]]*s[0]*U[i]+prof[:,[1]]*s[1]*N[i])
    V,F=grid(np.array(R),cu=True); m=len(prof)
    if cap: V=np.vstack([V,R[0].mean(0),R[-1].mean(0)]); i=np.arange(m); j=(i+1)%m; e=len(V)-2-m; F=np.vstack([F,np.stack([np.full(m,len(V)-2),j,i],1),np.stack([np.full(m,len(V)-1),e+i,e+j],1)])
    return V,F
def build(M):
    lip=[(-.8,-LIFT),(.8,-LIFT),(2.,5),(5.2,6),(6.2,8.2),(4.4,10.6),(-.6,14.6),(-2.2,14.8),(-5.4,10.),(-6.2,8.),(-5.2,6),(-2.,5)]
    for w,a,xc,flip in ((D['w1'],D['a1'],-578.,1),(D['w2'],D['a2'],22.,1)):
        L=line(w,34); N=nrm(L); n=len(L); t=np.linspace(0,1,n); sc=np.clip(np.minimum(t,1-t)/.012+.55,0,1); M.add('wipers','x_rubber',*sweep(L,N,lip,sc),deg=38)
        for q in (.02,.98): i=int(round(q*(n-1))); 
        # connector housing over the middle
        x=np.linspace(xc-42,xc+42,9); y=np.interp(x,L[:,0],L[:,1]); C=np.stack([x,y,Z(np.stack([x,y,0*x],1))],1); Nc=nrm(C); s=np.array([.62,.85,1,1,1,1,1,.85,.62]); M.add('wipers','x_black',*sweep(C,Nc,[(-8,7),(8,7),(8.6,10),(7.6,17),(4,20),(-4,20),(-7.6,17),(-8.6,10)],np.stack([s*.5+.5,s],1)),deg=38)
        # arm: leaves the connector, runs above the glass, goes under the bonnet edge
        a=np.asarray(a,float).copy(); j=np.array([[np.interp(0,[0,1],[xc,xc]),np.interp(xc,L[:,0],L[:,1]),0]]); j[0,2]=Z(j)[0]+17; d=unit(a[-1]-a[-3]); e1=a[-1]+d*60+[0,-6,-8]; e2=e1+d*70+[0,-14,-16]; K=np.vstack([j,a[1 if xc<-100 else 1:],e1,e2]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))]; ss=np.linspace(0,s[-1],22); K0=K.copy(); C=np.stack([np.interp(ss,s,K[:,k]) for k in range(3)],1)
        from scipy.ndimage import gaussian_filter1d as gf; C=np.stack([gf(C[:,k],1.4,mode='nearest') for k in range(3)],1); N=nrm(C); wdt=np.interp(np.linspace(0,1,22),[0,.08,.3,1],[.62,.75,.85,1.25]); hh=np.interp(np.linspace(0,1,22),[0,.1,1],[.7,.9,1.3]); M.add('wipers','x_black',*sweep(C,N,[(-7.5,-3),(7.5,-3),(8.2,-1),(8.0,3),(5.5,5.4),(-5.5,5.4),(-8.0,3),(-8.2,-1)],np.stack([wdt,hh],1)),deg=38)
if __name__=='__main__':
    M=Model(); build(M); pickle.dump(M.P,open('p_wipers.pkl','wb')); print(sum(len(p[3]) for p in M.P),'tris')
