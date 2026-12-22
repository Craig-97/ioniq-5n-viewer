"""The line and speed of the fastest lap.  The time of the whole lap is worked out for a line across the road and the line is then changed, a little everywhere at once, until no change makes the lap shorter.
Tyres may run on the painted kerbs up to their outer edge, elsewhere up to the white line."""
import numpy as np
from scipy.optimize import minimize
from scipy.interpolate import BSpline
G_=9.81
HALF=.95                                       # from the middle of the car to the outside of a tyre, m
# An Ioniq 5 N driven by its owner on a dry lap.  Fitted to what they gave: a high 58 s lap, 125 to 128 mph on the main straight, about 75 mph at the kerb of turn 1,
# 42 s (+-1) from the start to s=1457 on the clock of their dashcam.  mu: grip in turn 1, infield: in the other corners, brake and drive: share of it used in a straight line, power: W at the road without the boost
CAR=dict(mu=1.22,infield=.962,brake=.69,drive=.73,power=347e3,mass=2320.,cda=.88)
# N Grin Boost: 478 instead of 448 kW for 10 s, then 10 s of rest before it can be pressed again (hyundai-n.com, Ioniq 5 N page; Drive and Driven Car Guide say the same).
# Used as the owner says they do: out of the last corner and down the main straight, and a short one after the chicane.  Pressed once the tyres can take full power, let go at the braking point: (from, last place to press, let go by)
BOOST=dict(gain=478/448,on=10.,off=10.,where=((1672,1960,2230),(785,900,1010)))
def geometry(C,o,lat):
    """curvature and step length of the lines C + lat*o; o: lines x points"""
    X=C[:,0]+lat[:,0]*o; Y=C[:,1]+lat[:,1]*o; ax,ay=np.roll(X,1,-1),np.roll(Y,1,-1); bx,by=np.roll(X,-1,-1),np.roll(Y,-1,-1); ux,uy,vx,vy=X-ax,Y-ay,bx-X,by-Y; du=np.hypot(ux,uy); dv=np.hypot(vx,vy); return 2*(uy*vx-ux*vy)/(du*dv*np.hypot(bx-ax,by-ay)),dv          # + = turning left (x east, z south)
def grip(car,n): m=car['mu']; return np.interp(np.arange(n)*2040/n,(0,330,365,1770,1800,2040),(m,m,car['infield'],car['infield'],m,m))
def first(v): n=len(v); a,b=int(1040*n/2040),int(1100*n/2040); return a+int(v[a:b].argmin())            # a lap is worked out from the slowest point of Clark's: the boost has had time to recover by then, and out of the hairpin it has not quite
def lap(k,d,grade,bank,vert,car=CAR,p=0):
    """speed at every point for many lines at once.  p: how softly the limits meet (0: sharply), so that the search below has no edges to get stuck on"""
    low=(lambda a,b:np.minimum(a,b)) if not p else (lambda a,b:a*(1+(a/b)**p)**(-1/p))
    n=k.shape[1]; mu,M=grip(car,n),car['mass']; ka=np.abs(k); side=(mu+np.sign(-k)*bank)*G_                       # bank: cross fall, + = left side higher, helps in right-hand bends
    vm=np.minimum(np.sqrt(side/np.maximum(ka-mu*vert,2e-3)),75.); i0=first(vm.mean(0)); idx=(np.arange(n+1)+i0)%n; v=vm.copy(); air=.5*1.22*car['cda']/M; room=np.maximum(side+mu*vert*vm*vm,1.)
    at=np.arange(n)*2040/n; may=sum((at>=a)&(at<b) for a,b,_ in BOOST['where'])>0; use=sum(((at-a)%2040)<z-a for a,_,z in BOOST['where'])>0; since=np.full(len(k),99.); left=lambda u,i:np.sqrt(np.maximum(0.,1-np.minimum(1.,u*u*ka[:,i]/room[:,i])**2)); u=v[:,i0]
    for a,b in zip(idx[:-1],idx[1:]):
        tyre=car['drive']*mu[a]*G_*left(u,a); pw=car['power']/M/np.maximum(u,5)
        if may[a]: since=np.where((since>=BOOST['on']+BOOST['off'])&(pw<tyre),0.,since)
        ac=np.minimum(tyre,np.where((since<BOOST['on'])&use[a],BOOST['gain'],1.)*pw)-air*u*u-.013*G_-G_*grade[:,a]; since=since+d[:,a]/u; u=low(vm[:,b],np.sqrt(np.maximum(u*u+2*ac*d[:,a],1.))); v[:,b]=u
    u=v[:,i0]
    for b,a in zip(idx[::-1][:-1],idx[::-1][1:]): ac=car['brake']*mu[b]*G_*left(u,b)+air*u*u+G_*grade[:,a]; u=low(v[:,a],np.sqrt(u*u+2*ac*d[:,a])); v[:,a]=u
    return v,(2*d/(v+np.roll(v,-1,1))).sum(1)
