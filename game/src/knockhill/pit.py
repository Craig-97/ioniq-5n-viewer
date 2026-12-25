"""Pit lane, garages and paddock road: where they are and what the ground does there.  Evidence for every number: PIT.md.
Along the lane everything is written as (u, lat): u = metres along the lap from the start line, counted on past the line (the lane begins at u = 1800 and ends at u = L + 236), lat = metres left of the middle of the track."""
from layout import *
from shapely.ops import polygonize
import mapbox_earcut as earcut
U0,U1=1800.,L+236.
def P2(u,lat): return at(np.asarray(u,float)%L,lat)
def I(u,*t): return np.interp(u,[a for a,_ in t],[b for _,b in t])
HWU=lambda u:col(hw,np.asarray(u,float)%L)
# ---- edges read off the brightness of the survey points (flown 2018 and 2020); shapes agree with the drone pictures of 2025
OUTL=((1800,4.2),(1810,4.9),(1825,6.0),(1831,6.9),(1840,7.4),(1850,8.2),(1860,8.7),(1870,9.2),(1880,9.6),(1900,10.2),(1910,10.6),(1930,10.9),(1940,11.1),(1950,11.8),(1960,12.7),(1965,13.6))
def outer(u):
    """outer edge of the paved lane: grass beside the way in and out, the apron and the building in between"""
    u=np.asarray(u,float); a=I(u,*OUTL); b=I(u-L,(100,13.8),(105,12.9),(110,12.4),(120,11.9),(130,11.4),(150,10.8),(170,10.2),(180,9.7),(190,9.1),(200,8.5),(210,7.9),(220,7.3),(230,6.5),(236,6.0)); return np.where(u<1990,np.maximum(a,HWU(u)),np.maximum(b,HWU(u)))
# ---- the garage building: corners from the outline moved onto the survey, checked with the points: 57.6 x 8.8 m, roof 4.93 m at the front, 4.02 m at the back (heights over the start line)
GA,GB=np.array([-62.12,-26.96]),np.array([-4.98,-19.52]); GE=(GB-GA)/np.hypot(*(GB-GA)); GO=np.array([GE[1],-GE[0]]); GL=57.62; GW=8.82; ROOF_F,ROOF_B=4.95,4.02
NBAY=6; END=.16; BAYW=(GL-2*END)/NBAY; POST=.30                              # six doors: twelve roof lights 4.76 m apart, two to a door
def G2(a,v): """building frame -> circuit: a along the front from its first corner (driving direction), v behind the front"""; a=np.asarray(a,float); v=np.asarray(v,float); return GA+GE*a[...,None]+GO*v[...,None]
def bay(i): return END+BAYW*i,END+BAYW*(i+1)
OPEN=[1,1,1,1,1,0]; PLAYER=2                                                  # which doors are up
# ---- height of the paved surface: ground points of both flights, smoothed; joined to the edge of the road
_YS=None
def _fit():
    f=KH+'pit_surface.npz'
    if not os.path.exists(KH+'pit_points.npy'): f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/pit_surface.npz')
    if os.path.exists(f): return dict(np.load(f))
    q=np.load(KH+'pit_points.npy').astype(float); k=q[:,4]==2; q=q[k]; h=q[:,2]-np.array([STRIP_.get((int(p),int(a)),0.) for p,a in zip(q[:,8],q[:,7])]); s,l,d=frenet(q[:,:2]); u=np.where(s<1000,s+L,s); k=(u>U0-20)&(u<U1+20)&(l>3)&(l<34); u,l,h=u[k],l[k],h[k]
    base=road_y(u%L,np.minimum(l,HWU(u))); r=h-base; du,dl=1.,.5; nu,nl=int((U1-U0+40)/du),int(34/dl); w=np.ones(len(r))
    for it in range(4):
        A=np.zeros((nl,nu)); W=A.copy(); i=((u-U0+20)/du).astype(int); j=(l/dl).astype(int); ok=(i<nu)&(j<nl); np.add.at(A,(j[ok],i[ok]),(r*w)[ok]); np.add.at(W,(j[ok],i[ok]),w[ok]); num=den=0
        for sg,a in((1.,1.),(2.6,.02),(7.,1e-4)): num=num+a*cv2.GaussianBlur(A,(0,0),sigmaX=sg*2.2,sigmaY=sg*1.3); den=den+a*cv2.GaussianBlur(W,(0,0),sigmaX=sg*2.2,sigmaY=sg*1.3)
        R=num/np.maximum(den,1e-9); e=r-R[np.minimum(j,nl-1),np.minimum(i,nu-1)]; w=np.exp(-(e/.05)**2)+1e-4
    print('pit surface: points against the smoothed surface, 50/95 %',np.percentile(np.abs(e[w>.1]),[50,95]).round(3)); o=dict(R=R.astype('f4')); np.savez(f,**o); return o
