"""Dash, displays, centre controls, measured off the photographs.
Solved frame, mm: X car left (driver's side, left-hand drive as drawn), Y rearward, Z up."""
from sdf import *
from scipy.interpolate import BSpline,CubicSpline,RBFInterpolator,RegularGridInterpolator
from scipy.spatial import Delaunay
from shapely.geometry import Polygon,Point,LineString,box as sbox
from shapely import contains_xy
HW=745.
yb=lambda x:-1400+140*(np.abs(x)/HW)**2.2; zb=lambda x:812-20*(np.abs(x)/HW)**2        # the cowl, where the windscreen's black border starts
S=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
TH=np.radians([22,45,68,90])                                                            # steps of a rolled edge
# ------------------------------------------------------------------ surface tools
def facing(V,F,N): c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return np.where(((c*N[F].mean(1)).sum(1)<0)[:,None],F[:,::-1],F)
def tidy(V,F,N): u,i=np.unique(F,return_inverse=True); return V[u],i.reshape(-1,3),N[u]
def loop(P,h,tol=.1):
    """even out a closed outline: spacing h at most, closer where it bends"""
    g=LineString(np.r_[P,P[:1]]).simplify(tol).segmentize(h); return np.asarray(g.coords)[:-1]
def panel(f,P,h=16.,r=2.,g=.5,deep=5.,holes=(),bh=8.,rh=None,fine=None):
    """A trimmed piece of the surface f(u,v)->xyz (u,v about true size).  P, holes: outlines = middle of the shut lines (half gap g); every edge is rolled over with radius r and goes down `deep`; rh: another radius for the holes' edges."""
    P=np.asarray(P,float); way=1.
    def nrm(q): e=.25; a=f(q+[e,0])-f(q-[e,0]); b=f(q+[0,e])-f(q-[0,e]); return unit(np.cross(a,b))*way,a/(2*e),b/(2*e)
    way=1. if (nrm(P)[0]*unit(np.array([0,-250,1250.])-f(P))).sum()>0 else -1.                      # the front is the side that people see
    V,N,F,o,inner=[],[],[],0,[]; A=Polygon(P,holes); r0=r
    for i_,Q in enumerate([P,*holes]):
        r=r0 if rh is None or i_==0 else rh
        Q=loop(np.asarray(Q,float),bh); a,b=unit(Q-np.roll(Q,1,0)),unit(np.roll(Q,-1,0)-Q); t=unit(a+b); n=np.stack([t[:,1],-t[:,0]],1); k=1/np.clip((n*np.stack([a[:,1],-a[:,0]],1)).sum(1),.6,1); 
        if contains_xy(A,*(Q+n*.3).T).mean()>.5: n=-n
        m=len(Q); rows=[(g+r,0.,0.)]+[(g+r*(1-np.sin(t_)),r*(1-np.cos(t_)),t_) for t_ in TH]+[(g,deep,np.pi/2)]; R=[]
        for d,dn,th in rows: q=Q-n*(d*k)[:,None]; n3,fu,fv=nrm(q); out=unit(fu*n[:,:1]+fv*n[:,1:]); R.append(q); V.append(f(q)-n3*dn); N.append(n3*np.cos(th)+out*np.sin(th))
        i=np.arange(m); j=(i+1)%m
        for s in range(len(rows)-1): a_,b_=o+s*m,o+(s+1)*m; F+=[np.stack([a_+i,a_+j,b_+j],1),np.stack([a_+i,b_+j,b_+i],1)]
        inner.append((R[0],o)); o+=m*len(rows)
    I=Polygon(inner[0][0],[q for q,_ in inner[1:]]).buffer(0); x0,y0,x1,y1=I.bounds; X,Y=np.meshgrid(np.arange(x0+h*.4,x1,h),np.arange(y0+h*.4,y1,h*.87)); X=X+(np.arange(len(X))%2)[:,None]*h*.5; q=np.c_[X.ravel(),Y.ravel()]; q=q[contains_xy(I.buffer(-min(h,bh)*.55),*q.T)]
    if fine is not None:                                                                # (outline, spacing) of a spot that needs a closer mesh
        A2=Polygon(fine[0]); k=fine[1]; X,Y=np.meshgrid(np.arange(A2.bounds[0],A2.bounds[2],k),np.arange(A2.bounds[1],A2.bounds[3],k*.87)); X=X+(np.arange(len(X))%2)[:,None]*k*.5; w=np.c_[X.ravel(),Y.ravel()]; q=np.r_[q[~contains_xy(A2.buffer(k*.6),*q.T)],w[contains_xy(A2.intersection(I.buffer(-k*.55)),*w.T)]]
    allq=np.r_[tuple(k for k,_ in inner)+(q,)]; idx=np.r_[tuple(np.arange(len(k))+s for k,s in inner)+(np.arange(len(q))+o,)]
    if len(q): V.append(f(q)); N.append(nrm(q)[0])
    T=Delaunay(allq,qhull_options='QJ Pp').simplices; c=allq[T].mean(1); T=T[contains_xy(I,*c.T)]; F.append(idx[T]); V,N,F=np.concatenate(V),np.concatenate(N),np.concatenate(F).astype(np.int64); return tidy(V,facing(V,F,N),N)
def rails(K,r,ns,n=5,at=None,cubic=True):
    """K[station][point] (3-D sections); corner radii r per point (r None: the points steer a smooth curve of n points); ns sections blended along the stations"""
    K=np.asarray(K,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=2).mean(1))]; I=(CubicSpline if cubic else PchipInterpolator)(d,K,axis=0); s=np.linspace(0,d[-1],ns) if at is None else np.interp(at,np.arange(len(d)),d); Q=I(s); return np.array([rnd(q,r,n,False) for q in Q]) if r is not None else np.einsum('ij,kjl->kil',steer(K.shape[1],n),Q)
def steer(p,n,deg=2):
    """weights of a clamped quadratic B-spline: p steering points -> n points spread evenly"""
    t=np.r_[[0]*deg,np.linspace(0,1,p-deg+1),[1]*deg]; return BSpline(t,np.eye(p),deg)(np.linspace(0,1,n))
def gnorm(S_): a,b=np.gradient(S_,axis=0),np.gradient(S_,axis=1); return unit(np.cross(a,b))
def _edge(X,ra,rb,g,deep):
    if ra is None and rb is None: return X
    P=X[...,:3]; m,n=P.shape[:2]; a=np.r_[np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2),0)]; ia=0 if ra is None else g+ra; ib=0 if rb is None else g+rb; Q=np.empty_like(X)
    for j in range(n): t=ia+a[:,j]/max(a[-1,j],1e-9)*(a[-1,j]-ia-ib); Q[:,j]=np.stack([np.interp(t,a[:,j],X[:,j,k]) for k in range(6)],1)
    Q[...,3:]=unit(Q[...,3:]); R=[Q]
    for r,e,i in ((ra,0,1),(rb,-1,-2)):
        if r is None: continue
        p,q=Q[e,:,:3],Q[i,:,:3]; nn=Q[e,:,3:]; o=p-q; o=unit(o-nn*(o*nn).sum(1)[:,None]); rows=[np.c_[p+o*r*np.sin(t)-nn*r*(1-np.cos(t)),nn*np.cos(t)+o*np.sin(t)] for t in TH]+[np.c_[p+o*r-nn*deep,o]]
        R=[np.array(rows[::-1])]+R if e==0 else R+[np.array(rows)]
    return np.concatenate(R)
def sheet(S_,e=(None,)*4,g=.5,deep=5.,N=None,way=1):
    """a grid of points as one piece of trim; e = edge radii at row 0, last row, column 0, last column (None: leave as it is); way=-1 if rows x columns point away from the people, else the edges roll outward"""
    S_=np.asarray(S_,float); X=np.concatenate([S_,gnorm(S_)*way if N is None else N],2); X=_edge(X,e[0],e[1],g,deep); X=_edge(X.swapaxes(0,1),e[2],e[3],g,deep).swapaxes(0,1); V,F=grid(X[...,:3]); N=unit(X[...,3:].reshape(-1,3)); return V,facing(V,F,N),N
def tuck(K,over=6.,sink=3.2,start=1.):
    """let the first edge of a strip of sections run on under its neighbour, so that the joint never opens"""
    K=np.asarray(K,float); u=unit(K[:,1]-K[:,0]); t=unit(np.gradient(K[:,0],axis=0)); n=unit(np.cross(t,u)); n=n*np.where((n*(np.array([0,-300,900.])-K[:,0])).sum(1)<0,-1,1)[:,None]; return np.concatenate([(K[:,0]-u*over-n*sink)[:,None],(K[:,0]+u*start-n*.5)[:,None],K[:,1:]],1)
def below(G): G=G.copy(); k=G[...,1]<-1150; G[k,2]=under(*G[k].T); return G
def snap(S_,C,far=14.,w=(1,1,1,.8,.55,.3,.12)):
    """pull the first points of every section onto the seam curve C (row 1 or 2 lies on the seam)"""
    g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; k=np.r_[True,np.diff(g)>1e-6]; C=PchipInterpolator(g[k],C[k])(np.arange(0,g[-1],.7)); S_=S_.copy(); d=C[None]-S_[:,1][:,None]; l=np.linalg.norm(d,axis=2); i=l.argmin(1); k=np.arange(len(i)); q=d[k,i]*np.clip((far-l[k,i])/4,0,1)[:,None]
    for j,a in enumerate(w): S_[:,j]+=q*a
    return S_
def tube(p,r,n=8,flat=1.,up=(0,0,1),ends=True):
    """round moulding along a path, closed at both ends"""
    G=sweep(p,r,n,flat,up); 
    if ends: c0,c1=G[0].mean(0),G[-1].mean(0); G=np.concatenate([(c0+(G[0]-c0)*.02)[None],(c0+(G[0]-c0)*.7)[None],G,(c1+(G[-1]-c1)*.7)[None],(c1+(G[-1]-c1)*.02)[None]])
    V,F=grid(G,True); return V,F
