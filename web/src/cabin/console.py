"""Centre console: upper tray, sockets, side panels, low tray with cup holders, armrest on its column, belt buckles.
Read off photographs (S13 S26 S28 U24 U25 U32 O55 O56 O57 K35 K37 ...), mm.  The console is symmetric about x = X0 except for the cup holders and the tray floor.
Two ways of building: `field` lifts a flat drawing (outlines, offsets of outlines) to a curved surface - every line of the drawing stays a clean edge; `mesh` is for blended solids."""
from sdf import *
from scipy.spatial import Delaunay,cKDTree; from scipy.ndimage import gaussian_filter1d
X0=0.                                                                                # exactly in the middle: the pieces in node centre are not mirrored for right-hand drive, all round them is
_mesh=mesh
def mesh(f,lo,hi,h,err=.15): return _mesh(f,lo,hi,h,err)
def fn(P): P=sorted(P); A=np.array(P,float); f=PchipInterpolator(A[:,0],A[:,1]); return lambda t:f(np.clip(t,A[0,0],A[-1,0]))
def sst(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def edge(a,b,r):
    """two faces meeting in a true round edge of radius r (number or array)"""
    A,B=a+r,b+r; return np.minimum(np.maximum(A,B),0)+np.hypot(np.maximum(A,0),np.maximum(B,0))-r
def fall(d,r): d=np.clip(d,0,r); return r-np.sqrt(np.maximum(r*r-(r-d)**2,0))          # how far a round edge has dropped, d inside the outline
def smooth(P,n,closed=False):
    P=np.asarray(P,float); Q=np.r_[P,P[:1]] if closed else P; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    if closed: k=3; Q=np.r_[Q[-k-1:-1],Q,Q[1:k+1]]; e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; f=PchipInterpolator(e,Q,axis=0); return f(e[k]+np.linspace(0,d[-1],n,endpoint=False))
    return PchipInterpolator(d,Q,axis=0)(np.linspace(0,d[-1],n))
def sym(P): P=[tuple(p) for p in P]; return np.array([(X0+x,y) for x,y in P]+[(X0-x,y) for x,y in P[::-1] if abs(x)>.01],float)
def dense(P,step=.6,sig=3.):
    """closed outline -> evenly spaced and faired"""
    from scipy.ndimage import gaussian_filter1d as g
    P=np.asarray(P,float); Q=np.r_[P,P[:1]]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; n=int(d[-1]/step); t=np.linspace(0,d[-1],n,endpoint=False); C=np.stack([np.interp(t,d,Q[:,i]) for i in (0,1)],1); return g(C,sig/step,axis=0,mode='wrap')
def pdist(u,v,P):
    """signed distance to a closed outline through its nearest point (light on memory)"""
    P=np.asarray(P,float); Q=np.roll(P,-1,0); k=np.maximum(np.ceil(np.linalg.norm(Q-P,axis=1)/.8),1).astype(int); i=np.repeat(np.arange(len(P)),k); t=(np.arange(k.sum())-np.repeat(np.cumsum(k)-k,k))/k[i]; C=P[i]+(Q[i]-P[i])*t[:,None]; C=C[np.linalg.norm(C-np.roll(C,1,0),axis=1)>1e-6]
    q=np.stack([u.ravel(),v.ravel()],1); j=cKDTree(C).query(q)[1]; m=len(C); best=np.full(len(q),1e18); e=np.roll(C,-1,0)-C; l=np.linalg.norm(e,axis=1); n=np.stack([e[:,1],-e[:,0]],1)/l[:,None]; n*=np.sign((C[:,0]*np.roll(C[:,1],-1)-np.roll(C[:,0],-1)*C[:,1]).sum()); sg=np.zeros(len(q))
    for a in ((j-1)%m,j):
        w=q-C[a]; t=np.clip((w*e[a]).sum(1)/l[a]**2,0,1); r=w-e[a]*t[:,None]; d=(r*r).sum(1); mid=np.where((t>0)&(t<1),(r*n[a]).sum(1),(r*(n[(j-1)%m]+n[j])).sum(1)); k=d<best; best[k]=d[k]; sg[k]=mid[k]
    return (np.sqrt(best)*np.where(sg<0,-1,1)).reshape(u.shape)
def lut(P,lo,hi,h=1.):
    """distance to a closed outline, tabulated once: quick and smooth to ask many times"""
    from scipy.ndimage import map_coordinates as mp,spline_filter as sf
    x,y=np.arange(lo[0],hi[0]+h,h),np.arange(lo[1],hi[1]+h,h); D=sf(pdist(*np.meshgrid(x,y,indexing='ij'),P),mode='nearest')
    return lambda u,v:mp(D,np.broadcast_arrays((np.asarray(u,float)-lo[0])/h,(np.asarray(v,float)-lo[1])/h),order=3,mode='nearest',prefilter=False)
def nor2(C,closed=True):
    t=np.roll(C,-1,0)-np.roll(C,1,0)
    if not closed: t[0]=C[1]-C[0]; t[-1]=C[-1]-C[-2]
    n=np.stack([t[:,1],-t[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; a=(C[:,0]*np.roll(C[:,1],-1)-np.roll(C[:,0],-1)*C[:,1]).sum(); return n if a>0 else -n
class Line:
    """a closed outline with points close together in the bends and far apart on the straights"""
    def __init__(s,P,tol=.10,lo=1.6,hi=15.,sig=2.5,pre=False):
        s.D=np.asarray(P,float) if pre else dense(P,.5,sig); n=nor2(s.D); k=6; dn=np.linalg.norm(np.roll(n,-k,0)-np.roll(n,k,0),axis=1)/(np.linalg.norm(np.roll(s.D,-k,0)-np.roll(s.D,k,0),axis=1)+1e-9); from scipy.ndimage import gaussian_filter1d as g
        w=1/np.clip(np.sqrt(8*tol/(g(dn,5,mode='wrap')+1e-5)),lo,hi); w=g(w,10,mode='wrap'); L_=np.linalg.norm(np.roll(s.D,-1,0)-s.D,axis=1); c=np.r_[0,np.cumsum(w*L_)]; m=int(np.ceil(c[-1])); i=np.interp(np.linspace(0,c[-1],m,endpoint=False),c,np.arange(len(c))); a=i.astype(int)%len(s.D); s.C=s.D[a]; s.N=n[a]
    def at(s,o): return s.C-s.N*o                                                       # o mm inside the outline
def field(M,dom,pts,pitch=9.,box=None,axis=None,extra=None):
    """triangulate a flat region (dom<0 inside) through all given points and lift it with M(u,v)->(x,y,z).  Earlier point sets win where they crowd."""
    P=[]; 
    for p in pts:
        p=np.asarray(p,float); 
        if len(P): t=cKDTree(np.concatenate(P)); p=p[t.query(p)[0]>.42]
        p=p[dom(p[:,0],p[:,1])<.02]; P.append(p)
    A=np.concatenate(P); lo,hi=(A.min(0),A.max(0)) if box is None else box; g=np.stack(np.meshgrid(np.arange(lo[0]+pitch/2,hi[0],pitch),np.arange(lo[1]+pitch/2,hi[1],pitch),indexing='ij'),-1).reshape(-1,2); g[:,1]+=pitch/2*(np.round((g[:,0]-lo[0])/pitch-.5)%2); g=g[dom(g[:,0],g[:,1])<-pitch*.35]; g=g[cKDTree(A).query(g)[0]>pitch*.62]; A=np.r_[A,g]
    T=Delaunay(A).simplices; c=A[T].mean(1); a=np.abs(np.cross(np.c_[A[T[:,1]]-A[T[:,0]],0*T[:,0]],np.c_[A[T[:,2]]-A[T[:,0]],0*T[:,0]])[:,2])/2; T=T[(dom(c[:,0],c[:,1])<-.004)&(a>2e-3)]; V=M(A[:,0],A[:,1])
    e=.12; du=M(A[:,0]+e,A[:,1])-M(A[:,0]-e,A[:,1]); dv=M(A[:,0],A[:,1]+e)-M(A[:,0],A[:,1]-e); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    if axis is not None and (N@np.asarray(axis,float)).mean()<0: N=-N
    return V,out(V,T,N),N
def strip(M,rows,axis,closed=True,e=.1):
    """regular strip through rows of matching points (each n x 2), lifted by M: long clean lines, no zigzag"""
    q=np.concatenate(rows); n=len(rows[0]); V=M(q[:,0],q[:,1]); _,F=grid(V.reshape(len(rows),n,3),closed); N=np.cross(M(q[:,0]+e,q[:,1])-M(q[:,0]-e,q[:,1]),M(q[:,0],q[:,1]+e)-M(q[:,0],q[:,1]-e)); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; N=N*np.sign((N@np.asarray(axis,float)).mean()); return V,out(V,F,N),N
def reach(D,C,N,hi,o=0.):
    """from points C along N to where the distance table D reaches o -> how far"""
    P=cast(lambda q:D(q[...,0],q[...,1])-o,C,N,0,hi,90); return ((P-C)*N).sum(1)
def rim(M,ln,o,w,depth,rows=2,away=None):
    """the side of an outline: from the surface at o mm inside straight down by the vector depth; away = 3-D outward directions"""
    p=ln.at(o); a=M(p[:,0],p[:,1]); S=np.array([a+np.asarray(depth,float)*k for k in np.linspace(0,1,rows)]); V,F=grid(S,True); N=np.tile(away,(rows,1)); return V,out(V,F,N),N
def boxm(c,s,r,R=None,seg=2):
    c,s=np.array(c,float),np.array(s,float)/2; R=np.eye(3) if R is None else R; h=float(min(s))*2/(2*seg+2); V,F,N=_mesh(lambda X:rbox(X,s*2,r),-s-h,s+h,max(h*.8,min(r,h)*.7),.05); return V@R.T+c,F,N@R.T
def brick(c,s,k=.35):
    """a small raised mark: five faces, top drawn in by k"""
    c=np.array(c,float); x,y,z=np.array(s,float)/2; b=np.array([(-x,-y),(x,-y),(x,y),(-x,y)]); t=np.clip(b,-np.array([x-k,y-k]),np.array([x-k,y-k])); V=np.r_[np.c_[b,np.full(4,-z)],np.c_[t,np.full(4,z)]]+c; return V,np.array([[4,5,6],[4,6,7]]+[f for i in range(4) for f in ([i,(i+1)%4,4+(i+1)%4],[i,4+(i+1)%4,4+i])])
def bead(path,r,n=8,closed=False,flat=1.,up=(0,0,1)):
    p=np.asarray(path,float)
    if closed: p=np.r_[p[-1:],p,p[:2]]
    S=sweep(p,r,n,flat,up); S=S[1:-1] if closed else S; V,F=grid(S,True); q=p[1:-1] if closed else p; N=(S-q[:,None]).reshape(-1,3); return V,out(V,F,N),N/(np.linalg.norm(N,axis=1)[:,None]+1e-9)
def out(V,F,N): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return np.where(((n*N[F].sum(1)).sum(1)>=0)[:,None],F,F[:,::-1])
def loops(S,flip=False,closed=True):
    """rows of rings -> surface with normals from the grid itself"""
    S=np.asarray(S,float); V,F=grid(S,closed); du=np.gradient(S,axis=0); dv=(np.roll(S,-1,1)-np.roll(S,1,1)) if closed else np.gradient(S,axis=1); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=2)[...,None]+1e-12; N=N.reshape(-1,3)*(-1 if flip else 1); return V,out(V,F,N),N
def lathe(prof,c,R,n=48):
    """profile (radius, height) turned about R's third axis"""
    p=np.asarray(prof,float); a=np.linspace(0,2*np.pi,n,endpoint=False); S=np.stack([p[:,:1]*np.cos(a),p[:,:1]*np.sin(a),np.repeat(p[:,1:],n,1)],-1); V,F=grid(S,True); V=V@np.asarray(R).T+c
    n0=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    if (n0@np.asarray(R)[:,2]).sum()<0: F=F[:,::-1]
    k=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)>1e-6; return V,F[k]
def frame(n,up=(0,0,1)):
    """columns: to the reader's right, up, outward normal"""
    n=np.asarray(n,float); n=n/np.linalg.norm(n); x=np.cross(up,n); x/=np.linalg.norm(x); return np.stack([x,np.cross(n,x),n],1)
def quad(c,R,w,h):
    """a printed label: texture x runs to the reader's right, y down"""
    q=np.array([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)])@R.T+c; return q,np.array([[0,1,2],[0,2,3]]),None,np.array([[0,1],[1,1],[1,0],[0,0]],float)
def cast(f,S,D,lo,hi,n=40):
    """from inside point S along D: where f first turns positive"""
    t=np.linspace(lo,hi,n); g=np.stack([f(S+D*q) for q in t],-1); k=np.argmax(g>0,-1); k=np.where((g>0).any(-1),np.maximum(k,1),n-1); a,b=t[k-1],t[k]
    for _ in range(14): m=(a+b)/2; p=f(S+D*m[...,None])>0; b=np.where(p,m,b); a=np.where(p,a,m)
    return S+D*((a+b)/2)[...,None]

T4=np.radians([5,28,54,80])
def edgerows(ln,r,t=T4): return [ln.at((np.asarray(r)[:,None] if np.ndim(r) else r)*(1-np.cos(q))) for q in t]
def near(ln,o,D):
    """points o mm inside, only where the outline is really that far away"""
    p=ln.at(o); return p[np.abs(D(p[:,0],p[:,1])+o)<.35+.03*abs(o)]
def on_plane(c,R): return lambda V,F,N:(V@R.T+c,F,N@R.T)
def plate(P,z,r,deep,tol=.06,pitch=9.,h=None,sig=1.2,lo=.8,cut=None):
    """flat-lying plate with a round top edge: outline P, top at z (+h(u,v)), side going down by deep.  -> top, side"""
    ln=Line(P,tol,lo,12.,sig); a,b=ln.D.min(0)-6,ln.D.max(0)+6; D=lut(ln.D,a,b,.5); H=(lambda u,v:0*u) if h is None else h; M=lambda u,v:np.stack([u,v,z+H(u,v)-fall(-D(u,v),r)],1); dom=D if cut is None else (lambda u,v:np.maximum(D(u,v),cut(u,v)))
    top_=field(M,dom,edgerows(ln,r),pitch,None,(0,0,1)); return top_,rim(M,ln,r*(1-np.cos(T4[0])),None,(0,0,-deep),2,np.c_[ln.N,0*ln.N[:,0]])

# ---- upper tray --------------------------------------------------------------------------------------------------
B=[(0,-587.6),(16,-588.6),(30,-591),(46,-596),(60,-602.7),(74,-612.5),(85,-623),(93,-635),(98.5,-647),(103.5,-662),(107.5,-680),(111,-702),(113.5,-725),(114.6,-755),(115,-781),(115.6,-831),(114,-862),(112,-880),(109,-905),(105.5,-935),(98,-955),(82,-966),(0,-970)]
A_=[(0,-651),(40,-651.2),(57,-651.8),(66,-655),(73,-663),(80,-679),(86,-700),(89.5,-722),(91.8,-761),(91,-807),(87.2,-834),(83,-851),(77.8,-864.4),(70.5,-873.4),(62,-877.4),(0,-877.6)]
PO_=[(0,-620),(18,-621.5),(36,-626),(52,-634.5),(65,-647),(74,-662),(80.5,-679),(86.4,-700),(89.9,-722),(92.2,-761),(91.4,-807),(87.6,-834),(83.4,-851.2),(78.2,-864.7),(70.8,-873.8),(62,-877.8),(0,-878)]
lo2,hi2=(-140,-1000),(140,-560)
LB,LA,LP=[Line(sym(smooth(p,120)),.12,2.5,14.,2.5) for p in (B,A_,PO_)]; PB,PA,PP=[lut(l.D,lo2,hi2) for l in (LB,LA,LP)]
seam=fn([(-990,404),(-970,406.5),(-960,410.5),(-948,420.5),(-936,429),(-924,435.5),(-912,441.4),(-902,446),(-890,450.3),(-878,454),(-867,456.8),(-856,459),(-844,460.1),(-831,460.7),(-813,460.6),(-782,459.8),(-725,458),(-680,456),(-646,455),(-620,453.6),(-587,452.6),(-560,452.5)])
topb=fn([(-1000,398),(-972,412),(-955,428),(-943,441.5),(-926,454.5),(-912,464),(-896,472.5),(-875,478.3),(-856,479.6),(-825,479),(-778,476),(-724,473.7),(-650,472),(-623,472),(-560,471)])
top=lambda x,y:topb(y)-8*sst((-y-848)/36)
Lf,Zc=414.5,470.4                                                                   # tray floor, crescent plate that carries the pod
def pairs(P,Q,marks,n):
    """points along two half outlines so that the marks fall together; both halves, closed"""
    def half(H,ks):
        H=smooth(H,600); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]; at=[d[np.abs(H-np.array(k)).sum(1).argmin()] for k in ks]; t=np.linspace(0,1,n); s=np.interp(t,np.linspace(0,1,len(ks)),at); return np.stack([np.interp(s,d,H[:,i]) for i in (0,1)],1)
    a,b=half(P,[m[0] for m in marks]),half(Q,[m[1] for m in marks]); f=lambda H:np.r_[H,(H*[-1,1])[-2:0:-1]]+[X0,0]; return f(a),f(b)