from survey import STRIP as STRIP_
def surf_uv(u,l):
    global _YS
    if _YS is None: _YS=_fit()['R']
    u=np.asarray(u,float); l=np.asarray(l,float); from geo import _samp; w=HWU(u); f=lambda a,b:_samp(_YS,(a-U0+20)-.5,b/.5-.5); e=np.maximum(l-w,0); return road_y(u%L,np.minimum(l,w))+f(u,l)-f(u,w)*np.exp(-e/1.2)
def surf(x,z):
    """height of the pit surface; inside the garages the floor carries on from the door, rising 1 in 100"""
    P=np.stack([np.ravel(x),np.ravel(z)],1).astype(float); r=P-GA; a=r@GE; v=r@GO; ins=(a>-.3)&(a<GL+.3)&(v>0)&(v<10.5); Q=P.copy(); Q[ins]=P[ins]-GO*v[ins][:,None]; s,l,_=frenet(Q); u=np.where(s<1000,s+L,s); return (surf_uv(u,l)+np.where(ins,.01*v,0)).reshape(np.shape(x))
# ---- painted lines and areas: (code of the road shader, polygon). 10 blue, 12 white, 4 light concrete paint, 8 yellow, 10+m running metres: blue and white by turns every 2 m
def strip(a,b,l0,l1,st=2.):
    u=np.linspace(a,b,max(2,int(np.ceil((b-a)/st))+1)); f=lambda q:np.broadcast_to(q(u) if callable(q) else q,u.shape); return Polygon(np.r_[P2(u,f(l0)),P2(u,f(l1))[::-1]])