def best(C,limL,limR,ground,car=CAR,step=2,knot=8.,rounds=90,jerk=20.,say=print,start=None):
    """C: middle line every metre; lim: how far the middle of the car may go to the left and right; ground(o): grade, cross fall and vertical curvature under the line (for all points of the coarse lap)"""
    n0=len(C); I=np.arange(0,n0,step); c=C[I]; n=len(I); t=np.roll(C,-1,0)-np.roll(C,1,0); t/=np.hypot(*t.T)[:,None]; lat=np.stack([t[:,1],-t[:,0]],1)[I]; lo,hi=-limR[I],limL[I]
    m=int(round(n0/knot)); x=np.arange(n)*m/n; B=np.zeros((m,n)); f=BSpline.basis_element(np.arange(5)-2.,extrapolate=False)
    for j in range(m): u=(x-j+m/2)%m-m/2; B[j]=np.nan_to_num(f(u))
    E=np.r_[np.zeros((1,m)),np.eye(m)*.01]
    hi=np.maximum(hi,0); lo=np.minimum(lo,0); e=.001; wall=30.
    W=60*step*np.einsum('ij,kj->ik',B2:=(np.roll(B,-1,1)-2*B+np.roll(B,1,1))/step**2,B2)+.02*np.eye(m); W=np.linalg.inv(np.linalg.cholesky(W)).T           # searched in units in which bending the line anywhere, over any length, counts alike
    def value(z,p,bend):                                                               # with its slope in all directions; bend>0: least bending instead of least time
        q=W@z; o=(q+E*(e/.01))@B; k,d=geometry(c,o,lat); s=(np.roll(k,-1,1)-k)/np.maximum(d,.3); ov=np.maximum(o[0]-hi,0)-np.maximum(lo-o[0],0); J=jerk*(s*s*d).sum(1)          # jerk: nobody turns the wheel in jerks
        J=J+(bend*(k*k*d).sum(1) if bend else lap(k,d,*[np.broadcast_to(a,o.shape) for a in ground(o,I)],car,p)[1]); return J[0]+wall*step/2*(ov@ov),W.T@((J[1:]-J[0])/e+wall*step*(B@ov))
    q=np.zeros(m) if start is None else np.linalg.lstsq(B.T,start[I],rcond=None)[0]; opt=dict(maxcor=40,ftol=1e-9,gtol=1e-6,maxls=30); it=[]
    for p,bend,rn in((0,30.,150),(60,0,rounds),(200,0,rounds),(0,0,rounds))[0 if start is None else 1:]: z=minimize(value,np.linalg.solve(W,q),args=(p,bend),jac=True,method='L-BFGS-B',options=dict(opt,maxiter=rn)); q=W@z.x; it.append((z.nit,round(float(z.fun),3),z.message[:40]))
    o=q@B; k,d=geometry(c,o[None],lat); v,T=lap(k,d,*[np.broadcast_to(a,(1,n)) for a in ground(o[None],I)],car); T=T[0]; say('fastest line: steps',it,'lap',round(float(T),2),'s; over the limits by at most',round(float(np.maximum(o-hi,lo-o).max()),3),'m')
    s=np.arange(n0)*n/n0; g=lambda a:np.interp(s,np.arange(n+1),np.r_[a,a[:1]]); X=np.arange(n0)*m/n0; o1=np.zeros(n0)
    for j in np.arange(m): u=(X-j+m/2)%m-m/2; o1+=np.nan_to_num(f(u))*q[j]
    return o1,g(v[0]),float(T)
def boost(k,d,grade,bank,vert,v,car=CAR):
    """for one line and its speed: seconds of boost left (above 0), seconds until it is ready again (below 0), 0 = ready"""
    n=len(v); mu=grip(car,n); room=np.maximum((mu+np.sign(-k)*bank)*G_+mu*vert*v*v,1.); tyre=car['drive']*mu*G_*np.sqrt(np.maximum(0,1-np.minimum(1,v*v*np.abs(k)/room)**2)); ready=car['power']/car['mass']/v<tyre; t=np.zeros(n); at=let=None; T=0.; on,off=BOOST['on'],BOOST['off']; i0=int(1640*n/2040)          # before the hairpin it has recovered
    for i in (np.arange(n)+i0)%n:
        x=i*2040/n
        if at is None and let is None and ready[i] and any(a<=x<b for a,b,_ in BOOST['where']): at=T
        if at is not None and (T-at>=on or v[(i+1)%n]<v[i]): at,let=None,T
        if let is not None and T-let>=off: let=None
        t[i]=on-(T-at) if at is not None else T-let-off if let is not None else 0; T+=d[i]/v[i]
    return t
TRACK=.82                                      # from the middle of the car to the middle of a tyre
def kerb_h(x,w):
    """a kerb's height over the surveyed ground, x m from the white line.  The survey has the kerb's slope in it but rounds off its lip; checked against the raw points at nine kerbs"""
    return np.where(w>.05,np.interp(x,(0,.25,.5,.9),(0,.016,.010,.003)),0)
