"""Where things stand: barrier lines per side, gravel, hard surfaces, buildings, trees.  All from OSM/Overture where mapped; gaps filled by rule."""
import json,shapely
from shapely.geometry import LineString,Polygon,Point,MultiPolygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from osm import *
from survey import height,terrain,points,to_osgb,from_osgb
from track import nrm,BRIDGE_S
from scipy.ndimage import gaussian_filter1d as G1,median_filter
from scipy.spatial import cKDTree
D=np.load(KH+'track.npz'); C=D['C']; HR=D['h']; HB=D['hb']; HC=D['hc']; HT=D['ht']; hw=D['hw']; camber=D['camber']; k=D['k']; rl=D['rl']; L=float(D['L']); n=len(C); ds=L/n; T,NL=nrm(C); NAMES=json.loads(str(D['names'])); KT=cKDTree(C)
S=np.arange(n)*ds
def at(s,lat=0.):
    """x,z of a point at distance s (m, wraps) and lateral offset (+ = driver's left)"""
    i=(np.asarray(s,float)/ds)%n; a=np.floor(i).astype(int)%n; b=(a+1)%n; f=(i-np.floor(i))[...,None]; return C[a]*(1-f)+C[b]*f+(NL[a]*(1-f)+NL[b]*f)*np.asarray(lat,float)[...,None]
def col(a,s): i=(np.asarray(s,float)/ds)%n; j=np.floor(i).astype(int)%n; f=i-np.floor(i); return a[j]*(1-f)+a[(j+1)%n]*f
def road_y(s,lat):
    """height of the road; beyond its edge the surveyed ground, joined to the edge without a step"""
    s=np.asarray(s,float); lat=np.asarray(lat,float); w=col(hw,s); q=np.clip(lat,-w,w); y=col(HR,s)+col(HB,s)*q+col(HC,s)*q*q; o=np.abs(lat)-w
    if np.any(o>0): p=at(s,q); r=at(s,lat); y=np.where(o>0,y*np.exp(-o/1.5)+(height(r[...,0],r[...,1])-Y0-(height(p[...,0],p[...,1])-Y0)*np.exp(-o/1.5)),y)
    return y
def frenet(P):
    """s, lateral of the nearest centre line point"""
    d,i=KT.query(P); r=P-C[i]; return (i+(r*T[i]).sum(1)/ds)*ds%L,(r*NL[i]).sum(1),d
def near(g,m=700): c=g.centroid; return abs(c.x-45)<m and abs(c.y-150)<m
ROAD=Polygon(C+NL*hw[:,None]).symmetric_difference(Polygon(C-NL*hw[:,None])).buffer(0)
GRAVEL=[]; WOOD=[]; CLIFF=[]
for r in rows('land_far'):
    g=local_geom(r['geometry'])
    if r['class']=='shingle' and near(g): GRAVEL.append(g.buffer(0))
    if r['class'] in('wood','forest') and near(g,3500): WOOD.append(g.buffer(0))
for r in rows('land_cover_far'):
    g=local_geom(r['geometry']) if r['subtype']=='forest' else None
    if g is not None and near(g,3500): WOOD.append(g.buffer(0))
GRAVEL=[g for g in GRAVEL if not(g.area<600 and abs(frenet(np.array(g.centroid.coords))[0][0]-1670)<25)]          # inside the hairpin the 2026 stills show grass right up to the kerb
_q=np.r_[867.:884.]; _w=np.interp(_q,_q[[0,-6,-1]],(6.,6.,1.5)); GRAVEL.append(Polygon(np.r_[at(_q,np.interp(_q,np.arange(n)*ds,hw)+.12),at(_q,np.interp(_q,np.arange(n)*ds,hw)+_w)[::-1]]).buffer(0))          # behind the chicane's exit kerb the gravel reaches the white line (pictures of 2025 and 2026)
LINES={'fence':[],'wall':[],'barrier':[],'guard_rail':[],'hedge':[]}
for r in rows('infrastructure_far'):
    if r['subtype']=='barrier' and r['class'] in LINES:
        g=local_geom(r['geometry'])
        if g.geom_type=='LineString' and near(g,1200): LINES[r['class']].append(g)