def fin(p,nrm_,th,dep,r=1.1,taper=(1,1),k=3,up=(0,0,1)):
    """one louvre blade: a bar with a rounded nose following path p (nose line), nrm_ = way it faces; tapered ends curl back"""
    p=np.asarray(p,float); nrm_=unit(np.broadcast_to(np.asarray(nrm_,float),p.shape)); up=np.asarray(up,float); h=th/2; a=np.linspace(0,np.pi/2,k); sec=[(-dep,-h)]+[(-r+r*np.sin(t),-h+r-r*np.cos(t)) for t in a]+[(-r+r*np.cos(t),h-r+r*np.sin(t)) for t in a]+[(-dep,h)]; sec=np.array(sec); G=[]; t_=unit(np.gradient(p,axis=0)); m=len(p)
    def row(i,shift,back,sq): return p[i]+t_[i]*shift+nrm_[i]*(sec[:,:1]-back)+up*sec[:,1:]*sq
    if taper[0]: G+=[row(0,-r*1.6,r*2.2,.15),row(0,-r*1.1,r*.8,.6),row(0,-r*.5,r*.2,.88)]
    G+=[row(i,0,0,1) for i in range(m)]
    if taper[1]: G+=[row(-1,r*.5,r*.2,.88),row(-1,r*1.1,r*.8,.6),row(-1,r*1.6,r*2.2,.15)]
    return grid(G)
def ribbon(p,n_,w,lift=.25):
    """a dark line lying on a surface: path p, surface normals n_"""
    p=np.asarray(p,float); n_=unit(np.broadcast_to(np.asarray(n_,float),p.shape)); s=unit(np.cross(unit(np.gradient(p,axis=0)),n_)); V,F=grid(np.stack([p-s*w/2+n_*lift,p+s*w/2+n_*lift],1)); return V,F,np.repeat(n_,2,0)
def slab(c,s,R):
    """plain thin plate, for blades deep inside a vent"""
    a=np.array([(x,y,z) for x in (-.5,.5) for y in (-.5,.5) for z in (-.5,.5)])*s; F=np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]); return a@R.T+np.asarray(c,float),F
def smooth(P,n): return curve(P,n)
def out2d(P): t=unit(np.gradient(np.asarray(P,float),axis=0)); return np.stack([-t[:,1],t[:,0],0*t[:,0]],1)
# ------------------------------------------------------------------ measured lines
TJ=(563,-1188,785)                                                                      # where hump, collar and outer band meet
HB=[(469,-1386,788),(473,-1346,800.5),(479,-1322,806.5),(485,-1298,807),(497,-1278,799),(516,-1258,791),(540,-1222,786.5),TJ]      # hump / band, driver's side
HC=[TJ,(562,-1140,784),(564,-1085,783),(570,-1010,776),(577,-944,764),(580,-922,757)]                        # hump / collar
CB=[TJ,(604,-1147,785.5),(637,-1095,783.5),(655,-1040,780),(665,-985,774),(669,-955,758),(668.5,-935,738),(666,-918,717),(662,-905,698),(656,-895,684)]   # collar / band
HP=[(228,-1426,799),(205,-1390,801),(196,-1375,798),(182,-1355,794),(167,-1322,787),(152,-1293,783.5)]                                              # hump / band, passenger's side
SC=[(152,-1293,783.5),(133,-1245,785),(131,-1190,784.5),(133,-1140,783),(136,-1082,779),(139,-1000,765),(140,-930,740)]      # hump / centre pad
PB=[(152,-1293),(100,-1286),(0,-1290),(-110,-1291),(-223,-1290),(-350,-1284),(-465,-1262),(-560,-1185),(-621,-1089),(-648,-1012),(-661,-960),(-667,-941),(-670.5,-928)]    # pad / band
BACK=PchipInterpolator([-38,-14,-4,8,20,36,60,90],[797,803.5,805,808,812,816.5,821,827])            # how the hump climbs from the windscreen
under=lambda x,y,z:smin(z,zb(x)-6.5+.68*(y-yb(x)),4.)                                       # stay below the windscreen and its black border
def H(x,y):
    """top of the driver's side: a flat raised plateau with crisp shoulders that carries the head-up display"""
    zc=np.interp(y,[-1290,-1190,-1080,-925],[820.5,817,814,811.5]); t=y-yb(x); q=under(x,y,BACK(np.clip(t,-38,90))+zb(x)-810.5); zc=smin(zc,q,5.); f=S((y+1330)/120)*S((-1060-y)/60); zc=zc-6.5*f*S((x-300)/170)-.0012*(x-360)**2*.35
    xD=np.interp(y,[-1400,-1340,-1290,-1190,-1136,-1045,-925],[466,476,485,484,481,488,496]); s=np.array(HB+HC[1:]); xT=np.interp(y,s[:,1],s[:,0]); zT=np.interp(y,s[:,1],s[:,2]); w=np.maximum(xT-xD,1.); t=(x-xD)/w; sm=lambda t,k:.5*(t+np.sqrt(t*t+k*k)); u=np.clip(sm(t,np.minimum(9/w,.35)),0,1.6); g=np.where(u<1,1-np.clip(1-u,0,1)**1.7,1); zc=zc-(zc-zT)*g
    xP=np.interp(y,[-1400,-1320,-1200,-1120,-1050,-990,-925],[214,222,230,237,250,262,282]); s=np.array(HP+SC[1:]); xT=np.interp(y,s[:,1],s[:,0]); zT=np.interp(y,s[:,1],s[:,2]); w=np.maximum(xP-xT,1.); t=(xP-x)/w; u=np.clip(sm(t,np.minimum(14/w,.35)),0,1.6); g=np.where(u<1,1-np.clip(1-u,0,1)**1.8,1); return zc-(zc-zT)*g*(x<360)
fH=lambda q:np.c_[q,H(q[:,0],q[:,1])]
xy=lambda L:np.asarray(L,float)[:,:2]
def dedupe(P,e=.6): P=np.asarray(P,float); k=[0]+[i for i in range(1,len(P)) if np.linalg.norm(P[i]-P[i-1])>e]; P=P[k]; return P[:-1] if np.linalg.norm(P[0]-P[-1])<e else P
fdisp=lambda z:-901.5-(z-744.5)*.1157                                                     # front of the glass
def parts():
    O=[]
    def add(m,V,F,N=None,uv='box',deg=50,n='cabin',face=False):
        if (m=='gap' or face) and N is None: V,F=np.asarray(V,float),np.asarray(F); c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=np.where((c*(np.array([0,-250,800.])-V[F].mean(1))).sum(1,keepdims=True)<0,F[:,::-1],F)      # backing skins look at the people inside
        O.append((n,m,V,F,N,uv,deg))
    def P_(m,*a,uv='box',**k): V,F,N=panel(*a,**k); add(m,V,F,N,uv)
    top(add,P_); passenger(add,P_,O); display(add,P_); vents(add,P_); shelf(add,P_); controls(add,P_); lower(add,P_); return O
# ================================================================== top of the dash
def top(add,P_):
    # the driver's half, in two pieces: outer skin and the frame round the head-up display
    hb,hc,sc,hp=xy(smooth(HB,30)),xy(smooth(HC,24)),xy(smooth(SC,24)),xy(smooth(HP,14)); edge=dedupe(np.r_[hb,hc,sc[::-1],hp[::-1],[(x,yb(x)-37) for x in (240,270,330,390,440,470)]])
    fr=rnd([(475,-1300),(476,-1118),(243,-1118),(233,-1345),(474,-1330)],[6,26,24,6,6],8); op=rnd([(463,-1273),(457.5,-1184),(255.5,-1207),(260,-1319)],[5,15,6,5],6)
    P_('d_top',fH,edge,h=17.,r=1.6,g=.5,holes=[fr],bh=9.); P_('d_top',fH,fr,h=15.,r=.9,g=.35,holes=[op],bh=8.)
    L=loop(op,8.); c=np.array([360.,-1247.]); z=H(L[:,0],L[:,1]); W_=[np.c_[L,z-.8],np.c_[c+(L-c)*.985,z-3.5],np.c_[c+(L-c)*.955,z-24],np.c_[c+(L-c)*[.90,.86],np.full(len(L),754.)]]; V,F=grid(W_,True); add('d_well',V,F,None,'box',60); B=W_[-1]; V=np.r_[[[c[0],c[1],754.]],B]; n=len(B); add('gloss',V,np.array([(0,1+i,1+(i+1)%n) for i in range(n)]),None,None)
    # keeps the corner where hump, band and centre pad meet shut
    q=np.array([[(x,y) for x in np.linspace(120,190,6)] for y in np.linspace(-1330,-1250,6)]); z=np.where(q[...,0]>150,np.minimum(H(q[...,0],q[...,1]),786),784.5)-3.2; V,F=grid(np.dstack([q,z])); add('d_hard',V,F)
    # smooth collar round the display's driver end
    A=np.array(HC+CB[1:]+[(612,-1040,781),(612,-985,774),(618,-945,756),(628,-915,730),(640,-898,700),(612,-900,712),(640,-960,763),(645,-1000,773.5),(600,-930,747),(585,-1085,783),(610,-1090,784)],float); A,k=np.unique(A,axis=0,return_index=True); R=RBFInterpolator(A[:,:2]/100,A[:,2],smoothing=.002,kernel='thin_plate_spline'); fC=lambda q:np.c_[q,R(q/100)]
    cb=xy(smooth(CB,40)); edge=dedupe(np.r_[hc,[(602,-927),(642,-927),(650,-912)],cb[::-1]]); P_('d_soft',fC,edge,h=13.,r=1.8,g=.5,bh=7.)
    # outer band: rises to the windscreen, wraps round the door end and stops level with the display's lower edge
    K=[[(464,-1345,797),(463,-1354,796.5),(462,-1363,795.5),(461,-1374,793),(460,-1383,790),(459,-1398,783)],
       [(473,-1346,800),(476,-1351,800),(479,-1356,800),(484,-1361,799),(488,-1365,797),(492,-1374,789)],
       [(479,-1322,806.5),(484,-1329,806),(491,-1337,805),(498,-1343,803.5),(503,-1348,801.5),(510,-1368,792)],
       [(485,-1298,807),(490,-1308,805.5),(500,-1324,804.5),(508,-1336,803.5),(514,-1343,802),(522,-1364,793)],
       [(516,-1258,791),(520,-1278,792),(526,-1308,799),(530,-1326,803),(533,-1334,802),(540,-1358,791)],
       [(541,-1221,786.5),(547,-1244,789),(556,-1282,798),(562,-1305,802.5),(566,-1314,802),(575,-1345,789)],
       [(563,-1188,785),(570,-1214,788),(582,-1262,797),(590,-1288,802),(595,-1298,802),(608,-1332,787)],
       [(604,-1147,785.5),(616,-1168,789),(640,-1206,797),(655,-1232,801),(661,-1241,800.5),(685,-1278,784)],
       [(637,-1095,783.5),(652,-1105,788),(678,-1124,796),(698,-1143,799),(706,-1150,798),(734,-1186,780)],
       [(655,-1040,780),(670,-1040,786),(694,-1042,795),(714,-1046,797),(722,-1050,795),(738,-1068,782)],
       [(665,-985,774),(680,-980,782),(701,-975,792),(720,-974,793),(729,-977,790),(738,-986,781)],
       [(669,-955,758),(684,-947,768),(702,-938,777),(719,-938,780),(729,-944,777),(738,-956,768)],
       [(668.5,-935,738),(681,-924,744),(694,-917,750),(709,-918,752),(719,-924,750),(729,-936,744)],
       [(666,-918,717),(676,-909,720),(687,-904,723),(700,-906,724),(710,-913,722),(720,-926,718)],
       [(661.5,-905,697),(671,-898,697.5),(682,-894.5,698),(695,-898,698),(704,-906,698),(713,-920,697)]]
    add('d_band',*sheet(below(snap(rails(tuck(K),[0,1.2,18,16,12,8,0],70,4),np.r_[smooth(HB,90),smooth(CB,90)])),(None,1.4,None,None),g=.4,deep=6.,way=-1))
