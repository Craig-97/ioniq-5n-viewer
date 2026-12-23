"""Baked light.  Linear scene units: SUNC and SKYC are what a white surface gets from the sun and from the open sky."""
from place import *
SUNC=np.array([2.62,2.24,1.72]); SKYC=np.array([.47,.58,.77]); GRC=np.array([.13,.15,.07]); LG=4.0      # LG: largest stored value
_c=np.load(KH+'caster.npz'); CH,TH=_c['CH'],_c['TH']; HS=np.hypot(SUN[0],SUN[2]); SD=np.array([SUN[0],SUN[2]])/HS; TE=SUN[1]/HS; BR=dict(y0=None)
def bridge_poly(): return Polygon(np.r_[poly(BRIDGE_S,BRIDGE_S+.01,lambda s:-22.,1),poly(BRIDGE_S,BRIDGE_S+.01,lambda s:22.,1)[::-1]])
def sunvis(P,tmax=60,trees=True,self_=.12,hard=1.):
    """0..1 visibility of the sun from points P (n,3)"""
    P=np.asarray(P,float); v=np.ones(len(P),np.float32); t=.35; o=P[:,[0,2]]
    while t<tmax:
        q=o+SD*t; y=P[:,1]+self_+t*TE; px=(q[:,0]-NX0)*2-.5; py=(q[:,1]-NZ0)*2-.5; c=bil(CH,px,py); g=(y-c)/(.10+t*.03*hard); v=np.minimum(v,np.clip(.5+g,0,1))
        if trees: c=bil(TH,px,py); g=(y-c)/(.5+t*.06); v=np.minimum(v,np.clip(.5+g,.12,1))
        t*=1.07; t+=.12
    # footbridge deck
    y0=float(road_y(BRIDGE_S,0))+4.6; t=(y0-P[:,1])/TE; q=o+SD*np.maximum(t,0)[:,None]; s,l,_=frenet(q); ds_=np.abs((s-BRIDGE_S+L/2)%L-L/2); inside=np.clip(.5+(1.25-ds_)/.5,0,1)*np.clip(.5+(21-np.abs(l))/.5,0,1)*(t>0); v*=1-inside.astype(np.float32); return v
def vlight(P,N,ao=1.,self_=.12,trees=True,vis=None):
    P=np.asarray(P,float); N=np.asarray(N,float); v=sunvis(P+N*.15,self_=self_,trees=trees) if vis is None else vis; nl=np.clip(N@SUN,0,1); up=.5+.5*N[:,1]; ao=np.broadcast_to(ao,(len(P),)); return SUNC*(nl*v)[:,None]+(SKYC*up[:,None]+GRC*(1-up)[:,None]*1.2)*ao[:,None]+.06*SUNC*(1-nl)[:,None]*ao[:,None]