def rowmesh(f,rows,e=.12):
    S=np.array(rows); V,F=grid(S,True); N=grad(f,V,e); return V,out(V,F,N),N
roll=lambda y:9-5.*sst((y+700)/45)+5.*sst((-y-842)/28)                                                     # how softly the lip turns down into the bowl
def head(add):
    def pad(X):
        x,y,z=X[...,0],X[...,1],X[...,2]; b=PB(x,y)-.5; e=np.clip(-b,0,34); return smax(edge(b,z-(top(x,y)-13*(1-e/34)**2.2),3.),-PP(x,y),roll(y))
    b,p=pairs(B,PO_,[((0,-587.6),(0,-620)),((85,-623),(58,-640)),((107.5,-680),(80.5,-679)),((115,-781),(92.2,-761)),((112,-880),(83.4,-851)),((98,-955),(69,-875)),((0,-970),(0,-878))],64); d=p-b; w=np.linalg.norm(d,axis=1); d/=w[:,None]; C=lambda o,z:np.c_[b+d*np.broadcast_to(o,w.shape)[:,None],np.broadcast_to(z,w.shape)]; D=lambda a:np.c_[-d*np.cos(rad(a)),np.full(len(d),np.sin(rad(a)))]
    zs=seam(b[:,1]); s0=b+d*4; ze=np.maximum(top(s0[:,0],s0[:,1])-13.6,zs+3.5); up=lambda o:cast(pad,C(o,np.full(len(b),0)+ze-1),np.tile([0,0,1.],(len(b),1)),0,34); R=[C(3.,zs),C(.7,zs),C(-.3,zs+.35)]
    R+=[cast(pad,C(6.,zs+1.2),D(0),0,12),cast(pad,C(6.,(zs+ze)/2),D(0),0,12)]+[cast(pad,C(5.,ze-2),D(a),0,14) for a in (8,30,52,72)]; o0,o1=np.full(len(w),6.8),w-np.maximum(9.5,roll(p[:,1])+.5)
    R+=[up(o0+(o1-o0)*k) for k in (0,.22,.5,.78,1.)]; q=p-d*7; zq=top(q[:,0],q[:,1]); rr=roll(p[:,1]); q=p-d*(rr-2)[:,None]; zq=top(q[:,0],q[:,1]); S=np.c_[p-d*(rr-1.5)[:,None],zq-rr-.4]; D2=lambda a:np.c_[d*np.cos(rad(a)),np.full(len(d),np.sin(rad(a)))]
    R+=[cast(pad,S,D2(a),0,16) for a in (72,52,34,17,3)]; zl=top(p[:,0],p[:,1])-rr; e=np.c_[p,zl]; R+=[e,e-np.c_[d*1.2,np.full(len(d),.5)],e-np.c_[d*4,np.full(len(d),.4)]]
    S=np.array(R); V,F=grid(S,True); N=grad(pad,V,.15); m=len(w); N[:2*m]=(0,0,-1); k=slice(2*m,3*m); N[k]=N[k]*.75+[0,0,-.65]; N[k]/=np.linalg.norm(N[k],axis=1)[:,None]; j=len(R)-3; N[j*m:(j+1)*m]=np.c_[d,0*w]; N[(j+1)*m:]=(0,0,-1); add('con_soft',V,out(V,F,N),N)
    # skirt under the soft edge
    g=fn([(410,24),(418,19),(421,14),(426,9),(432,5.2),(441,2.4),(448,.9),(452.5,.3),(480,.3)]); zt=seam(LB.C[:,1])-.9; S=[]
    for k in range(10): z=417.5+(zt-417.5)*np.array([0,.06,.14,.24,.36,.5,.66,.82,.97,1.])[k]; o=g(417.5+(z-417.5)*np.maximum(457-417.5,zt-417.5)/np.maximum(zt-417.5,1.))+1.2*sst((-LB.C[:,1]-690)/60)+(.5 if k==9 else 0); o=np.maximum(o,26*sst((zt-8.6-z)/7)*sst((-LB.C[:,1]-706)/16)); S.append(np.c_[LB.at(o[:,None]),z])
    S.append(np.c_[LB.at(3.6),zt+4.])
    S=[np.c_[LB.at(S[0][:,2:]*0+30),S[0][:,2]+2.]]+[S[0]+0]+S; V,F,N=loops(S); N*=np.sign((N[-40:,:2]*LB.N[-40:]).sum()); 
    add('con_hard',V,out(V,F,N),N)
    # the bowl: wall, round foot, floor
    n=len(LA.C); c=LA.C; sep=-PP(c[:,0],c[:,1]); wr=sst((sep-3)/4); t=top(c[:,0],c[:,1]); z1=(t-roll(c[:,1])+.2)*(1-wr)+Zc*wr; fw=sst((-LA.N[:,1]-.55)/.4)*sst((-c[:,1]-820)/30); ex=(5.8*fw)[:,None]; r=.6+2.8*wr; S=[np.c_[LA.at((-3.2-0*r)[:,None]),z1]]
    for a in (88,60,30,2): S.append(np.c_[LA.at((.5-r+r*np.cos(rad(a)))[:,None]),z1-r+r*np.sin(rad(a))])
    z0=z1-r; zb=Lf+7.; ob=.5+(z0-zb)*(.09+.172*fw)
    for k in (.25,.5,.75,1.): S.append(np.c_[LA.at((.5+(ob-.5)*k)[:,None]),z0+(zb-z0)*k])
    for a in (25,50,72,90): S.append(np.c_[LA.at((ob+7*(1-np.cos(rad(a))))[:,None]),0*z0+zb-7*np.sin(rad(a))])
    S.append(np.c_[LA.at(ob[:,None]+9.5),0*z0+Lf]); V,F,N=loops(S); N*=np.sign(N[-n:,2].sum()); add('con_smooth',V,out(V,F,N),N)
    M=lambda x,y:np.stack([x,y,0*x+Zc-fall(-PP(x,y)-.3,.8)],1); add('con_smooth',*field(M,lambda x,y:np.maximum(np.maximum(PP(x,y)+.35,2.85-PA(x,y)),-(y+684)),[LA.at(-2.9),LP.at(.36),LP.at(.6),LP.at(1.2)],12.,None,(0,0,1)))
    q=near(LA,9.,PA); add('con_smooth',*field(lambda x,y:np.stack([x,y,0*x+Lf-.02],1),lambda x,y:PA(x,y)+8.8,[q],26.,None,(0,0,1)))
    # rubber floor with a raised lip round it, charging pad, rows of small marks, side clip
    fr_=lambda x,y:PA(x,y)+13.4+5.8*sst((-y-832)/18); a=np.linspace(0,2*np.pi,400,endpoint=False); q=cast(lambda q:fr_(q[...,0],q[...,1]),np.tile([X0,-765.],(400,1)),np.stack([np.cos(a),np.sin(a)],1),20,140,90); LR_=Line(q,.1,2.,14.,3.); S=[np.c_[LR_.at(o),np.full(len(LR_.C),z)] for o,z in ((0.,Lf-.2),(.05,Lf+1.),(.5,Lf+1.5),(1.6,Lf+1.5),(2.1,Lf+1.),(3.2,Lf+.9))]; V,F,N=loops(S); N*=np.sign(N[-len(LR_.C):,2].sum()); add.fix('con_rubber',V,out(V,F,N),N)
    q=LR_.at(3.2); Q=lut(dense(q,.6,1.),lo2,hi2); add.fix('con_rubber',*field(lambda x,y:np.stack([x,y,0*x+Lf+.9],1),lambda x,y:Q(x,y)-.03,[q],20.,None,(0,0,1))); Lr=Lf+.9
    P=rrect(84,80,27,8)+[28,-763]
    for q in plate(P,Lr+2.2,1.,3.): add.fix('con_charge',*q)
    c=P.mean(0); add.fix('con_rubber',*bead(np.c_[(P-c)*1.035+c,np.full(len(P),Lr+.1)],1.,6,True)); add.fix('dec_con_nfc',*quad((28,-765,Lr+2.26),frame((0,0,1),(0,-1,0)),20,24))
    for x in np.linspace(-20,54,19): add.fix('con_rubber',*brick((x,-822,Lr+.5),(2.3,4.6,1.4)),None,'box',20)
    for x in np.linspace(-20,56,15): add.fix('con_rubber',*brick((x,-699,Lr+.5),(3.2,3.2,1.4)),None,'box',20)
    add.fix('con_rubber',*mesh(lambda X:smin(smax(edge(np.abs(X[...,0]+56)-13,np.abs(X[...,1]+812)-9,3.),X[...,2]-Lf-9-.25*(X[...,1]+812),2.5),smax(edge(np.abs(X[...,0]+40)-5,np.abs(X[...,1]+800)-20,2.5),X[...,2]-Lf-5+.12*(X[...,1]+800),1.5),3.),(-72,-836,Lf),(-32,-776,Lf+15),1.7,.13))
    V=rrect(38,60,11,6)+[-57,-755]; add.fix('con_rubber',*bead(np.c_[V,np.full(len(V),Lr)],.9,6,True))
    add.fix('con_rubber',*mesh(lambda X:smax(edge(np.abs(X[...,0]+58)-23,np.abs(X[...,1]+710.5)-10.5,2.5),(X[...,2]-Lf-9.6+.36*(X[...,1]+721))/1.06,2.),(-83,-724,Lf-.5),(-33,-697,Lf+13),1.8,.13))                  # ramp that ends the pocket
    # USB panel leaning on the front wall: frame and three plates with fine gaps
    c=np.array([X0,-869.4,439.7]); R=frame((0,1,.262)); lay=on_plane(c,R); f=Line(rrect(127.6,37.6,8.5,7),.05,1.,14.,.8); i_=Line(rrect(119.6,29.6,5,7),.05,1.,14.,.8); Df,Di=lut(f.D,(-72,-26),(72,26),.5),lut(i_.D,(-72,-26),(72,26),.5)
    M=lambda u,v:np.stack([u,v,1.1-np.maximum(fall(-Df(u,v),2.4),fall(4+Df(u,v),.5))],1); add.fix('con_smooth',*lay(*strip(M,[f.at(o) for o in (.004,.18,.7,1.48,2.4,3.5,3.7,3.9,3.996)],(0,0,1)))); add.fix('con_smooth',*lay(*rim(M,f,.004,None,(0,0,-5),2,np.c_[f.N,0*f.N[:,0]]))); add.fix('con_smooth',*lay(*rim(M,f,3.996,None,(0,0,-3),2,-np.c_[f.N,0*f.N[:,0]])))
    for a,b in ((-59.45,-16.0),(-15.4,15.5),(16.1,59.45)):
        q=poly_cut(i_.at(.35),a,b); 
        for g_ in plate(q,.9,.45,2.4,.04,8.,None,.4,.6): add.fix('con_key',*lay(*g_))
    V,F=brick((0,0,-1.6),(119.8,30,1.2)); add.fix('gap',*lay(V,out(V,F,V+[0,0,1.6]),V*0+[0,0,1.])); add.fix('dec_con_usb',*quad(c+R@[0,0,.96],R,118.6,28.9))
    # the button pod: one lens split in two
    q=dense(rnd([(-40.6,-635.4),(-37,-637.8),(-22,-639.5),(0,-640.2),(22,-640.1),(35,-638.4),(37.6,-636.2),(33.5,-633),(22,-627.8),(10,-624.7),(-3,-623.7),(-16,-624.7),(-28,-627.9),(-37,-632.2)],2.5,3),.4,1.2)
    ln=Line(q,.05,1.,10.,.8); add.fix('gap',*strip(lambda x,y:np.stack([x,y,0*x+Zc+.12],1),[ln.at(-.75),ln.at(3.)],(0,0,1)))
    for a,b,h in ((-60,-3.,0.),(-2.6,-1.,.3),(-.6,60,0.)):
        for g_ in plate(poly_cut(ln.D,a,b),473.4-h,1.3,5.,.05,9.,lambda x,y:-.055*(y+632)-.0006*(x+1.8)**2,.5,.7): add.fix('con_key',*g_)
    Rp=frame((0,.055,1),(0,-1,0)); add.fix('dec_con_pod',*quad((-1.6,-632.2,473.5),Rp,72,13))
