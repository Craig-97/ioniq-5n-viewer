"""Fastest lines for the lap driven the other way round and for the kart track, worked out as raceline.py does for the lap itself.
KH=... python lines.py OUT.json reverse|kart      adds {name: metres left of the middle, one value a metre, in the direction of travel}"""
import sys,os,json,numpy as np
import raceline as R
from scipy.ndimage import gaussian_filter1d as G1
def ground_of(h,hb,hc,hw,ds):
    def ground(o,I): y=np.clip(o,-hw[I],hw[I]); H=h[I]+hb[I]*y+hc[I]*y*y; d=ds*(I[1]-I[0]); g=(np.roll(H,-1,1)-np.roll(H,1,1))/2/d; return g,hb[I]+2*hc[I]*y,G1(np.gradient(g,axis=1)/d,1.5,axis=1,mode='wrap')
    return ground
def reverse():
    from layout import C,hw,n,ds,KH
    f=np.load(KH+'track.npz'); i=(n-np.arange(n))%n; L,Rr=R.limits(); g0=R.grip; R.grip=lambda car,m:g0(car,m)[(m-np.arange(m))%m]
    R.BOOST=dict(gain=1.,on=10.,off=10.,where=()); R.BOOST['where']=((0,0,0),); R.first=lambda v:int(v[len(v)//8:-len(v)//8].argmin())+len(v)//8
    return R.best(C[i],Rr[i],L[i],ground_of(f['h'][i],-f['hb'][i],f['hc'][i],hw[i],ds),rounds=60)
def kart():
    import roads; K=roads.KARTR; n=len(K.C); R.grip=lambda car,m:np.full(m,car['mu']); R.BOOST=dict(gain=1.,on=10.,off=10.,where=((0,0,0),)); R.first=lambda v:int(v.argmin()); lim=K.hw-.68-.12
    car=dict(mu=1.30,infield=1.,brake=.42,drive=.55,power=5900.,mass=232.,cda=.62); return R.best(K.C,lim,lim,ground_of(K.Y,K.b,K.c,K.hw,K.len/n),car,step=1,knot=4.,rounds=60,jerk=3.)
def rally(back=False):
    import roads; K=roads.RALLY; n=len(K.C); u=K.u; gr=np.full(n,.84)
    for a,b in roads.GRAV: gr[(u>a-10)&(u<b+3)]=.55
    for a,b in roads.MUD: gr[(u>a-10)&(u<b+3)]=.33
    i=(n-np.arange(n))%n if back else np.arange(n); s=-1 if back else 1; R.grip=lambda car,m:np.interp(np.arange(m)*n/m,np.arange(n),(car['mu']*gr)[i]); R.BOOST=dict(gain=1.,on=10.,off=10.,where=((0,0,0),)); R.first=lambda v:int(v.argmin()); lim=K.hw[i]-1.05
    car=dict(mu=1.05,infield=1.,brake=.62,drive=.55,power=98000.,mass=1255.,cda=.69); return R.best(K.C[i],lim,lim,ground_of(K.Y[i],s*K.b[i],K.c[i],K.hw[i],K.len/n),car,step=1,knot=6.,rounds=60)
p,k=sys.argv[1:]; o,v,T=dict(reverse=reverse,kart=kart,rally=rally,rallyback=lambda:rally(True))[k](); J=json.load(open(p)) if os.path.exists(p) else {}; J[k]=[round(float(x),2) for x in o]; json.dump(J,open(p,'w'),separators=(',',':')); print(k,'lap',round(T,2),'speed',v.min().round(1),v.max().round(1),'offset',o.min().round(2),o.max().round(2))