# ================================================================== passenger's side
def passenger(add,P_,O):
    # upper pad and centre: one skin, creased at the stitched seam
    xs=np.array([160,60,-60,-160,-300,-460,-620,-760.]); SEC=[]
    for x in xs:
        e=S((-560-x)/140); y0=-984.-1.*S((-x)/300); z0=np.interp(x,[-680,-396,-132],[755,757.6,757]); SEC.append([(-1430,786.5-e*3),(-1290,783.4-e*3),(-1180,782-e*3),(-1110,778.4-e*2.5),(-1045,769.6-e*1.5),(y0,z0),(y0+34,z0-9.5),(-926-e*4,z0-22),(-911.5-e*5,z0-33),(-909.5-e*6,718),(-917-e*6,708),(-934-e*8,702.5),(-960-e*8,701)])
    SEC=np.array(SEC); tt=np.linspace(0,1,150); D=[]
    for q in SEC: d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; c=CubicSpline(d,q)(np.linspace(0,d[-1],1200)); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; k=np.interp(d[5],np.linspace(0,d[-1],1200),a); v=np.linspace(-430,150,581); D.append(np.stack([np.interp(v,a-k,c[:,0]),np.interp(v,a-k,c[:,1])],1))
    o=np.argsort(xs); G=RegularGridInterpolator((xs[o],np.linspace(-430,150,581)),np.array(D)[o],bounds_error=False,fill_value=None)
    lobe=Polygon(rnd([(-60,30),(-154,30),(-181,42),(-198,64),(-206,92),(-206,170),(-60,170)],[0,26,36,40,40,0,0],6))      # beside the display the bulge is cut flat; outline on the skin
    from shapely import points,distance
    def fP(q):
        u,v=q[:,0],q[:,1]; yz=G(np.c_[u,v]); y,z=yz[:,0],yz[:,1]-1.5*np.exp(-(v/2.2)**2); m=(u>-240)&(v>0)
        if m.any(): pt=points(u[m],v[m]); d=np.where(contains_xy(lobe,u[m],v[m]),1,-1)*distance(pt,lobe.exterior); y,z=y.copy(),z.copy(); w=S((d+6)/15); t=np.clip((v[m]-28)/64,0,1); A,B=G(np.c_[u[m],np.full(m.sum(),28.)]),G(np.c_[u[m],np.full(m.sum(),92.)]); C=A+(B-A)*t[:,None]; w=w*(v[m]>28)*(v[m]<92); y[m]+=(C[:,0]-y[m])*w; z[m]+=(C[:,1]-z[m])*w
        return np.c_[u,y,z]
    vs=np.linspace(-430,150,581); vof=lambda x,y:np.interp(y,np.maximum.accumulate(G(np.c_[np.full(504,x),vs[:504]])[:,0])+np.arange(504)*1e-6,vs[:504])          # y -> v while the skin still runs rearward
    b=np.array([(x,vof(x,y)) for x,y in smooth(PB,60)]); b=b[b[:,1]<62]; low=vs[np.argmin(np.abs(G(np.c_[np.full(581,-300.),vs])-[-932,702.3]).sum(1)+(vs<60)*99)]
    end=[(-671.5,71),(-671,80),(-667,89),(-660,97),(-650,low-1.5),(-638,low)]; sc=np.array([(x,vof(x,y)) for x,y,_ in smooth(SC,14)]); edge=dedupe(np.r_[b,end,[(-300,low),(-120,low)],[(-120,40),(138,40)],sc[::-1][1:]])
    gr=rnd([(86,-1033),(104,-1062),(103,-1098),(82,-1135),(40,-1158),(-20,-1163),(-68,-1149),(-101,-1115),(-114,-1072),(-108,-1047),(-92,-1032)],[8,30,40,50,60,60,50,50,30,16,8],8); gr=np.array([(x,vof(x,y)) for x,y in gr])
    P_('d_soft',fP,edge,h=18.5,r=2.2,g=.6,deep=6.,holes=[gr],bh=8.5,fine=([(-140,20),(-218,20),(-218,125),(-140,125)],6.5))
    O.append(('cabin','stitch',np.array([fP(np.array([[x,1.2]]))[0]+[0,.6,.7] for x in np.linspace(-640,-120,40)]),None,None,'stitch',(0,.35,1)))
    grille(add,P_,fP,gr,vof)
    # outer band and lower pad: one shell wrapping round the pad and the slot vent
    I=lambda x:G(np.array([[x,vof(x,float(np.interp(-x,[-152,-100,0,110,223,350,465],[-1293,-1286,-1290,-1291,-1290,-1284,-1262])))]]))[0]
    a=np.array([(152,-1293,783.5),(158,-1305,785),(171,-1331,788.5),(184,-1358,794.5),(196,-1376,798.5),(205,-1391,801),(222,-1420,791)]); K=[a+[15,-5,-6],a+[5,-2,-2.6]]
    for x in (139,118,60,0,-110,-223,-350,-465): y,z=I(min(x,152)); w=yb(x)+24; h=804.-4*(x/465)**2; K.append([(x,y,z),(x,y-12,z+1.),(x,y+(w-y)*.42,z+(h-z)*.50),(x,y+(w-y)*.72,h-1.5),*([(x,w+17,h+2.),(x,w+9,h+1.),(x,w-6,h-9)] if x>-120 else [(x,w+10,h+1.5),(x,w-32,h-.3),(x,w-54,h-7)])])
    K+=[[(-560,-1185,781),(-566,-1200,783),(-582,-1244,792),(-592,-1276,799.5),(-596,-1292,801),(-600,-1304,800),(-614,-1340,786)],
        [(-621,-1089,776.5),(-632,-1098,779),(-658,-1126,790),(-680,-1152,797.5),(-690,-1164,798.5),(-698,-1172,797),(-726,-1212,780)],
        [(-648,-1012,765),(-661,-1012,770),(-688,-1016,784),(-710,-1024,791.5),(-718,-1030,792),(-726,-1036,789.5),(-741,-1054,779)],
        [(-661,-960,752),(-674,-956,757),(-696,-950,773.5),(-711,-949,783.5),(-720,-951,784),(-729,-955,781),(-739,-965,773)],
        [(-668,-938,735),(-679,-932,739),(-692,-926,746.5),(-703,-924,752.5),(-712,-926,754),(-720,-931,752),(-729,-943,746)],
        [(-673,-935,715),(-682,-924,715.5),(-691,-914,718),(-699,-910,721),(-708,-911,722),(-716,-916,721),(-725,-928,716)],
        [(-687,-948,703),(-687.5,-927,703),(-690.5,-908,700),(-697.5,-901,697),(-706,-902,695),(-714,-908,694),(-722,-921,691)],
        [(-681,-937,683),(-683.5,-915,680),(-688,-899,675),(-694,-892,672),(-701,-892.5,669),(-709,-899,666),(-717,-912,661)],
        [(-671.5,-930,667.5),(-675,-908,660),(-681,-891,651),(-687,-884,644),(-694,-884,638),(-701,-890,632),(-708,-903,625)],
        [(-655,-926,659.4),(-659,-904,651.5),(-664,-884,640),(-669,-875.5,629.5),(-674,-876,621),(-679,-881,613.5),(-683,-893,607)],
        [(-630,-925,656.6),(-634,-903,650),(-640,-881,638),(-645,-873,625),(-649,-873,618),(-653,-878,611),(-655,-894,606)],
        [(-560,-923,656),(-560,-900,651),(-560,-877,639),(-560,-868.5,624),(-560,-870,615.5),(-560,-877,609),(-560,-892,607)],
        [(-400,-918,655.5),(-400,-896,651),(-400,-874,639),(-400,-866,624),(-400,-868,615),(-400,-875,608.5),(-400,-890,607)],
        [(-280,-913,656),(-280,-892,651),(-280,-871,639),(-280,-864,624),(-280,-866,614.5),(-280,-873,608),(-280,-888,606.5)],
        [(-188,-908,656.5),(-188,-889,651),(-187,-869,639),(-186,-862,624),(-186,-864,614),(-186,-871,607.5),(-186,-886,606)]]
    add('d_band',*sheet(below(snap(rails(tuck(K),[0,1.2,10,26,16,8,6,0],132,3),fP(np.r_[b,end[:3]])[1::2])),(None,2.,None,None),g=.5,deep=6.))
    # defroster outlet: a plain strip between the band's ridge and the windscreen, driver's half
    hx=lambda y:np.interp(y,[-1500,-1426,-1390,-1375,-1355,-1322],[262,228,205,196,182,167]); G_=[]
    for i,x in enumerate(np.r_[230,226,np.linspace(192,-128,28)]):
        w=np.interp(x,[-128,-96,120,185],[1.,15,15,3]); u=S((x-40)/145); y0=yb(min(x,190))+20-24*u; q=np.array([(x,y0+w,798),(x,y0+w*.8,801.5),(x,y0,803),(x,y0-14,801),(x,y0-26,795),(x,y0-44,784)])
        if i<2: q[:,0]=hx(q[:,1])+[4,-2.5][i]; q[:,2]-=[9,3.5][i]
        G_.append(q)
    V,F=grid(below(np.array(G_))); add('d_dark',V,F,None,None,70)
    slotvent(add,P_)