def rectg(a0,a1,v0,v1): return Polygon(G2(np.array([a0,a1,a1,a0]),np.array([v0,v0,v1,v1])))
win=lambda u:np.maximum(I(u,(1838,5.25),(1850,5.65),(1870,6.3),(1890,7.15),(1910,7.7),(1930,8.1),(1948,8.35)),HWU(u)+.06)
wout=lambda u:np.maximum(I(u-L,(60,8.0),(100,7.65),(130,7.2),(160,6.75),(180,6.35),(192,5.75)),HWU(u)+.06)
WALLB=lambda u:HWU(u)+.55+.37                                                 # back of the pit wall
WALL=(1947.,L+96.); RAIL=((1971.,2031.6),(L+11.,L+84.)); RLAT=7.95             # the wall; the rail of the signalling places 1.3 m behind it, seen in the survey as a second row of points
LIMIT_IN,LIMIT_OUT=1950.,L+87.
def paint():
    o=[]; w=.12
    o+= [(10,strip(1838,1947,lambda u:HWU(u)+.02,win)),(12,strip(1838,1947,win,lambda u:win(u)+w))]
    o+= [(10,strip(1947,1973.5,lambda u:WALLB(u)-.1,lambda u:I(u,(1947,8.35),(1952,8.1)))),(12,strip(1947,1973.5,lambda u:I(u,(1947,8.35),(1952,8.1)),lambda u:I(u,(1947,8.35),(1952,8.1))+w))]
    for a,b in RAIL: o.append((100,strip(max(a,1974),b,8.05,8.32)))
    o+= [(10,strip(L+62,L+192,lambda u:np.where(u<WALL[1],WALLB(u)-.1,HWU(u)+.02),wout)),(12,strip(L+62,L+192,wout,lambda u:wout(u)+w))]
    o+= [(12,strip(1974,L+78,12.0,12.13)),(10,strip(1974,L+78,11.72,12.0)),(12,strip(1976,L+2,15.36,15.47))]
    o+= [(12,strip(1833,1962,lambda u:outer(u)-.36,lambda u:outer(u)-.24)),(12,strip(L+104,L+190,lambda u:outer(u)-.36,lambda u:outer(u)-.24))]
    o+= [(12,strip(LIMIT_IN,LIMIT_IN+.30,8.5,11.35)),(12,strip(LIMIT_OUT,LIMIT_OUT+.30,8.05,12.9))]
    # slanted bays between that line and the garages, on past Race Control as far as the bridge, with one yellow box (aerial view)
    k0_=len(o); far=lambda u:I(u-L,(0,20.7),(60,20.7),(74,20.1),(80,18.9)); free=region().buffer(-.15).difference(rectg(-.4,GL+.4,-.35,GW+.3)); sl=.55; e0,e1=L+20.3,L+28.5
    o+= [(12,strip(L+1.9,L+79,15.36,15.47)),(12,strip(L+14.5,L+79+sl*3.4,lambda u:far(u)-.11,far))]
    def tick(u0,c=12,w=.05): b_=float(far(np.array([u0+2.6]))[0]) if u0>L+8 else 23.; d=(b_-15.42)*sl; return (c,Polygon(P2(np.array([u0-w,u0+w,u0+d+w,u0+d-w]),np.array([15.42,15.42,b_,b_]))))
    o+= [tick(u) for u in np.arange(1977.6,L+79.2,4.08) if not e0-1.5<u<e1+1.5]+[tick(e0,8),tick(e1,8)]
    for p,q in(((e0,15.6),(e1+2.8,20.5)),((e0+2.8,20.5),(e1,15.6)),((e0+1.4,18.),(e0+5.6,20.5)),((e1+1.4,18.),(e1-2.8,15.6)),((e0+1.4,18.),(e0+4.,15.6)),((e1+1.4,18.),(e1-1.2,20.5))):
        d=np.subtract(q,p); n=np.array([-d[1],d[0]])/np.hypot(*d)*.05; o.append((8,Polygon(P2(np.array([p[0]-n[0],p[0]+n[0],q[0]+n[0],q[0]-n[0]]),np.array([p[1]-n[1],p[1]+n[1],q[1]+n[1],q[1]-n[1]])))))
    o=[(c,g.intersection(free) if i>=k0_ else g) for i,(c,g) in enumerate(o)]
    a,b=bay(PLAYER); o.append((4,rectg(a+.22,b-.22,.35,GW-.38)))               # the player's garage has a painted floor
    m=(a+b)/2; o+= [(8,rectg(m+sg*1.55-.05,m+sg*1.55+.05,.9,6.9)) for sg in(-1,1)]+[(8,rectg(m-1.5,m+1.5,6.8,6.9))]
    return [(c,g.buffer(0)) for c,g in o]
def _stations():
    """the road mesh has corners at these places (mesh.py, steps): the lane shares them"""
    ns=int(round(L/2.)); b=G1(np.abs(k),2,mode='wrap'); o=[]
    for i in range(ns): q=b[int(i*L/ns/ds):int((i+1)*L/ns/ds)+1].max(); m=1 if q<.008 else 2 if q<.025 else 4; o+=[(i+j/m)*L/ns for j in range(m)]
    o=np.array(o); return np.sort(np.where(o<1000,o+L,o))