BLD=[]
for r in rows('building_far'):
    g=local_geom(r['geometry'])
    if g.geom_type=='Polygon' and near(g,1500):
        nm=(r.get('names') or {}).get('primary'); src=r['sources'][0]['dataset']
        if g.intersection(ROAD).area>1: continue                        # the footbridge, seen by a machine as a building
        BLD.append(dict(g=g,name=nm,cls=r.get('class'),h=r.get('height'),src=src,area=g.area))
def survey_buildings():
    """slide every outline by up to 4 m onto what stands there in the survey (Microsoft's outlines are drawn 2.4 m off OpenStreetMap's); height = top of the walls above the ground round it. Outlines with nothing on them in 2020 are dropped"""
    out=[]; r_=.5
    for b in BLD:
        c=b['g'].centroid
        if max(abs(c.x-20),abs(c.y-100))>700: out.append(b); continue
        x0,y0,x1,y1=b['g'].buffer(7).bounds; X,Z=np.meshgrid(np.arange(x0,x1,r_),np.arange(y0,y1,r_)); S=height(X,Z,'dsm')-height(X,Z); B=(S>1.8).astype(np.float32); m=np.zeros(S.shape,np.uint8); cv2.fillPoly(m,[np.round((np.array(b['g'].exterior.coords)-[x0,y0])/r_).astype(np.int32)],1); m=m.astype(np.float32); ring=cv2.dilate(m,np.ones((5,5)))-m; best=(-9,0,0)
        for i in range(-8,9):
            for j in range(-8,9): t=lambda M:cv2.warpAffine(M,np.float32([[1,0,i],[0,1,j]]),M.shape[::-1]); q=((t(m)*B).sum()-.5*(t(ring)*B).sum())/m.sum()-.004*np.hypot(i,j); best=max(best,(q,i,j))
        q,i,j=best; 
        if q<.30 and b['area']>25: print('dropped: nothing there in the survey',b['name'],b['src'][:5],round(b['area'])); continue
        if q>.55: b=dict(b,g=shapely.transform(b['g'],lambda c_:c_+[i*r_,j*r_]))
        t=np.zeros(S.shape,np.uint8); cv2.fillPoly(t,[np.round((np.array(b['g'].exterior.coords)-[x0,y0])/r_).astype(np.int32)],1); v=S[(cv2.erode(t,np.ones((3,3)))>0)]; v=v[v>1.2]; b['h']=float(np.clip(np.percentile(v,40),2.2,9)) if len(v)>8 else b['h']
        if len(v)>8: A_=height(X,Z,'dsm')[(cv2.erode(t,np.ones((3,3)))>0)&(S>1.2)]; b['top']=float(np.percentile(A_,50))-Y0
        out.append(b)
    return out
BLD=survey_buildings()
SEG=[]
for r in rows('segment_far'):
    g=local_geom(r['geometry'])
    if near(g,1200): SEG.append((r['class'],g,(r.get('road_surface') or [{}])[0].get('value') if r.get('road_surface') else None))
PIT=LineString(way(5064300)); LINK=LineString(way(170005874)); RX=LineString(way(170005869)); KART=LineString(way(88284572))
BRIDGE=LineString(way(104657718)) if 'wkt' in W[104657718] else None
if BRIDGE is None:
    for c,g,_ in SEG:
        if c=='footway' and abs(g.length-29)<4 and frenet(np.array(g.centroid.coords))[2][0]<12: BRIDGE=g
# ------------------------------------------------------------------ places written down before the survey (metres along the old line) and where they are on the traced one
_o=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/line0.npz')); OC=np.stack([(_o['EN'][:,0]-E0)/K,-(_o['EN'][:,1]-N0)/K],1); _ot,_on=nrm(OC)
def old(s,l=0.):
    """(s, lateral) on the old line -> the same spot on the traced line"""
    i=int(round(s/float(_o['L'])*len(OC)))%len(OC); q=frenet((OC[i]+_on[i]*l)[None]); return float(q[0][0]),float(q[1][0])
