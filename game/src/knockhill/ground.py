"""Rasters: 1 m height field, ground colours, surface classes, sun and shadow for the near square; 10 m colours for the land beyond.
near square: 1024 m, texel centres at NX0+i+.5, NZ0+j+.5"""
from layout import *
import pit,roads
from scipy.ndimage import gaussian_filter as GF,distance_transform_edt as EDT
NW=1024; NX0,NZ0=45-512.,150-512.; LW=1024; LR=10.; LX0,LZ0=45-5120.,190-5120.
AZ,EL=np.radians(222),np.radians(29); SUN=np.array([np.sin(AZ)*np.cos(EL),np.sin(EL),-np.cos(AZ)*np.cos(EL)])          # towards the sun
gx,gz=np.meshgrid(NX0+np.arange(NW)+.5,NZ0+np.arange(NW)+.5); GP=np.stack([gx.ravel(),gz.ravel()],1)
def mask(gs,ss=8,line=None):
    """coverage 0..1 of polygons (or buffered lines) on the near grid"""
    I=np.zeros((NW,NW),np.uint8); q=lambda c:np.round((np.asarray(c)-[NX0,NZ0])*256-128).astype(np.int32).reshape(-1,1,2)
    I4=np.zeros((NW*4,NW*4),np.uint8); q4=lambda c:np.round((np.asarray(c)-[NX0,NZ0])*4*64-32).astype(np.int32).reshape(-1,1,2)
    for g in gs:
        for p in getattr(g,'geoms',[g]):
            if p.is_empty or p.geom_type!='Polygon': continue
            cv2.fillPoly(I4,[q4(p.exterior.coords)]+[q4(h.coords) for h in p.interiors],255,cv2.LINE_8,6)
    return I4
def sdf(I4):
    """signed distance in m, + inside, at 1 m"""
    d=(EDT(I4>127)-EDT(I4<=127))/4.; return cv2.resize(d.astype(np.float32),(NW,NW),interpolation=cv2.INTER_AREA)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
rng=np.random.default_rng(5)
def noise(w,cell,seed=0,oct=1):
    o=np.zeros((w,w),np.float32); a=1.; r=np.random.default_rng(seed)
    for k in range(oct):
        m=max(4,int(round(w/cell*2**k))); N=r.standard_normal((m,m)).astype(np.float32); N=np.pad(N,2,mode='wrap'); s=w/m; b=cv2.resize(N,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); p=int(2*s); o+=a*cv2.resize(b[p:p+int(m*s),p:p+int(m*s)],(w,w)); a*=.55
    return o/o.std()
def near_road(P):
    """distance to the road edge and height of that edge"""
    s,l,d=frenet(P); w=col(hw,s); side=np.sign(l); return np.abs(l)-w,road_y(s,side*w),s,l
BAR,BTAB=barriers()
_w=[(np.array(LineString(b['P']).segmentize(.25).coords),b) for b in BAR if b['kind']!='pitwall']; _wp=np.concatenate([p for p,_ in _w])
def _wn(p,sd): t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]+1e-9; return np.stack([-t[:,1],t[:,0]],1)*sd         # towards the track
_wn_=np.concatenate([_wn(p,b['side']) for p,b in _w]); WT=cKDTree(_wp)
def wall_off(P):
    """signed distance behind the face of the nearest tyre wall (minus = track side; 99 = none within 3 m)"""
    d,i=WT.query(P,distance_upper_bound=3.); k_=d<3; o=np.full(len(P),99.); r=P[k_]-_wp[i[k_]]; q=-(r*_wn_[i[k_]]).sum(1); o[k_]=np.where(np.abs(np.abs(q)-d[k_])<.25,np.sign(q)*d[k_],99.); return o,np.where(k_,i,0)