def poly_cut(P,a,b,ax=0):
    """the part of a convex outline between a and b, evenly spaced"""
    P=np.asarray(P,float)
    for s,c in ((1,a),(-1,b)):
        Q=np.roll(P,-1,0); O=[]
        for p,q in zip(P,Q):
            u,v=s*(p[ax]-c),s*(q[ax]-c)
            if u>=0: O.append(p)
            if u*v<0: O.append(p+(q-p)*u/(u-v))
        P=np.array(O)
    return P

def dish(D,u,w,ins,r0,r1,deep,rin,A=((1,0),(0,1))):
    """cone round a socket at (u,w): from r0 (deep) out to r1, but never nearer than ins to the outline D.  A: the socket's own plane seen in the drawing.  -> depth(x,y), rings of points"""
    A=np.asarray(A,float); I=np.linalg.inv(A); th=np.linspace(0,2*np.pi,72,endpoint=False); cs=np.stack([np.cos(th),np.sin(th)]); d=(A@cs).T; k=reach(lambda x,y:D(x,y)+ins,np.tile([u,w],(72,1)).astype(float),d,40.)/(d*d).sum(1)
    e=np.minimum(k,r1)-np.maximum(0,2.-np.abs(k-r1))**2/8; R_=np.r_[e,e[:1]]; t_=np.r_[th,2*np.pi]
    def f(x,y): a,b=I[0,0]*(x-u)+I[0,1]*(y-w),I[1,0]*(x-u)+I[1,1]*(y-w); q=np.interp(np.arctan2(b,a)%(2*np.pi),t_,R_); g=deep if np.isscalar(deep) else np.interp(np.arctan2(b,a)%(2*np.pi),t_,np.r_[deep,deep[:1]]); return g*np.clip((q-np.hypot(a,b))/np.maximum(q-r0,.2),0,1)**1.3
    return f,[np.array([u,w])+d*(rin+(e-rin)*k)[:,None] for k in (0,.14,.26,.4,.56,.76,1.)]