OLD0=np.array([(468517.574-E0)/K,-(6220764.18-N0)/K])                                  # where the origin of the first version lies now
def poly(s0,s1,lat,step=3.):
    """polyline along the track"""
    if s1<s0: s1+=L
    m=max(2,int(round((s1-s0)/step))+1); s=np.linspace(s0,s1,m); la=np.array([lat(q%L) if callable(lat) else lat for q in s]); return at(s,la)
WL={k_:v for k_,v in np.load(KH+'walls.npz').items()}                                   # traced tyre walls: s, lateral of their middle
# height and kind; every wall in the survey stands 0.8 to 1.3 m high with the bank level behind it
WK=dict(L1=('tyre',1.1),L2=('tyre',1.05),L3=('tyre',1.1),L4=('tyre',1.1),L5=('tyre',1.0),R1=('tyre',1.0),R2=('tyre',1.0),R3=('low',1.0),R4=('low',1.0),R5=('tyre',1.0))
PITW=(1945.,96.)                                                                       # pit wall, its front 0.55 m from the edge of the road; 1.5 m over the road and turquoise in the 2026 dashcam still, with a mesh fence on it
# local x,z read off the surface model: the wall round the outside of the hairpin, which the trace left out, and the front wall after it, where the trace had jumped to the terrace behind
L3_END=np.array([[-388.6,-1.12],[-389.1,-5.18],[-389.38,-10.05],[-388.89,-15.01],[-388.48,-20.55],[-387.59,-26.51],[-386.69,-32.99],[-385.4,-38.93],[-384.29,-43.96],[-383.2,-49.9]])
L4_START=np.array([[-382.72,-50.67],[-377.96,-49.97],[-372.44,-49.95],[-367.5,-49.6],[-361.95,-48.97],[-356.45,-48.57]])
def _mend(nm,P,q,la):
    """two spots where a trace by (s, lateral) goes wrong: folds at a centre of curvature, and the start of L4"""
    if nm=='L4': es,el,_=frenet(L4_START); k=P[:,0]>L4_START[-1,0]+2.; q=np.r_[es,q[k]]; la=np.r_[np.abs(el),la[k]]; P=np.r_[L4_START,P[k]]
    if nm=='L3': es,el,_=frenet(L3_END); q=np.r_[q,es]; la=np.r_[la,np.abs(el)]; P=np.r_[P,L3_END]
    i=0
    while i<len(P)-3:                                                                                     # back within reach of a point already passed: leave the loop out
        d=np.hypot(*(P[i+2:i+13]-P[i]).T); w=np.r_[0,np.cumsum(np.hypot(*np.diff(P[i:i+13],axis=0).T))][2:]; j=np.where((d<.55*w)&(d<4.5))[0]
        if len(j): j=i+2+j[-1]; keep=np.r_[np.arange(i+1),np.arange(j,len(P))]; P,q,la=P[keep],q[keep],la[keep]
        else: i+=1
    k=np.ones(len(P),bool)
    for j in range(1,len(P)-1): k[j]=np.hypot(*(P[j]-P[np.where(k[:j])[0][-1]]))>1.2
    P,q,la=P[k],q[k],la[k]
    if len(P)%2==0: j=np.argmin(np.hypot(*(P[2:]-P[:-2]).T))+1; P,q,la=[np.delete(v,j,0) for v in(P,q,la)]      # panels come in pairs
    return P,q,la