ST=_stations(); ST=np.r_[U0,ST[(ST>U0+.5)&(ST<U1-.5)],U1]
_RG=None
def region():
    """everything the pit mesh covers"""
    global _RG
    if _RG is not None: return _RG
    u=ST; a=u[u<=1966.]; b=u[u>L+98.]; lane=Polygon(np.r_[P2(a,HWU(a)-.0),P2(1967,HWU(1967))[None],P2(1967,14.2)[None],P2(a,outer(a))[::-1]]).buffer(0); out=Polygon(np.r_[P2(b,HWU(b)),P2(b,outer(b))[::-1]]).buffer(0)
    m=u[(u>1964)&(u<L+101)]; ap=Polygon(np.r_[P2(m,HWU(m)),P2([L+100],13.8),P2([L+96,L+90,L+84,L+76,L+62,L+30,L+12],[14.6,16.3,18.5,20.6,21.6,21.6,21.2]),P2([L-5.8],[21.0]),G2(np.array([GL+.05,-.05]),np.array([.1,.1])),P2([1974.2,1969.5,1966.5,1966],[21.4,20.6,17.8,13.8])]).buffer(0)
    _RG=unary_union([lane,ap,out,rectg(-.02,GL+.02,-.3,GW-.12)]).buffer(.01).buffer(-.01); _RG=max(getattr(_RG,'geoms',[_RG]),key=lambda g:g.area).simplify(.004); shapely.prepare(_RG); return _RG
XC=1794.; XS=(U1+4-XC)/2; LAT0,LATW=3.6,28.4                                   # the two columns of the road picture that belong to the pit lane: first metre, metres to a column, lateral range
def frame(P): s,l,_=frenet(P); return np.where(s<1000,s+L,s),l
_M=None
def surface_mesh(edge,snap):
    """triangles of the lane: faces between all painted edges and a loose net, so that no line is a separate sheet.  edge: the road's outer edge (x,y,z), whose corners are taken over"""
    global _M
    if _M is not None: return _M
    R_=region(); pt=paint(); from shapely import set_precision
    us=ST;
    cuts=[LineString(P2(np.array([u,u,u]),np.array([3.,18.,32.]))) for u in us]; lats=[LineString(P2(np.arange(U0-2,U1+2.1,2.),np.full(len(np.arange(U0-2,U1+2.1,2.)),l))) for l in(7.3,9.6,10.8,13.7,17.2,19.3)]
    gl=[LineString(G2(np.array([a,a]),np.array([-.3,GW]))) for a in np.arange(0,GL,2.)]+[LineString(G2(np.array([-.5,GL+.5]),np.array([v,v]))) for v in(0.,1.1,2.2,3.3,4.4,5.5,6.6,7.7)]; ins=rectg(-.02,GL+.02,-.3,GW)
    net=[c.difference(ins) for c in cuts+lats]+gl; re_=LineString(P2(ST,HWU(ST))).buffer(.06); lines=[R_.boundary.intersection(re_),R_.boundary.difference(re_).segmentize(.9)]+[g.boundary.segmentize(2.2) for _,g in pt]+net; N_=unary_union(set_precision(unary_union(lines),.01)); RB=R_.buffer(.03); shapely.prepare(RB); faces=[f for f in polygonize(N_) if f.area>1e-5]; rp_=shapely.point_on_surface(np.array(faces)); k_=shapely.contains(RB,rp_); faces=[f for f,q in zip(faces,k_) if q]; rp_=rp_[k_]; cd=np.zeros(len(faces))
    for k_,g in pt: cd[shapely.contains(g,rp_)]=k_
    V=[];F=[];K_=[];key={}; E=cKDTree(edge[:,[0,2]])
    for f,code in zip(faces,cd):
        c=np.array(f.exterior.coords)[:-1]; rings=[len(c)]; allc=c
        for h in f.interiors: hc=np.array(h.coords)[:-1]; allc=np.r_[allc,hc]; rings.append(len(allc))
        t=earcut.triangulate_float64(allc,np.array(rings,np.uint32)).reshape(-1,3); 
        b=len(V); V+=list(allc); K_+=[code]*len(allc); F.append(t+b)
    V=np.array(V); K_=np.array(K_); F=np.concatenate(F); y=surf(V[:,0],V[:,1]); d,i=E.query(V); on=d<.025; W=np.c_[V[:,0],y,V[:,1]]; W[on]=edge[i[on]]; u,l=frame(W[:,[0,2]]); k_=K_==100; K_[k_]=10.+(u[k_]-1974.)%4000.
    W=snap(W); a,b_,c_=W[F[:,0]],W[F[:,1]],W[F[:,2]]; ny=(b_[:,2]-a[:,2])*(c_[:,0]-a[:,0])-(b_[:,0]-a[:,0])*(c_[:,2]-a[:,2]); F=np.where((ny<0)[:,None],F[:,::-1],F); F=F[np.abs(ny)>1e-5]
    # outline of the finished mesh, for the ground to join on to
    ky=np.round((W[:,[0,2]])*200).astype(np.int64); _,first,inv=np.unique(ky,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); f2=inv[F]; e=np.concatenate([f2[:,[0,1]],f2[:,[1,2]],f2[:,[2,0]]]); es=np.sort(e,1); _,ix,ct=np.unique(es,axis=0,return_index=True,return_counts=True); be=e[ix[ct==1]]; be=be[be[:,0]!=be[:,1]]
    _M=dict(V=W,F=F,k=K_,u=u,l=l,B=W[first][be]); return _M