# ---- rear face with the sockets -----------------------------------------------------------------------------------
Yc=fn([(280,-566.5),(300,-570.5),(350,-583.4),(364,-589.2),(388,-597.2),(420,-606),(436,-611)]); Ye=fn([(280,-579.5),(295,-587),(343,-611),(394,-633),(427,-651),(436,-655.5)])
def Yn(x,z): a=np.sqrt((x-X0)**2+9.)-3.; p=1.65+.45*np.clip((420-z)/60,0,1); return Yc(z)+(Ye(z)-Yc(z))*(a/92+1e-4)**p
OV=[(0,420),(27,419.2),(52,416),(66,411),(76,403.2),(82.6,393),(84.2,383),(81,372.6),(72.5,364.8),(60,361.6),(50,361.2),(24,362.3),(0,362.6)]
AR=[(0,351.6),(20,351.3),(40,349.9),(52,348.4),(60,346.7),(68,344.2),(75,340.2),(80,335),(83.5,327),(85,316),(85.4,300),(85.4,266),(0,266)]
LO=Line(sym(smooth(OV,160)),.07,1.4,11.); LR=Line(dense(sym(smooth(AR[:-1],120)),.6,2.),.1,2.,14.,1.); oval=lut(LO.D,(-120,240),(120,450),.6); arch=lut(LR.D,(-120,240),(120,450),.7)
SK=[(55.1,386.),(-55.1,386.)]                                                      # USB-C on the car's left, 12 V cap on its right: in left- and right-hand drive cars alike
def nrm(x,z): e=.5; return np.array([-(Yn(x+e,z)-Yn(x-e,z)),1.,-(Yn(x,z+e)-Yn(x,z-e))])
def neck(add):
    ed=94.3; Hn=lambda x,z:np.maximum(np.maximum(fall(ed-np.abs(x-X0),3.),fall(arch(x,z),3.)),fall(oval(x,z)-.45,1.)); M=lambda x,z:np.stack([x,Yn(x,z)-Hn(x,z),z],1)
    zz=np.linspace(291.5,431.5,20); sd=[np.c_[X0+s*(ed-3*(1-np.cos(q)))*np.ones(20),zz] for q in T4 for s in (1,-1)]; dom=lambda x,z:np.maximum(np.maximum(np.maximum(np.abs(x-X0)-ed,.45-oval(x,z)),2.995-arch(x,z)),np.maximum(z-431.6,291.4-z))
    pts=[LO.at(-.45-(1-np.cos(q))) for q in T4]+[LR.at(-3.),np.array([(X0+q*88.4,z) for q in (1,-1) for z in (291.45,297.)])]+sd+[LO.at(-4),np.c_[np.linspace(-90,88,16),np.full(16,431.5)]]; add('con_hard',*field(M,dom,pts,10.,None,(0,1,0)))
    o=lambda ln:np.stack([ln.N[:,0],0*ln.N[:,0],ln.N[:,1]],1); add('con_hard',*rim(M,LO,-.455,None,(0,-4,0),2,-o(LO))); cl=lambda p,z:np.c_[p[:,0],np.maximum(p[:,1],z)]; V,F,N=strip(M,[cl(LR.at(-3.*(1-np.cos(q))),291.) for q in (0,*T4,np.pi/2)],(0,1,0)); add('con_hard',V,F[(V[F][:,:,2]>291.1).any(1)&(np.abs(V[F][:,:,0]-X0)<ed).all(1)],N); a=cl(LR.at(-.02),288.); a=M(a[:,0],a[:,1]); V,F=grid(np.array([a+[0,k,0] for k in (0,-7,-14)]),True); N=np.tile(-o(LR),(3,1)); add('con_hard',V,F[(V[F][:,:,2]>288.1).any(1)],N)
    for s in (1,-1): x=np.full(20,X0+s*ed); a=M(x,zz); S=np.array([a+[0,-k,0] for k in (0,7,16)]); V,F=grid(S); N=np.tile([s,0,0.],(len(V),1)); add('con_hard',V,out(V,F,N),N)
    # sloping border (6 mm at the ends, 3.5 mm along the bottom), a crisp step, the flat face; a cone round each socket that ends just inside the step
    nz=LO.N[:,1]; wb=4.7+1.3*np.abs(LO.N[:,0])**1.5-1.3*np.clip(-nz,0,1)**4+.7*np.clip(nz,0,1)**4; bd=lambda k,e=0.:LO.at(((wb-.45)*k+.454+e)[:,None]); stp=lut(bd(1.),(-120,240),(120,450),.6); th=np.linspace(0,2*np.pi,72,endpoint=False)
    def base(x,z): a=np.maximum(-oval(x,z)-.45,0); b=stp(x,z); t=np.where(b>0,a/(a+np.maximum(b,0)+1e-6),1.); return fall(a,1.)+2.3*np.sin(t*np.pi/2)**1.6+.75*sst(-b/.5)
    def sock(u,w): R=frame(nrm(u,w)); return dish(stp,u,w,1.,18.6,27.3,4.8,17.3,[[R[0,0],R[0,1]],[R[2,0],R[2,1]]])
    dd=[sock(*q) for q in SK]; M=lambda x,z:np.stack([x,Yn(x,z)-base(x,z)-dd[0][0](x,z)-dd[1][0](x,z),z],1); face=bd(1.,.6)
    add('con_smooth',*strip(M,[bd(0,k) for k in (0,.1,.35)]+[bd(k) for k in (.22,.42,.62,.82,.985)]+[bd(1.,k) for k in (.12,.32,.6)],(0,1,0)))
    for _,q in dd: add('con_smooth',*strip(M,q,(0,1,0)))
    Dd=[lut(q[-1],(-120,340),(120,440),.6) for _,q in dd]; Df=lut(face,(-120,340),(120,440),.6); add('con_smooth',*field(lambda x,z:np.stack([x,Yn(x,z)-4.05,z],1),lambda x,z:np.maximum(Df(x,z),-np.minimum(Dd[0](x,z),Dd[1](x,z))),[face,dd[0][1][-1],dd[1][1][-1]],7.,None,(0,1,0)))
    add('con_smooth',*rim(M,LO,.455,None,(0,-4,0),2,o(LO)))
    # inside of the arch: a dark open box running forward under the tray
    def box(X): x,y,z=X[...,0],X[...,1],X[...,2]; a=np.abs(x-X0); k=smax(smax(a-86.6,z-355.4,20.),-(y+880),10.); return np.maximum(np.maximum(np.maximum(a-91,z-360),np.maximum(-(y+885),y-Yn(x,z)+11)),-k)
    add('con_dark',*mesh(lambda X:np.maximum(box(X),148-X[...,2]),(-95,-888,146),(94,-570,371),4.6,.25))
    for i,(u,w) in enumerate(SK):
        n=nrm(u,w); R=frame(n); n=R[:,2]; c=np.array([u,Yn(u,w),w])-n*8.6; lay=on_plane(c+n*.5,R)
        q=np.c_[np.cos(th),np.sin(th),0*th][::2]; e=dd[i][1][0][::2]; V,F=grid(np.array([M(e[:,0],e[:,1]),(q*(18.6,18.95)[i]+[0,0,(.2,1.5)[i]])@R.T+c+n*.5]),True); N=np.tile(-q@R.T,(2,1)); F=out(V,F,N); add.fix('gap',np.r_[V,V],np.r_[F,F[:,::-1]+len(V)],np.r_[N,-N])          # from the edge of the hole back to the ring: no slit (both sides, or the export turns it round)
        if i==0:
            add.fix('gap',*lathe([(19.4,-1.5),(18.9,.1),(18.4,.4),(17.95,-.2),(17.9,-1)],c+n*.5,R,48),None,'box',60)
            add.fix('con_key',*lathe([(17.7,-1.5),(17.7,1.),(17.3,1.6),(16.5,1.9),(9,2.),(.01,2.)],c+n*.7,R,48),None,'box',50); add.fix('dec_con_usbc',*quad(c+n*2.85,R,34,34))
        else:
            add.fix('satin_dark',*lathe([(18.9,-3),(18.9,1.6),(18.4,2.3),(17.4,2.4),(16.7,1.8),(16.5,-.5),(16.3,-2)],c+n*.8,R,48),None,'box',50)
            add.fix('con_black',*lathe([(15.9,-2.5),(15.9,3.4),(15.3,4.4),(14.,4.8),(8,4.8),(.01,4.8)],c+n*.5,R,40),None,'box',50)
            for q in plate(rrect(34.6,17.2,3.,5),10.4,1.6,8.,.05,12.,lambda u_,v_:-.0045*u_**2,.6): add.fix('con_black',*lay(*q))
            for q in plate(rrect(5.2,14.6,1.6,4)+[19.7,0],7.8,1.,9.,.05,12.,None,.4): add.fix('con_black',*lay(*q))
            u_=np.linspace(-14.5,14.5,9); V,F=grid(np.array([np.c_[u_,0*u_+v_,11.02-.0045*u_**2] for v_ in (-6.3,6.3)])); add.fix('dec_con_12v',V@R.T+c,F,None,np.array([(u_[i]/29+.5,q) for q in (1,0) for i in range(9)],float))