def grille(add,P_,fP,gr,vof):
    """perforated plate, its holes smaller toward the rim, and the light sensor's dome"""
    from shapely.geometry.polygon import orient
    f=lambda q:fP(q)+[0,0,1.]; A=Polygon(gr).buffer(-.8); core=A.buffer(-4.5); inn=A.buffer(-6.); P_('d_plate',f,np.asarray(A.exterior.coords)[:-1],h=30.,r=1.8,g=.1,deep=5.,holes=[np.asarray(core.buffer(.05).exterior.coords)[:-1]],bh=13.,rh=.05)
    a,b=np.array([6.8,-.6]),np.array([-.6,6.5]); v0=vof(0,-1110); V,F=[],[]; o=0; q=np.array([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)])@np.array([a,b])
    for i in range(-20,21):
        for j in range(-14,20):
            c=a*i+b*j+[0,v0]; cell=Polygon(c+q*1.0005)
            if not core.intersects(cell): continue
            d=inn.exterior.distance(Point(c)) if inn.contains(Point(c)) else 0
            if d>2. and np.hypot(c[0]+2.5,c[1]-vof(0,-1116))>15.5: hq=q*(.42+.22*S(d/22)); p=f(np.r_[c+q,c+hq]); V.append(np.r_[p,p[4:]-[0,0,2.4]]); F.append(np.array([(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)]+[(4+k,4+(k+1)%4,8+(k+1)%4,8+k) for k in range(4)])+o); o+=12
            else:
                w=core.buffer(.2).intersection(cell)
                if w.is_empty or w.geom_type!='Polygon': continue
                u=np.asarray(orient(w).exterior.coords)[:-1]; m=len(u); V.append(f(u)); F.append(np.array([(0,k,k+1,k+1) for k in range(1,m-1)])+o); o+=m
    F=np.concatenate(F); F=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; F=F[F[:,1]!=F[:,2]]; V=np.concatenate(V); add('d_plate',V,F,None,'box',30)
    L=loop(np.asarray(core.exterior.coords)[:-1],16.); c=L.mean(0); V=f(np.r_[[c],L])-[0,0,2.9]; n=len(L); add('gap',V,np.array([(0,1+i,1+(i+1)%n) for i in range(n)]),None,None)
    c=np.array([-2.5,-1116,780.4]); pr=[(12.7,-2),(12.7,.5),(12.2,1.5),(11,2.7),(9.2,3.9),(6.8,5.),(3.8,5.8),(.01,6.1)]; V,F=grid([[c+[r*np.cos(t),r*np.sin(t),z-.09*r*np.sin(t)*-1] for t in np.linspace(0,2*np.pi,28,endpoint=False)] for r,z in pr],True); add('d_dome',V,F,None,None,70)
    V,F=grid([[c+[r*np.cos(t),r*np.sin(t),.7+.09*r*np.sin(t)] for t in np.linspace(0,2*np.pi,28,endpoint=False)] for r in (12.6,13.8)],True); add('gap',V,F,None,None)
def yslot(x,z):
    """front of the slot vent: leans forward toward the top"""
    x=np.asarray(x,float); a=np.interp(-x,[186,412,700],[-931,-932,-948]); b=np.interp(-x,[189,400,671],[-921,-926,-933]); c=np.interp(-x,[190,399,659],[-906,-918,-925]); return np.where(z>679,b+(a-b)*(z-679)/21.,c+(b-c)*(z-657)/22.)
def slotvent(add,P_):
    X=np.linspace(-191,-512,9); n=np.array([0,.86,.5]); path=lambda x,z,d=0:np.c_[x,yslot(x,z)+d,np.full(len(x),z)]
    for z in (697.2,692.6,688,683.4,674.4,669.6,664.8,660): add('d_fin',*fin(path(X,z,-1.4),(0,1,.12),3.2,9,.9,(0,1)),None,None,60)
    G=[[(x,yslot(x,z)-9,z) for z in (654,679,703)] for x in (-187,-300,-499)]; V,F=grid(G); add('gap',V,F,None,None)
    e=[np.array([(x,float(yslot(x,z))-1.3-q,z) for x,q in ((-187.4,8),(-187.6,1.5),(-188.6,.2),(-190.5,0),(-194.6,0),(-195.4,.6),(-195.6,8))]) for z in np.linspace(656.5,700.5,6)]; add('d_fin',*grid(e),None,None,50)
    x=np.linspace(-190,-669,26); add('glow_blue',*tube(path(x,678.4,-.2),1.75,8,1.,(0,0,1)),None,None,70); add('d_fin',*tube(path(x,678.4,-2.6),2.9,8,1.,(0,0,1)),None,None,70)
    # satin frame: two rails that run round the door end, with a dark groove between them
    onS=lambda q,d:np.c_[q[:,0],yslot(q[:,0],q[:,1])+d,q[:,1]]
    fo=rnd([(-189,701.4),(-691,700.2),(-681.5,684.5),(-672,662),(-640,657.6),(-560,655.8),(-189,655.8)],[0,5,60,15,60,0,0],7,False); fi=rnd([(-505,696.8),(-681.5,696.2),(-677.5,684),(-668.5,665.8),(-640,661.2),(-560,659.4),(-505,659.4)],[0,4,60,13,60,0,0],7,False)
    ev=lambda q,h:np.asarray(LineString(q).segmentize(h).coords); fo,fi=ev(fo,36),ev(fi,36)
    add('d_line',*tube(onS(fo,-.6),.95,6),None,None,70); add('d_line',*tube(onS(fi,-2.),.6,6),None,None,70); add('d_dark',*grid([onS(fo,-1.4),onS(fo+out2d(fo)[:,:2]*4.2,-3.2)]),None,None,60)
    # the outlet at the door end: box, upright vanes, satin end panel, sliding tab
    for a,b in (((-514,-8),(-514,-75)),((-514,-75),(-690,-75)),((-690,-75),(-690,-8))): V,F=grid([[(x,float(yslot(x,z))+d,z) for z in (655,679,703)] for x,d in (a,b)]); add('gap',V,F,None,None)
    for z in (655.2,702.6): V,F=grid([[(x,float(yslot(x,z))+d,z) for d in (-3,-75)] for x in (-514,-600,-690)]); add('gap',V,F,None,None)
    for x in np.linspace(-526,-640,8): y=float(yslot(x,680)); add('d_vane',*slab((x,y-28,679),(1.6,34,42),rot(rz=14)),None,None,20)
    cap=rnd([(-657.5,695),(-655,681.5),(-651.5,671.5),(-648,663),(-660,665),(-669,671.5),(-676,683.5),(-680.5,695)],[1,60,60,1.5,20,12,60,4],6); P_('d_cap',lambda q:onS(q,-4.),cap,h=9,r=1.2,g=.1,deep=12,bh=6,uv=None)
    tab(add,(-619,float(yslot(-619,675))+15,675.4),rz=2.)
def tab(add,c,rz=0.,w=42.):
    """sliding vent tab: slim ribbed body, satin ring round the slot in its face"""
    R=rot(rz=rz); f=lambda X:smax(rbox(loc(X,c,R),(w,26,13.4),5.6),-rbox(loc(X,np.array(c)+R@[0,14.5,0],R),(w-8.6,7,5.4),2.4),.9); V,F,N=mesh(f,np.array(c)-[w/2+4,17,9],np.array(c)+[w/2+4,17,9],1.5,.045); add('d_tab',V,F,N)
    L=rrect(w-7.4,6.8,3.4,5); L=np.c_[L[:,0],np.full(len(L),12.9),L[:,1]]@R.T+c; add('d_line',*closed(L,.75))
    add('d_hard',*boxm(np.array(c)+R@[0,-14,0],(13,10,9),2.,R),None)