def barriers():
    """list of dicts: P polyline (x,z) of the face, kind, h height, side (+1/-1: which side of it the track lies on), s and lat along it; and per side the lateral of the wall face (40 where there is none)"""
    out=[]; tab={sd:np.full(n,40.) for sd in(1,-1)}
    for nm,(kind,h) in WK.items():
        s,l=WL[nm].T; sd=1 if l.mean()>0 else -1; m=2*max(1,int(round((s[-1]-s[0])/6))); q=np.linspace(s[0],s[-1],m+1); la=np.interp(q,s,G1(np.abs(l),1.5,mode='nearest'))-.30; P=at(q%L,la*sd); P,q,la=_mend(nm,P,q,la); out.append(dict(P=P,kind=kind,h=h,side=sd,s0=s[0],s1=s[-1],nm=nm,s=q,lat=la)); i=(np.arange(int(np.ceil(s[0]/ds)),int(s[-1]/ds))%n); tab[sd][i]=np.interp(np.arange(int(np.ceil(s[0]/ds)),int(s[-1]/ds))*ds,q,la)
    a_,b_=[[b for b in out if b['nm']==k_][0] for k_ in('L4','L5')]; q=np.linspace(a_['s'][-1],b_['s'][0],7); la=np.interp(q,q[[0,-1]],[a_['lat'][-1],b_['lat'][0]]); P=at(q%L,la); P[0]=a_['P'][-1]; P[-1]=b_['P'][0]; out.append(dict(P=P,kind='tyre',h=1.1,side=1,s0=q[0],s1=q[-1],nm='G',s=q,lat=la)); i=np.arange(int(np.ceil(q[0]/ds)),int(q[-1]/ds))%n; tab[1][i]=np.interp(i*ds,q,la)          # the old way up to the paddock beside the clubhouse is shut with tyre stacks: only its mouth is left (post 10, 2022)
    done_=unary_union([LineString(b['P']) for b in out]).buffer(4.)
    g=LINES['barrier']; g=[x for x in g if abs(frenet(np.array(x.coords))[1]).max()>40][:1]                                 # the infield side of the run-off at Scotsman, where the lap line folds over itself
    for x in g:
        r=LineString(x.coords[::-1]).difference(done_)
        for p in getattr(r,'geoms',[r]):
            if p.length>20: out.append(dict(P=np.array(p.segmentize(3.).coords),kind='tyre',h=1.,side=-1,s0=0,s1=0,nm='X'))
    q=np.arange(PITW[0],PITW[1]+L,3.); la=col(hw,q)+.55; out.append(dict(P=at(q%L,la),kind='pitwall',h=1.24,side=1,s0=PITW[0],s1=PITW[1],nm='pit',s=q,lat=la))
    return out,tab
# catch fences measured in the survey: wall, from, to, distance behind the wall, height
CATCH=[('L1',233,360,1.6,3.1),('L2',402,470,1.5,3.0),('L2',470,545,3.6,2.4),('L2',757,857,1.6,3.0),('L3',955,1052,1.9,2.8),('L3',1567,1655,2.2,2.9),('R1',L+236,L+285,3.2,2.5),
 ('L2',560,740,4.0,1.15),('L2',870,942,3.,1.0),('L4',1683,1815,2.8,1.0),('G',1815,1836,4.,1.0),('L5',1835,1920,5.2,1.0)]
def fences():
    """see-through fences: (polyline, height). The catch fences from the survey, and the mapped ones that are not the same thing over again"""
    F=[]; W=[]; bb={b['nm']:b for b in barriers()[0]}; BU=unary_union([b['g'].buffer(.6) for b in BLD if near(b['g'],545)])
    for nm,a,e,o,h in CATCH:
        b=bb[nm]; q=np.linspace(max(a,b['s'][0]),min(e,b['s'][-1]),max(2,int((e-a)/4))); o=np.interp(q,[1235,1334,1360,1380,1560],[7.9,8.2,6.0,4.0,2.9]) if o is None else o; g=LineString(at(q%L,b['side']*(np.interp(q,b['s'],b['lat'])+o))); W.append(g)
        for p in getattr(g.difference(BU),'geoms',[g.difference(BU)]):
            if p.length>6: F.append((np.array(p.coords),h))
    q=np.arange(PITW[0]+1,PITW[1]+L-1,4.); F.append((at(q%L,col(hw,q)+.71),2.12)); W.append(LineString(at(np.linspace(1235,1560,60),np.interp(np.linspace(1235,1560,60),bb['L3']['s'],bb['L3']['lat'])+5.)))          # mesh on the pit wall; the white rails along the run to the hairpin are built in props.py
    done_=unary_union(W+[LineString(b['P']) for b in bb.values()]).buffer(9.)
    for g in LINES['fence']:
        if near(g,520):
            r=g.difference(done_).difference(ROAD.buffer(8))
            for p in getattr(r,'geoms',[r]):
                if p.length>25: P=np.array(p.segmentize(6.).coords); s,l,d=frenet(P); (F.append((P,1.6)) if d.min()<75 else None)
    return F