# ---- sides: frame, inner strip, fabric ----------------------------------------------------------------------------
# outlines (y, z): outer edge, shut line of the strip behind it, crest, fabric
FR=[(-992,322),(-989,350),(-979,378),(-960,403),(-938,421),(-915,433.5),(-890,443),(-864,449.4),(-840,452.4),(-817,453.6),(-765,453),(-725,451.8)]
FB=[(-660,224.5),(-690,221),(-719,218),(-790,210),(-862,203),(-928,204.5),(-955,212),(-972,225),(-985,248),(-993,285)]
PF=FR+[(-705,450.9),(-690,450.2),(-675,448.6),(-662,445),(-650,438.5),(-639,429),(-630.5,418),(-624.5,408.5),(-614.5,388),(-606,367),(-597.5,350),(-590,333),(-584,318),(-578,301),(-574,285),(-574,270),(-586,248),(-618,232)]+FB
PF2=FR+[(-705,450.6),(-690,449.4),(-675,447.4),(-662,443.4),(-650,436.4),(-640.5,427),(-632.5,416.5),(-626.5,407),(-617,388),(-608.5,367),(-600,350),(-592.5,333),(-586.5,318),(-580.5,301),(-577,286),(-577,272),(-588,250),(-620,233.5)]+FB
PC=[(-951,358),(-944.5,378),(-932,398),(-916,416),(-893,433),(-868,443.5),(-840,448.4),(-800,450),(-765,449.7),(-720,448.4),(-695,446.6),(-677,443.6),(-664,439),(-653.5,430.5),(-645.5,418),(-640,404.5),(-634.5,391),(-628.5,377),(-621.5,363),(-612,346),(-603,327.5),(-596,310),(-591.5,294),(-594,279),(-608,267),(-640,262),(-696,259),(-748,257),(-812,250.5),(-874,249.5),(-915,261),(-941,286),(-954,318)]
PE=[(-931.5,354),(-927,374),(-917,392),(-903,410),(-888,421),(-866,430),(-834,435),(-790,435.6),(-743,435),(-719,434.2),(-704,432.4),(-692,426.5),(-684,418),(-678.5,408.5),(-670,389.5),(-661.5,369),(-652.5,349),(-643.5,328),(-634.5,306),(-629,292),(-632,283),(-642,279.6),(-696,277),(-770,273.5),(-828,271),(-872,272),(-907,285),(-923,311),(-931,335)]
def side(add):
    Lm=((-1010,180),(-560,470)); L1,L2,LC,LE=[Line(smooth(p,400,True),.13,2.2,16.,3.) for p in (PF,PF2,PC,PE)]; F1,F2,FC,FE=[lut(l.D,*Lm) for l in (L1,L2,LC,LE)]
    gx=fn([(-1000,111.2),(-840,111.5),(-745,112.6),(-713,112.6),(-695,111.9),(-677,110.4),(-645,106.8),(-620,104.6),(-600,104),(-560,103.5)]); us=lambda y,z:111.2+(gx(y)-111.2)*sst((z-250)/50)+4.4*sst((z-396)/52)*sst((-y-690)/90)+1.5*sst((300-z)/60)*sst((-y-700)/60); er=lambda y,z:3.2+6.8*sst((y+735)/50); sink=lambda y,z:8.6-4.6*sst((y+720)/50)*sst((z-262)/40)
    def ha(y,z): c=FC(y,z); return us(y,z)-1.6+np.where(c>0,1.6*np.exp(-(np.clip(c,0,20)/4.)**2),1.6-sink(y,z)*sst(-c/15.))-fall(-F1(y,z),er(y,z))
    hf=lambda y,z:107.6+1.3*sst((z-380)/50)+5.*(1-np.exp(np.minimum(FE(y,z),0)/8.))-fall(-FE(y,z)-.35,1.2)
    r1=er(*L1.C.T); eo=lambda ln:np.stack([0*ln.N[:,0],ln.N[:,0],ln.N[:,1]],1)
    q=L1.D+nor2(L1.D)*1.3; q=q[((L1.D[:,1]<262)|(L1.D[:,0]<-900))&(q[:,1]<327)]; q=q[np.argsort(np.arctan2(q[:,1]-330,q[:,0]+780))]         # the cover follows the frame's edge 1.3 mm away
    T=[(-1040,338.4),(-1006,339),(-994,335)]+[tuple(p) for p in q[::12]]+[(-556,266),(-300,262),(-226,262)]; covs=[Line(dense(np.array(f+T+[(-226,-70)],float),.8,3.),.2,3.,30.,1.) for f in ([(-1400,-70),(-1400,334.4)],[(-1190,-70),(-1206,30),(-1211,85),(-1207,125),(-1195,160),(-1180,190),(-1152,232),(-1117,276),(-1100,304),(-1085,338)])]; CVs=[lut(l.D,(-1410,-80),(-216,380),1.5) for l in covs]
    ul=fn([(-1400,100),(-1200,104),(-1030,111),(-960,113.5),(-862,113.5),(-722,113),(-620,111),(-540,109),(-250,107.6)]); fz=fn([(-1390,380),(-1359,330),(-1310,250),(-1268,150),(-1240,98),(-1228,76),(-1200,50),(-1150,34),(-1100,28),(-1000,28),(-930,24),(-760,-14),(-640,-33),(-560,-36),(-200,-36)]); ft=fn([(-1200,82),(-860,82),(-800,84.5),(-700,88.5),(-600,93),(-500,96),(-420,100),(-330,104),(-200,104.5)])     # floor under the cover; half width at the floor (U24, G1: 84-88 beside the mat's binding)
    def hc(CV,y,z): t=(208-z)/(208-np.minimum(fz(y),50)); t=np.where(t<.12,np.maximum(t+.12,0)**2/.48,t); return ul(y)-(ul(y)-ft(y))*np.minimum(t,1.1)-fall(-CV(y,z)-.4,3.)
    # infill between cover, frame and dash; its top runs up behind the dash
    q=L1.D+nor2(L1.D)*1.3; q=q[(q[:,0]<-940)&(q[:,1]>346)]; q=q[np.argsort(q[:,1])][::14]; T=[(-1040,339.8),(-1003,340.4)]+[tuple(p) for p in q if p[1]<372]+[(-1000,378),(-1020,387),(-1044,386)]; gap=np.array([tuple(p) for p in q if p[1]>360]+[(-957,426),(-980,424),(-1000,408),(-1040,392),(-1040,362)])
    infs=[Line(dense(np.array(a+T+b,float),2.,3.),.35,4.,60.,1.) for a,b in (([(-1398,335.8)],[(-1056,436),(-1398,436)]),([(-1074,339.5)],[(-1054,384),(-1059,366),(-1069,346)]))]; CIs=[lut(l.D,(-1410,325),(-930,445),1.) for l in infs]
    # the frame is a ring: columns run from its crest line outwards to the edge and inwards to the fabric
    C_,n_=LC.C,LC.N; wo=reach(F2,C_,n_,90.); tE=cKDTree(LE.D).query(C_)[1].astype(float); nE=len(LE.D); k=np.arange(len(C_)); sg=np.sign(np.median((np.diff(tE)+nE/2)%nE-nE/2)); u_=np.unwrap(tE*2*np.pi/nE)-sg*k*2*np.pi/len(C_); u_=gaussian_filter1d(u_,3.2,mode='wrap')+sg*k*2*np.pi/len(C_); j=np.round(u_*nE/2/np.pi).astype(int)%nE; E_=LE.D[j]; eN=nor2(LE.D)[j]; wi=np.linalg.norm(C_-E_,axis=1); iv=(E_-C_)/wi[:,None]; P_=C_+n_*wo[:,None]; re_=np.minimum(er(*P_.T),wo*.6); col=lambda d:C_+n_*d[:,None]
    ring=[E_+eN*(.306+o) for o in (0,.25,.8)]+[C_+iv*np.minimum(wi*k,d)[:,None] for k,d in ((.75,12.),(.55,8.),(.36,5.),(.16,2.2))]+[C_]+[col(np.minimum(wo*k,d)) for k,d in ((.07,1.2),(.16,2.8),(.27,5.),(.38,9.))]+[col(wo-np.maximum(re_*(1-np.cos(q)),o)) for q,o in zip(np.radians([84,60,40,24,12]),(1.6,1.2,.8,.45,.16))]+[col(wo-.006)]
    k=(L2.D[:,0]>-712)&(L2.D[:,1]>250); q=L2.D[k][np.argsort(-L2.D[k][:,1]-L2.D[k][:,0]*.0)][::1]; q=q[(np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]//10.)!=np.r_[-1,(np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]//10.)[:-1]]]; nS=L2.N[cKDTree(L2.C).query(q)[1]]; ws=reach(F1,q,nS,20.); k=ws>1.08; q,nS,ws=q[k],nS[k],ws[k]
    lo_=np.minimum(1.65,.906+(ws-.966)*.5); slat=[q+nS*(.906+(lo_-.906)*u)[:,None] for u in (0,.2,.53,1.)]+[q+nS*(lo_+(ws-.06-lo_)*u)[:,None] for u in (.28,.55,.78,.92,1.)]          # thins out to nothing under the pad
    for s,cov,CV,inf,CI in zip((1,-1),covs,CVs,infs,CIs):
        P3=lambda h:lambda y,z:np.stack([X0+s*h(y,z),y,z],1); ax=(s,0,0); dn=lambda d:(-s*d,0,0)
        M=P3(lambda y,z:ha(y,z)-np.maximum(fall(-F2(y,z),.8),fall(FE(y,z)-.3,.8)))
        add('con_frame',*strip(M,ring,ax)); add('con_frame',*rim(M,LE,-.306,None,dn(6),2,-eo(LE)))
        xw=95.3; V,F,N=rim(M,L2,.006,None,dn(17),3,eo(L2)); k=(V[:,1]>-708)&(V[:,2]>240); V[k,0]=X0+s*np.maximum(np.abs(V[k,0]-X0),xw+.7); add('con_frame',V,F,N)
        M=P3(lambda y,z:np.maximum(ha(y,z)-fall(F2(y,z)-.9,.7),xw)); add('con_frame',*strip(M,slat,ax,False))
        a=M(*slat[0].T); b=a-[s*6,0,0]; b[:,0]=X0+s*np.maximum(np.abs(b[:,0]-X0),np.minimum(np.abs(a[:,0]-X0),xw+.7)); S=np.array([a,b]); V,F=grid(S); N=np.tile(np.c_[0*nS[:,:1],-nS],(2,1)); add('con_frame',V,out(V,F,N),N)
        a=M(*slat[-1].T); i=a.copy(); i[:,0]=X0+s*(xw-.01); e=np.c_[0*nS[:,:1],nS]; V,F=grid(np.array([a,i])); N=np.tile(e,(2,1)); add('con_frame',V,out(V,F,N),N)
        V,F=grid(np.array([i,i-np.c_[0*nS[:,:1],nS*26]])); N=np.tile([-s,0,0.],(len(V),1)); add('con_frame',V,out(V,F,N),N)       # turns forward beside the rear face, 1 mm away from it
        M=P3(hf); add('con_knit',*field(M,lambda y,z:FE(y,z)+.35,[LE.at(.35+1.2*(1-np.cos(q))) for q in T4]+[LE.at(o) for o in (4,9,16)]+[near(LE,26,FE)],27.,None,ax)); add('con_knit',*rim(M,LE,.356,None,dn(5),2,eo(LE)))
        d=lambda y,z:np.maximum(np.maximum(CV(y,z)+.4,fz(y)-3-z),np.maximum(-(y+1360),y+248)); M=P3(lambda y,z:hc(CV,y,z)); g=np.array([(y,z) for z in (225.,208,190,150,95) for y in np.linspace(-1300,-270,18)]); g=g[g[:,1]>fz(g[:,0])+8]; g=np.r_[g[CV(*g.T)<-16],[(y,float(fz(y))-2.9) for y in np.linspace(-1359,-249,32)]]; add('con_hard',*field(M,d,[cov.at(.4+3*(1-np.cos(q))) for q in np.radians([5,30,58,86])]+[g],60.,None,ax)); V,F,N=rim(M,cov,.43,None,dn(12),2,eo(cov)); k=(V[F][:,:,2]>-39).all(1)&((V[F][:,:,1]>-1362)&(V[F][:,:,1]<-245)).all(1); add('con_dark',V,F[k],N)
        M=P3(lambda y,z:ul(y)-fall(-CI(y,z)-.4,2.)); add('con_hard',*field(M,lambda y,z:CI(y,z)+.4,[inf.at(.4+2*(1-np.cos(q))) for q in T4[::3]],60.,None,ax)); add('con_dark',*rim(M,inf,.41,None,dn(10),2,eo(inf)))
        # nothing shows through the shut lines: dark strips behind them
        n=nor2(L1.D); k=(L1.D[:,0]<-940)&(L1.D[:,1]<400)|(L1.D[:,1]<262); c,n=np.roll(L1.D,-np.where(k&~np.roll(k,1))[0][0],0),np.roll(n,-np.where(k&~np.roll(k,1))[0][0],0); c,n=c[:k.sum()][::26],n[:k.sum()][::26]
        for a,b in ((c-n*3,c+n*8),(np.array([(y,331.) for y in (-985,-1078)]+([(-1358,328.)] if s>0 else [])),np.array([(y,351.) for y in (-985,-1078)]+([(-1366,348.)] if s>0 else [])))):
            V,F=grid(np.array([np.c_[0*q[:,:1]+X0+s*98.5,q] for q in (a,b)])); N=np.tile([s,0.,0],(len(V),1)); add('con_dark',V,out(V,F,N),N)
        # lids behind the frame and the shut line: they keep the sun out of the narrow channels (thin shells alone let it through)
        q=L1.at((1.+23*sst((L1.C[:,0]+735)/30)*sst((L1.C[:,1]-284)/14))[:,None])[::5]; q=q[q[:,1]<408]; e=-1066 if s<0 else -1330
        for q,o in ((q,94.8),(np.array([(-975,312.),(e,312),(e,372),(-975,372)]),93.3),(np.array([(-1188,-30.),(-300,-45),(-300,140),(-1188,140)]),72.)): a=np.c_[0*q[:,:1]+X0+s*o,q]; a=np.r_[a,[a.mean(0)]]; n=len(q); F=np.array([[i,(i+1)%n,n] for i in range(n)]); N=np.tile([s,0.,0],(n+1,1)); add('con_dark',a,out(a,F,N),N)
        a=np.c_[0*gap[:,:1]+X0+s*92,gap]; F=np.array([[0,i,i+1] for i in range(1,len(a)-1)]); N=np.tile([s,0.,0],(len(a),1)); add('con_dark',a,out(a,F,N),N)          # dark gap between frame and dash
        if s<0:          # behind the open front end of the passenger's cover: its return, a dark wall and the grey air duct
            for ln,m,z0,z1 in ((cov,lambda y,z:hc(CV,y,z),-10,336),(inf,lambda y,z:ul(y),341,440)):
                k=(ln.N[:,0]<-.35)&(ln.C[:,0]<-1050)&(ln.C[:,1]>z0)&(ln.C[:,1]<z1); p=ln.at(.44)[k]; n=np.c_[0*p[:,:1],ln.N[k]]; o=np.argsort(p[:,1]); p,n=p[o],n[o]; a=P3(m)(*p.T); b=a.copy(); b[:,0]=X0-66; V,F=grid(np.array([a,b])); N=np.tile(n,(2,1)); add('con_hard' if ln is cov else 'con_dark',V,out(V,F,N),N)
            yy=np.array([-1080,-1150,-1200,-1228,-1240,-1268,-1310,-1359.]); V,F=grid(np.array([np.c_[0*yy+X0-67,yy,q] for q in (fz(yy)-3,np.maximum(fz(yy)+20,430))])); N=np.tile([-1.,0,0],(len(V),1)); add('con_dark',V,out(V,F,N),N)
            q=rnd([(-60,258),(-174,289),(-174,420),(-60,420)],[0,22,0,0],5); c=q.mean(0); S=np.array([np.c_[q[:,0]+(c[0]-q[:,0])*k,0*q[:,0]+y,q[:,1]+(c[1]-q[:,1])*k] for k,y in ((.16,-1149),(.05,-1150.5),(.012,-1155),(0,-1163),(0,-1300))]); S[-1,:,1]=np.interp(S[-1,:,2],[98,150,250,330,380,420],[-1240,-1268,-1310,-1359,-1390,-1412])-3; V,F,N=loops(S); N*=np.sign((N*(V-[c[0],-1200,c[1]])).sum()); add('con_hard',V,out(V,F,N),N); q=S[0]; V=np.r_[q,[q.mean(0)]]; n=len(q); F=np.array([[i,(i+1)%n,n] for i in range(n)]); N=np.tile([0,1.,0],(n+1,1)); add('con_hard',V,out(V,F,N),N)

# ---- low tray -----------------------------------------------------------------------------------------------------
Zm=151.; C1,C2=(-44.3,-537.3),(-39.2,-421.); T1,T2=(-21.8,-526.6,50.2),(-17.6,-413.4,49.6)     # floor inlays; edges of the cup openings (x, y, r)
def cpl(u,v,n): F=(u+1e-6)**n+(v+1e-6)**n; return F
def col_plan(x,y,a,b,cy,n=2.):
    """straight-sided towards the front, elliptic at the rear"""
    u=np.abs(x-X0)/a; v=np.maximum(y-cy,0)/b; g=np.hypot((u+1e-6)**(n-1)*n/a,(v+1e-6)**(n-1)*n/b); return np.maximum((cpl(u,v,n)-1)/np.maximum(g,1e-3),-60)
def low(add):
    sl=lambda y:-.013*(y+590)
    SEC=rnd([(107.6,262),(107.6,281),(104.5,289.5),(95,293),(83,291.5),(75.5,286.5),(73.2,276),(70.6,168),(61,151),(-90.4,151),(-90.4,246),(-87.,253),(-87.6,273.5),(-88.6,274.6),(-89.4,283),(-92,290),(-97,293),(-104.5,289.5),(-107.6,281),(-107.6,262),(-94.,138),(94.,138)],[0,6,6,8,8,6,20,26,12,3,2,2,2,2,5,5,6,6,6,0,4,4],5); S=lut(SEC,(-125,120),(125,360),.7)
    rear=lambda y:sst((y+318)/70)
    def tray(X):
        x,y,z=X[...,0],X[...,1],X[...,2]; d=S(x*(1+.13*rear(y)),z-sl(y)*np.clip((z-200)/60,0,1)); col=np.maximum(smax(col_plan(x,y,94.,90.,-124.),-(y+281),16.),z-340); return smin(d,col,30*sst((z-225)/50)*sst((y+345)/30)+4.)
    # straight from under the armrest to the bulkhead: one section swept forwards (no joint anywhere in the walls); the rails end inside the frame's feet, the walls run on under the upper tray
    ya,yb=-320.,-597.; xr=lambda x:np.where(x>0,84.9,86.95); q=Line(dense(SEC,.4,1.2),.06,1.3,24.,1.).C; q=np.roll(q,-np.argmin(np.hypot(q[:,0]-107.6,q[:,1]-262.5)),0); q=q[:np.argmin(np.hypot(q[:,0]+107.6,q[:,1]-262.5))+1]
    if q[len(q)//4,1]<q[0,1]-60: q=q[::-1]
    f=np.abs(q[:,0])-xr(q[:,0]); i=np.nonzero(f[:-1]*f[1:]<0)[0]; i0,i1=i[0],i[-1]; cut=lambda k:q[k]+(q[k+1]-q[k])*(np.sign(q[k,0])*xr(q[k,0])-q[k,0])/(q[k+1,0]-q[k,0]); q=np.r_[q[:i0+1],[cut(i0)],q[i0+1:i1+1],[cut(i1)],q[i1+1:]]; i0,i1=i0+1,i1+2
    tk=lambda y,z:1-.64*sst((-y-560)/17)*sst((z-256)/7)                                 # tucks in beside the frame's feet (U25)
    def at_(P,y):
        z=P[:,1]+sl(y)
        for _ in range(12): z=P[:,1]+sl(y)*np.clip((z-200)/60,0,1)
        a=np.abs(P[:,0]); return np.c_[np.sign(P[:,0])*np.where(a>95,95+(a-95)*tk(y,z),a),0*z+y,z]
    for P,ys in ((q,(ya,-440,-560,-564,-568,-572,-577,-583,yb)),(q[i0:i1+1],(yb,-640,-720,-881))):
        V,F=grid(np.array([at_(P,y) for y in ys])); N=grad(lambda X:tray(np.stack([np.where(np.abs(X[...,0])>95,np.sign(X[...,0])*(95+(np.abs(X[...,0])-95)/tk(X[...,1],X[...,2])),X[...,0]),X[...,1],X[...,2]],-1)),V,.1); add('con_hard',V,out(V,F,N),N)
    for P in (q[:i0+1],q[i1:]): P=P[P[:,1]>256]; V=at_(np.r_[P,[(np.sign(P[0,0])*xr(P[0,0]),262.)]],yb); n=len(V); V=np.r_[V,[V.mean(0)]]; F=np.array([[k,(k+1)%n,n] for k in range(n)]); N=np.tile([0,-1.,0],(n+1,1)); add('con_hard',V,out(V,F,N),N)
    add('con_hard',*mesh(lambda X:np.maximum(np.maximum(tray(X),X[...,1]+236),-(X[...,1]-ya)),(-112,ya-4,142),(110,-234,344),3.3,.3))
    # rubber mat and the two round inlays
    M=Line(dense(rnd([(-62,-878),(68,-878),(68.5,-340.5),(-60,-340.5)],[6,6,3,3],3),.8,1.),.05,1.5,60.,1.); m=lut(M.D,(-100,-900),(100,-320),1.); rg=lambda x,y:np.minimum(np.hypot(x-C1[0],y-C1[1]),np.hypot(x-C2[0],y-C2[1])); th=np.linspace(0,2*np.pi,48,endpoint=False)
    add('con_mat',*field(lambda x,y:np.stack([x,y,Zm+1.6-np.maximum(fall(-m(x,y),.8),fall(rg(x,y)-43.4,.8))],1),lambda x,y:np.maximum(m(x,y),43.4-rg(x,y)),edgerows(M,.8)+[np.c_[cx+r*np.cos(th),cy+r*np.sin(th)] for cx,cy in (C1,C2) for r in (43.41,43.6,43.9,44.3)],60.,None,(0,0,1)))
    for cx,cy in (C1,C2):
        pr=[(43.5,-.8),(43.3,1.),(42.8,2.2),(42.1,2.5),(41.3,2.3),(40.8,1.7),(40.4,.7)]
        for r in (36,27,18,9): pr+=[(r+1.4,.7),(r+.6,1.5),(r-.6,1.5),(r-1.4,.7)]
        add('con_rubber',*lathe(pr+[(.01,.7)],(cx,cy,Zm),np.eye(3),36),None,'box',55)
    # wall of the cup holders on the passenger's side: a plate on top with wide openings, narrower wells beneath it
    ln=lambda y:np.interp(y,[-600,-590,-566,-482,-452,-366,-340],[-50.5,-50.2,-47.4,-43.4,-38.8,-35.2,-34.]); zc=lambda x,y:254.4-.02*(x+50)+1.4*sst((y+470)/60)
    def cw(X):
        x,y,z=X[...,0],X[...,1],X[...,2]; f=np.clip((254-z)/104,0,1.1); d=x-ln(y)+6.*f; d=smax(d,-(y+592+17*f**1.3)-.06*(x+70),7.); d=smax(d,(y+346.5-3*f)+.07*(x+60),7.); d=smax(d,z-zc(x,y),5.)
        for (cx,cy),(tx,ty,tr) in ((C1,T1),(C2,T2)):
            well=np.maximum(np.hypot(x-cx-.3,y-cy)-44.9,z-243.5); lip=np.hypot(x-tx,y-ty)-tr; mouth=np.maximum(lip,236-z); d=smax(d,-mouth,3.4); d=smax(d,-smin(well,smax(lip-3.,z-243.5,2.),4.),2.6)
        return d
    PU=[(-77.6,-489.3),(-79.8,-484),(-79.6,-470),(-77.8,-452),(-76.4,-446.5),(-73.6,-443.6),(-69.6,-446.4),(-64.4,-455),(-61.3,-467.4),(-64.2,-479),(-70,-487.4),(-74.6,-490.2)]; lp=Line(dense(rnd(PU,2.2,3),.4,1.),.05,.8,9.,.6); hole=Line(lp.at(-1.),.05,.8,9.,.6)
    V,F,N=mesh(lambda X:np.maximum(cw(X),-89.8-X[...,0]),(-91.6,-616,Zm-1),(-28,-336,262),2.1,.13)
    add('con_smooth',V,F,N)
    dk=lambda x,y:np.stack([x,y,zc(x,y)+.4],1); add('gap',*strip(dk,[hole.at(.01),hole.at(1.5)],(0,0,1))); x_=np.linspace(-80.2,-61,4); add('gap',*strip(dk,[np.c_[x_,0*x_+y_] for y_ in (-468.1,-466.7)],(0,0,1),False))          # dark line round and between the two keys
    for a,b in ((-600,-467.8),(-467.,-400)):
        for q in plate(poly_cut(lp.D,a,b,1),257.4,1.1,3.4,.05,9.,lambda x,y:1.1*np.exp(-((x+70)/7.)**2),.4,.7): add('con_key',*q)
    Rk=np.array([(.1,1.,0),(-1.,.1,0),(0,0,1.005)]).T/1.005
    for y in (-479,-456): add('dec_con_push',*quad((-71.3,y,258.58),Rk,15,6))
    # sliding divider in the middle post: a flap between two dark guides
    fl=np.array([-44.6,-466.8,198.]); Rf=rot(rz=-9.5)@rot(ry=2.6); fr=lambda X:loc(X,fl,Rf)
    add('con_well',*mesh(lambda X:rbox(fr(X),(4.6,25.5,92),1.2),(-56,-486,150),(-33,-448,246),1.9,.1)); add('con_smooth',*mesh(lambda X:rbox(fr(X)-[1.4,0,1.],(4.6,17.,92),1.6),(-55,-482,150),(-32,-452,247),1.9,.1))
    for s_ in (-1,1):
        for z in np.arange(34,46,2.6): V,F=brick((2.2,s_*10.6,z),(2.6,3.6,1.5)); add('con_key',V@Rf.T+fl,out(V,F,V-[2.2,s_*10.6,z]),None,'box',25)

# ---- armrest ------------------------------------------------------------------------------------------------------
YG=-75.                                                                              # joint between front and rear pad
def arm(add):
    yf,LL=-332.,86.; y0=yf+LL
    def plan(x,y,W,n=2.05): u=np.abs(x-X0)/W; v=np.maximum(y0-y,0)/LL; g=np.hypot((u+1e-6)**(n-1)*n/W,(v+1e-6)**(n-1)*n/LL); return np.maximum((cpl(u,v,n)-1)/np.maximum(g,2e-3),-60)     # rounded nose
    def tail(x,y,W,b,n): u=np.abs(x-X0)/W; v=np.maximum(y+100,0)/b; g=np.hypot((u+1e-6)**(n-1)*n/W,(v+1e-6)**(n-1)*n/b); return np.maximum((cpl(u,v,n)-1)/np.maximum(g,2e-3),-60)        # rounded rear end
    def fpad(X): x,y,z=X[...,0],X[...,1],X[...,2]; d=plan(x,y,105.5-4.5*sst((y+230)/150))+.42*np.clip(429-z,0,None); d=edge(d,z-(472.6-.03*(y+200))+1.2*((x-X0)/100)**2,43.); return edge(d,y-(YG-.5),7.)
    def rpad(X): x,y,z=X[...,0],X[...,1],X[...,2]; d=tail(x,y,101.,119.,3.6)+.25*np.clip(449-z,0,None); d=edge(d,z-(470.2-.055*(y+75))+1.2*((x-X0)/100)**2,34.); return edge(d,(YG+.5)-y,3.)
    def outline(f,z,c,n=700):       # section at height z seen from c
        a=np.linspace(0,2*np.pi,n,endpoint=False); D=np.stack([np.cos(a),np.sin(a),0*a],1); P=cast(f,np.tile([c[0],c[1],z],(n,1)).astype(float),D,0,320,160); return P[:,:2]
    for f,zw,zb,c in ((fpad,429.5,411.4,(X0,-190.)),(rpad,450.5,445.6,(X0,-40.))):
        ln=Line(dense(outline(f,zw,c),.6,1.2),.12,1.8,15.,2.); D=lut(ln.D,ln.D.min(0)-5,ln.D.max(0)+5,1.); M=lambda x,y:cast(f,np.c_[x,y,0*x+zw],np.tile([0,0,1.],(len(x),1)),0,60,30); q=[near(ln,o,D) for o in (.05,.5,1.5,3.2,6,10,16,24,34)]; V,F,_=field(M,D,q,16.,None,(0,0,1)); add('con_soft',V,F,grad(f,V,.15))
        h=zw-zb; R=[]; O3=np.c_[ln.N,0*ln.N[:,0]]
        for z,o in ((zw,None),(zw-h*.35,None),(zw-h*.7,None),(zb+1.,None),(zb+.25,.35),(zb,1.2),(zb,7.)): P=cast(f,np.c_[ln.at(9.),np.full(len(ln.C),z)],O3,0,14,40); R.append(P-O3*(o or 0))
        R[0]=np.c_[ln.at(.05),M(*ln.at(.05).T)[:,2]]; S=np.array(R); V,F=grid(S,True); N=grad(f,V,.15); m=len(ln.C); N[4*m:5*m]=N[4*m:5*m]*.7+[0,0,-.7]; N[4*m:5*m]/=np.linalg.norm(N[4*m:5*m],axis=1)[:,None]; N[5*m:]=(0,0,-1); add('con_soft',V,out(V,F,N),N)
    add('gap',*mesh(lambda X:np.maximum(np.maximum(plan(X[...,0],X[...,1]-14,86.),tail(X[...,0],X[...,1],84.,100.,3.6)),np.abs(X[...,2]-424)-18),(-92,-325,402),(90,6,446),6.,1.6))
    # satin plate round the rear end, drawn in (length along it, height): rounded ends, a shallow recess from socket to socket, discs turned a little outwards in it; a rounded lip above it carries the rear pad
    zb0,hw,zs=411.5,31.,-2.
    a=np.linspace(0,np.pi,900); D=np.stack([np.cos(a),np.sin(a),0*a],1); bd=lambda X:tail(X[...,0],X[...,1],103.4,140.,3.5); C=cast(bd,np.tile([X0,-95.,zb0],(900,1)).astype(float),D,0,200,120)[:,:2]; C=np.r_[[[X0+103.4,-130.]],C,[[X0-103.4,-130.]]]; sa=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; t=np.arange(0,sa[-1],1.); C=np.stack([np.interp(t,sa,C[:,i]) for i in (0,1)],1); C=gaussian_filter1d(C,3,axis=0,mode='nearest'); mid=sa[-1]/2; T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Nn=np.stack([T[:,1],-T[:,0]],1); Nn*=np.sign((Nn*(C-[X0,-100])).sum())
    ip=lambda A,s:np.stack([np.interp(s+mid,t,A[:,i]) for i in (0,1)],1); half=len(C)//2; se=abs(np.interp(-76.,C[:half,1],t[:half])-mid); sx=lambda x:(np.interp(-x,X0-C[:,0],t)-np.interp(x,X0-C[:,0],t))/2; us=[sx(66.6),sx(-66.6)]; ov=Line(rrect(2*se,2*hw,hw-1,24),.07,1.6,9.,1.5); st=Line(rrect(2*abs(sx(83.4)),45.2,22.5,24)+[0,-4.2],.05,1.8,9.,1.); box2=((-se-12,-hw-10),(se+12,hw+10)); Do,Ds=lut(ov.D,*box2,.8),lut(st.D,*box2,.8)
    th=np.linspace(0,2*np.pi,72,endpoint=False); dd=[dish(Ds,u,zs,.6,18.4,27.5,2.5+2.0*np.cos(th)*k,16.4) for u,k in zip(us,(1,-1))]; ex_=[lut(q[-1],*box2,.8) for _,q in dd]; far=lambda s,v:-np.minimum(ex_[0](s,v),ex_[1](s,v))
    def Mb(s,v): h=.8+1.4*(np.abs(v)/hw)**3+fall(-Do(s,v),2.4)+2.4*(1-(1-np.clip(-Ds(s,v)/2.,0,1))**2)+dd[0][0](s,v)+dd[1][0](s,v); return np.c_[ip(C,s)-ip(Nn,s)*h[:,None],zb0+v]
    def face(V,F,N): N=N*(np.sign(((V[:,:2]-[X0,-100])*N[:,:2]).sum(1)))[:,None]; add('con_band',V,out(V,F,N),N)
    ro=[ov.at(2.4*(1-np.cos(q))) for q in T4]+[ov.at(2.6)]; rs=[st.at(o) for o in (0,.3,.8,1.4,2.1)]; face(*strip(Mb,ro,(0,1,0))); face(*strip(Mb,rs,(0,1,0))); face(*field(Mb,lambda s,v:np.maximum(Do(s,v)+2.595,-Ds(s,v)),[ro[-1],rs[0]],11.)); face(*field(Mb,lambda s,v:np.maximum(Ds(s,v)+2.095,far(s,v)-1.),[rs[-1]]+[q[-1] for _,q in dd]+[q[-2] for _,q in dd],11.))
    for _,q in dd: face(*strip(Mb,q[::2],(0,1,0)))
    e=ov.at(2.4*(1-np.cos(T4[0]))); n3=ip(Nn,e[:,0]); tg=ip(T,e[:,0]); a0=Mb(e[:,0],e[:,1]); S=np.array([a0-np.c_[n3*k,0*n3[:,0]] for k in (0,5,11)]); V,F=grid(S,True); N=np.tile(np.c_[tg*ov.N[:,:1],ov.N[:,1]],(3,1)); add('con_band',V,out(V,F,N),N)
    for u,k in zip(us,(1,-1)):
        n=ip(Nn,np.array([u]))[0]; q=rot(rz=k*-7.)@np.r_[n,0]; R=frame((q[0],q[1],.03)); n=R[:,2]; c=np.r_[ip(C,np.array([u]))[0],zb0+zs]-n*6.6
        add.fix('gap',*lathe([(19.6,-2.5),(19.,.2),(18.5,.4),(17.95,-.3),(17.9,-1.5)],c,R,44),None,'box',60); add.fix('con_key',*lathe([(17.7,-2.5),(17.7,.9),(17.3,1.6),(16.5,1.9),(9,2),(.01,2.)],c,R,44),None,'box',50); add.fix('dec_con_usbc',*quad(c+n*2.15,R,33,33))
    s_=np.r_[np.linspace(-se+3,-abs(us[0])-22,8),np.linspace(-abs(us[0])-15,abs(us[0])+15,30),np.linspace(abs(us[0])+22,se-3,8)]; P,Q=ip(C,s_),ip(Nn,s_); w=reach(lambda x,y:-tail(x,y,96.,112.,3.6),P-Q*.5,-Q,40.)+.5; S=np.array([np.c_[P-Q*np.minimum(o+f*w,w)[:,None],0*w+z] for o,f,z in ((1.6,0,438.),(1.2,0,441.9),(1.3,0,443.2),(2.,.03,444.5),(2.8,.12,445.2),(3.2,.35,445.9),(2.,.7,446.5),(0,1.,446.9))]); V,F,N=loops(S,closed=False); N*=np.sign(N[-30:,2].sum()); add('con_band',V,out(V,F,N),N)
    # hard lower body: under the front pad it narrows to the column, at the rear it sweeps up to the plate in one hollow curve
    def lower(X):
        x,y,z=X[...,0],X[...,1],X[...,2]; fr=plan(x,y,98.)+.18*np.clip(411-z,0,None)+.0042*np.clip(400-z,0,None)**2; up=np.maximum(np.maximum(smax(fr,y+56,12.),z-410.4),300-z); h=np.clip((z-306)/73,0,1)**2.3
        neck=np.maximum(smax(col_plan(x,y,94.,90.,-124.)*(1-h)+(tail(x,y,100.5,133.,3.4)+2.6)*h,-(y+281),18.),z-379.); d=smin(up,neck,16.); core=np.maximum(np.maximum(tail(x,y,100.5,133.,3.4)+3.4+7.5*sst((y+50)/25),np.abs(z-409)-32.6),-(y+92)); return np.minimum(np.maximum(d,218-z),core)
    a=np.linspace(0,np.pi,39); D=np.stack([np.cos(a),np.sin(a),0*a],1); yo=np.array([-255.,-228,-200,-172,-146]); D=np.r_[np.tile([1.,0,0],(5,1)),D,np.tile([-1.,0,0],(5,1))]; yo=np.r_[yo,0*a-124,yo[::-1]]; zz=np.r_[221.5,240,262,284,304,320,333,345,355,364,372,378.4]; S=np.array([cast(lower,np.c_[0*yo+X0,yo,0*yo+z],D,60,178,60) for z in zz]); V,F=grid(S); N=grad(lower,V,.4); add('con_hard',V,out(V,F,N),N)
    V,F,N=mesh(lambda X:np.maximum(np.maximum(lower(X),np.where(X[...,2]<330,-(X[...,1]+262),-99.)),np.where(X[...,2]<377.5,X[...,1]+249.,-99.)),(-104,-326,221.5),(102,34,444),3.1,.14); F=F[~((V[F][:,:,1]>-249.6)&(V[F][:,:,2]<377.)).all(1)]; k=(V[:,1]>-258)&(V[:,2]<376.5); N[k]=grad(lower,V[k],.4); add('con_hard',V,F,N)
    # raised squares in two rows round the column
    th=np.linspace(0,np.pi,2400); ex=np.stack([94*np.cos(th),-124+90*np.sin(th)],1); ar=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ex,axis=0),axis=1))]; mid2=ar[1200]; at=lambda s:np.stack([np.interp(s,ar,ex[:,i]) for i in (0,1)],-1); sq=[[],[],[]]; k0=0
    for zc,o in ((259.6,6.7),(242.,-9.)):
        for k in range(-4,5):
            s0=mid2-(o+k*33.3)
            if not 12<s0<ar[-1]-12: continue
            s=np.linspace(s0-7.4,s0+7.4,4); p=at(s); nn=np.c_[p[:,0]/94**2,(p[:,1]+124)/90**2]; nn/=np.linalg.norm(nn,axis=1)[:,None]; S=np.array([np.c_[p+nn*h,np.full(4,zc+dz)] for dz,h in ((-7.6,-.5),(-7.6,.35),(-7.2,.8),(7.2,.8),(7.6,.35),(7.6,-.5))]); S[:,:,0]+=X0
            m=np.array([0,1,1,1,1,0])[:,None,None]; S=np.concatenate([S[:,:1]-np.r_[nn[0]*.9,0]*m,S,S[:,-1:]-np.r_[nn[-1]*.9,0]*m],1); V,F=grid(S); N=np.c_[np.repeat(nn[1:2],len(V),0),0*V[:,0]]+(V-S.reshape(-1,3).mean(0))*.05; sq[0].append(V); sq[1].append(out(V,F,N)+k0); k0+=len(V)
    add('con_hard',np.concatenate(sq[0]),np.concatenate(sq[1]),None,'box',25)
    # foot down to the carpet
    q=Line(dense(np.r_[[(X0+101.5,-262.)],ex/[94,90]*[101.5,97]*1.+[X0,-124*(1-97/90)],[(X0-101.5,-262.)]],.8,1.),.1,2.,20.,1.); R=[]
    for z,o in ((221.8,12.),(221.8,5.),(221.4,3.),(220.3,1.3),(218.8,.35),(216.8,0.),(170,-2.8),(100,-6.7),(30,-10.5),(-37,-14.2)): R.append(np.c_[q.at(o),np.full(len(q.C),z)])
    V,F,N=loops(R); N*=np.sign((N[-len(q.C):,:2]*q.N).sum()); add('con_hard',V,out(V,F,N),N)