def ground_y(x,z):
    """Height of the ground outside the road, from the survey.  The 50 cm grid smears the step at a tyre wall over a metre: in front of the face the ground of the run-off goes on up to it, behind it the bank."""
    P=np.stack([np.ravel(x),np.ravel(z)],1).astype(float); o,i=wall_off(P); Q=P.copy(); f=(o>-1.1)&(o<=0); Q[f]=P[f]+_wn_[i[f]]*(1.1+o[f])[:,None]; f=(o>0)&(o<1.5); Q[f]=P[f]-_wn_[i[f]]*(1.5-o[f])[:,None]
    y=terrain(Q[:,0],Q[:,1])-Y0; s,l,_=frenet(P); w=col(hw,s); d=np.abs(l)-w; k_=(d<9)&(d>-1); 
    if k_.any(): e=at(s[k_],np.sign(l[k_])*w[k_]); y[k_]+=(road_y(s[k_],np.sign(l[k_])*w[k_])-(height(e[:,0],e[:,1])-Y0))*np.exp(-np.maximum(d[k_],0)/1.5)
    return y.reshape(np.shape(x))
def heightfield():
    G=sum(ground_y(gx+a,gz+b) for a in(-.25,.25) for b in(-.25,.25))/4; r_=pit.region(); m_=shapely.contains_xy(r_,GP[:,0],GP[:,1]).reshape(NW,NW); G[m_]=pit.surf(gx[m_],gz[m_]); d,e,s,l=near_road(GP); d=d.reshape(NW,NW); e=e.reshape(NW,NW); return np.where(d>0,G,e-.35).astype(np.float32),d          # under the road the ground is lowered, the road mesh covers it
def buf(g,w): return g.buffer(w,cap_style=2,join_style=1)
pave=[];grit=[]
for c,g,sf in SEG:
    w={'service':2.6,'track':1.9,'unclassified':2.9,'footway':1.1,'path':1.0,'residential':2.8,'tertiary':3.1}.get(c)
    if w: (grit if (sf in('gravel','unpaved') or c in('track','path','footway')) else pave).append(buf(g,w))