def emit_surface(mesh_):
    m=mesh_; W,F,K_,u,l=m['V'],m['F'],m['k'],m['u'],m['l']; q=np.where(u[F].mean(1)<XC+XS,0,1); out=[]
    ls=(l-12)*.25; tr=np.c_[ls,u+4000.,np.abs(ls)+6.,K_]
    # floors of the garages: brushed towards the door, not along the lane, and no tyre black over the paint
    r=W[:,[0,2]]-GA; a_,v_=r@GE,r@GO; fc=np.stack([a_[F].mean(1),v_[F].mean(1)],1); t_=F[(fc[:,1]>.02)&(fc[:,0]>0)&(fc[:,0]<GL)]; i_=np.unique(t_); la_=a_[i_]*.04-1.1; tr[i_]=np.c_[la_,v_[i_]*4+6000.,np.where(K_[i_]>.5,np.abs(la_)-.6,np.abs(la_)+6.),K_[i_]]
    for c in(0,1):
        f=F[q==c]; mp=np.c_[(2048+c*512+6+np.clip((l-LAT0)/LATW,0,1)*500)/3072,(8+np.clip((u-XC-c*XS)/XS,0,1)*2032)/2048]; out.append((W,f,tr.astype(np.float32),mp.astype(np.float32)))
    return out
def bays():
    o=[]
    for i in range(NBAY):
        a,b=bay(i); m=(a+b)/2; c=G2(np.array([m]),np.array([4.3]))[0]; y=float(surf(*c)); f=-GO; o.append(dict(x=round(float(c[0]),3),y=round(y,3),z=round(float(c[1]),3),heading=round(float(np.arctan2(f[0],f[1])),4),open=bool(OPEN[i]),width=round(BAYW-POST,2),depth=round(GW-.3,2),name=f'Pit garage {i+1}'))
    return o
LANE=((1800,2.0),(1815,3.0),(1830,4.7),(1845,6.6),(1860,7.35),(1880,8.25),(1900,8.95),(1920,9.4),(1945,9.8),(1975,10.1))
LANEOUT=((0,10.1),(70,10.1),(88,10.4),(105,10.1),(130,9.2),(150,8.7),(170,8.2),(185,7.5),(200,6.4),(215,4.9),(236,2.6))
def lane():
    u=np.r_[np.arange(U0,U1,3.),U1]; la=np.where(u<L-20,I(u,*LANE),I(u-L,*LANEOUT)); la=G1(la,1.2,mode='nearest'); P=P2(u,la); w=HWU(u); y=np.where(la<w,road_y(u%L,np.minimum(la,w)),surf_uv(u,np.maximum(la,w)))
    lo=np.where(u<1838,-w,np.where(u<1947,win(u)+.12,np.where(u<L+84,8.35,np.where(u<L+192,wout(u)+.12,-w)))); hi=np.where((u>1974)&(u<L+78),11.7,np.where((u>L+78)&(u<L+100),12.9,outer(u))); return u,la,P,y,np.minimum(la-lo,hi-la)*2
