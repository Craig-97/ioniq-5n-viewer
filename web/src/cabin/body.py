"""Windscreen, pillars, roof, mirror, belts, rear bench, boot, bonnet, and a plain driver.
Built for the left side (x > 0) from lines measured in the photographs, then mirrored; lists marked (measured) are photo readings in mm."""
from sdf import *; import mapbox_earcut as earcut
from scipy.interpolate import CubicSpline
HW=742.
yb=lambda x:-1400+140*(np.abs(x)/HW)**2.2; zb=lambda x:812-20*(np.abs(x)/HW)**2        # the cowl line
BL=np.array([742.,-1262.,797.]); TL=np.array([590.,-668.,1128.])
def wind(u,v,off=0.):
    b=BL*[u,1,1]+[0,-140*(1-u*u),14*(1-u*u)]; t=TL*[u,1,1]+[0,-62*(1-u*u),26*(1-u*u)]; q=b+(t-b)*v; q[2]+=24*np.sin(np.pi*v); return q+np.array([0,off*.47,-off*.88])
def orient(V,F,p,away=False):
    c=V[F].mean(1); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); a=((np.asarray(p)-c)*n).sum(); return F if (a>0)!=away else F[:,::-1]
def boxm(c,s,r,R=None,seg=2):
    """rounded box as a light mesh with true normals"""
    s=np.asarray(s,float)/2; r=min(r,*(s*.98)); t=np.linspace(0,np.pi/2,seg); V=[];F=[]; k=[np.unique(np.round(np.r_[-s[i],-s[i]+r*(1-np.cos(t)),s[i]-r*(1-np.cos(t[::-1])),s[i]],5)) for i in range(3)]; o=0
    for a in range(3):
        b,c_=[i for i in range(3) if i!=a]; B,C=np.meshgrid(k[b],k[c_],indexing='ij')
        for sg in (-1,1):
            P=np.zeros(B.shape+(3,)); P[...,a]=sg*s[a]; P[...,b]=B; P[...,c_]=C; q=P.reshape(-1,3); core=np.clip(q,-(s-r),s-r); d=q-core; n=d/(np.linalg.norm(d,axis=1)[:,None]+1e-12); q=core+n*r; v,f=grid(P); m=np.cross(np.eye(3)[b],np.eye(3)[c_])[a]*sg; f=(f if m<0 else f[:,::-1])+o; V.append(np.c_[q,n]); F.append(f); o+=len(q)
    V=np.concatenate(V); F=np.concatenate(F); R=np.eye(3) if R is None else R; F=F if np.linalg.det(R)>0 else F[:,::-1]; return V[:,:3]@R.T+np.asarray(c,float),F,V[:,3:]@R.T
# ------------------------------------------------------------------ small tools of this file
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
li=lambda t:(lambda A:(lambda q:np.interp(q,A[:,0],A[:,1])))(np.array(sorted(t),float))
pc=lambda t:(lambda A:(lambda f:(lambda q:f(np.clip(q,A[0,0],A[-1,0]))))(PchipInterpolator(A[:,0],A[:,1])))(np.array(sorted(t),float))
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def spl(P):
    """smooth curve through points, by share of its length; runs on straight past the ends"""
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; d/=d[-1]; f=CubicSpline(d,P,bc_type='natural'); g=lambda t:(lambda c:f(c)+f(c,1)*(np.asarray(t,float)-c)[...,None])(np.clip(t,0,1)); return g
def outn(P):
    """outward normals of a closed polygon and its area sign"""
    t=np.roll(P,-1,0)-np.roll(P,1,0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; a=(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)).sum(); return np.c_[t[:,1],-t[:,0]]*np.sign(a),np.sign(a)
def cap(P,holes=()):
    R=[np.asarray(P,float)]+[np.asarray(h,float) for h in holes]; return earcut.triangulate_float64(np.concatenate(R),np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1,3).astype(np.int64)
def turn(V,F,n): m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]).sum(0); return F if m@np.asarray(n,float)>0 else F[:,::-1]
def plate(P,h,r,fn,steps=3,open_=False,inner=()):
    """a flat piece with a rounded edge: outline P (u,v), top at w = 0, sides h deep; fn(u,v,w) puts it in the car. open_: rim only"""
    P=np.asarray(P,float); n,_=outn(P); a=np.linspace(0,np.pi/2,steps); L_=[(0,-h)]+[(r*(1-np.cos(t)),-r*(1-np.sin(t))) for t in a]; S=np.array([fn(*(P-n*d).T,np.full(len(P),w)) for d,w in L_]); V,F=grid(S,True)
    o=fn(P[:,0].mean(),P[:,1].mean(),0.); q=fn(P[:,0].mean(),P[:,1].mean(),1.); up=np.ravel(q)-np.ravel(o); k=len(P); c=V.mean(0)
    s=V[F].mean(1); F=F if (np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])*(s-c)).sum()>0 else F[:,::-1]
    if not open_:
        Q=P-n*r; m=Q.mean(0)
        for g in inner: Z=m+(Q-m)*g; j=len(V); V=np.r_[V,fn(*Z.T,np.zeros(k))]; i=np.arange(k); e=(i+1)%k; F=np.r_[F,turn(V,np.r_[np.c_[j-k+i,j-k+e,j+e],np.c_[j-k+i,j+e,j+i]],up)]
        F=np.r_[F,turn(V[-k:],cap(m+(Q-m)*(inner[-1] if len(inner) else 1.)),up)+len(V)-k]
    return V,F
def rings(P,prof,fn,toward):
    """a band following outline P: prof = [(inset, height), ...]"""
    P=np.asarray(P,float); n,_=outn(P); S=np.array([fn(*(P-n*d).T,np.full(len(P),float(w))) for d,w in prof]); V,F=grid(S,True); return V,turn_ring(V,F,toward)