# ---- belt buckles -------------------------------------------------------------------------------------------------
def buckles(add):
    for s,c,yaw in ((1,(127.5,-343,349.),8.),(-1,(-122,-371,360.),20.)):
        c=np.array(c); ax=np.array([-.10*s,-.30,.95]); ax/=np.linalg.norm(ax); y=np.array([-np.sin(rad(yaw))*s,np.cos(rad(yaw)),0]); y-=ax*(y@ax); y/=np.linalg.norm(y); R=np.stack([np.cross(y,ax),y,ax],1); lay=on_plane(c,R)
        ln=Line(rrect(24,44,6.5,6),.05,1.,40.,.8); rows=[]
        for w,o in ((-7,3.6),(1.2,3.),(2.2,2.7),(2.6,2.),(2.5,1.),(1.9,.3),(.8,0),(-13.4,.35),(-14,.75),(-14.6,.4),(-50,1.6),(-70,2.6),(-75,3.6),(-77.4,5.5),(-78,9.)): rows.append(np.c_[ln.at(o),np.full(len(ln.C),w)])
        V,F,N=loops(rows); N*=np.sign((N[10*len(ln.C):11*len(ln.C),:2]*ln.N).sum()); add('con_black',*lay(V,out(V,F,N),N))
        # red key on the side of the console, the slot for the tongue behind it
        add('con_hard',*lay(*boxm((0,0,-5.8),(18.5,39,2.6),.6))); add('gap',*lay(*boxm((s*5.6,0,-4.4),(4.4,25,.6),.25)))
        for q in plate(rrect(10.6,36.6,3.4,5)-[s*3.5,0],1.1,2.2,7.,.05,9.,lambda u,v:-.10*(u*s+3.5)-.0012*v**2,.6): add('press_red',*lay(*q))
        Q=np.stack([R[:,1]*s,-R[:,0]*s,R[:,2]],1); add('dec_con_press',*quad(c+R@[-s*3.6,0,1.16],Q@rot(rx=5.7),20,5))
        # felt patch against rattling on the same side
        P=dense(rnd([(-16.5,-17.5),(16.5,-17.5),(14.5,-66),(-13,-66)],[2,2,5,5],4),.5,.8); n=-s*R[:,0]+.035*ax; Rf=frame(n,ax); k=1 if Rf[:,0]@R[:,1]>0 else -1; o=c+R@[-s*11.75,0,-15]
        for q in plate((P+[0,15.])*[k,1],.75,.7,1.6,.1,16.,None,1.): add('con_felt',*on_plane(o,Rf)(*q))
        for b in (-14,15): add('satin_dark',*lathe([(3.2,-2),(3.2,.6),(2.6,1.2),(1.4,1.2),(1.3,.2),(.01,.2)],c+R@[s*9.6,b,-72.],frame(R[:,0]*s),12))
        b=c-ax*72; e=np.array([s*118.,b[1]+34,205.]); P=curve([b,b*.55+e*.45+np.array([0,2,0]),e],9); V,F=grid(sweep(P,12.5,10,.14,R[:,0]),True); add('belt',V,F,None,None,60)