# Kerbs.  Where they start and end and how wide the blocks are comes from the survey (paint is brighter than grass or gravel); what lies behind them from pictures of 2026: the owner's own stills, British Superbikes in June and
# touring cars in August (list in SOURCES.md).  From, to, width of the blocks, width of the strip behind (or a list of (metre, width)), what the strip is:
# 1 bare, 2 red, 3 bare concrete, 4 red, then grass, then green, 5 green, 6 green and then red.  The left one at 722 is too worn to see in the survey and is set by its height and a picture.
KERB={1:[(316,410,1.5,[(316,3.2),(384,3.2),(389.5,.85),(405,.85),(410,.6)],5),(435,502,1.55,.5,5),(518,602,1.55,.5,5),(722,748,1.9,[(722,1.6),(736,2.3),(748,1.2)],6),(781,869,1.45,[(781,.55),(830,.60),(869,.87)],5),(980,1048,1.5,0,5),(1094,1172,1.1,2.6,4),(1604,1652,1.45,.40,3),(1684,1756,1.5,.55,5)],
     -1:[(289,313,1.3,[(289,0),(291,0),(293,.75),(302,.75),(305,0),(313,0)],2),(338,356,1.2,0,1),(497,529,1.4,[(497,0),(501,0),(504,.65),(525,.65),(527,0),(529,0)],2),(621,652,1.25,[(621,0),(625,0),(627,.5),(648,.5),(650,0),(652,0)],2),(741,783,1.5,[(741,1.35),(764,1.35),(779,.9),(780,0),(783,0)],5),(1040,1102,1.25,[(1040,0),(1044,0),(1047,.5),(1098,.5),(1100,0),(1102,0)],2),
         (1632,1700,1.25,[(1632,0),(1646,0),(1654,.8),(1662,1.3),(1684,1.4),(1692,1.05),(1699,.25),(1700,.25)],2)]}
TIP={1:[(313,316,1.5),(966,980,1.35),(1806,1757,1.8)],-1:[]}                                                        # green paint on the ground in front of a kerb, widening up to it; the last one runs on behind the kerb out of the hairpin (photographs of 2022): from its far end back to the kerb
SAUSAGE=[(-1,742.,763.5,1.0,.13),(1,391.,403.5,.75,.13),(-1,626.5,649.2,.48,.10),(-1,1046.5,1097.5,.48,.10)]                                                      # side, from, to, width, height: red raised kerbs behind the painted ones: inside the chicane (there in August 2026, away in June), Leslie's, at the tightest point of the bend (photographs of 2022), McIntyre's (2022) and Clark's (February and June 2025). Where they start and end is read off the pictures by counting blocks; heights judged by eye
HUMP=(.27,.09); POST=(-1,1695.5,.65)                      # yellow humps on the red strip of the hairpin (HUMPS, below): half their width, height
def edges():
    """per side at every metre: kerb width, width of the painted strip behind it, what the strip is"""
    out={}
    for sd in(1,-1):
        w=np.zeros(n); ap=np.zeros(n); st=np.ones(n,int); tip=np.zeros(n)
        for a,b,kw,aw,c in KERB[sd]: i=slice(int(a/ds),int(b/ds)); w[i]=kw; ap[i]=np.interp(np.arange(i.start,i.stop)*ds,*zip(*aw)) if isinstance(aw,list) else aw; j=slice(max(0,i.start-12),i.stop+12); st[j]=c
        for a,b,kw in TIP[sd]: i=slice(int(min(a,b)/ds),int(max(a,b)/ds)+2); q_=np.arange(i.start,i.stop)*ds; tip[i]=kw*np.clip((q_-a+.5)/(b-a),0,1)**.7 if a<b else kw*np.clip((a-q_)/12.,0,1); st[i]=5
        w=G1(w,1.2,mode='wrap'); ap=G1(ap,1.6,mode='wrap'); w=np.where(w>.12,w,0); out[sd]=(w,np.where((ap>.12)&(w>.3),ap,np.where(w<.3,np.maximum(tip-w,0),0)),st)
    return out