def turn_ring(V,F,toward): m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return F if (m@np.asarray(toward,float)).sum()>0 else F[:,::-1]
def ribbon(path,w,up):
    """flat strip of width w along a path, facing up"""
    p=np.asarray(path,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; b=np.cross(t,np.broadcast_to(np.asarray(up,float),p.shape)); b/=np.linalg.norm(b,axis=1)[:,None]+1e-9; V,F=grid(np.stack([p-b*w/2,p+b*w/2],1)); m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return V,(F if (m*np.asarray(up,float)).sum()>0 else F[:,::-1])
def shut(V,F,push=(0,0,0)):
    """closes every open rim with a fan on the unseen side, so that export.py does not have to guess which way the part faces"""
    V=np.asarray(V,float); F=np.asarray(F); _,w=np.unique(np.round(V*200).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; E=E[w[E[:,0]]!=w[E[:,1]]]; have=set(zip(w[E[:,0]].tolist(),w[E[:,1]].tolist())); nx={}
    for a,b in E.tolist():
        if (int(w[b]),int(w[a])) not in have: nx.setdefault(int(w[a]),[]).append((a,b))
    P=[V]; G=[F]; o=len(V); L=[]
    while nx:
        k=next(iter(nx)); lp=[]
        while k in nx: e=nx[k].pop(); nx.pop(k) if not nx[k] else 0; lp.append(e); k=int(w[e[1]])
        L.append(lp)
    push=np.asarray(push,float)
    for lp in L:
        E=np.array(lp); n=len(E)
        if push.any(): P.append(V[E[:,0]]+push); i=np.arange(n)+o; j=(np.arange(n)+1)%n+o; G+=[np.c_[E[:,1],E[:,0],i],np.c_[E[:,1],i,j]]; E=np.c_[i,j]; o+=n
        P.append((V[np.array(lp)[:,0]].mean(0)+push)[None]); G.append(np.c_[E[:,1],E[:,0],np.full(n,o)]); o+=1
    return np.concatenate(P),np.concatenate(G)
def punch(V,F,hole):
    """cuts an opening, given as an outline in (y, z), into the side of a trim part"""
    from shapely.geometry import Polygon
    H=Polygon(hole); V=np.asarray(V,float); P=[]; G=[]; o=0
    for t in np.asarray(F):
        q=V[t]; T=Polygon(q[:,1:]); 
        if T.area<1e-3 or not T.intersects(H): P.append(q); G.append(np.arange(3)[None]+o); o+=3; continue
        D=T.difference(H); m=np.cross(q[1]-q[0],q[2]-q[0]); M=np.linalg.inv(np.c_[q[:,1:],np.ones(3)])@q[:,0]
        for g in getattr(D,'geoms',[D]):
            if g.geom_type!='Polygon' or g.area<1e-3: continue
            e=np.array(g.exterior.coords)[:-1]; hs=[np.array(i.coords)[:-1] for i in g.interiors]; c=cap(e,hs); e=np.concatenate([e]+hs); X=np.c_[np.c_[e,np.ones(len(e))]@M,e]; P.append(X); G.append(turn(X,c,m)+o); o+=len(X)
    V=np.concatenate(P); F=np.concatenate(G); _,i,k=np.unique(np.round(V*100).astype(np.int64),axis=0,return_index=True,return_inverse=True); F=k.ravel()[F]; return V[i],F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
def tube(S):
    S=np.asarray(S,float); V,F=grid(S,True); c=np.repeat(S.mean(1),S.shape[1],0)[F].mean(1); m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return shut(V,F if ((V[F].mean(1)-c)*m).sum()>0 else F[:,::-1])
def web(path,across,w,t=1.4):
    """belt webbing: a flat strip with two faces"""
    p=np.asarray(path,float); a=np.broadcast_to(np.asarray(across,float),p.shape); a=a/np.linalg.norm(a,axis=1)[:,None]; g=np.gradient(p,axis=0); n=np.cross(a,g); n/=np.linalg.norm(n,axis=1)[:,None]; o=[(-.5,0),(-.47,.5),(.47,.5),(.5,0),(.47,-.5),(-.47,-.5)]; return tube(np.array([p+a*w*x+n*t*y for x,y in o]).transpose(1,0,2))
xg=lambda z:811-.27*(z-780)-.0002*(z-780)**2          # the side glass (doors.py) leans in toward the roof
# ---- measured lines of the A pillar trim and the headliner edge
GE=spl([(717.9,-1214.9,796.8),(717.8,-1080.1,865.6),(697.7,-936.7,951.9),(659.3,-774.7,1037.5),(607.3,-591.5,1121.4)]); CR=spl([(676.4,-1146.1,801.8),(672.7,-1051.4,832.1),(657.8,-926.5,900.4),(631.8,-765.3,989.9),(589.1,-564.4,1090.6)]); SE=spl([(724.3,-1164.4,702.2),(707.3,-1021.4,794.3),(679.3,-866.2,883.1),(640.8,-700.1,969.8),(587.5,-517.9,1040.)])
EY=[-600,-560,-543,-522,-474,-370,-220,-21,90,210,475,670,800,930,1050,1290,1360]; EX=[576,576,580,589,611,620,620,625,633,637,649,666,688,676,655,588,580]; EZ=[1034,1033,1033,1038,1058,1103,1128,1126,1121,1126,1120,1112,1090,1092,1096,1091,1088]
ex=pc(list(zip(EY,EX))); ez=pc(list(zip(EY,EZ)))
LPX=[0,153.8,293.2,442.2,600.6]; LPy=pc(list(zip(LPX,[-673,-665.5,-634,-618.2,-607.4])))
VIS=[(140,-563),(570,-569),(588,-544),(618,-514),(620,-458),(602,-418),(560,-390),(200,-385),(163,-415),(145,-450),(137,-530)]; VISR=[8,20,22,34,34,34,46,34,34,30,34]
vz=lambda y:1123+.215*(y+560); cz=lambda y:1127+.14*(y+487)
zc=pc([(-690,1149),(-640,1147),(-570,1146),(-385,1169),(-329,1184),(-220,1206),(-115,1220),(100,1233),(300,1235),(600,1223),(900,1197),(1200,1167),(1360,1152)])
YJ=pc([(1036,-539),(1040,-543),(1052,-557),(1080,-574),(1120,-600)])
def ceil_(x,y):
    """height of the lining away from its sides"""
    Hc=zc(y)-(28-14*ss(y,-600,-350)+16*ss(y,-300,0))*(x/600)**1.4
    qx=x-88+60; qv=np.abs(y+487-41)-157+60; d=np.hypot(np.maximum(qx,0),np.maximum(qv,0))+np.minimum(np.maximum(qx,qv),0)-60; Hb=cz(y)+9+.5*(np.sqrt(np.maximum(d,0)**2+16**2)-16); return smin(Hc,Hb,14)
LEAN=pc([(-600,.05),(-560,.09),(-512,.24),(-450,.28),(-250,.42)])
def head(X):
    """the headliner as a solid above the cabin"""
    x,y,z=np.abs(X[...,0]),X[...,1],X[...,2]; Hc=ceil_(x,y)
    w=ex(y)+LEAN(y)*(z-ez(y))-x; f=smin((Hc-z)*.96,w*.94,60+100*ss(y,-430,-250))
    yJ=YJ(z); yF=LPy(np.minimum(x,597)); yF=yF+ss(x,545,592)*(yJ-yF); f=smax(f,yF-y,7.); f=smax(f,ez(y)-z,3.); f=smax(f,y-(1354-48*(x/540)**2),4.)
    k=(np.abs(y+480)<140)&(x>90)&(z<1215); g=np.full(x.shape,60.); 
    if k.any(): g[k]=poly2(x[k],y[k],VP)-6.5
    return smax(f,-smax(g,np.abs(z-vz(y)-1)-16,5.),11.)
VP=rnd(VIS,VISR,7)
def onhead(x,y,z0=1235.,z1=1040.):
    """height of the headliner surface over (x, y)"""
    a,b=z1,z0
    for _ in range(40):
        m=(a+b)/2; a,b=(a,m) if head(np.array([[x,y,m]]))[0]<0 else (m,b)
    return (a+b)/2
def handx(y,z):
    a,b=430.,650.
    for _ in range(40):
        m=(a+b)/2; a,b=(a,m) if head(np.array([[m,y,z]]))[0]<0 else (m,b)
    return (a+b)/2
# ---- B pillar: inner face by height, front and rear edge
bx=pc([(1140,621),(1120,625),(1050,636),(960,656),(880,681),(790,704),(704,716),(555,718),(470,727),(300,738),(30,742)])
bf=pc([(1140,30),(1100,16),(1060,8),(1000,-10),(940,-24),(880,-42),(800,-56),(711,-60),(625,-72),(506,-94),(300,-118),(30,-140)]); br=pc([(1140,150),(960,150),(880,147),(790,138),(700,138),(560,128),(470,112),(300,94),(150,100),(30,140)])
# ---- outline of the window openings in the doors (y, z), only to lay the closing strips behind the door frames
DF=[(-1010,800),(-960,838),(-900,871),(-800,932.6),(-700,985),(-600,1032),(-500,1073),(-400,1102.5),(-300,1122),(-200,1133.6),(-100,1137),(6,1134),(-21,1000),(-50,900),(-80,784)]; DR=[(158,784),(176,930),(206,1132),(327,1130.5),(445,1125),(619,1111.7),(772,1096),(822,1074),(900,991),(990,897),(975,785)]
def screen(add,EYE):
    """windscreen, its black border, bonnet, scuttle and wipers"""
    U=np.linspace(-1.12,1.12,21); Vv=np.linspace(0,1.06,10); V,F=grid([[wind(u,v) for u in U] for v in Vv]); add('glass',V,F,None,None,60,'outer')
    def band(f0,f1,n=33): V,F=grid([[f0(t) for t in np.linspace(0,1,n)],[f1(t) for t in np.linspace(0,1,n)]]); add('frit',V,orient(V,F,EYE),None,None,80,'outer')
    ue=lambda v:1.094-.030*(1-ss(v,.15,.55))          # inner edge of the black strip beside the pillars (measured)
    band(lambda t:wind(2.2*t-1.1,-.02,3),lambda t:wind(2.2*t-1.1,.064,3)); band(lambda t:wind(2.2*t-1.1,1.11,3),lambda t:wind(2.2*t-1.1,1.030-.012*abs(2*t-1)**3,3),41)
    for s in (-1,1): band(lambda t:wind(s*1.19,1.08*t-.02,3),lambda t:wind(s*ue(1.08*t-.02),1.08*t-.02,3))
    def hood(x,t): y=-1452-900*t; u=x/(1-.05*t*t)/860; return (x,y+120*np.abs(u)**2.6*(1-.5*t),764-26*np.abs(u)**2.6-34*t-94*t*t+10*np.exp(-((np.abs(u)-.52)/.05)**2)-5*np.exp(-((np.abs(u)-.62)/.03)**2))
    V,F=grid([[hood(x*(1-.05*t*t),t) for x in np.linspace(-860,860,37)] for t in np.linspace(0,1,12)]); add('hood',V,orient(V,F,(0,-1800,5000)),None,None,50,'outer')
    V,F=grid([[(x,yb(x*.86)-60+130*abs(x/860)**2.6*.4+d,z-24*abs(x/860)**2.4) for x in np.linspace(-860,860,33)] for d,z in ((-22,752),(6,744),(40,772),(66,792))]); add('hard',V,orient(V,F,(0,-1500,3000)),None,None,60,'outer')
    for x0,x1 in ((610,-60),(-120,-640)):
        p=np.array([wind(u,.006,-8) for u in np.linspace(x0/742,x1/742,18)]); V,F=tube(sweep(p,np.linspace(7,4.5,18),8,.8,(0,0,1))); add('rubber',V,F,None,None,70,'outer'); q=p+[0,-1,5]; V,F=tube(sweep(q,2.2,6,1,(0,0,1))); add('hard',V,F,None,None,70,'outer')

def apillar(sym):
    """the trim on the windscreen pillar: a light narrow face to the glass, a soft crease, a broad face to the door"""
    T=np.r_[np.linspace(-.055,.94,16),.965,.985,1.,1.015]; S=[]
    for t in T:
        g,c,s=GE(t),CR(t),SE(t); n=nz([0,.47,-.88]); u=g[0]/np.interp(g[1],[-1262,-668],[742,590]); 
        w=min((wind(1.12,v,3.) for v in np.linspace(-.1,1.1,61)),key=lambda q:np.linalg.norm(q-g)); m=(c+s)/2-g; o=nz(s-c); back=nz(np.cross(SE(t+.01)-SE(t-.01),s-c)); back=back if back[0]>0 else -back
        P=np.array([w,w*.35+g*.65+[1.5,0,0],g,(g+c)/2+nz(np.cross(CR(t+.01)-CR(t-.01),c-g))*0,c,(c+s)/2,s,s+o*1.5+back*9,s+o*1+back*26]); S.append(rnd(P,[0,0,3.6,0,11,0,3.2,3,0],4,False)+np.array([.75,0,.62])*(4*ss(t,.97,1.))); S[-1][:,0]+=np.clip(head(S[-1])+2.5,0,30)*ss(S[-1][:,1]-YJ(S[-1][:,2]),1,9)
    V,F=grid(np.array(S)); add=sym; add('trim_cloth',V,orient(V,F,(0,-600,800)),None,'box',48)
    # the crease is a pressed line; and a thin shadow where the trim meets the glass
    p=np.array([GE(t) for t in np.linspace(0,1,24)]); q=np.array([min((wind(1.11,v,3.4) for v in np.linspace(-.1,1.1,61)),key=lambda q:np.linalg.norm(q-g)) for g in p]); V,F=grid(np.stack([p*.8+q*.2,q],1)+np.array([4.,0,2])); add('gap',V,orient(V,F,(-900,-300,900)),None,None,60)

def zones(f,lo,hi,h,pick,e0,e1,keep):
    import meshoptimizer as mo; V,F,_=mesh(f,lo,hi,h,0,False); F=F[keep(V[F].mean(1))]; k=pick(V[F].mean(1)); R=[]
    for G,e in ((F[k],e0),(F[~k],e1)): D=np.zeros(G.size,np.uint32); n=mo.simplify(D,G.ravel().astype(np.uint32),V.astype('f').copy(),target_index_count=0,target_error=e,options=mo.SIMPLIFY_ERROR_ABSOLUTE|mo.SIMPLIFY_LOCK_BORDER); R.append(D[:int(n)].reshape(-1,3).astype(np.int64))
    F=np.concatenate(R); u,i=np.unique(F,return_inverse=True); V=V[u]; return V,i.reshape(-1,3),grad(f,V,.35)
def tiles(P,holes,step,fn,up):
    """a flat area filled with points every `step`, so that shading can vary across it"""
    from shapely.geometry import Polygon,box
    P=np.asarray(P,float); Z=Polygon(P,[np.asarray(h) for h in holes]).buffer(0); x0,y0,x1,y1=Z.bounds; V=[];F=[];o=0
    for a in np.arange(x0,x1,step):
        for b in np.arange(y0,y1,step):
            q=Z.intersection(box(a,b,a+step,b+step))
            for g in getattr(q,'geoms',[q]):
                if g.geom_type!='Polygon' or g.area<1: continue
                e=np.array(g.exterior.coords)[:-1]; hs=[np.array(i.coords)[:-1] for i in g.interiors]; t=cap(e,hs); e=np.concatenate([e]+hs); V.append(e); F.append(t+o); o+=len(e)
    V=np.concatenate(V); F=np.concatenate(F); V=fn(*V.T,np.zeros(len(V))); return V,turn(V,F,up)
solid=lambda f,lo,hi,h,err=.1:mesh(f,lo,hi,h,err*1.9)
def near(P,yz):
    P=np.asarray(P,float); a,b=P[:-1],P[1:]; e=b-a; t=np.clip(((yz-a)*e).sum(1)/(e*e).sum(1),0,1); q=a+e*t[:,None]; i=np.argmin(((q-yz)**2).sum(1)); n=nz([-e[i][1],e[i][0]]); return q[i],n
YE=pc([(784,-70),(711,-84),(625,-96),(590,-104),(506,-118),(430,-130),(300,-140),(40,-150)]); YA=pc([(790,160),(717,158),(638,150),(515,140),(424,136),(339,122),(247,114),(185,118),(40,150)])       # ends of the door trims (doors.py)
def seals(sym):
    """body side rubber round both door openings, with a closing strip that runs up behind the door frame"""
    up=np.array([SE(t)+[3*ss(t,.88,.955),0,0] for t in np.linspace(-.05,.955,17)]); he=np.array([(ex(y)+1+2.5*ss(-y,470,520),y,ez(y)) for y in np.r_[-520,-502,-474,-430,-370,-300,-220,-140,-78]]); bz=np.array([1097,1078,1060,1030,1000,960,920,880,840,800,711,625,506,400,300,160,40]); r0=[(628,-50,1122),(636,-30,1117.5),(648,-14,1109)]
    f=np.r_[up,he,r0,np.c_[bx(bz)+4+27*ss(bz,730,800),bf(bz)-3-16*ss(bz,730,800),bz]]; zz=np.array([40,160,240,300,400,470,560,640,700,790,840,880,920,960,1000,1040,1075,1098]); rr=np.r_[np.c_[bx(zz)+4,br(zz)+3,zz],[(632,164,1116),(636,190,1124)],[(ex(y)+1,y,ez(y)) for y in (230,300,400,475,570,670,740,790)],[(700,840,1062),(712,874,1032),(724,912,990),(737,949,945),(746,985,880),(750,1006,800),(750,1012,760),(748,1013,700),(745,1013,600),(742,1012,480),(740,1010,360)]]
    for P,D,c in ((f,DF,np.array([-450,930.])),(rr,DR,np.array([560,930.]))):
        o=[]
        for p in P:
            if p[2]<778 and p[1]>-300: rear_=p[1]>700; first=P is f; e=float((YE if first else YA)(p[2])) if not rear_ else 1010.; k=1. if first or rear_ else -1.; o.append((np.array([k,0.]),np.array([e-46*k,p[2]]))); continue
            q,n=near(D,p[1:]); n=n if ((q-c)@n)>0 else -n; m=p[1:]-c; m=nz(m*[1,1.3]); m=nz(m+n) if m@n>-.3 else n; o.append((m,q+n*58))
        M=np.array([a for a,_ in o]); M=np.array([np.convolve(np.pad(M[:,i],1,'edge'),[.25,.5,.25],'valid') for i in (0,1)]).T; M/=np.linalg.norm(M,axis=1)[:,None]
        ctr=P+np.c_[np.full(len(P),9.),M*1.5]; t=np.gradient(ctr,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; ix=np.array([-1.,0,0])-t*(-t[:,:1]); ix/=np.linalg.norm(ix,axis=1)[:,None]; oy=np.cross(t,ix); oy*=np.sign((oy[:,1:]*M).sum(1))[:,None]
        # section: a lip against the trim, the hollow bulb, the grip on the flange
        sec=[(5,7.),(6.4,4.2),(5.4,1.4),(2.6,.6),(3.4,-3),(0,-6.2),(-4.4,-4.4),(-5.9,0),(-7,12)]; V,F=tube(np.array([ctr+ix*a-oy*b*-1 for a,b in sec]).transpose(1,0,2)); sym('seal_cloth',V,F,None,None,65)
        Q=np.array([[xg(min(q[1],1140))-17 if q[1]>=778 or q[0]<-300 else 808,*q] for _,q in o]); mid=(ctr+[8,0,0])*.55+Q*.45+np.c_[np.zeros(len(P)),M*12]; mid=np.where(((P[:,2]<778)&(P[:,1]>-300))[:,None],np.c_[ctr[:,0]+60,ctr[:,1:]],mid); V,F=grid(np.stack([ctr+[4,0,0],mid,Q,Q+[24,0,0]])); sym('seal_band',V,orient(V,F,(0,-250 if P is f else 500,850)),None,None,70)

def roof(add,sym):
    n='roof'; lo,hi=np.array([0.,-692.,1024.]),np.array([704.,1364.,1244.]); V,F,N=zones(head,lo,hi,4.,lambda c:c[:,1]<-262,.27,.8,lambda c:(c[:,2]<ceil_(np.abs(c[:,0]),c[:,1])+17)|((np.abs(c[:,1]+480)<150)&(np.abs(c[:,0])>85)&(c[:,2]<vz(c[:,1])+20)))
    lim=np.interp(V[:,1],[800,850,900,950,1000,1050,1100,1150,1200,1250,1300],[704,676,667,657,642,629,616,601,580,566,566]); V[:,0]=np.where(V[:,1]>800,np.minimum(V[:,0],lim),V[:,0])          # behind the C pillar the lining ends just outside the trim
    c=V[F].mean(1); F=F[np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)>.02]; c=V[F].mean(1); F=F[(c[:,1]<1356)&~((c[:,2]<1031.)&(N[F].mean(1)[:,2]>.5))]; sym('roof_cloth',V,F,N,'box',40,n)
    # visors, a shade deeper than the lining, each in its shallow recess
    fv=lambda u,v,w:np.stack([u,v,vz(v)-np.asarray(w,float)],-1); PV=VP[::-1]
    for s in (-1,1):
        f_=lambda u,v,w:fv(u,v,w)*[s,1,1]; V,F=plate(PV,15.,6.,f_,5,inner=(.8,.45)); add('visor_cloth',V,F,None,'box',50,n)
        k=ribbon(f_(*(PV-outn(PV)[0]*-.2).T,np.full(len(PV),-7.5)),.9,(0,0,-1))
        # clip at the inner front corner and the pivot at the outer one
        c=f_(212,-560,3.); add('hard_roof',*boxm(c+[0,-7,3],(40,13,13),3.),None,40,n); add('trim_black',*boxm(c+[0,-3,-3],(26,17,9),3.),None,40,n)
        a,b=f_(600,-551,4),f_(566,-567,4); add('trim_black',*solid(lambda X:smin(capsule(X,a,b,5.2),rbox(X-a-[0,0,6],(24,22,16),6),6),a-22,a+22,2.6,.1),None,40,n)
    # airbag warning on the passenger's visor
    q=fv(np.array([-314.,-314,-446,-446]),np.array([-441.,-539,-539,-441]),np.full(4,.4)); cell(add,'visor',q,(0,0,-1),n)
    # grab handles: two feet and a flat bar, folded up against the lining
    for y0,y1,z0,z1 in ((-331,-117,1150,1182),(483,682,1172,1160)):
        a,b=np.array([handx(y0,z0),y0,z0]),np.array([handx(y1,z1),y1,z1]); tu=nz(sum(np.array([handx(y,z+7)-handx(y,z),0,7.]) for y,z in ((y0,z0),(y1,z1)))); ax=nz(b-a); nn=nz(np.cross(ax,tu)); nn=nn if nn[0]<0 else -nn; tu=np.cross(nn,ax); tu=tu if tu[2]>0 else -tu
        P=curve(rnd([a-tu*9-nn*3,a+tu*20+nn*15,a+tu*30+nn*17+ax*34,b+tu*30+nn*17-ax*34,b+tu*20+nn*15,b-tu*9-nn*3],[0,22,30,30,22,0],6,False),25); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; w=np.cross(nn,t); w/=np.linalg.norm(w,axis=1)[:,None]; m=np.cross(t,w); m*=np.sign(m@nn)[:,None]; j=np.linspace(-1,1,25); hw=10.5+4.5*ss(np.abs(j),.72,.95); hh=6.2+0*j
        sq=rnd([(-1,-1),(1,-1),(1,1),(-1,1)],.62,3); V,F=tube(np.array([P+w*(u*hw)[:,None]+m*(v*hh)[:,None] for u,v in sq]).transpose(1,0,2)); sym('hard_roof',V,F,None,'box',50,n)
    rconsole(add); mirror(add)
    # small round lamp for the rear seats
    for s in (-1,1):
        z=onhead(470,600); R=rot(ry=0); t=np.linspace(0,2*np.pi,28,endpoint=False); P=np.c_[np.cos(t),np.sin(t)]; gx=(onhead(478,600)-onhead(462,600))/16; f_=lambda r,w:np.c_[s*(470+P[:,0]*r),600+P[:,1]*r,z+gx*P[:,0]*r-w]
        V,F=grid(np.array([f_(14.5,-2),f_(14.2,1.2),f_(12.6,1.8),f_(11,1),f_(10.4,-1)]),True); add('roof_chrome',V,orient(V,F,(0,300,0)),None,None,50,n); q=np.r_[f_(10.6,-.6),[[s*470,600,z+.2]]]; F=np.array([(i,(i+1)%28,28) for i in range(28)]); add('lamp_lens',q,turn(q,F,(0,0,-1)),None,None,60,n)
    z=onhead(0,1010); P=rnd([(-52,-14),(52,-14),(52,14),(-52,14)],13.9,7); f_=lambda u,v,w:np.stack([u,1010+v,z-.088*v-np.asarray(w)],-1); V,F=plate(P,4,3,f_); add('lamp_lens',V,F,None,None,50,n); V,F=rings(P,[(-3,-1),(-2.6,1.6),(-.6,1.8),(-.4,-1)],f_,(0,0,-1)); add('hard_roof',V,F,None,None,50,n)

RCO=np.array([0.,-487.,1127.]); RCR=np.stack([[1,0,0],nz([0,1,.14]),nz(np.cross([1,0,0],nz([0,1,.14])))],1)       # overhead console: across, back, up
rc=lambda u,v,w:np.asarray(np.stack([np.asarray(u,float),np.asarray(v,float),-np.asarray(w,float)],-1))@RCR.T+RCO        # w = height toward the cabin
def rconsole(add):
    n='roof'; dn=(0,0,-1); OUT=lambda d:rnd([(-79+d,-104+d),(79-d,-104+d),(79-d,187-d),(-79+d,187-d)],[44-d*.6,44-d*.6,74-d,74-d],12)
    def loops(m,prof,deg=50): V,F=grid(np.array([rc(*OUT(d).T,np.full(48,float(w))) for d,w in prof]),True); add(m,V,turn_ring(V,F,dn),None,None,deg,n)
    # chrome edge, then the dished dark ring that carries the two lamps, then a shut line round the grey panel
    loops('roof_chrome',[(-1.4,-16),(-1.,-8.6),(.2,-6.6),(1.8,-5.8),(3.6,-6.2),(4.6,-7.4)],60); loops('roof_dark',[(4.4,-7.6),(5.2,-6.9),(8,-5.6),(12,-3.6),(16,-1.6),(19.6,-.3),(20.8,-.4),(21.3,-1.4),(21.5,-8)],45)
    I=OUT(22.6); base=0.; F2=lambda u,v,w:rc(u,v,np.asarray(w,float)+base)
    V,F=grid(np.array([rc(*OUT(21.2).T,np.full(48,-6.)),rc(*OUT(30).T,np.full(48,-6.))]),True); add('gap',V,turn_ring(V,F,dn),None,None,60,n)
    from shapely.geometry import Polygon,box
    IP=Polygon(I); 
    def piece(m,x0,x1,v0,v1,r=1.2,w=0.,h=6.,rr=2.2,cut=None,deg=40):
        q=IP.intersection(box(x0,v0,x1,v1)); q=q if cut is None else q.difference(cut); q=q.buffer(-rr*.6,join_style=1).buffer(rr*.6,join_style=1,quad_segs=4)
        for g in (q.geoms if hasattr(q,'geoms') else [q]):
            if g.area<20: continue
            P=np.array(g.exterior.coords)[:-1]; P=P if outn(P)[1]>0 else P[::-1]; hs=[np.array(i.coords)[:-1] for i in g.interiors]
            if not hs: V,F=plate(P,h,r,lambda u,v,w_:F2(u,v,np.asarray(w_)+w),3); add(m,V,F,None,None,deg,n); continue
            no,_=outn(P); S=[F2(*P.T,np.full(len(P),w-h)),F2(*P.T,np.full(len(P),w-r)),F2(*(P-no*r*.3).T,np.full(len(P),w-r*.3)),F2(*(P-no*r).T,np.full(len(P),w))]; V,F=grid(np.array(S),True); add(m,V,turn_side(V,F),None,None,deg,n)
            H=[]
            for q_ in hs: q_=q_ if outn(q_)[1]>0 else q_[::-1]; nh,_=outn(q_); H.append(q_+nh*r*.8); V,F=grid(np.array([F2(*H[-1].T,np.full(len(q_),w)),F2(*(q_+nh*r*.2).T,np.full(len(q_),w-r*.35)),F2(*q_.T,np.full(len(q_),w-r)),F2(*q_.T,np.full(len(q_),w-h-14))]),True); add(m,V,turn_side(V,F,-1),None,None,deg,n)
            A=[P-no*r]+H; V=np.concatenate([F2(*a.T,np.full(len(a),w)) for a in A]); add(m,V,turn(V,cap(A[0],A[1:]),dn),None,None,deg,n)
    def ribs(x0,x1,v0,v1,pitch,ang,clip,m='roof_satin'):
        """fine parallel ribs inside the area clip, turned by ang degrees from the length of the car"""
        c,s=np.cos(rad(ang)),np.sin(rad(ang)); a=clip.bounds; R_=np.hypot(a[2]-a[0],a[3]-a[1]); m0=((a[0]+a[2])/2,(a[1]+a[3])/2)
        for k in np.arange(-R_/2,R_/2,pitch):
            q=clip.intersection(Polygon([(m0[0]+c*(k+dx)-s*dy,m0[1]+s*(k+dx)+c*dy) for dx,dy in ((-pitch*.3,-R_),(pitch*.3,-R_),(pitch*.3,R_),(-pitch*.3,R_))]))
            for g in (q.geoms if hasattr(q,'geoms') else [q]):
                if g.is_empty or g.area<4: continue
                b=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e=np.linalg.norm(np.roll(b,-1,0)-b,axis=1); i=0 if e[0]>e[1] else 1; A,B,C,D=b[i],b[(i+1)%4],b[(i+2)%4],b[(i+3)%4]; M0,M1=(A+D)/2,(B+C)/2
                V=np.array([F2(*A,-1.8),F2(*B,-1.8),F2(*(A*.72+M0*.28),0.),F2(*(B*.72+M1*.28),0.),F2(*(D*.72+M0*.28),0.),F2(*(C*.72+M1*.28),0.),F2(*D,-1.8),F2(*C,-1.8)]); F=np.array([(0,1,3),(0,3,2),(2,3,5),(2,5,4),(4,5,7),(4,7,6)]); add(m,V,turn(V,F,dn),None,None,30,n)
    front=IP.buffer(-2.2).intersection(box(-60,-90,60,-24.6)); rear=IP.buffer(-2.2).intersection(box(-60,102.6,60,170))
    fl=front.bounds; diag=Polygon([(-10,-24),(-60,-24),(-60,-90),(-44,-90)]); ribs(0,0,0,0,3.3,0,front.difference(diag.buffer(1.2))); ribs(0,0,0,0,3.3,33,front.intersection(diag)); diag=Polygon([(-60,102),(-12,102),(-46,170),(-60,170)]); ribs(0,0,0,0,3.3,0,rear.difference(diag.buffer(1.2))); ribs(0,0,0,0,3.3,-33,rear.intersection(diag))
    for g in (front,rear): P=np.array(g.buffer(2.).exterior.coords)[:-1]; V=F2(*P.T,np.full(len(P),-1.9)); add('roof_satin',V,turn(V,cap(P),dn),None,None,60,n)
    slot=lambda x0,x1,v0,v1,r:Polygon(rnd([(x0,v0),(x1,v0),(x1,v1),(x0,v1)],r,5))
    lampP=Polygon(rnd([(-41,-20.5),(41,-20.5),(41,0),(-41,0)],[2,2,9,9],5)); sos=slot(-29,29,2.4,28,4); cut=lampP.buffer(.7).union(sos.buffer(.7)); piece('roof_satin',-60,60,-23.4,30.2,cut=cut)
    P=np.array(lampP.exterior.coords)[:-1]; V,F=plate(P[::-1] if outn(P)[1]<0 else P,5,.8,lambda u,v,w:F2(u,v,np.asarray(w)-.8)); add('roof_gloss',V,F,None,None,40,n)
    # SOS: a clear lid over a red button
    P=np.array(slot(-23,25,5,25.6,3).exterior.coords)[:-1]; P=P if outn(P)[1]>0 else P[::-1]; V,F=plate(P,5,1.4,lambda u,v,w:F2(u,v,np.asarray(w)-1.6)); add('sos_red',V,F,None,None,40,n)
    P=np.array(sos.exterior.coords)[:-1]; P=P if outn(P)[1]>0 else P[::-1]; V,F=rings(P,[(0,-7),(0,-.6),(.5,.6),(1.4,1.),(2.6,.9),(3.6,.2),(3.8,-3)],F2,dn); add('roof_satin',V,F,None,None,45,n); V,F=plate(P,2,.8,lambda u,v,w:F2(u,v,np.asarray(w)+1.1)); add('sos_lid',V,F,None,None,40,n)
    # keys left and right of the open tray
    tray=slot(-16,16,33.4,97.6,3.5); 
    for s in (-1,1):
        for v0,v1 in ((31.6,65.4),(66.6,100.4)): piece('roof_satin',*sorted((s*17.6,s*60)),v0,v1,r=1.4,w=.9)
    P=np.array(tray.exterior.coords)[:-1]; P=P if outn(P)[1]>0 else P[::-1]; V,F=rings(P,[(0,.6),(.6,.9),(1.2,.4),(1.6,-3),(2.6,-24)],F2,dn); F=F; add('roof_gloss',V,orient(V,F,rc(0,65,0)),None,None,40,n); q=F2(*(P*.97+[0,1.9]).T,np.full(len(P),-23.)); add('gap',q,turn(q,cap(P),dn),None,None,60,n)
    V,F=grid(np.array([F2(*OUT(24).T,np.full(48,-6.)),F2(*OUT(44).T,np.full(48,-6.))]),True); add('gap',V,turn_ring(V,F,dn),None,None,60,n)
    # the two reading lamps in the ring
    for s in (-1,1):
        t=np.linspace(0,2*np.pi,28,endpoint=False); e=lambda r,w:rc(s*66.6+8.2*r*np.cos(t),-9+13.4*r*np.sin(t),w-.45*(8.2*r*np.cos(t)*s)); V=np.r_[e(1.,-4.2),e(.97,-2.4),e(.8,-1.5),e(.4,-1.),rc([s*66.6],[-9],[-.9])]; F=np.r_[grid(np.zeros((4,28,3)),True)[1],np.array([(84+i,84+(i+1)%28,112) for i in range(28)])]; add('lamp_lens',V,turn_ring(V,F,dn),None,None,50,n); V=np.r_[e(1.14,-4.4),e(1.08,-2.3),e(1.,-2.5)]; add('roof_dark',V,turn_ring(V,grid(np.zeros((3,28,3)),True)[1],dn),None,None,50,n)
    # what is printed on it
    q=lambda x0,x1,v0,v1,w:F2(np.array([x1,x1,x0,x0],float),np.array([v1,v0,v0,v1],float),np.full(4,float(w)))
    cell(add,'sos',q(-14,16,7,23,1.3),dn,n); cell(add,'airbag',q(-38,38,-19.5,-1,-.6),dn,n)
    for k,(x0,x1,v0,v1) in dict(k0=(-55,-19,36,62),k1=(-52,-19,70,96),k2=(19,55,36,62),k3=(19,52,70,96)).items(): cell(add,k,q(x0,x1,v0,v1,1.05),dn,n)
def turn_side(V,F,s=1):
    c=V.mean(0); k=V[F].mean(1); m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return F if ((k-c)*m).sum()*s>0 else F[:,::-1]
# ---- one sheet of small print: name -> x, y, w, h in the picture (1024 x 1024)
SHEET=dict(sos=(0,0,300,160),airbag=(0,170,608,148),k0=(0,330,288,208),k1=(300,330,264,208),k2=(576,330,288,208),k3=(0,550,264,208),visor=(310,546,640,474),abag=(640,0,320,70),tether=(640,80,300,120),vmark=(0,780,240,60),press=(640,210,200,90),tyre=(0,860,300,150))
def cell(add,name,q,toward,n='cabin'):
    """a printed patch; q: corners upper left, lower left, lower right, upper right as you read it"""
    x,y,w,h=SHEET[name]; uv=np.array([(x+2,y+2),(x+2,y+h-2),(x+w-2,y+h-2),(x+w-2,y+2)])/1024.; q=np.asarray(q,float); F=np.array([(0,1,2),(0,2,3)]); add('dec_roof',q,turn(q,F,toward),None,uv,60,n)
def mirror(add):
    # the glass keeps its aim at the driver; its place is read from three photographs
    mc=np.array([-2.,-683.,1039.]); R=rot(rx=-1.,rz=-18); P=rnd([(-116,-27),(116,-27),(128.5,28.5),(-128.5,28.5)],[17,17,11,11],8); n='mirror'
    def shell(X): q=loc(X,mc,R); b=np.maximum(-q[...,1],0); return smax(poly2(q[...,0],q[...,2],P)+.0075*b*b,np.abs(q[...,1]+12)-16,6.)
    add('hard_roof',*solid(shell,mc-[146,82,46],mc+[146,72,46],2.6,.19),None,40,n)
    f_=lambda u,v,w:np.stack([u,np.asarray(w,float),v],-1)@R.T+mc; V,F=rings(P,[(-.4,1.),(.2,4.6),(1.2,5.4),(2.4,5.2),(2.9,4.5)],f_,(0,1,0)); add('mirror_rim',V,F,None,None,60,n)
    no,_=outn(P); q=f_(*(P-no*2.7).T,np.full(len(P),4.7)); add('mirror',q,turn(q,cap(P),(0,1,0)),None,None,60,n)
    # buttons underneath
    for x,w,m in ((-44,8,'roof_gloss'),(-31,15,'hard_roof'),(-19,6,'roof_gloss')): add(m,*boxm(mc+R@[x+36,-9,-28.4],(w,10,4.6),1.8,R),None,40,n)
    add('roof_gloss',*boxm(mc+R@[34,-9,-27.6],(48,11,3.),1.2,R),None,40,n)
    # ball joint, stalk and the camera housing behind, tight against the glass
    c0=np.array([-7.,-722.,1101.]); add('trim_black',*solid(lambda X:smin(smin(capsule(X,mc+[0,-20,6],mc+[-2,-32,30],11,13),L(X-mc-[-2,-34,33])-15.5,4),capsule(X,mc+[-2,-34,33],c0+[0,-4,22],12,17),5),np.array([-34,-760,1030]),np.array([30,-690,1136]),2.8,.17),None,40,n)
    nn=nz([0,.47,-.88]); tt=nz([0,-.88,-.47]); Rh=np.stack([[1,0,0],tt,nn],1); C=np.array([-45.,-757.,1127.]); H=rnd([(-134,-88),(-108,98),(56,104),(96,40),(127,-88)],[14,30,40,60,14],8)
    def dep(q): return 47-.10*np.maximum(-q[...,1],0)-.0009*(q[...,0]+4)**2
    def hous(X): q=loc(X,C,Rh); w=q[...,2]; return smax(poly2(q[...,0],q[...,1],H)*.94+.30*np.maximum(w,0),w-dep(q),13.)
    add('hard_roof',*solid(lambda X:smax(hous(X),-(loc(X,C,Rh)[...,2]-2),7.),C-[150,130,100],C+[150,130,70],3.6,.2),None,40,n)
    P2=lambda u,v,e=.35:C+np.stack([u,v,0*u],-1)@Rh.T+nn*(dep(np.stack([u,v,0*u],-1))+e)[...,None]
    for a,b in (((-26,-80),(-22,62)),((48,-80),(30,62))): t=np.linspace(0,1,8); V,F=ribbon(P2(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),1.1,nn); add('gap',V,F,None,None,60,n)
    t=np.linspace(-22,30,6); V,F=ribbon(P2(t,0*t+62),1.1,nn); add('gap',V,F,None,None,60,n)
    for i in range(8): u=np.linspace(-84,-56,4)+i*.6; V,F=ribbon(P2(u,0*u-34+i*7.4+.10*(u+70),.45),2.9,nn); add('gap',V,F,None,None,60,n)
def bpillar(add,sym):
    RT=lambda h,w,r=None:rnd([(-w,-h),(w,-h),(w,h),(-w,h)],(w if r is None else r)*.985,8)
    IN=(-1,0,0)
    def sect(z,front=1):
        x,a,b=float(bx(z)),float(bf(z)),float(br(z)); P=[(x+52,a-20),(x+26,a-17),(x+9,a-6),(x+.5,a+9),(x-1.5,(a+b)/2),(x+.5,b-11),(x+10,b+5),(x+26,b+12),(x+52,b+14)]; q=rnd(P,[0,9,9,13,60,14,9,9,0],3,False); return np.c_[q,np.full(len(q),z)]
    def body(m,zz,rim=()):
        S=[sect(z) for z in zz]
        for k,(i,d) in enumerate(rim): S[i]=S[i]+[d,0,0]
        V,F=grid(np.array(S)); F=orient(V,F,(-900,60,700))
        if zz[0]>700>zz[-1]: a=rad(5.8); h=RT(79.2,25.8); V,F=punch(V,F,np.c_[90.5+h[:,0]*np.cos(a)+h[:,1]*np.sin(a),633+h[:,1]*np.cos(a)-h[:,0]*np.sin(a)])
        sym(m,V,F,None,'box',45)
    z1=lambda y:1121.6; up=np.r_[1127,1121,1112,np.linspace(1096,806,11),794,791.6,790.4]; body('trim_cloth',up,((-2,.8),(-1,2.6))); lo_=np.r_[789.6,788.4,786,np.linspace(772,482,9),475.4,474.2,473.2]; body('trim_low',lo_,((0,2.4),(1,.7),(-2,.7),(-1,2.4))); lo2=np.r_[472.4,471.4,469,455,436,434.8,434]; body('trim_low',lo2,((0,2.4),(1,.7),(-2,.7),(-1,2.4))); lo3=np.r_[433.2,432,430,np.linspace(415,-12,8)]; body('trim_low',lo3,((0,2.4),(1,.7)))
    S=[]; 
    for zz in (790.,472.8,433.6): V,F=grid(np.array([sect(zz-6)+[3,0,0],sect(zz+6)+[3,0,0]])); sym('gap',V,orient(V,F,(-900,60,700)),None,None,60)
    n0=lambda z:nz([-1,0,(bx(z+4)-bx(z-4))/8])
    on=lambda y0,z0,a:(lambda u,v,w:(lambda y,z:np.stack([bx(z)-1.3*(1-((y-(bf(z)+br(z))/2)/60)**2)-np.asarray(w)*.97,y,z-np.asarray(w)*.25*0],-1))(y0+np.asarray(u)*np.cos(a)+np.asarray(v)*np.sin(a),z0+np.asarray(v)*np.cos(a)-np.asarray(u)*np.sin(a)))
    # the long oval panel that carries the belt loop, and its shut line
    P=rnd([(-60,-90),(60,-90),(60,90),(-60,90)],59,9); f=on(62,937,rad(-2.)); V,F=plate(P,3.,1.2,lambda u,v,w:f(u,v,np.asarray(w)+.9),3,inner=(.86,.7,.5,.25)); sym('trim_cloth',V,F,None,'box',45); p=f(*(np.r_[P,P[:1]]*[1.014,1.009]).T,np.full(len(P)+1,.15)); V,F=ribbon(p,1.7,IN); sym('gap',V,F,None,None,60)
    # belt loop: a domed hood with a round height button on it, the slot underneath
    c=np.array([bx(930)-2,54.,931.]); 
    def hood(X):
        q=X-c; z=q[...,2]; tp=1-.16*ss(-z,-10,38); rx,ry=37*tp,42*tp; d=(np.sqrt((q[...,0]/rx)**2+(q[...,1]/ry)**2)-1)*rx; d=smax(d,z-37-.10*q[...,0],27.); d=smax(d,-(z+37),5.)
        return smax(d,-(capsule(X,c+[-10,-31,-37],c+[-10,31,-37],12.5)),3.)
    sym('trim_low',*solid(hood,c-[44,48,44],c+[14,48,44],2.8,.15),None,40)
    a_=np.linspace(-1.75,1.75,26); p=np.array([c+[-37.2*np.cos(t),42.2*np.sin(t),12.] for t in a_]); V,F=grid(np.stack([p+[0,0,-.8],p+[0,0,.8]],1)); sym('gap',V,orient(V,F,c+[-300,0,0]),None,None,70)
    h=c+[-3,0,-37]; V,F=grid(np.array([[h+[x*1.,y,z] for y in (-36,-20,0,20,36)] for x,z in ((4,16),(-16,13),(-18,8))])); sym('gap',V,orient(V,F,h+[-60,0,-40]),None,None,60)
    sym('roof_dark',*solid(lambda X:smin(capsule(X,h+[-8,-32,-1],h+[-8,32,-1],3.6),smin(capsule(X,h+[-8,-32,-1],h+[4,-36,6],3.4),capsule(X,h+[-8,32,-1],h+[4,36,6],3.4),2),2),h-[16,44,8],h+[12,44,14],1.8,.08),None,40)
    # webbing down to the anchor by the seat, a second layer behind it on the way back up, the parked tongue
    path=curve([(653,54,906),(655,50,880),(669,37,800),(684,18,700),(691,2,620),(693,-32,540),(693,-66,450),(692,-98,330),(690,-126,190),(688,-140,96)],30); al=nz([.04,.93,-.30]); V,F=web(path,al,47.); sym('belt',V,F,None,'box',50); V,F=web(path[:26]+[3.6,3,0],al,47.); sym('belt',V,F,None,'box',50)
    i=17; c=path[i]; t=nz(path[i-1]-path[i+1]); b=nz(np.cross(t,nz(np.cross(t,al)))*-1); nn=nz(np.cross(b,t)); nn=nn if nn[0]<0 else -nn; R=np.stack([b,t,nn],1); sym('trim_black',*solid(lambda X:(lambda q:smax(smin(rbox(q-[0,2,0],(64,20,11),5),rbox(q-[0,-10,2],(30,18,8),3.6),4),-rbox(q-[0,4,0],(51,4.6,40),2.),.8))(loc(X,c,R)),c-42,c+42,2.2,.17),None,40)
    sym('trim_satin',*boxm(c+R@[0,-29,2],(23,26,2.4),1.1,R),None,40); sym('gap',*boxm(c+R@[0,-32,2.8],(11,8,1.8),.6,R),None,40)
    sym('trim_black',*boxm((688,-142,82.),(20,62,38),7),None,40)
    # AIR BAG embossed high up
    q=lambda s:np.array([(s*(bx(z)-1.9),y,z) for y,z in (((52,1103),(52,1092),(104,1092),(104,1103)) if s<0 else ((104,1103),(104,1092),(52,1092),(52,1103)))])
    for s in (-1,1): cell(add,'abag',q(s),(-s,0,0))
    # ---- the long oval air vent low on the pillar
    f=on(90.5,633.,rad(5.8)); IN2=np.array([-1.,0,0])
    P=RT(80,26.6); I_=RT(66.5,20.2); I_=I_[[int(np.argmin(np.abs(np.arctan2(I_[:,1]*.4,I_[:,0])-np.arctan2(p[1]*.4,p[0])))) for p in P]] if len(I_)!=len(P) else I_
    V,F=rings(P,[(-1.3,.1),(-.7,-3.)],f,IN2); sym('gap',V,F,None,None,60)
    V,F=grid(np.array([f(*(P*(1-t)+I_*t).T,np.full(len(P),float(w))) for t,w in ((-.02,.2),(.0,2.6),(.06,4.3),(.16,4.9),(.30,4.2),(.60,.2),(.92,-4.),(1.,-5.6))]),True); sym('trim_satin',V,turn_ring(V,F,IN2),None,None,60)
    V,F=grid(np.array([f(*I_.T,np.full(len(P),float(w))) for w in (-5.6,-22)]),True); sym('trim_gloss',V,orient(V,F,f(0,0,20)),None,None,60); q=f(*I_.T,np.full(len(I_),-19.)); sym('gap',q,turn(q,cap(I_),IN2),None,None,60)
    lo_=np.array([(x,y) for x,y in RT(76,22.6) if y<-39.9]); lo_=np.r_[lo_,[(22.1,-37),(-22.1,-37)]] if lo_[0,0]<0 else np.r_[lo_,[(-22.1,-37),(22.1,-37)]]
    A=np.arctan2(lo_[:,1]+55,lo_[:,0]); lo_=lo_[np.argsort(A)]; V,F=plate(lo_,14,2.2,lambda u,v,w:f(u,v,np.asarray(w)+2.6-.0016*np.asarray(u)**2),3); sym('trim_satin',V,F,None,None,45)
    Q=rnd([(-13,-61),(13,-61),(13,-53),(-13,-53)],3.9,5); V,F=rings(Q,[(-.8,2.4),(0,3.1),(.5,2.4),(.9,-1)],f,IN2); sym('trim_satin',V,F,None,None,45); V,F=plate(Q*[.95,.86]+[0,-8],2,.5,lambda u,v,w:f(u,v,np.asarray(w)+2.75)); sym('gap',V,F,None,None,45)
    for i in range(9): V,F=plate(np.array([(-10.4+i*2.6,-59.4),(-9.2+i*2.6,-59.4),(-9.2+i*2.6,-54.6),(-10.4+i*2.6,-54.6)]),1.,.3,lambda u,v,w:f(u,v,np.asarray(w)+3.5),2); sym('trim_black',V,F,None,None,45)
    for i,u in enumerate((-15.4,-8.,0,8.,15.4)):
        hh=lambda u:np.interp(abs(u),[0,9,15.4,20],[64.5,62,54,44]); V=np.array([f(u+du,v,w) for du,w in ((-.9,-2.6),(-.5,-.8),(.5,-.8),(.9,-2.6),(1.,-17),(-1.,-17)) for v in (-38.,float(hh(u)))]); S=V.reshape(6,2,3); V,F=tube(S.transpose(1,0,2)); sym('trim_vane',V,F,None,None,40)
    V,F=plate(rnd([(-4.6,-17),(4.6,-17),(4.6,17),(-4.6,17)],2.,4),13,1.6,lambda u,v,w:f(u,v-4,np.asarray(w)+3.6)); sym('trim_satin',V,F,None,None,45); 
    for v in (-38,38): V,F=plate(rnd([(-22,v-.9),(22,v-.9),(22,v+.9),(-22,v+.9)],.5,2),10,.4,lambda u,v,w:f(u,v,np.asarray(w)-7.)); sym('trim_vane',V,F,None,None,40)

# ------------------------------------------------------------------ rear bench. Seams (measured) as x over s; s = y on the cushion, z on the backrest
def prof(P,r,s0,k,n=9):
    """an open side view (y, z) with rounded corners as a function of s; s runs straight along the k-th leg by its own measure"""
    q=rnd(P,r,n,False); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; f=lambda t:np.stack([np.interp(t,d,q[:,i]) for i in (0,1)],-1); return f,d,q
def panel(bL,bR,ss_,at,puff,nu,sink=1.,pw=3.2,lim=70.,dip=None):
    """upholstery between two seams: at(x, s) -> surface point and its outward normal; swells between the seams and dives into them"""
    S=[]; u=np.r_[0,.02,np.linspace(.07,.93,nu),.98,1]; 
    for s in ss_:
        a,b=float(bL(s)),float(bR(s)); w=max(b-a,.01); x=a+u*w; p,n=at(x,s); h=puff*min(1,w/lim)*(1-np.abs(2*u-1)**pw)-sink*min(1,w/12)*np.exp(-(np.minimum(u,1-u)*w/2.6)**2); h=h if dip is None else h+dip(x,s); S.append(p+n*h[:,None])
    return np.array(S)
def bench(add,sym):
    n='rear'; UP=(0,-300,900)
    zt=lambda y:345-.18*(y-350)
    # ---- cushion: side view from the back edge forward, over the rounded front, down to the floor
    q=rnd([(815,zt(815)),(303,zt(303)),(318,196),(332,120)],[0,58,40,0],9,False); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; ds=lambda y:775-np.asarray(y,float)
    tn=np.gradient(q,d,axis=0); nn=np.c_[tn[:,1],-tn[:,0]]*-1; nn=nn/np.linalg.norm(nn,axis=1)[:,None]; nn=nn if nn[0,1]>0 else -nn
    rise=pc([(0,4),(120,3),(178,1),(250,-9),(330,-15),(430,-12),(500,-2),(570,9),(620,8),(650,0),(690,-30)]); back=pc([(0,0),(440,0),(520,6),(580,20),(630,44),(660,72),(690,118)])
    def at(x,s):
        t=815-s; p=np.array([np.interp(t,d,q[:,i]) for i in (0,1)]); m=np.array([np.interp(t,d,nn[:,i]) for i in (0,1)]); m/=np.linalg.norm(m); X=np.abs(x); f=ss(s,150,330); h=rise(X)*(.35+.65*f)*(1-.55*ss(s,560,760)*(X>180)); g=back(X)*(1-ss(s,330,560)); return np.c_[x,p[0]+m[0]*h+g,p[1]+m[1]*h-.10*g],np.broadcast_to([0,*m],(len(x),3))
    sv=np.r_[812,750,715,690,671,np.linspace(645,390,8),np.linspace(360,215,10),170,100]; clampv=lambda T:(lambda f:lambda s:f(np.clip(s,300,775)))(pc(T))
    mR=clampv([(300,137),(600,134),(700,128),(775,124)]); mL=clampv([(300,-147),(600,-144),(700,-137),(775,-132)]); bR=clampv([(300,182),(400,178),(650,160),(775,150)]); bL=clampv([(300,-195),(350,-200),(480,-215),(600,-250),(700,-265),(775,-270)])
    A_=clampv([(300,184),(372,186),(400,205),(420,240),(460,249),(520,250),(620,238),(700,225),(775,214)]); B_=clampv([(300,553),(350,548),(370,532),(430,476),(480,440),(580,390),(700,366),(775,360)]); C_=clampv([(300,556),(350,549),(430,520),(550,480),(700,440),(775,425)]); D_=clampv([(300,600),(350,632),(400,645),(620,645),(700,598),(775,560)]); E_=clampv([(300,622),(340,660),(400,680),(520,684),(640,676),(700,650),(775,612)])
    neg=lambda f:(lambda s:-f(s)); lo_=lambda f,g:(lambda s:np.minimum(f(s),g(s))); hi_=lambda f,g:(lambda s:np.maximum(f(s),g(s)))
    # hollows round the buckles: a wide round one on the left (piped), a narrow one on the right; outlines in (x, y), open to the rear under the backrest
    HO=[rnd([(-184,790),(-184,676),(-70,676),(-64,790)],[0,30,46,0],9,False),rnd([(118,790),(116,664),(178,672),(178,790)],[0,24,22,0],9,False)]; RM=[[],[]]
    def put(m,a,b,puff,nu,dip=None):
        V,F=grid(panel(a,b,sv,at,puff,nu)); F=orient(V,F,(0,-600,1600))
        if dip:
            V=V[:,[2,0,1]]
            for i,h in enumerate(HO): V,F=punch(V,F,h); RM[i].append(V)
            V=V[:,[1,2,0]]
        add(m,V,F,None,'box',38,n)
    pock=True
    put('rear_lea',mL,mR,6,9,dip=pock); put('rear_lea',mR,bR,5,5,dip=pock); put('rear_lea',bL,mL,6,5,dip=pock)
    A2=hi_(A_,bR); put('rear_alc',bR,A2,3.5,4,dip=pock); put('rear_alc',A2,B_,5,8); put('rear_alc',B_,C_,3.5,3); put('rear_lea',C_,D_,8,6); put('rear_lea',D_,E_,4,2)
    AL=lo_(neg(A_),lambda s:bL(s)-1); put('rear_alc',AL,bL,3.5,3); put('rear_alc',neg(B_),AL,5,8); put('rear_alc',neg(C_),neg(B_),3.5,3); put('rear_lea',neg(D_),neg(C_),8,6); put('rear_lea',neg(E_),neg(D_),4,2)
    from scipy.ndimage import gaussian_filter1d
    for h,v in zip(HO,RM):
        h=np.concatenate([np.linspace(h[i],h[i+1],max(2,int(np.hypot(*(h[i+1]-h[i]))/6)),endpoint=False) for i in range(len(h)-1)]); h=h[h[:,1]<727]; v=np.concatenate(v); dd=np.hypot(v[:,None,1]-h[None,:,0],v[:,None,2]-h[None,:,1]); j=dd.min(1)<.6; v=v[j]; t=np.r_[0,np.cumsum(np.hypot(*np.diff(h,axis=0).T))]
        tv=t[dd[j].argmin(1)]; o=np.argsort(tv); z=gaussian_filter1d(np.interp(t,tv[o],v[o,0]),1.2); g=np.gradient(h,axis=0); g/=np.hypot(*g.T)[:,None]; u=np.c_[g[:,1],-g[:,0]]; u=u if ((h.mean(0)-h)*u).sum()>0 else -u           # u: into the hollow
        P=lambda a,dz:np.c_[h+u*a,z+dz]; V,F=grid(np.stack([P(-2.6,-1.6),P(-2.2,.6),P(-.9,1.7),P(.7,1.6),P(1.9,.4),P(2.2,-1.6),P(2.6,-12),P(4,-26),P(9,-46)],1)); c=np.r_[h.mean(0),900]; add('rear_lea',V,orient(V,F,c),None,'box',50,n)
        b=P(8,-45); V=np.r_[b,[[*h.mean(0),z.mean()-45]]]; F=np.array([[i,i+1,len(b)] for i in range(len(b)-1)]+[[len(b)-1,0,len(b)]]); add('gap',V,orient(V,F,c),None,None,40,n)
    for s_ in (-1,1):         # cushion ends
        S=[]
        for s in sv: p,m=at(np.array([s_*float(E_(s))]),s); p=p[0]; S.append([p,p+[s_*7,2,-5],p+[s_*10,4,-16],[p[0]+s_*6,p[1]+6,min(p[2]-30,190)],[p[0]-s_*6,p[1]+8,96]])
        V,F=grid(np.array(S)); add('rear_lea',V,orient(V,F,(s_*3000,300,600)),None,'box',45,n)
    # plain carpet riser below the cushion
    V,F=grid([[(x,336+.00016*max(abs(x)-420,0)**2,z) for x in np.linspace(-650,650,15)] for z in (124,30,-30)]); add('rear_carpet',V,orient(V,F,(0,-600,100)),None,'box',45,n)
    # ---- backrest: front plane, rounded top, a little way down the back
    ty=lambda z:745+(z-318)*.5; Q=rnd([(ty(236),236),(ty(806),806),(1172,816),(1160,790)],[0,64,34,0],10,False); D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; Tn=np.gradient(Q,D,axis=0); Nn=np.c_[-Tn[:,1],Tn[:,0]]; Nn/=np.linalg.norm(Nn,axis=1)[:,None]; Nn=Nn if Nn[0,0]<0 else -Nn; kz=1/np.sqrt(1.25)
    fwd=lambda X,s:np.interp(X,[0,100,150,215,240,330,400,482,530,574,612,636,650],[8,8,8,2,-8,-24,-32,-36,-28,-15,4,0,-18])*ss(s,250,400)*(1-ss(s,640,850)*(X>130)*.92)*(1-ss(s,850,960))-9*ss(s,850,960)
    def bt(x,s):
        t=(s-236)/kz; p=np.array([np.interp(t,D,Q[:,i]) for i in (0,1)]); m=np.array([np.interp(t,D,Nn[:,i]) for i in (0,1)]); m/=np.linalg.norm(m); X=np.abs(x); h=fwd(X,s); dr=30*ss(X,560,650)**2*ss(s,640,800); return np.c_[x,p[0]+m[0]*h,p[1]+m[1]*h-dr],np.broadcast_to([0,*m],(len(x),3))
    top=236+D[-1]*kz; sb=np.r_[240,290,330,365,390,396,402,np.linspace(430,675,8),686,690,694,720,750,np.linspace(778,top,10)]; cl=lambda T:(lambda f:lambda s:f(np.clip(s,300,900)))(pc(T))
    m0=cl([(300,98),(420,104),(700,108),(790,102),(900,100)]); m1=cl([(300,170),(330,196),(430,214),(560,232),(690,214),(760,222),(900,226)]); m2=cl([(300,-124),(900,-124)]); m3=cl([(300,-136),(900,-136)])
    f1=cl([(300,366),(480,370),(590,366),(690,352),(900,350)]); f2=cl([(300,474),(500,479),(690,482),(900,482)]); f3=cl([(300,518),(470,522),(504,525),(538,530),(572,539),(606,552),(639,563),(685,575),(750,594),(790,603),(900,606)]); f4=cl([(300,632),(500,640),(700,644),(800,636),(900,632)])
    def pb(m,a,b,puff,nu,s0=0,s1=9999,**k):
        sv_=sb[(sb>=s0)&(sb<=s1)]; V,F=grid(panel(a,b,sv_,bt,puff,nu,**k)); add(m,V,orient(V,F,(0,-600,900)),None,'box',38,n)
    arm=lambda x,s:-5*np.exp(-((s-396)/5.)**2)
    pb('rear_lea',neg(m0),m0,7,6,dip=arm); pb('rear_lea',m0,m1,6,4); pb('rear_lea',m2,neg(m0),2,1); pb('rear_lea',neg(m1),m3,6,4); 
    V,F=grid([[bt(np.array([x]),s)[0][0]+[0,14,0] for x in (-137,-123)] for s in sb]); add('gap',V,orient(V,F,(0,-600,900)),None,None,60,n)
    yo=lambda x,s:-2.2*np.exp(-((s-690)/2.6)**2)
    for g in (1,-1):
        o=(lambda a,b:(a,b)) if g>0 else (lambda a,b:(neg(b),neg(a)))
        pb('rear_alc',*o(m1,f1),3.5,3,s1=691,dip=yo); pb('rear_alc',*o(f1,f2),4,3,s1=691,dip=yo); pb('rear_alc',*o(f2,f3),4,4,s1=691,dip=yo); pb('rear_lea',*o(m1,f3),5,8,s0=689,dip=yo,pw=6); pb('rear_lea',*o(f3,f4),9,9)
        # side of the backrest, back to the shell
        S=[]
        for s in sb:
            p=bt(np.array([g*float(f4(s))]),s)[0][0]; w_=15*(1-ss(s,424,470)); yk=min(956+(p[2]-380)*.517,1172); S.append([p,p+[g*4,6,-2],p+[g*(3.9-w_*.35),15,-2],p+[g*(3.8-w_),26,-2],[p[0]+g*(3-w_),max(p[1]*.5+yk*.5,p[1]+27),p[2]-2],[p[0]-g*(4+w_),max(yk,p[1]+28),p[2]-1]])          # the lower part steps in under the bolster
        V,F=grid(np.array(S)); add('rear_lea',V,orient(V,F,(g*3000,900,600)),None,'box',45,n)
        # the twin blue seams on the outer bolsters
        sc=np.linspace(800,322,140); kc=5+15*ss(sc,458,488); q_=np.c_[kc,sc]; tq=np.gradient(q_,axis=0); tq/=np.hypot(*tq.T)[:,None]
        for e in (-4.5,4.5): u_=q_+np.c_[-tq[:,1],tq[:,0]]*e; p=np.array([bt(np.array([g*float(f4(s))]),s)[0][0]+[g*(float(np.interp(k,[0,6,30],[0,4,3.8]))+.7),k,-2.] for k,s in u_]); add('stitch',p,None,None,'stitch',np.array([g,-.1,0.]),n)
    # belt guide on the shoulder, webbing down to its buckle
    c=bt(np.array([176.]),806)[0][0]; add('trim_black',*solid(lambda X:smax(rbox(loc(X,c+[0,16,3],rot(rx=8)),(84,58,16),7),-rbox(loc(X,c+[0,4,10],rot(rx=8)),(56,9,30),3),1.),c-[52,32,14],c+[52,56,24],3.,.1),None,40,n)
    # ---- two buckles standing in the hollows, broad sides to left and right, a red key across the top; the middle belt is plugged into the left one
    for i,(t_,e) in enumerate((((-153.,698.,303.),(.06,-.36,.93)),((152.,708.,303.),(-.06,-.36,.93)))):
        t_=np.array(t_); e=nz(e); w=nz(np.cross([1.,0,0],e)); w=w if w[1]>0 else -w; u=np.cross(w,e); R=np.stack([w,e,u],1); c=t_-R@[0,31,0]
        add('trim_black',*solid(lambda X:(lambda q:smax(rbox(np.stack([q[...,0]*(1-.0012*(q[...,1]-32)),q[...,1],q[...,2]],-1),(47,64,22),6),-rbox(q-[0,33,0],(38,9,12),2.5),1.))(loc(X,c,R)),c-46,c+46,3.,.18),None,40,n)
        k=c+R@[0,30.4,0]; add('belt_red',*boxm(k,(36.4,6,10.6),2.2,R),None,40,n)
        if i==0: add('trim_satin',*boxm(k+R@[0,17,-7.2],(43,32,2.6),1.,R),None,40,n); add('trim_black',*solid(lambda X:(lambda q:smax(rbox(q,(62,17,11),5),-rbox(q-[0,2.6,0],(50,3.8,40),1.6),1.))(loc(X,k+R@[0,38,-6.],R)),k+R@[0,38,-6.]-38,k+R@[0,38,-6.]+38,2.6,.14),None,40,n); BE=k+R@[0,42,-6.]; Bw=w
    P=[]
    for s,x in ((800,174),(770,171),(700,160),(620,136),(540,92),(470,34)): p,m=bt(np.array([float(x)]),s); P.append(p[0]+m[0]*(18 if s<790 else 6))
    P+= [BE*.55+P[-1]*.45+[0,-6,0],BE]; p=curve(P,64); g_=np.gradient(p,axis=0); ac=np.array([nz(np.cross(t,[0,-.9,.5])) for t in g_]); q_=ss(np.linspace(0,1,len(p)),.68,.97)[:,None]; Bw=Bw if Bw@ac[-1]>0 else -Bw; ac=ac*(1-q_)+Bw*q_; ac/=np.linalg.norm(ac,axis=1)[:,None]; V,F=web(p,ac,47.); add('belt',V,F,None,'box',50,n)
    # outer belts: down from the pillar behind the bolsters to the gap beside the cushion
    for g in (-1,1):
        p=curve([(g*722,1047,900),(g*713,1037,860),(g*700,1006,770),(g*692,958,650),(g*689,926,550),(g*685,895,400),(g*682,885,290),(g*680,880,222)],24); ac=np.array([nz(np.cross(t,[g,0,0])) for t in np.gradient(p,axis=0)]); V,F=web(p,ac,47.); add('belt',V,F,None,'box',50,n)
        c=np.array([g*726,1049,905.]); Ra=rot(rx=-32); add('trim_black',*boxm(c,(15,82,42),7,Ra,4),None,40,n); add('gap',*boxm(c-[g*.6,0,0],(15,64,24),6.5,Ra,3),None,40,n)          # guide in the pillar trim
    # ---- headrests: low wedges that hang over the front edge of the backrest; side view measured in K37, height checked in O58 and U21
    for x,w,H in ((-360,238,[(1133,836),(1120,826),(976,765),(957,772),(947,806),(957,836),(1016,903),(1036,911),(1064,908)]),(0,196,[(1133,834),(1120,824),(1006,808),(985,816),(975,842),(984,868),(1024,901),(1040,908),(1066,904)]),(360,238,None)):
        P=np.array(H if H else P0_,float); P0_=H if x<0 else P0_; w2=w/2; cc=np.array([1046.,848.]); e_=np.roll(P,-1,0)-P; nn_=np.c_[e_[:,1],-e_[:,0]]/np.hypot(*e_.T)[:,None]; nn_=nn_*np.sign(((P-cc)*nn_).sum(1))[:,None]; dd_=(P*nn_).sum(1); rr=(4,10,16,16,16,16,14,14,6)
        def rest(X,x=x,w2=w2,nn_=nn_,dd_=dd_):
            a=np.abs(X[...,0]-x); y=X[...,1]-13*np.clip(a/w2,0,1.1)**4*ss(-X[...,1],-1090,-1000); z=X[...,2]; d=nn_[0,0]*y+nn_[0,1]*z-dd_[0]
            for i in range(1,len(dd_)): d=smax(d,nn_[i,0]*y+nn_[i,1]*z-dd_[i],rr[i])
            return smax(d,a-w2+.06*(z-810),12)
        sx=lambda z:w2-17-.06*(z-810)
        f_=lambda X:rest(X)+1.6*np.exp(-((np.abs(X[...,0]-x)-sx(X[...,2]))/2.)**2); add('rear_lea',*solid(f_,np.array([x-w2-6,936,755]),np.array([x+w2+6,1144,920]),4.9,.24),'box',44,n)
        for g in (-1,1):      # seam thread round the end panel
            L_=[]
            for a_ in np.linspace(-.05,4.05,60):
                u_=np.array([np.cos(a_),np.sin(a_)]); lo,hi=10.,150.
                for _ in range(24):
                    m=(lo+hi)/2; q=cc+u_*m; p=np.array([x+g*(sx(q[1])-3.4),*q]); lo,hi=(m,hi) if rest(p[None])[0]<.4 else (lo,m)
                L_.append(p)
            add('stitch',np.array(L_),None,None,'stitch',np.array([g*.35,-.7,.6]),n)
        for g in (-1,1): o=np.array([x+g*58,1092,818.]); V,F=tube(sweep(np.array([o+[0,-4,30],o+[0,3,-20]]),6.,12,1,(1,0,0))); add('trim_satin',V,F,None,None,60,n); add('trim_black',*solid(lambda X:cyl(loc(X,o,np.eye(3)),15,12,4,2),o-20,o+20,2.8,.1),None,40,n)
AP=np.array([(0,1350,1155),(140,1336,1154),(272,1318,1150),(420,1296,1128),(505,1290,1104),(556,1310,1070),(592,1362,1015),(613,1424,960),(629,1520,898),(635,1600,842),(635,1690,784),(628,1756,736),(600,1812,697),(570,1860,664),(552,1933,616),(546,1999,545),(541,2034,460),(520,2046,395),(465,2050,352),(300,2050,338),(0,2050,332)],float)       # edge of the tailgate opening (half, measured to 10-15 mm)
def boot(add,sym):
    n='rear'; A=spl(AP); ta=np.linspace(0,1,36); a=A(ta); EYE=(0,1300,700)
    loop=np.r_[a,(a[1:-1]*[-1,1,1])[::-1]]; t=np.roll(loop,-1,0)-np.roll(loop,1,0); t/=np.linalg.norm(t,axis=1)[:,None]; inn=nz([0,-.62,-.3])-0*t; inn=np.cross(t,np.broadcast_to(nz([0,.78,.62]),t.shape)); inn/=np.linalg.norm(inn,axis=1)[:,None]; c=np.array([0,1660,760.]); inn*=np.sign(((c-loop)*inn).sum(1))[:,None]; ow=np.cross(t,inn); ow*=np.sign(ow@np.array([0,.78,.62]))[:,None]
    sec=[(9*np.cos(q),9*np.sin(q)) for q in np.linspace(0,2*np.pi,8)[:-1]]
    S=np.array([loop+inn*u+ow*(w+4) for u,w in sec]); S=np.concatenate([S,S[:,:1]],1); V,F=tube(S.transpose(1,0,2)); add('rubber',V,F,None,None,70,n)
    k=a[(a[:,2]>1050)&(a[:,0]>390)]
    for g in (-1,1): p=k*[g,1,1]; V,F=grid(np.stack([p+[0,-3,-2],p+[g*2,-1,14],p+[g*4,2,27]],1)); add('gap',V,orient(V,F,(0,600,900)),None,'box',50,'roof')          # closes the corner between seal, lining and trim
    # side trims: upper part over the rear door's edge to the opening, lower part with the wheel arch
    CFz=[1090,1062,1032,990,945,880,800,700,600,480,360]; cfx=pc(list(zip(CFz,[694,703,715,727,739,747,751,749,743,736,732]))); cfy=pc(list(zip(CFz,[800,842,876,914,951,987,1008,1012,1012,1010,1008]))); k=np.argsort(AP[4:19,2]); apx=pc(list(zip(AP[4:19,2],AP[4:19,0]))); apy=pc(list(zip(AP[4:19,2],AP[4:19,1])))
    arch=pc([(950,1),(1150,.86),(1400,.72),(1600,.45),(1760,.12),(1860,0)])
    def side(z,m=17):
        t=np.linspace(0,1,m); y=cfy(z)+(apy(z)-6-cfy(z))*t; x=cfx(z)+6+(apx(z)+4-cfx(z)-6)*t-18*np.sin(np.pi*t)*(1-ss(z,900,1090)); d=np.interp(z,[360,430,520,590,650,720],[235,222,170,85,22,0]); x=x-d*arch(y); f=-10*np.exp(-(t/.03)**2); return np.c_[x-f*0,y,np.full(m,float(z))]
    for zz,mt in ((np.r_[1103,1097,1088,np.linspace(1078,812,13),803,801,800.2],'trim_cloth'),(np.r_[799,798.2,796,np.linspace(778,352,17)],'trim_low')):
        S=np.array([side(z) for z in zz]); 
        if mt=='trim_cloth': S[-1]+=[3,0,0]; S[-2]+=[.8,0,0]
        else: S[0]+=[3,0,0]; S[1]+=[.8,0,0]
        V,F=grid(S); sym(mt,V,orient(V,F,(0,1300,800)),None,'box',50,n)
        if mt=='trim_low': V,F=grid(np.array([[(a[0],a[1],a[2]),(a[0]+3,a[1]-3,a[2]),(max(cfx(a[2])+30,a[0]+20),a[1]-3,a[2])] for a in S[:,0]])); sym(mt,V,orient(V,F,(0,0,700)),None,'box',35,n)
    V,F=grid(np.array([[(x,1011,372),(x,1011,236),(x,690,236)] for x in (590,680,772)])); sym('gap',V,orient(V,F,(0,-300,900)),None,None,40,n)         # dark floor of the slot beside the cushion
    V,F=grid(np.array([side(z)+[4,0,0] for z in (806,793)])); sym('gap',V,orient(V,F,(0,1300,800)),None,None,60,n)
    # slatted speaker opening and boot lamp in the side trim
    def on(y,z): 
        s=side(z,60); return np.array([np.interp(y,s[:,1],s[:,0]),y,z])
    P=rnd([(-118,-34),(50,-32),(140,-4),(122,14),(-6,35),(-128,28)],[22,34,12,16,60,22],5); f=lambda u,v,w:np.array([on(1338+a_*1.18,678+b_*1.12)+[-c_,0,0] for a_,b_,c_ in zip(np.ravel(u),np.ravel(v),np.broadcast_to(w,np.shape(np.ravel(u))))]); V,F=rings(P,[(-2.,-.5),(-1.4,1.4),(0,1.8),(1.4,1.2),(1.8,-1)],f,(-1,0,0)); sym('trim_low',V,F,None,None,50,n)
    from shapely.geometry import Polygon,box
    from shapely.affinity import rotate
    from shapely.geometry import LineString
    PP=Polygon(P).buffer(-1.)
    def strips(reg,ang,tt,dt,ws,m,mat):          # bars that follow the curved trim, at an angle, inside a region
        R_=rotate(reg,-ang,origin=(0,0)); ca,sa=np.cos(rad(ang)),np.sin(rad(ang))
        for t in tt:
            q=[]
            for k,w in ws:
                l=R_.intersection(LineString([(-400,t+k),(400,t+k)])); q.append(None if l.is_empty or l.length<2 else (l.bounds[0],l.bounds[2]))
            if all(i is None for i in q): continue
            q=[i or min((j for j in q if j),key=lambda j:j[1]-j[0]) for i in q]; V=np.concatenate([(lambda u:f(u*ca-(t+k)*sa,u*sa+(t+k)*ca,w))(np.linspace(*x_,m)) for (k,w),x_ in zip(ws,q)]).reshape(len(ws),m,3); V,F=grid(V); sym(mat,V,turn(V,F,(-1,0,0)),None,None,40,n)
    strips(PP,0,-28.7+8.35*np.arange(8),4.2,[(-4.17,.35),(4.17,.35)],7,'gap')
    cut=Polygon([(-200,-90),(68,-90),(-28,90),(-200,90)]); bar=[(-1.9,.5),(-1.2,2.3),(1.2,2.3),(1.9,.5)]
    strips(PP.intersection(cut),-3,np.arange(-31,34,7.4),1.9,bar,4,'trim_low'); strips(PP.difference(cut.buffer(3)),-38,np.arange(-26,96,7.4),1.9,bar,3,'trim_low')
    c=on(1556,690)+[-1,0,0]; sym('lamp_lens',*boxm(c,(5,16,46),2.4,rot(rx=36)),None,40,n)
    c=on(1146,413); sym('trim_low',*solid(lambda X:smax(cyl(loc(X,c),17,14,3,0),-rbox(loc(X,c+[-7,0,0],rot(rx=30)),(9,30,4),1.),1.),c-[14,22,22],c+[14,22,22],2.8,.12),None,40,n)
    # load floor, sill plate with its ribs and latch pocket
    fl=lambda y:np.interp(y,[930,1000,1960],[386,384,351]); hw=lambda y:side(fl(y),60)
    ys=np.linspace(932,1968,16); S=[]
    for y in ys: s=side(max(fl(y),361),60); x=np.interp(y,s[:,1],s[:,0])+8; S.append([(u*x,y,fl(y)) for u in np.linspace(-1,1,13)])
    V,F=grid(np.array(S)); V,F=shut(V,orient(V,F,(0,1300,3000)),(0,0,-20)); add('rear_carpet',V,F,None,'box',60,n)
    X=np.linspace(-532,532,41); po=lambda x:ss(np.abs(x),72,92); V,F=grid([[(x,y-(np.abs(x)/532)**6*26,z*1.-(1-po(x))*d) for x in X] for y,z,d in ((1960,347,0),(1962,356,0),(1967,359.5,4),(1990,361,18),(2016,360,24),(2034,355,24),(2044,340,10),(2047,326,0))]); add('trim_low',V,orient(V,F,(0,1500,3000)),None,'box',45,n)
    for x in np.r_[np.arange(130,470,42.)]: sym('trim_low',*boxm((x,1993,361.6),(17,34,3.2),1.5),None,40,n)
    R=rot(rx=0); add('trim_satin',*solid(lambda X:smin(capsule(X,(-12,2010,340),(-12,2010,358),3.4),smin(capsule(X,(12,2010,340),(12,2010,358),3.4),capsule(X,(-12,2010,358),(12,2010,358),3.4),2),2),np.array([-18,2004,334]),np.array([18,2016,364]),1.8,.08),None,40,n)
    # carpeted backs of the seats, split 60:40, with the frames of the child-seat anchors
    yk=lambda z:956+(z-380)*.517
    for x0,x1 in ((-630,-133.),(-127.,630)):
        m=1 if x0<-200 else 0; P=rnd([(x0,372),(x1,372),(x1,812),(x0,812)],[8,8,9 if m else 54,54 if m else 9],7); hole=rnd([((-355 if m else 355)+u*32,610+v*37) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],12,5); f=lambda u,v,w:np.stack([u,yk(np.asarray(v))+np.asarray(w)*.888,v-np.asarray(w)*.459],-1); no,_=outn(P); w9=lambda k,q:f(*q.T,np.full(len(q),float(k)))
        V,F=grid(np.array([w9(-22,P),w9(-5,P),w9(-1.4,P-no*1.4),w9(0,P-no*5)]),True); add('rear_carpet',V,turn_side(V,F),None,'box',50,n); q=np.r_[P-no*5,hole]; V,F=shut(*tiles(P-no*5,[hole],80.,f,(0,1,-.5)),(0,-22,11.4)); add('rear_carpet',V,F,None,'box',60,n)
        V,F=rings(hole,[(-3.5,-.5),(-3,1.8),(-1,2.6),(1.5,1.6),(2.6,-4),(4,-24)],f,(0,1,-.5)); add('trim_black',V,F,None,None,50,n); q=f(*hole.T,np.full(len(hole),-23.)); add('gap',q,turn(q,cap(hole),(0,1,-.5)),None,None,60,n); cx=-355. if m else 355.
        b=f(np.array([cx-27,cx+27.]),np.array([622.,622]),np.array([-9.,-9])); V,F=tube(sweep(b,3.2,10,1,(0,0,1))); add('trim_satin',V,F,None,None,60,n); q=f(np.array([cx-26,cx-26,cx+26,cx+26]),np.array([604.,582,582,604]),np.full(4,-3.)); cell(add,'tether',q[[3,2,1,0]],(0,1,-.5),n); V,F=plate(np.array([(cx-28,578),(cx+28,578),(cx+28,606),(cx-28,606)]),3,1,lambda u,v,w:f(u,v,np.asarray(w)-3.6),2); add('trim_black',V,F,None,None,40,n)
    V,F=grid([[(x,yk(z)-26,z) for x in (-150,-110)] for z in (370,815)]); add('gap',V,orient(V,F,(0,3000,500)),None,None,60,n)
    # tailgate from inside (no photograph of it shut: guessed): window surround, glass, lower panel
    out=A(np.linspace(0,.60,30)); win=spl([(0,1392,1147),(250,1364,1140),(440,1350,1104),(505,1398,1040),(536,1478,966),(548,1558,908),(536,1622,868),(470,1652,850),(240,1674,846),(0,1680,846)]); wi=win(np.linspace(0,.78,30)); rn=np.array([0,.62,.78]); mid=out*.45+wi*.55
    V,F=grid(np.array([out+rn*4+[14,0,0],out+rn*12-[4,0,0],mid+rn*22,wi+rn*22,wi+rn*34])); sym('hard_roof',V,orient(V,F,(0,1100,600)),None,'box',50,n)
    wl=win(np.linspace(.74,1,16)); lo=np.array([(np.interp(p[0],[0,545],[0,632]),1700+(1-(p[0]/545)**2)*24,776) for p in wl]); V,F=grid(np.array([wl+rn*34,wl+rn*22,wl*.5+lo*.5+[0,16,6],lo+[0,14,0]])); sym('hard_roof',V,orient(V,F,(0,1100,700)),None,'box',50,n)
    zz=np.linspace(780,330,14); S=np.array([[(u*(np.interp(z,AP[::-1][2:12,2],AP[::-1][2:12,0]) if z>352 else 520)+u*14,(np.interp(z,AP[::-1][2:12,2],AP[::-1][2:12,1]))+26+(1-u*u)*18,z) for u in np.linspace(-1,1,17)] for z in zz]); V,F=grid(S); add('hard_roof',V,orient(V,F,(0,1100,600)),None,'box',50,n)
    al=win(np.linspace(0,1,40)); al=np.r_[al,(al[1:-1]*[-1,1,1])[::-1]]+rn*30; L_=np.array([[al[i]*(1-u)+(al[(39*2-i)%78]*[1,1,1])*u for u in np.linspace(0,1,9)] for i in range(40)]); V,F=grid(L_); add('glass',V,F,None,None,60,n)
def parts():
    O=[]; add=lambda m,V,F,N=None,uv='box',deg=40,n='cabin':O.append((n,m,V,F,N,uv,deg)); EYE=(0,-300,700)
    def sym(m,V,F,N=None,uv='box',deg=40,n='cabin'):
        add(m,V,F,N,uv,deg,n); M=np.array([-1.,1,1]); add(m,V*M,F[:,::-1],None if N is None else N*M,uv,deg,n)
    screen(add,EYE); apillar(sym); seals(sym); bpillar(add,sym); roof(add,sym); bench(add,sym); boot(add,sym)
    # ---- driver: a plain figure in a plain helmet
    cx=371.6; H0=np.array((cx,-262.,935.)); WC=np.array([cx,-685.,681.])
    def body(X):
        d=capsule(X,(cx,-188,300),(cx,-176,520),140,142); d=smin(d,capsule(X,(cx-104,-190,650),(cx+104,-190,650),112),70); d=smin(d,capsule(X,(cx,-200,720),(cx,-228,850),64,56),40)
        for s in (-1,1):
            Sh=(cx+s*188,-204,728); El=(cx+s*254,-440,560); Ha=WC+[s*163,34,52]; d=smin(d,L(X-np.array(Sh))-74,50); Hp=(cx+s*88,-172,280); K=(cx+s*160,-612,398); An=(cx+s*180,-1024,150); d=smin(d,capsule(X,Hp,K,92,66),40); d=smin(d,capsule(X,K,An,62,45),30)
        return d-2.5*np.sin(X[...,2]*.055+1.3*np.sin(X[...,1]*.03+X[...,0]*.021))*np.sin(X[...,0]*.043+X[...,1]*.026)
    V,F,N=mesh(body,(-10,-1200,-20),(770,110,920),10.,.7); add('suit',V,F,N,'box',40,'driver')
    # race boots, kept with the wheel and pedals: right foot on the accelerator, left on the footrest
    for h,b,top in ((np.array([-166.,-1048,72]),np.array([-167.,-1158,250]),np.array([-179.,-1024,176])),(np.array([194.,-1050,74]),np.array([213.,-1170,166]),np.array([181.,-1024,176]))):
        ax_=b-h; ln=np.linalg.norm(ax_); ax_/=ln; up=np.array([0,1.,1])-ax_*(ax_@[0,1.,1]); up/=np.linalg.norm(up); e=b+ax_*32
        shoe=lambda X:smax(smax(smin(smin(capsule(X,h,e,41,35),capsule(X,h+ax_*35+up*16,h+ax_*115+up*14,38,30),24),capsule(X,h+up*8,top,42,47),26),-((X-h)@up)-31,5),(X-top)@((top-h)/np.linalg.norm(top-h))-18,4)
        P=np.array([h,b,e,top]); add('glove',*mesh(shoe,P.min(0)-60,P.max(0)+60,6.,.6),n='shoes')
        sole=lambda X:smax(capsule(X*[1,1,1],h-up*2,e-up*2,43.5,37.5),np.abs((X-h)@up+32)-4.5,2); add('rubber',*mesh(sole,P.min(0)-60,P.max(0)+60,6.,.6),n='shoes')
    # arms: two straight pieces each, bent by the viewer to follow the hands. Built along +x from the joint.
    fold=lambda X:2.2*np.sin(X[...,0]*.075+1.2*np.sin(X[...,1]*.05))*np.sin(X[...,2]*.045+X[...,0]*.02)
    V,F,N=mesh(lambda X:smin(capsule(X,(0,0,0),(297,0,0),62,48),L(X-np.array([297.,0,0]))-49,8)-fold(X),(-75,-75,-75),(360,75,75),9.,.6); add('suit',V,F,N,'box',40,'arm_u')
    V,F,N=mesh(lambda X:smin(capsule(X,(0,0,0),(270,0,0),47,34),smax(L(X-np.array([262.,0,0]))-39,np.abs(X[...,0]-268)-11,4),5)-fold(X),(-60,-60,-60),(300,60,60),8.,.5); add('suit',V,F,N,'box',40,'arm_l')
    WC=np.array([0.,-685.,681.])
    for s in (-1,1):
        h=WC+rot(rx=23)@[s*166,2,24.]; add('glove',*mesh(lambda X:smin(smin(capsule(X,h+[s*8,20,-30],h+[s*12,14,30],30,28),torusarc(X,WC,h,s),14),capsule(X,h+[0,22,22],h+[-s*30,14,44],14,11),12)+1.2*np.sin(X[...,2]*.32),h-92,h+92,4.,.18),n='hands')
    # belt across the chest and lap, laid on the body from the front
    def lay(P,d,h=23.,reach=420.):
        P=np.asarray(P,float); d=np.asarray(d,float)/np.linalg.norm(d); t=np.gradient(P,axis=0); w=np.cross(t,d); w/=np.linalg.norm(w,axis=1)[:,None]; S=[]
        for e in np.linspace(-h,h,5):
            o=P+w*e; g=np.full(len(P),reach)
            for _ in range(60): g=np.maximum(g-np.maximum(body(o+d*g[:,None])-4.5,0)*.8,-60)
            S.append(g)
        g=np.stack(S,1); g=np.where(g<-40,np.nan,g); m=np.nanmax(g,1); m=np.convolve(np.pad(m,3,'edge'),np.ones(7)/7,'valid'); g=np.where(np.isnan(g)|(g<m[:,None]-14),m[:,None]-14,g); k_=np.exp(-.5*(np.arange(-6,7)/2.6)**2); k_/=k_.sum(); g=np.stack([np.convolve(np.pad(q,6,'edge'),k_,'valid') for q in g.T],1); g=g*.45+np.maximum(g.mean(1),g.max(1)-9)[:,None]*.55+3
        return np.stack([P+w*e+d*g[:,i][:,None] for i,e in enumerate(np.linspace(-h,h,5))],1)
    a=lay(curve([(cx+138,-200,772),(cx+92,-200,700),(cx+10,-200,585),(cx-80,-200,480),(cx-168,-200,392)],34),(0,-1,.22)); top=np.array([664.,2.,906.]); e0=a[0]; lead=[]
    for t in np.linspace(0,1,7)[:-1]: m_=top+(e0-top)*t; m_=m_+np.array([0,-18,22])*np.sin(np.pi*t); wv=(e0[-1]-e0[0])*t+np.array([0,46.,0])*np.sign((e0[-1]-e0[0])[1] or 1)*(1-t); lead.append([m_[2]+wv*k for k in np.linspace(-.5,.5,5)])
    for S_ in (np.concatenate([lead,a]),lay(curve([(cx-176,-120,322),(cx-120,-170,352),(cx,-190,366),(cx+120,-170,352),(cx+182,-120,316)],44),(0,-.86,.5))):
        V,F=grid(S_); F=orient(V,F,(cx,-900,900)); n_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); add('belt',V,F,None,'box',60,'driver')
    def helm(X): q=X-H0; d=(np.linalg.norm(q/[127,158,140],axis=-1)-1)*127; d=smin(d,capsule(X,H0+[-42,-104,-84],H0+[42,-104,-84],46),58); return smax(d,-(q[...,2]+134),14)
    ey=lambda X:(lambda q:smax(np.abs(q[...,2]-6)-45-.0011*q[...,0]**2*0,q[...,1]+40,18))(X-H0)
    V,F,N=mesh(lambda X:smax(helm(X),-smax(ey(X),-(helm(X)+7),3),5.),H0-[150,190,150],H0+[150,180,152],3.2,.1); add('helmet',V,F,N,np.c_[(V[:,0]-cx)/340+.5,.5-(V[:,2]-H0[2])/340],40,'driver')
    V,F,N=mesh(lambda X:smax(np.abs(helm(X)+5)-2.3,ey(X)-5,1.),H0-[150,190,60],H0+[150,20,70],3.4,.1); add('visor',V,F,N,None,40,'driver')
    for s in (-1,1): add('hard',*mesh(lambda X:cyl(loc(X,H0+[s*121,-34,8],rot(rz=90)),19,18,5),H0+[s*121-22,-56,-14],H0+[s*121+22,-12,30],2.2,.07),n='driver')
    add('gap',*boxm(H0+[0,-196,-86],(66,22,17),7)); O[-1]=('driver',*O[-1][1:])
    return O
def torusarc(X,WC,h,s):
    q=loc(X,WC,rot(rx=23)); a0=np.arctan2(h[2]-WC[2],h[0]-WC[0]); return smax(np.hypot(np.hypot(q[...,0],q[...,2])-166,q[...,1])-30,L(X-h)-52,14)