def seen(O,far=260.,rings=1):
    """leave out faces nobody can ever see in either hand: no free line of sight from them to open space (the carpet closes the underside)"""
    from trimesh.ray.ray_pyembree import RayMeshIntersector; import trimesh
    S=[o for o in O if not o[1].startswith('dec')]; n=np.cumsum([0]+[len(o[2]) for o in S]); V=np.concatenate([o[2] for o in S]); F=np.concatenate([np.asarray(o[3])+k for o,k in zip(S,n)]); f0=np.cumsum([0]+[len(o[3]) for o in S])
    g=np.array([(-900,-1700,-36),(900,-1700,-36),(900,900,-36),(-900,900,-36)],float); ok=np.zeros(len(F),bool); i=np.arange(56)+.5; ph=np.arccos(1-2*i/56); th=np.pi*(1+5**.5)*i; D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1); D=D[D[:,2]>-.75]
    turn=np.concatenate([np.full(len(o[2]),-1. if o[0]=='cabin' else 1.) for o in S])
    for hand in (1,-1):
        Vh=V if hand>0 else V*np.c_[turn,0*turn+1,0*turn+1]; R=RayMeshIntersector(trimesh.Trimesh(np.r_[Vh,g]*.001,np.r_[F,len(V)+np.array([[0,1,2],[0,2,3]])],process=False)); T=Vh[F]; m=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); m/=np.linalg.norm(m,axis=1)[:,None]+1e-12
        for w in ((.34,.33,.33),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8)):
            c=np.einsum('i,nij->nj',w,T)
            for side in (1,-1):
                for d in D:
                    j=np.nonzero(~ok&((m@d)*side>.03))[0]
                    if not len(j): continue
                    h=np.full(len(j),1e9); loc_,ir,_=R.intersects_location((c[j]+m[j]*side*.12)*.001,np.repeat(d[None],len(j),0),multiple_hits=False); h[ir]=np.linalg.norm(loc_*1000-c[j][ir],axis=1); ok[j[h>far]]=True
    _,w=np.unique(np.round(V*50).astype(np.int64),axis=0,return_inverse=True); w=w.ravel()
    for _ in range(rings): k=np.zeros(w.max()+1,bool); k[w[F[ok]]]=True; ok|=k[w[F]].any(1)
    R=[]; q=0
    for o in O:
        if o[1].startswith('dec'): R.append(o); continue
        f=np.asarray(o[3])[ok[f0[q]:f0[q+1]]]; q+=1
        if not len(f): continue
        u,i=np.unique(f,return_inverse=True); uv=o[5]; R.append((o[0],o[1],np.asarray(o[2])[u],i.reshape(-1,3),None if o[4] is None else np.asarray(o[4])[u],uv if uv is None or isinstance(uv,str) else np.asarray(uv)[u],o[6]))
    return R
def adder(O):
    """add(..): mirrored for right-hand drive; add.fix(..): the same way round in every car (sockets, USB panel, button pod, tray floor)"""
    def add(m,V,F,N=None,uv='box',deg=35): O.append(('cabin',m,V,F,N,uv,deg))
    def fix(m,V,F,N=None,uv='box',deg=35): O.append(('centre',m,V,F,N,uv,deg))
    add.fix=fix; return add
def parts():
    O=[]; add=adder(O)
    for f in (head,neck,side,low,arm,buckles): f(add)
    return seen(O)
if __name__=='__main__':
    import time,sys; D={}
    for f in (head,neck,side,low,arm,buckles):
        if len(sys.argv)>1 and f.__name__ not in sys.argv[1:]: continue
        t=time.time(); O=[]; f(adder(O)); O=[(o[1],len(o[3])) for o in O]; print(f.__name__,round(time.time()-t,1),'s',sum(n for _,n in O),O if len(O)<16 else [o for o in O if o[1]>500])