ED=edges()
def humps(sd,a,b,gap=4.):
    """places every `gap` metres along the middle of the strip behind a kerb, not along the middle of the road: inside a tight bend that is a big difference"""
    s=np.arange(a,b,.1); f=lambda v:np.interp(s,np.arange(n)*ds,v); p=at(s,sd*(f(hw)+f(ED[sd][0])+f(ED[sd][1])*.5)); u=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; k=int(u[-1]//gap); return [(sd,float(v)) for v in np.interp((u[-1]-k*gap)/2+np.arange(k+1)*gap,u,s)]
HUMPS=humps(-1,1652.,1692.,2.9)
# The blocks of the kerbs: a pair of blue and white is 4.0 m long, measured along the kerb itself (periodogram of the survey's brightness; the paint of 2026 follows the same castings).
# KPH: where the middle of the first white block lies, metres from the start of the kerb, where the survey shows it clearly
KPH={(1,518):1.85,(1,722):2.61,(1,1604):2.05,(1,1684):1.13,(-1,741):2.65,(-1,1632):.22}
def kerb_runs(sd):
    R=[]
    for a,b,*_ in KERB[sd]:
        if R and R[-1][1]==a: R[-1][1]=b
        else: R.append([a,b])
    return R
def kerb_len():
    """per side at every metre: length along the kerb, so that 0..4 is one pair of blocks and 2 the middle of the white one"""
    o={}
    for sd in(1,-1):
        q=np.arange(n+1)*ds; p=at(q%L,(col(hw,q%L)+.5)*sd); u=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; v=np.zeros(n+1)+u
        for a,b in kerb_runs(sd): i=slice(max(0,int(a/ds)-6),int(b/ds)+7); v[i]=u[i]-u[int(a/ds)]-KPH.get((sd,a),0.)+42.
        o[sd]=v
    return o
KU=kerb_len()
def sausage_h(s,x,sd):
    """height of the raised red kerb over the strip it stands on, x m from the outer edge of the painted blocks"""
    h=0.
    for q,a,b,w,t in SAUSAGE:
        if q==sd: u=np.clip(np.asarray(x)/w,0,1); e=np.clip(np.minimum(s-a,(b-s)*2.2)/.9,0,1); h=np.maximum(h,t*np.sin(np.pi*u**.8)**.65*np.sin(e*np.pi/2)*((s>a)&(s<b)))
    return h
def edge_lat(s,sd): return col(hw,s)+col(ED[sd][0],s)+col(ED[sd][1],s)
MW=G1(np.maximum(7.,np.array([max((hw+ED[sd][0]+ED[sd][1])[(i+q)%n] for sd in(1,-1) for q in(-4,0,4)) for i in range(n)])+.4),3,mode='wrap')          # half the width that one column of the road picture covers
if __name__=='__main__':
    print('gravel',len(GRAVEL),'woods',len(WOOD),'bld',len(BLD)); [print(b['nm'],b['kind'],len(b['P']),round(LineString(b['P']).length)) for b in barriers()[0]]; print('fences',[(len(p),h) for p,h in fences()])
    print('footbridge: road',float(road_y(90.6,0)),'deck top above it',[round(float(height(*at(90.6,l),'dsm')-Y0-road_y(90.6,0)),2) for l in(-14,-10,-6,0,6,10,12)])
    for b in BLD:
        if near(b['g'],480): q=np.array(b['g'].exterior.coords); s,l,_=frenet(q); print(b['name'],b['cls'],round(b['area']),b['src'][:4],'height',b['h'],'s',s.min().round(),s.max().round(),'lat',l.min().round(1),l.max().round(1))