def closed(L,r,n=6):
    """thin round wire along a closed outline"""
    L=np.asarray(L,float); t=unit(np.roll(L,-1,0)-np.roll(L,1,0)); m=np.cross(t.mean(0)*0+unit(np.cross(L[0]-L.mean(0),L[len(L)//4]-L.mean(0))),t); m=unit(m); b=np.cross(t,m); a=np.linspace(0,2*np.pi,n,endpoint=False); W_=L[:,None]+r*(m[:,None]*np.cos(a)[None,:,None]+b[:,None]*np.sin(a)[None,:,None]); N=unit((W_-L[:,None])); V,F=grid(np.r_[W_,W_[:1]],True); N=np.r_[N,N[:1]].reshape(-1,3); return V,facing(V,F,N),N,None
# ================================================================== display
C0=np.array([248.,-901.5,744.5]); RD=rot(rx=6.6)
onD=lambda u,v,d:np.c_[u-C0[0],np.broadcast_to(d,np.shape(u)),v-C0[2]]@RD.T+C0          # x, height and distance in front of the glass -> space
def display(add,P_):
    # casing: deep rounded shell with a slim metal line round its front edge
    out=rrect(819,138,22,9); 
    def ringed(d,off): q=np.asarray(Polygon(out).buffer(off,quad_segs=12).exterior.coords)[:-1]; return q,d
    from shapely import get_exterior_ring
    base=loop(out,60,.05); n=len(base); t=unit(np.roll(base,-1,0)-np.roll(base,1,0)); nr=np.stack([t[:,1],-t[:,0]],1); nr=nr if (nr*base).sum()>0 else -nr
    prof=[(-1.9,.2),(-.9,.4),(-.3,.1),(0,-.9),(0,-14),(-.8,-17.5),(-3.2,-21),(-8,-24),(-30,-26)]; G=[onD(C0[0]+base[:,0]+nr[:,0]*o,C0[2]+base[:,1]+nr[:,1]*o,d) for o,d in prof]; V,F=grid(np.array(G),True); add('d_case',V,F,None,'box',50); add('gap',np.r_[onD(np.array([C0[0]]),np.array([C0[2]]),-26),G[-1]],np.array([(0,1+i,1+(i+1)%n) for i in range(n)]),None,None)
    q=base+nr*-1.35; k=q[:,1]<200; add('d_edge',*closed(onD(C0[0]+q[:,0],C0[2]+q[:,1],.4),.42,5))
    f=lambda d:(lambda q:onD(q[:,0],q[:,1],d)); hw,hh=407.6,67.1; x0,x1,z0,z1=C0[0]-hw,C0[0]+hw,C0[2]-hh,C0[2]+hh
    P_('d_glass',f(0.),rnd([(x0,z0),(x0,z1),(525.4,z1),(529.4,z0)],[20,20,.8,.8],9),h=400.,r=.7,g=.25,deep=5.,bh=300.,uv=None)
    cl=rnd([(x1,z0),(x1,z1),(526.6,z1),(530.6,z0)],[20,20,1.2,1.2],9); cx=(x1+528)/2
    def fc(q): d=np.minimum(np.minimum(x1-q[:,0],q[:,0]-527),np.minimum(z1-q[:,1],q[:,1]-z0)); return onD(q[:,0],q[:,1],-.6+1.6*S(d/26))
    P_('d_cloth',fc,cl,h=16.,r=1.6,g=.5,deep=5.,bh=9.)
    def quad(m,x0,x1,z0,z1,off): V=onD(np.array([x0,x1,x1,x0],float),np.array([z0,z0,z1,z1],float),off); add(m,V,np.array([[0,2,1],[0,3,2]]),None,np.array([[1,1],[0,1],[0,0],[1,0]],float))
    quad('scr_nav',-130,162.5,691,801,.3); quad('scr_gauge',229,527,688,803,.3)
    # the housing below it
    V,F=grid([[(x,y,z) for y,z in ((-915,683),(-900,680),(-899,675.5),(-906,673),(-960,672))] for x in np.linspace(-138,634,9)]); add('d_hard',V,F,None,'box',40)
# ================================================================== vents under the display
def vents(add,P_):
    for x0,x1 in ((-152,650),):
        V,F=grid([[(x,-958,z) for x in (x0,x1)] for z in (628,676)]); add('gap',V,F,None,None); V,F=grid([[(x,y,629.5) for x in (x0,x1)] for y in (-958,-886)]); add('gap',V,F,None,None)
    for a,b in ((-146,37),(1e9,0),(41,173),(507,646)):
        if a>1e8: continue
        lo=lambda x:631.+max(0,(-116-x)*.62)**1.2*.35+max(0,(x-616)*.62)**1.2*.35
        for x in np.arange(a+9,b-3,15.4): z0=lo(x); add('d_vane',*slab((x,-930,(z0+673)/2),(1.9,34,673-z0),rot(rz=5)),None,None,20)
    for a,b in ((-149.5,-3.5),(40.5,175),(505,646.5)): x=np.linspace(a,b,9); add('d_dark',*fin(np.c_[x,np.full(9,-889.),np.full(9,654.6)],(0,1,0),2.5,22,1.1,(0,0)),None,None,60); add('d_line',*tube(np.c_[x[[0,-1]],[-888.6]*2,[654.6]*2],.62,6),None,None,70)
    for x in (109.,-66.): tab(add,(x,-880.5,657.6),0.)
    tab(add,(585.,-878.,657.6),0.)
    # dense ribs toward the column
    for a,b,e in ((177,264,1),(505,490,0)):
        p=smooth([(176,-892,0),(196,-889.5,0),(230,-890,0),(256,-893,0),(268,-899,0)],12) if e else smooth([(507,-892,0),(492,-888,0),(470,-887,0),(452,-890,0),(446,-896,0)],10)
        for z in np.linspace(641.6,671.4,6): add('d_fin',*fin(p+[0,0,z],-out2d(p) if out2d(p)[4,1]<0 else out2d(p),3.7,14,1.5,(1,1)),None,None,60)
        V,F=grid([[q+[0,-9,z] for q in p] for z in (636,676)]); add('gap',V,F,None,None)
    V,F=grid([[(x,y,z) for x in (262,300,380,440,456)] for y,z in ((-905,676),(-900,664),(-902,640),(-912,626),(-945,618))]); add('d_hard',V,F,None,'box',50)
    # hazard switch: dark block with the red triangle standing out of it
    f=lambda q:np.c_[q[:,0],-893.5-(q[:,1]-653)*.10,q[:,1]]; P_('d_gloss',f,rnd([(39.2,637),(39.2,672),(-3.,672),(-3.,637)],3,5),h=60.,r=1.5,g=.1,deep=26.,bh=30.,uv=None)
    tri=np.array([(16.6,667.2),(30.6,641.9),(2.6,641.9)]); g=lambda q:f(q)+[0,1.5,0]; P_('d_red',g,rnd(tri,3.4,5),h=40.,r=1.,g=0.,deep=4.,bh=20.,uv=None)
    c=tri.mean(0); q=np.array([(c[0]-16,c[1]-12),(c[0]+16,c[1]-12),(c[0]+16,c[1]+20),(c[0]-16,c[1]+20)]); add('dec_haz',g(q)+[0,.12,0],np.array([[0,2,1],[0,3,2]]),None,np.array([[1,1],[0,1],[0,0],[1,0]],float))
# ================================================================== the soft shelf, its raised ends and the metal shell under it
fyc=lambda z:-808+(607.5-z)*.168; fyd=lambda z:-842.5+(607.5-z)*.168                    # fronts of the centre panel and of the driver's switch panel
NC=[(166,-811),(184,-824),(203,-846),(224,-864),(246,-872),(265,-873.5)]; ND=[(555,-845),(542,-858),(525,-869),(508,-873),(490,-874)]      # plan of both necks, toward the column
def lip(K):
    """sharpen the rear edge of the shelf sections: one more steering point either side of it"""
    K=np.asarray(K,float); a,b,c=K[:,0],K[:,1],K[:,2]; return np.stack([a,b+(a-b)*.22,b,b+(c-b)*.22,*K[:,2:].swapaxes(0,1)],1)
# edge of the soft cushion and, outside it, the ridge of the metal shell, each solved from four or five photographs
PP=[(-181.2,-926,702.4),(-181.8,-918.2,700.6),(-181.8,-907.6,698.6),(-181.5,-897.8,695.2),(-181,-888.6,690.5),(-180.2,-879.9,684.9),(-179.2,-871.7,678.5),(-178,-863.8,671.7),(-176.4,-856.2,664.6),(-174.7,-848.9,657.4),(-172.9,-841.8,650),(-171.1,-835.1,642.2),(-169.3,-828.7,634.1),(-167.6,-822.9,625.6),(-165.7,-817.9,616.7),(-163.5,-813.7,607.4),(-161,-810.6,597.7)]
RP=[(-183.4,-926,703),(-184.1,-909.3,699.6),(-184.1,-897.4,693.5),(-183.4,-886.4,686.4),(-181.9,-876,678.5),(-180,-866.2,669.9),(-177.8,-856.6,661.1),(-175.6,-847.2,652),(-173.2,-838.2,642.6),(-170.7,-829.8,632.8),(-168,-822.4,622.3),(-165.2,-816.2,611.1),(-162.2,-811.7,598.8)]
PD=[(678.4,-896,694),(677.4,-890.7,683.9),(676.3,-886.2,675.6),(674.9,-881.4,667.4),(673.4,-876.6,659.4),(671.7,-871.6,651.4),(669.9,-866.7,643.3),(668.1,-861.9,635.3),(666.1,-857.2,627.2),(663.9,-852.7,619.1),(661.4,-848.3,611),(658.5,-844.3,602.8),(656,-841.5,595)]
RD_=[(684.4,-907.5,699),(683.6,-905.8,696.8),(681.3,-899.2,686.9),(679.1,-892.6,677),(677.1,-886,667.1),(675,-879.4,657.2),(672.8,-872.7,647.4),(670.5,-866.1,637.5),(668,-859.6,627.6),(665.3,-853.4,617.7),(662.4,-847.6,607.5),(659.4,-842.4,596.9),(656.4,-838.1,586)]
def atz(C,z): C=np.array(C,float)[::-1]; return PchipInterpolator(C[:,2],C)(z)
def rim(add,A,B,sd):
    """satin strip between cushion edge A and shell ridge B, with the dark joint along the cushion"""
    A,B=np.asarray(A,float),np.asarray(B,float); u=unit(B-A); t=unit(np.gradient(A,axis=0)); n=unit(np.cross(t,u)); n=n*np.where(n@[.6*sd,.6,.5]<0,-1,1)[:,None]; w=np.linalg.norm(B-A,axis=1)[:,None]
    for m,R in (('gap',[A-u*2.-n*2.6,A+u*np.minimum(1.4,w)-n*2.6]),('d_shell',[A+u*.35-n*2.8,A+u*.45-n*1.,A+u*np.minimum(1.3,w*.6)-n*.5,B-n*.1])): V,F=grid(np.stack(R,1)); N=np.repeat(n,len(R),0); add(m,V,facing(V,F,N),N if m=='gap' else None,None if m=='gap' else 'box',60)
def shelf(add,P_):
    # stations: points = tucked under the vents, rear edge, hollow, crown, nose, lower edge
    K=[[(-160,-917,699),(-153,-905,701.5),(-158,-911,703),(-168,-919,704),(-178.4,-922.5,704.6),(-181.2,-926,702.4)],
       [(-167,-918,687),(-160,-905,692),(-165,-899,696),(-172.5,-896,699.3),(-179.8,-896.2,699.4),(-181.7,-900.5,696.4)],
       [(-160,-912,671),(-153,-898,673),(-162,-881,682),(-171,-873.5,688),(-177.4,-875.3,688),(-180.2,-879.9,684.9)],
       [(-158.5,-905,663),(-151.5,-891,664),(-160,-868,666),(-167,-849.5,665.5),(-172.7,-847.8,663.5),(-175.3,-851.5,660)],
       [(-152,-908,646),(-145.5,-894,648),(-153,-865,643),(-160.5,-830.5,639),(-166.2,-825,636),(-168.9,-827.3,632)],
       [(-137,-908,632),(-132,-893,638),(-139.5,-864,632),(-150,-826,623),(-159.8,-814.4,617),(-164.1,-815,610.2)],
       [(-120,-908,628),(-117,-891.5,635),(-128,-860,629.3),(-142.5,-818.5,620),(-151.8,-811.8,614.9),(-153.6,-812.9,609.8)],
       [(-100,-908,625),(-98,-890.5,633),(-112,-857,627.5),(-127,-818,618.7),(-134,-810.7,613.9),(-135,-811.7,609.5)],
       [(-76,-908,624.3),(-80,-890.1,632.7),(-87,-856.2,626.8),(-95,-817.3,618.2),(-98,-810.4,613.5),(-98.5,-811.4,609.5)]]
    K+=[[(x,-908,624),(x,-890,632.5),(x,-856,626.5),(x,-817,618),(x,-810.3,613.4),(x,-811.3,609.5)] for x in (-60,20,110)]
    K+=[[(156,-908,625),(156,-890.5,632.7),(156,-858,627),(155,-819,618.5),(154,-810.8,613.4),(154,-811.6,609.6)],
        [(192,-908,627),(191,-891,634),(188,-868,630),(185,-835,623),(183,-825,616.5),(183,-825.4,610.4)],
        [(218,-910,629),(217,-892.5,635.5),(214,-881,633.5),(211,-862,628.5),(209,-852,621),(209,-852,611)],
        [(242,-912,630),(241,-895,637),(239,-888,636),(237,-876,632.5),(236,-869.5,624),(236,-870,613)],
        [(264,-914,631),(264,-898,638),(264,-891,637.5),(264,-879,634.5),(264,-872.5,626),(264,-874.5,614)]]
    K1=lip(K); add('d_soft',*sheet(rails(K1,None,90,13),(None,.8,None,1.),g=.25,deep=5.)); E1=atz(RP,np.interp(np.arange(26)/5,np.arange(6),[702.8,699.3,686.4,662.5,633.5,608.6])); A=rails(K1,None,0,13,at=np.linspace(0,5,26))[:,-1]; A=A[A[:,2]>622]; rim(add,A,atz(RP,np.clip(A[:,2]-1,598.8,702.8)),-1)
    K=[[(657.5,-915,689),(651.5,-901,691),(659.5,-895,693.4),(668,-893,694),(675,-893.6,692.6),(677.8,-896,690)],
       [(659,-911,680),(652,-896,681),(660,-885.5,682),(667.5,-881.8,682),(674,-883.6,681),(676.8,-888,679)],
       [(655.5,-908,662),(649,-893.5,663),(656,-879,661.5),(664.5,-868.6,660),(670.2,-869,658),(672.6,-873.9,655)],
       [(648,-906,647),(641.5,-891,649),(649,-873.5,644),(657.5,-856.5,637.5),(664,-854.6,634),(666.8,-858.8,630)],
       [(630.5,-904,632),(626,-888.5,638),(636,-870.5,632.5),(647,-851,625),(656.4,-846.8,620),(662.3,-850,614.4)],
       [(615,-903.5,629.5),(613,-887.5,636),(621,-869.5,630.8),(632,-849.8,623),(642,-843.8,619),(645.5,-845.4,614.2)],
       [(598,-903,626),(597,-886.5,634),(604,-869,629.5),(614,-849.3,621.8),(622,-842.8,618),(623.5,-844.2,614)],
       [(565,-903,626),(566,-886,634.5),(570,-869,630),(577,-849.5,622),(583,-842.8,617.2),(584,-844.2,613.4)],
       [(548,-904,628),(549,-887,636),(551,-873,632.5),(553,-854,625),(555,-846,618),(555,-846.8,612.6)],
       [(528,-906,630),(528,-889.5,637.5),(527,-881,635.5),(526,-870,630),(526,-863.5,622),(526,-866.5,612.8)],
       [(508,-907,631),(508,-891,639),(508,-883,638),(508,-870,634),(508,-863,626),(508,-869,613)],
       [(490,-907,632),(490,-892,640),(490,-884,639),(490,-870.5,635),(490,-863,627),(490,-869,613.5)]]
    K2=lip(K); add('d_soft',*sheet(rails(K2,None,76,13),(.8,.8,None,1.),g=.25,deep=5.,way=-1)); E2=atz(RD_,np.interp(np.arange(21)/5,np.arange(5),[697.5,681,656,632,610])); A=rails(K2,None,0,13,at=[0])[0][3:-1]; A2=rails(K2,None,0,13,at=np.linspace(0,4,21))[:,-1]; w=np.array([(645,-909,699),(651,-908,699.6),(660,-906,699.8),(669,-905,699.8),(675,-905.3,699.6),(680,-905.4,698.6),(683.2,-905.3,696.4)])
    B=np.c_[(q:=np.interp(np.linspace(0,1,len(A)),[0,1],[A[0,0]-1,682.6])),np.interp(q,w[:,0],w[:,1]),np.interp(q,w[:,0],w[:,2])]; rim(add,np.r_[A,A2[1:],[(657,-845,606),(654,-843,599)]],np.r_[B,atz(RD_,np.r_[A2[1:,2]-1,604,597])],1)
    # hard caps closing the necks toward the column
    for x0,sg,P in ((264.6,1,[(-912,608),(-912,639.5),(-892,640),(-877,636.5),(-870.5,627.5),(-873,611)]),(489.4,-1,[(-912,608),(-912,641.5),(-893,642),(-869,637.5),(-860.8,628),(-867,610.5)])):
        q=rnd(P,[2,2,6,8,7,3],5); c=q.mean(0); L=[(x0,1.0),(x0+sg*.5,1.02),(x0+sg*8,1.02),(x0+sg*9.6,.985),(x0+sg*10.2,.94),(x0+sg*10.2,.01)]; V,F=grid([np.c_[np.full(len(q),x),c+(q-c)*k] for x,k in L],True); add('d_case',V,F,None,'box',40)
    # bright line: down the horn, round the panel's corner and along its lower edge
    LC=np.r_[E1,[(-161.8,-811,597),(-156.8,-804,577.5),(-147.8,-801.5,563.8),(-135,-799.5,554.6),(-112,-798.7,549.6),(-60,-798.3,547),(40,-798.2,545.6),(172,-798.2,545.2)]]
    LD=np.r_[E2,[(657.1,-840.6,588.6),(649.2,-837.4,572),(635.2,-835.8,559.4),(612,-834.9,554.6),(585,-834.5,553.4),(554,-834.2,552.3)]]
    # shell: from that line to the pad beside it (passenger) or toward the door (driver)
    RC=[(-176,-944,703),(-190,-930,696),(-194,-915,680),(-194,-905,655),(-190.5,-888,637),(-186,-876,616),(-185,-876,598),(-184,-884,578),(-181,-889,558),(-174,-889,543),(-156,-884,532),(-110,-874,524.5),(0,-866,521),(172,-862,520)]
    RDr=[(690,-906.5,698),(688.5,-898.5,681),(685.5,-887.5,656),(682.7,-875,632),(682.7,-865.5,610),(679.7,-867.5,581),(676,-877,562),(664,-876,546),(632,-873,534),(590,-870,526),(552,-868,522)]
    nL=len(LC),len(LD); LC=np.r_[LC,[(184,-811,544),(202,-832,541),(222,-850,538.5),(244,-860,536.5),(266,-862,535)]]; RC+=[(184,-868,519),(202,-874,518),(222,-880,517),(244,-884,516),(266,-885,515.5)]
    LD=np.r_[LD,[(542,-846,550),(525,-858,547.5),(508,-862.5,545),(489,-864,543.5)]]; RDr+=[(542,-873,521),(525,-879,520),(508,-883,519),(489,-885,518)]
    for L,R,bl,m in ((LC,RC,-1,nL[0]),(LD,RDr,1,nL[1])):
        q=L[:m]; g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; add('d_line',*tube(PchipInterpolator(g,q)(np.linspace(0,g[-1],64)),1.05,6),None,None,70); K=[]; i=np.r_[np.arange(0,26 if bl<0 else 21,5),np.arange(26 if bl<0 else 21,len(L))]
        for a,b in zip(L[i],np.array(R,float)):
            flat=S((560-a[2])/14); side=np.array([bl*(1-flat),.30,-.95*flat]); w=np.linalg.norm(b-a)*(1-.68*flat)*(flat+(1-flat)*(.22 if bl<0 else .6)); a2=a+unit(np.array([bl*(1-flat),-.25,-1.2*flat]))*1.5; K.append([a2,a2+(b-a)*.10+side*w*.11,a+(b-a)*.40+side*w*.24,a+(b-a)*.78+side*w*.14,b])
        G=rails(K,None,56,9); add('d_shell',*sheet(G,(None,None,.8,1.2),g=.15,deep=4.,way=-bl),None)
        if bl<0:
            G=rails(K,None,280,24)[:150]; n=gnorm(G); n=n*np.where(n[...,:1]>0,-1,1)
            for z in (662.4,667.2,672,681,685.8,690.6): i=np.abs(G[...,2]-z).argmin(0); j=np.arange(24); q=G[i,j]; m=n[i,j]; q[:,2]=z; k=j>9; add('d_shell',*fin((q+m*(.2+1.1*S((j-9)/6.))[:,None])[k][::2],m[k][::2],2.9,3,1.2,(1,0)),None,None,60)
    # ribbed trims curving in to the column
    for P,off,zz in ((NC,-3.5,np.arange(603.,538,-6.9)),(ND,-3.5,np.arange(605.,541,-6.9))):
        q=smooth([(x,y,0) for x,y in P],13); n=out2d(q); n=n if n[:,1].mean()>0 else -n
        for z in zz: add('d_fin',*fin(q+n*(off+(607-z)*.03)+[0,0,z],n+[0,0,.1],4.5,12,1.8,(0,1)),None,None,60)
        V,F=grid([[p+[0,0,z] for p in q-n*13] for z in (530,612)]); add('gap',V,F,None,None)
        e=q[-1]; sg=1 if P is NC else -1; add('d_hard',*boxm((e[0]+sg*5,e[1]-24,572),(3.,46,86),1.2),None)
# ================================================================== keys, knobs, climate glass, switches
def board(add,m,x0,x1,z0,z1,fy,off=.18):
    """a printed sheet on a leaning front: x1 is the driver's end = left edge of the drawing"""
    q=np.array([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],float); add(m,np.c_[q[:,0],fy(q[:,1])+off,q[:,1]],np.array([[0,2,1],[0,3,2]]),None,np.array([[1,1],[0,1],[0,0],[1,0]],float))
def cut(A,x0,x1,z0,z1,r):
    g=A.intersection(sbox(x0,z0,x1,z1)).buffer(-r).buffer(r,quad_segs=5); return np.asarray(g.exterior.coords)[:-1]
CX=[170.5,83.9,59.3,35.,10.7,-13.8,-37.9,-62.3,-86.5,-110.4,-170.]
def controls(add,P_):
    on=lambda fy,d=0.:(lambda q:np.c_[q[:,0],fy(q[:,1])+d,q[:,1]]); A=Polygon(rnd([(169.6,607),(-161.,607),(-158.,591),(-148.8,563.6),(-114,549.8),(-40,547.4),(171.6,546.4)],[0,0,20,40,70,60,1.5],9))
    P_('d_dark',on(fyc,-3.),np.asarray(A.buffer(-.4).exterior.coords)[:-1],h=200.,r=.6,g=0.,deep=26.,bh=60.,uv=None)
    zk=(589.6,604.8)
    def key(P,fy,z0,z1,d=0.,**k):       # slightly barrel-shaped front
        zc,h=(z0+z1)/2,(z1-z0)/2; P_('d_key',lambda q:np.c_[q[:,0],fy(q[:,1])+d+1.3*(1-((q[:,1]-zc)/h)**2),q[:,1]],P,h=5.2,r=1.1,g=.38,deep=6.,bh=40.,uv=None,**k)
    for a,b in zip(CX[1:],CX[:-1]): key(cut(A,a,b,*zk,1.2),fyc,*zk)
    P_('d_gloss',on(fyc,.6),cut(A,-170,175,540,589.6,2.),h=120.,r=.9,g=.35,deep=6.,bh=40.,uv=None)
    P_('d_gloss',on(fyc,-.8),cut(A,-170,175,604.8,608,.4),h=200.,r=.3,g=.1,deep=4.,bh=80.,uv=None)
    R=rot(rx=9.5)
    for x in (97.4,-126.1): knob(add,(x,fyc(597.9)+1.2,597.9),R)
    board(add,'dec_ckeys',-162,170,589.6,604.8,lambda z:fyc(z)+1.3,.2); board(add,'dec_cclim',-150,114,551.5,587.5,lambda z:fyc(z)+.6,.12)
    # start button and the light bar beside it
    c=np.array([145.8,fyc(570.4)+.6,570.4]); ring_=lambda r,d:[c+R@np.array([r*np.cos(t),d,r*np.sin(t)]) for t in np.linspace(0,2*np.pi,40,endpoint=False)]
    for m,pr in (('d_gloss',[(20.4,-.2),(20.2,.7),(19.6,1.2),(19.,1.2)]),('glow_white',[(19.,1.2),(18.8,1.7),(17.2,1.7),(17.,1.2)]),('d_btn',[(17.,1.2),(16.6,-.6),(16.2,-.6),(16.,1.4),(15.3,2.1),(13.2,2.),(8.,1.5),(.02,1.3)])): V,F=grid([ring_(r,d) for r,d in pr],True); add(m,V,F,None,None,60)
    q=np.array([(-14,-14),(14,-14),(14,14),(-14,14)]); add('dec_cstart',np.array([c+R@np.array([a,2.25,b]) for a,b in q]),np.array([[0,2,1],[0,3,2]]),None,np.array([[1,1],[0,1],[0,0],[1,0]],float))
    P_('glow_white',on(fyc,1.1),rnd([(120.9,553),(123.9,553),(123.9,586.6),(120.9,586.6)],1.3,4),h=40.,r=.5,g=0.,deep=1.,bh=20.,uv=None)
    for x0,x1,z,fy in ((-160.6,171,608.3,fyc),(557,661.6,611.2,fyd)): add('d_line',*tube([(x0,fy(z)+.4,z),((x0+x1)/2,fy(z)+.4,z),(x1,fy(z)+.4,z)],.55,5),None,None,70)      # bright edge above the keys
    # ---- the driver's switches
    B=Polygon(np.r_[[(556,608.6),(661.9,608.6)],smooth([(658.7,597),(655.7,588.4),(652.5,580),(648.4,572.6),(643.2,566.6),(637,561.7),(629.2,558.3),(620,556.4),(610,555.4),(590,554.5)],22),[(556,553.4)]])
    P_('d_dark',on(fyd,-3.),np.asarray(B.buffer(-.4).exterior.coords)[:-1],h=200.,r=.6,g=0.,deep=26.,bh=60.,uv=None)
    w=np.array([(628.6,591.6),(637.4,591.6),(637.4,605.4),(628.6,605.4)]); zk=(589.4,607.6)
    for a,b in ((616.2,670),(595.6,616.2),(575.2,595.6),(556,575.2)): key(cut(B,a,b,*zk,1.2),fyd,*zk,holes=[rnd(w,1.2,3)] if a==616.2 else ())
    # levelling wheel for the headlamps, in its window
    th=np.linspace(-1.1,1.1,34); rr=10.4+.35*(np.arange(34)%2); c=np.array([633.,fyd(598.5)-9.6,598.5]); V,F=grid([[c+[x,r*np.cos(t),r*np.sin(t)] for t,r in zip(th,rr)] for x in (-4.2,4.2)]); add('d_hard',V,F,None,None,10)
    P_('d_gloss',on(fyd,.6),cut(B,626.4,670,540,589.4,2.),h=120.,r=.9,g=.35,deep=7.,bh=30.,uv=None)
    hole=rnd([(559.4,557.2),(622.,558.6),(622.,585.),(559.4,585.)],[7,12,12,7],6); P_('d_gloss',on(fyd,.6),cut(B,556,626.4,540,589.4,2.),h=120.,r=.9,g=.35,deep=7.,holes=[hole],bh=20.,uv=None)
    P_('d_gloss',on(fyd,1.5),rnd([(560,557.8),(593.6,557.8),(593.6,584.4),(560,584.4)],[7,1.2,1.2,7],5),h=60.,r=1.,g=.2,deep=9.,bh=20.,uv=None)
    L0=loop(hole,9.); c=L0.mean(0); G=[[(x,fyd(z)+.2-d,z) for x,z in c+(L0-c)*k] for d,k in ((0,1),(9,.97),(14,.88),(15,.5),(15,.01))]; V,F=grid(G,True); add('d_gloss',V,F,None,None,60)
    board(add,'dec_dkeys',556,668,589.4,607.6,lambda z:fyd(z)+1.3,.2); board(add,'dec_dpanel',556,668,554,589.4,lambda z:fyd(z)+1.5,.2)
def knob(add,c,R):
    """turning knob: knurled barrel, polished edge, slightly domed cap"""
    n=48; c=np.asarray(c,float); a=np.linspace(0,2*np.pi,n,endpoint=False); k=.16*(np.arange(n)%2); row=lambda r,d,k=0:np.c_[(r+k)*np.cos(a),np.full(n,float(d)),(r+k)*np.sin(a)]@R.T+c
    V,F=grid([row(11.4,-1.),row(11.4,1.2),row(10.9,1.9),row(10.2,1.9)],True); add('d_key',V,F,None,None,40); V,F=grid([row(9.7,0,k),row(9.7,9.6,k)],True); add('d_knurl',V,F,None,None,15)
    V,F=grid([row(9.85,9.6),row(9.85,10.6),row(9.3,11.5),row(8.6,11.8)],True); add('d_line',V,F,None,None,60); V,F=grid([row(8.6,11.8),row(8.2,11.3),row(5,11.7),row(.02,11.9)],True); add('d_btn',V,F,None,None,60)
# ================================================================== lower dash
def lower(add,P_):
    # fronts of the lower panels: nearly upright below the pad, then leaning away under the dash; toward the passenger's door the whole face falls back (D).
    # profile = glovebox seam seen by four photos, outer edge and door-side seam from O56, U32, G1, S13
    base=PchipInterpolator([330,378,392,407,423,440,458,476,495,515,535,556,580,605,650],[-1092,-1022,-1005,-988.5,-972.5,-957.5,-942,-927.5,-915,-902.5,-891,-881,-874.5,-873.5,-878]); D=PchipInterpolator([-745,-725,-700,-680,-660,-640,-620,-600,-330,-235,1000],[34,28,21,17,12.5,9.2,7.5,7,7,0,0])
    yL=lambda x,z:base(z)-D(x); f=lambda q:np.c_[q[:,0],yL(q[:,0],q[:,1]),q[:,1]]; kz=PchipInterpolator(np.r_[330,378,392,407,423,440,458,476,495,515,535,556,575,600,615,632,658,682,704],np.r_[-1092,-1022,-1005,-988.5,-972.5,-957.5,-942,-927.5,-915,-902.5,-891,-881,-877,-882,-889,-895,-905,-918,-934]); knee=lambda q:np.c_[q[:,0],kz(q[:,1]),q[:,1]]      # O55, S13 and U33 give the driver's side the same profile
    pocket=rnd([(-319.8,524),(-321.7,563.2),(-427,564.4),(-433.8,525.4)],[15,17,11,27],8)
    ln=[(-239.5,606),(-240,560),(-238,507),(-235.5,442),(-236.5,378)]; sh=[(-662,606),(-658.5,576.5),(-647,548),(-638,515),(-633.5,481.5),(-636.5,454.5),(-647,428)]
    P_('d_hard',f,rnd(ln+[(-307,385.5),(-365,386),(-420,384),(-500,387.5),(-560,398),(-611,408.7)]+sh[::-1],[2,60,60,60,6,60,60,60,60,60,60,2,20,60,60,60,60,2],6),h=34.,r=1.8,g=.55,deep=12.,holes=[pocket],bh=15.)
    P_('d_hard',f,rnd(sh+[(-649,432),(-663,463),(-678,499),(-694,532.5),(-705,561),(-711,590),(-711.5,609),(-685,609)],[2,60,60,60,60,20,1,1,60,60,60,60,60,3,2],6),h=28.,r=1.8,g=.55,deep=12.,bh=14.)
    # pull: hollow oval with a flat paddle lying in it
    Q=loop(pocket,6.); c=Q.mean(0); G=[np.c_[c[0]+(Q[:,0]-c[0])*k,yL(Q[:,0],Q[:,1])-d,c[1]+(Q[:,1]-c[1])*k2] for k,k2,d in ((.995,.98,.3),(.985,.95,3.5),(.95,.84,11),(.88,.6,16),(.5,.3,17.5),(.01,.01,17.5))]; V,F=grid(G,True); add('d_hard',V,F,None,'box',60)
    pd=rnd([(-322,526.2),(-324,561),(-392,562),(-397.5,546),(-386,526.6)],[13,15,10,14,14],6); P_('d_hard',lambda q:f(q)+[0,1,0]*(np.array([0,1.4,0])-np.array([0,6,0])*S((-360-q[:,0:1])/40)),pd,h=14.,r=2.4,g=.3,deep=5.,bh=8.)
    # centre and driver's knee panel in one sweep, cut out round the column
    col=[(262,600),(262,520),(256,472),(262,446),(288,432),(328,431.5),(354,435),(402,446.5),(428,457),(443,466.5),(452,477.5),(463,501),(473,523),(486,600)]
    mix=lambda q:(lambda t:f(q)*(1-t)+knee(q)*t)(S((q[:,:1]+220)/200)); P_('d_hard',mix,rnd(ln+[(-100,380),(60,381),(250,381.5),(382,383),(452,390),(538,398.5),(604,404),(660,408),(714,409.5),(709,427),(701,449),(697,482),(691,511),(682,541),(676,560),(676,600),(664,614),(-60,614),(-150,606)]+col[::-1],[2,60,60,60,6]+[0]*8+[9,12,30,40,40,40,8,2,2,0,0]+[2,30,40,40,40,60,60,60,40,20,18,20,40,2],6),h=38.,r=2.,g=.55,deep=16.,bh=17.)
    # flap in the knee panel with its finger scoop
    iw=smooth(np.array([(664,430,0),(671,446,0),(672,470,0),(669,488,0),(661,503.5,0),(645,513,0),(620,516.5,0),(592,516.5,0),(561,512.7,0),(535.5,505.8,0),(516.5,493,0),(507.5,476,0),(508.5,458.4,0),(520.6,445.4,0),(541.4,434.5,0),(565,425.5,0),(592.6,421.5,0),(622,419.8,0),(646,421,0),(664,430,0)]),60)[:-1,:2]; L=loop(iw,14.,.25)
    sc=rnd([(638,432),(633,447.5),(604,450.5),(577,446.5),(565,439),(577,428.5),(604,425.5)],[9,10,30,20,7,20,30],5); kf=lambda q:knee(q)+[0,1.1,0]; P_('d_hard',kf,L,h=30.,r=1.6,g=.2,deep=3.,bh=14.,holes=[sc],rh=2.4); pr=knee(np.r_[L,L[:1]]); add('gap',*ribbon(pr,(0,1,0),2.4,.3),None)
    Q=loop(sc,9.); c=Q.mean(0); G=[np.c_[c[0]+(Q[:,0]-c[0])*k,kz(Q[:,1])+1.1-d,c[1]+(Q[:,1]-c[1])*k2+u] for k,k2,d,u in ((.995,.97,.3,0),(.97,.9,5,0),(.9,.6,12,-1),(.5,.2,14,-2),(.01,.01,14,-2))]; V,F=grid(G,True); add('d_hard',V,F,None,'box',60)
    # dark skins behind everything, so that no daylight shows between the parts: close behind the glovebox, far back behind the column
    X=np.r_[np.linspace(-698,-420,8),np.linspace(-300,712,7)]; t=S((X+60)/200); zb_=np.interp(X,[-711,-694,-678,-663,-643,-608,-559,0],[585,531,498,464,431,410,398,384])+12; G=[]
    for k,(y,z) in zip((1,.72,.4,.02),((-1030,600),(-1030,520),(-1030,440),(-1030,393))): zp=zb_+(604-zb_)*k; G+=[np.c_[X,(yL(X,zp)-20)*(1-t)+y*t,zp*(1-t)+z*t]]
    V,F=grid(np.array([np.c_[X,X*0-1012-18*t,X*0+738]]+G)); add('gap',V,F,None,None)
    q=G[-1]*[1.05,1,1]; q[:,0]=np.clip(q[:,0],-727,727); z1=np.maximum(513,q[:,2]+6); V,F=grid(np.stack([q+[0,2.5,4],np.c_[q[:,0],q[:,0]*0-1536,z1],np.c_[q[:,0],q[:,0]*0-1300,z1+25]],1)[:,::-1],True); add('d_hard',V,F,None,'box',40)      # and underneath, forward to the bulkhead
    # the dash's ends as the open door shows them (O55): a flat side cap from the band down to the knee panel's edge; behind it the inner wall, and a plate that shuts the slit toward the door
    up_=[[(698,-945),(699,-950),(700,-955),(702,-965),(704,-980)],[(710,-940),(711,-945),(712,-950),(713,-960),(714,-975)]]
    capD=[(762,up_[0]),(735,up_[1]),(702,[(690.4,-912),(691.2,-908.5),(700,-914),(711,-926),(714,-943)]),(690,[(689.3,-905),(690,-901.6),(700,-906),(712,-920),(716,-938)]),(673,[(687.8,-898),(688.5,-894.4),(701,-897.5),(712,-907),(716,-932)]),(653,[(686,-889.3),(687,-887),(698,-889),(707,-899),(714.5,-927)]),(633,[(683.6,-878.4),(684.6,-876.2),(694,-880),(701,-891),(713,-920)]),
          (616,[(683.5,-869.5),(684.5,-867.5),(690,-873),(696,-886),(712,-918)]),(597,[(682.2,-868.5),(683.2,-867),(687,-877),(691,-884),(711.5,-917)]),(578,[(680,-872),(681,-871),(684,-881),(690,-894),(711,-922)]),(558,[(676.3,-883),(677.3,-881),(682,-885),(690,-895),(711,-925)]),(541,[(682.3,-891),(683.2,-889),(687,-893),(695,-903),(711.5,-932)]),
          (511,[(691.3,-908.5),(692.2,-906.5),(696,-910),(702,-920),(713,-948)]),(482,[(697.3,-926.5),(698.2,-924.5),(701.5,-929),(707,-939),(714,-965)]),(449,[(701.3,-953),(702.2,-951),(706,-955),(710.5,-965),(715,-990)]),(427,[(709.3,-972),(710.1,-970),(712,-974),(713.5,-984),(715,-1005)]),(409,[(713.6,-989),(714.2,-987),(714.6,-991),(715,-1000),(715.5,-1015)])]
    capP=[(762,up_[0]),(735,up_[1]),(700,[(708,-925),(709,-930),(712,-942),(713,-950),(714,-960)]),(650,[(706,-915),(707,-920),(709,-925),(711,-933),(713,-950)])]+[(z,[(x+.3,y-3),(x+.18*min(6,714-x),y-1),(x+.7*min(6,714-x),y-5),(x+.45*(714-x),y-18),(713,y-46)]) for x,z in ((711,608),(711,590),(705,561),(694,532.5),(678,499),(663,463),(649,432)) for y in (float(yL(-x,z)),)]
    for s,cap in ((1,capD),(-1,capP)):
        G=np.array([[(s*x,y,z) for x,y in r+[(715.5,-1040),(713,-1180),(707,-1180),(707,-1040),(min(707,r[4][0]-5),r[4][1])]] for z,r in cap],float); G=np.concatenate([G[:1]*0+G[0].mean(0),G,G[:1]*0+G[-1].mean(0)]); V,F=grid(G,True); T=V[F]; T=np.einsum('ij,ij->',T[:,0],np.cross(T[:,1],T[:,2])); add('d_hard',V,F if T>0 else F[:,::-1],None,'box',50)      # a closed body, seen from both sides
        V,F=grid([[(s*x,y,z) for x,y in ((xi,-1010),(xi+(786-xi)*.45,-1016),(786,-1019))] for z,xi in (((330,724),(530,721),(562,712),(600,691),(768,690)) if s<0 else ((330,748),(430,690),(610,690),(768,690)))]); add('d_hard',V,F,None,'box',40,face=True)
# ------------------------------------------------------------------ shared small solids (other modules use these)
def boxm(c,s,r,R=None,seg=2):
    """rounded box as a mesh, light: 6 faces with one bevel ring of `seg` steps"""
    s=np.asarray(s,float)/2; r=min(r,*(s*.98)); t=np.linspace(0,np.pi/2,seg); ax=[0,1,2]; V=[];F=[]
    # sphere-corner construction: a cube grid mapped to the rounded box
    k=[np.r_[-s[i],-s[i]+r*(1-np.cos(t)),s[i]-r*(1-np.cos(t[::-1])),s[i]] for i in ax]; k=[np.unique(np.round(q,5)) for q in k]; o=0
    for a in ax:
        b,c_=[i for i in ax if i!=a]; B,C=np.meshgrid(k[b],k[c_],indexing='ij')
        for sg in (-1,1):
            P=np.zeros(B.shape+(3,)); P[...,a]=sg*s[a]; P[...,b]=B; P[...,c_]=C; q=P.reshape(-1,3); core=np.clip(q,-(s-r),s-r); d=q-core; n=d/(np.linalg.norm(d,axis=1)[:,None]+1e-12); q=core+n*r; v,f=grid(P); f=f+o; nn=np.cross(q[f[0,1]-o]-q[f[0,0]-o],q[f[0,2]-o]-q[f[0,0]-o]); m=np.cross(np.eye(3)[b],np.eye(3)[c_])[a]*sg; f=f if m>0 else f[:,::-1]; V.append(np.c_[q,n]); F.append(f); o+=len(q)
    V=np.concatenate(V); F=np.concatenate(F); R=np.eye(3) if R is None else R; return V[:,:3]@R.T+np.asarray(c,float),F,V[:,3:]@R.T
def tor(c,R_,r,nu=28,nv=7,R=None,arc=(0,2*np.pi),flat=1.):
    a=np.linspace(*arc,nu+1); b=np.linspace(0,2*np.pi,nv,endpoint=False); A,B=np.meshgrid(a,b,indexing='ij'); P=np.stack([(R_+r*np.cos(B))*np.cos(A),flat*r*np.sin(B),(R_+r*np.cos(B))*np.sin(A)],-1); N=np.stack([np.cos(B)*np.cos(A),np.sin(B),np.cos(B)*np.sin(A)],-1).reshape(-1,3); V,F=grid(P,True); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (n*N[F[:,0]]).sum()>0 else F[:,::-1]; R=np.eye(3) if R is None else R; return V@R.T+np.asarray(c,float),F,N@R.T