def surface(s,lat):
    """height the tyre meets: road and kerbs, the same shape that mesh.py gives them"""
    from layout import road_y,col,hw,ED,sausage_h
    e=np.abs(lat)-col(hw,s); w=np.where(lat>0,col(ED[1][0],s),col(ED[-1][0],s)); return road_y(s,lat)+np.where(e>0,kerb_h(np.minimum(e,w),w),0)+np.where((e>w)&(w>.3),np.where(lat>0,sausage_h(s,e-w,1),sausage_h(s,e-w,-1)),0)
def limits(rise=.095,over=.5):
    """how far the middle of the car may go to the left and right: up to the outer edge of a kerb and `over` on to a painted strip behind it, but no tyre higher up than `rise`; without a kerb up to the white line"""
    from layout import C,HR,HB,HC,hw,n,ds,ED
    from scipy.ndimage import gaussian_filter1d as G1
    out=[]
    for sd in(1,-1):
        w,strip=ED[sd][:2]; e=np.arange(0,2.6,.05); lat=(hw[:,None]+e)*sd; up=surface(np.repeat((np.arange(n)*ds)[:,None],len(e),1),lat)-(HR[:,None]+HB[:,None]*lat+HC[:,None]*lat**2); ok=np.maximum.accumulate(up,1)<rise; top=np.where(ok.all(1),e[-1],e[np.argmin(ok,1)])
        q=np.minimum(w-.05+np.minimum(strip,over),top+.13); q=np.where(w>.3,np.maximum(q,-.1),-.10); out.append(hw-HALF+np.minimum(q,G1(q,2,mode='wrap')+.1))
    return out
def main():
    """reads and completes KH/track.npz: racing line, speed, curvature, boost, height under each tyre and the plane the body follows (camber, and ht: its height at the middle line)"""
    from layout import C,hw,n,ds,ED,KH,kerb_runs
    from scipy.ndimage import gaussian_filter1d as G1
    f=dict(np.load(KH+'track.npz')); h,hb,hc=f['h'],f['hb'],f['hc']; s=np.arange(n)*ds
    def ground(o,I): y=np.clip(o,-hw[I],hw[I]); H=h[I]+hb[I]*y+hc[I]*y*y; d=ds*(I[1]-I[0]); g=(np.roll(H,-1,1)-np.roll(H,1,1))/2/d; return g,hb[I]+2*hc[I]*y,G1(np.gradient(g,axis=1)/d,1.5,axis=1,mode='wrap')
    o,v,T=best(C,*limits(),ground,rounds=60); t=np.roll(C,-1,0)-np.roll(C,1,0); t/=np.hypot(*t.T)[:,None]; k,d=geometry(C,o[None],np.stack([t[:,1],-t[:,0]],1)); k=G1(k[0],2,mode='wrap'); b=boost(k,d[0],*[a[0] for a in ground(o[None],np.arange(n))],v)
    y=np.stack([np.max([surface(s,o+sd*TRACK+c) for c in(-.09,0,.09)],0) for sd in(1,-1)],1); y=G1(y,.6,axis=0,mode='wrap'); z=G1(y,1.4,axis=0,mode='wrap'); camber=(z[:,0]-z[:,1])/2/TRACK        # a tyre stands on the highest place under its tread; the body follows more gently
    f.update(rl=o,v=v,kR=k,boost=b,tyres=y,camber=camber,ht=z.mean(1)-camber*o); np.savez(KH+'track.npz',**f); t=np.r_[0,np.cumsum(2*d[0]/(v+np.roll(v,-1)))]; at=lambda x:np.interp(x,np.arange(n+1)*ds,t); mph=v*2.237
    for sd in(1,-1):
        for a,c in kerb_runs(sd): j=np.arange(int(a/ds),int(c/ds)); e=o[j]*sd+HALF-hw[j]; print({1:'left ',-1:'right'}[sd],a,c,'kerb: tyre over the white line by',round(float(max(e.max(),0)),2),'m, on it for',int((e>.1).sum()),'m')
    i=[j for j in range(n) if v[j]==v[np.arange(j-25,j+26)%n].min()]; j=np.arange(286,316); j=j[HALF-o[j]>hw[j]]; print('lap',round(t[-1],2),'s; start to 1457 m',round(at(1457)-at(10.7),1),'s; mph: main straight',round(mph[:220].max(),1),'kerb of turn 1',round(mph[j[0]],1),'slowest',[(q,round(mph[q])) for q in i]); print('boost on at',np.flatnonzero((b>0)&(np.roll(b,1)<=0)),'off at',np.flatnonzero((b<0)&(np.roll(b,1)>0)),'ready again at',np.flatnonzero((b==0)&(np.roll(b,1)<0)),'| tilt on kerbs up to',round(float(np.degrees(np.abs(camber-(hb+2*hc*np.clip(o,-hw,hw))).max())),1),'degrees')
if __name__=='__main__': main()