# pit lane read off the survey (inner and outer edge), flares where the link road meets the lap, paddock, yard inside the lap
_i=lambda q,t:float(np.interp((q-1800)%L,*np.array(t,float).T)) 
PITL0=Polygon(np.r_[poly(1800,L+232,lambda q:_i(q,[(0,4.2),(35,5.),(50,6.2),(80,7.),(100,7.6),(135,8.1),(145,5.6),(335.8,5.6),(337.8,7.4),(370,7.2),(400,6.7),(425,6.1),(445,5.4),(470,4.8)])),poly(1800,L+232,lambda q:_i(q,[(0,4.6),(20,8.9),(50,9.3),(80,10.8),(100,11.6),(125,13.),(145,17.),(175,18.6),(235,18.6),(330,17.),(340,13.5),(370,12.),(425,10.),(445,8.),(471,5.1)]))[::-1]]).buffer(0)
_shut=Polygon([(-226,-34.4),(-217,-33.4),(-205,-30.9),(-198,-29.8),(-196,-64),(-220,-64)]); pave=[g.difference(_shut) for g in pave]          # behind the tyre stacks across the old way up to the paddock (barriers(), G) there is grass
PITL=unary_union([pit.region(),pit.strip(1962,1978,lambda u:np.interp(u,[1962,1966,1978],[20.,14.,18.]),30.)])          # the measured lane (pit.py) and the way up into the paddock beside the garages
def pg(*p): return Polygon(p).buffer(0)
def fl(*p): return Polygon([at(np.array(a%L),np.array(b)) for a,b in p]).buffer(0)
FLARE=[fl((1484,-4.),(1492,-9.),(1499,-16.),(1532,-16.),(1540,-9.),(1549,-4.)),fl((1788,-4.),(1802,-9.),(1811,-17.),(1814,-26.),(1831,-26.),(1838,-17.),(1848,-10.),(1860,-4.5)),fl((396,-4.),(401,-9.),(407,-9.),(415,-4.))]
PADD=[shapely.transform(pg(*p),lambda c:c+OLD0) for p in(((-315,-128),(-150,-117),(-60,-108),(40,-95),(70,-88),(60,-60),(95,-52),(100,-30),(30,-22),(-60,-32),(-110,-36),(-140,-56),(-205,-62),(-320,-78)),((20,-20),(100,-12),(100,-3),(20,-12)))]+[pg((225,-79),(292,-74),(290,-36),(220,-41))]
pave=[g.difference(roads.STAGE) for g in pave]; grit=[g.difference(roads.STAGE) for g in grit]+roads.LINKS+[roads.RALLY.poly.buffer(.7)]          # the hillside with the rally stage: its own ways instead of the map's
HARDP=[PITL,buf(LINK,6.5),buf(RX,4.5),roads.paved().buffer(.25)]+roads.HARD+roads.YARD+FLARE+PADD+pave+[b['g'].buffer(1.2) for b in BLD if near(b['g'],560) and b['area']>60]
GRITP=GRAVEL+grit+[pg((-42,33),(87,35),(86,62),(75,75),(60,85),(-30,85),(-32,73),(-60,73),(-61,55),(-42,55))]
if __name__=='__main__':
    H,d=heightfield(); hard=sdf(mask(HARDP)); np.savez_compressed(KH+'height.npz',H=H,d=d)
    grav=sdf(mask(GRITP)); grav=np.minimum(grav,d-.15); hard=np.minimum(hard,60)
    # colours: satellite, with hard surfaces, buildings and gravel painted out so that grass runs up to every edge
    M=sat(gx,gz)[...,:3].astype(np.float32); bad=(np.maximum(grav,hard)>-9)|(d<9); nir=sat(gx,gz)[...,3]; ndvi=(nir-M[...,0])/(nir+M[...,0]+1e-4); bad|=(ndvi<.52)&(EDT(d>0)<140)
    w=(~bad).astype(np.float32); num=0;den=0
    for sg,a in((6,1.),(16,.05),(45,.002),(120,1e-5)): num=num+a*cv2.GaussianBlur(M*w[...,None],(0,0),sg); den=den+a*cv2.GaussianBlur(w,(0,0),sg)
    F=num/den[...,None]; bl=cv2.GaussianBlur(bad.astype(np.float32),(0,0),2.5)[...,None]; A=F*bl+M*(1-bl)
    print('grass albedo',np.percentile(A.reshape(-1,3),[5,50,95],axis=0).round(3).tolist())
    g=cv2.resize(mask(GRAVEL),(NW,NW),interpolation=cv2.INTER_AREA)>250; print('gravel albedo',np.percentile(sat(gx,gz)[g][:,:3],[50,90],axis=0).round(3)); pd=cv2.resize(mask(PADD[:1]),(NW,NW),interpolation=cv2.INTER_AREA)>250; print('paddock',np.median(sat(gx,gz)[pd][:,:3],0).round(3))
    # mown verges next to the road are greener and more even than the rough beyond the barriers
    mow=1-sm(7,17,d); lush=np.array([.066,.108,.029],np.float32); A=A*(1-.62*mow[...,None])+lush*.62*mow[...,None]
    n1=noise(NW,26,3,3); n2=noise(NW,7,4,2); dry=np.array([.155,.135,.066],np.float32); r=np.clip(.5+.55*n1,0,1)*(1-mow)*sm(12,40,d)*.26; A=A*np.array([.88,1.12,.78],np.float32); A=A*(1-r[...,None])+dry*r[...,None]; A*=(1+.07*n2+.05*n1)[...,None]; so=np.clip(1-d/1.1,0,1)*np.clip(.45+.5*n2,0,1)*(d>0); A=A*(1-so[...,None])+np.array([.075,.066,.042],np.float32)*so[...,None]
    np.savez_compressed(KH+'near.npz',A=A.astype(np.float32),grav=grav,hard=hard)
    lx,lz=np.meshgrid(LX0+(np.arange(LW)+.5)*LR,LZ0+(np.arange(LW)+.5)*LR); np.savez_compressed(KH+'land.npz',A=sat(lx,lz)[...,:3],H=terrain(lx,lz)-Y0)
    v=np.clip(A/.25,0,1)**.5; v=np.where((hard>0)[...,None],.55,v); v=np.where((grav>0)[...,None],[.8,.7,.6],v); v=np.where((d<0)[...,None],.35,v)
    gy_,gx_=np.gradient(H); sh=np.clip(.75+(gx_*SUN[0]+gy_*SUN[2])*-2.,.3,1.4); cv2.imwrite(KH+'out/near.png',(np.clip(v*sh[...,None],0,1)*255).astype(np.uint8)[...,::-1])
