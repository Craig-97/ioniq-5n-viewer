"""mesh helpers: lofts, plates, tubes, faired fills, panels with rounded rims, soft crease strips"""
import numpy as np,triangle
from skin import Patch,resamp,X,D,spl
class Model:
    def __init__(s): s.P=[]
    def add(s,node,mat,V,F,deg=35,N=None,uv=None,mir=False,flip=False):
        V=np.asarray(V,float); F=np.asarray(F,int); F=F[:,::-1] if flip else F
        if not len(F): return
        s.P.append((node,mat,V,F,N,uv,deg))
        if mir: s.P.append((node,mat,V*[-1,1,1],F[:,::-1],None if N is None else N*[-1,1,1],uv,deg))
    def join(s,o): s.P+=o.P
unit=lambda v:np.asarray(v,float)/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def grid(R,cu=False,cv=False):
    """(m,n,3) rows -> V,F; cu closes rows, cv closes columns"""
    R=np.asarray(R,float); m,n=R.shape[:2]; I=np.arange(m*n).reshape(m,n)
    if cv: I=np.vstack([I,I[:1]])
    if cu: I=np.hstack([I,I[:,:1]])
    a,b,c,d=I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]; return R.reshape(-1,3),np.vstack([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)])
def cat(L):
    V=[];F=[];o=0
    for v,f in L: V.append(v); F.append(np.asarray(f)+o); o+=len(v)
    return np.vstack(V),np.vstack(F)
def rows(*C,n=None,h=20.):
    """polylines with the same number of samples"""
    n=n or int(max(np.linalg.norm(np.diff(np.asarray(c,float),axis=0),axis=1).sum() for c in C)/h)+2; return np.stack([resamp(c,n=n) for c in C])
def bez(R,k):
    """refine rows by a spline through them (rows direction), k per span"""
    from scipy.interpolate import PchipInterpolator,CubicSpline; R=np.asarray(R); t=np.arange(len(R)); return (CubicSpline if len(R)>2 else PchipInterpolator)(t,R,axis=0)(np.linspace(0,len(R)-1,(len(R)-1)*k+1))
def frame(n,up=(0,0,1)):
    n=unit(n); u=np.cross(up,n); u=unit(u) if np.linalg.norm(u)>1e-6 else np.array([1.,0,0]); return np.stack([u,np.cross(n,u),n])
def tri2(loops,h=None,holes=()):
    """2D loops (first outer, rest holes) -> triangulated"""
    P=np.vstack(loops); S=[];o=0; H=[]
    for k,l in enumerate(loops): n=len(l); i=np.arange(n)+o; S.append(np.stack([i,np.roll(i,-1)],1)); o+=n; 
    d=dict(vertices=P,segments=np.vstack(S))
    if len(loops)>1:
        for l in loops[1:]: t=triangle.triangulate(dict(vertices=np.asarray(l),segments=np.stack([np.arange(len(l)),np.roll(np.arange(len(l)),-1)],1)),'pQ'); tv=t['vertices'][t['triangles']]; a=np.abs((tv[:,1,0]-tv[:,0,0])*(tv[:,2,1]-tv[:,0,1])-(tv[:,1,1]-tv[:,0,1])*(tv[:,2,0]-tv[:,0,0])); H.append(t['vertices'][t['triangles'][a.argmax()]].mean(0))
        d['holes']=np.array(H)
    t=triangle.triangulate(d,'pQ' if h is None else f'pq25a{h*h*.6:.2f}YYQ'); return t['vertices'],t['triangles']
def offset(P,d,closed=True):
    """2D loop moved inwards (ccw) by d with mitred corners"""
    P=np.asarray(P,float); a=unit(P-np.roll(P,1,0)); b=unit(np.roll(P,-1,0)-P); 
    if not closed: a[0]=b[0]; b[-1]=a[-1]
    na=np.stack([-a[:,1],a[:,0]],1); nb=np.stack([-b[:,1],b[:,0]],1); m=unit(na+nb); c=np.maximum((m*na).sum(1),.45); return P+m*(d/c)[:,None]
def ccw(P): P=np.asarray(P,float); x,y=P.T; return P if (x*np.roll(y,-1)-y*np.roll(x,-1)).sum()>0 else P[::-1]
def slab(loop,O,M,t,r=1.,h=None,holes=(),back=False,k=2):
    """flat plate: 2D outline(s) in the plane O + M[0]*x + M[1]*y, face at +0, thickness t to the back, rounded front edge r"""
    out=[]; W=lambda p,z:O+p[:,[0]]*M[0]+p[:,[1]]*M[1]+np.broadcast_to(np.asarray(z,float),(len(p),))[:,None]*M[2]
    L=[ccw(loop)]+[ccw(q)[::-1] for q in holes]; face=[offset(l,r) for l in L]; v,f=tri2(face,h); out.append((W(v,0),f))
    if back: v,f=tri2(L,h); out.append((W(v,-t),f[:,::-1]))
    for l in L:
        R=[W(offset(l,r*(1-np.sin(a))),-r*(1-np.cos(a))) for a in np.linspace(0,np.pi/2,k+1)]+[W(l,-t)]; V,F=grid(np.stack(R),cu=True); out.append((V,F[:,::-1]))
    return cat(out)
def tube(P,r,n=8,closed=False,cap=True,up=None):
    P=np.asarray(P,float); T=unit(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else unit(np.gradient(P,axis=0)); u=np.array(up if up is not None else ([0,0,1.] if abs(T[0,2])<.9 else [1.,0,0])); r=np.broadcast_to(r,len(P)); R=[]
    for p,t,q in zip(P,T,r):
        u=unit(u-t*(u@t)); w=np.cross(t,u); a=np.arange(n)*2*np.pi/n; R.append(p+q*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    V,F=grid(np.array(R),cu=True,cv=closed); 
    if cap and not closed: m=len(V); V=np.vstack([V,P[:1],P[-1:]]); i=np.arange(n); j=(i+1)%n; e=m-n; F=np.vstack([F,np.stack([np.full(n,m),j,i],1),np.stack([np.full(n,m+1),e+i,e+j],1)])
    return V,F
def lathe(prof,c,ax,n=48,a0=0,a1=2*np.pi):
    """profile (radius, along axis) turned about ax through c"""
    M=frame(ax); full=abs(a1-a0-2*np.pi)<1e-6; a=np.linspace(a0,a1,n+(0 if full else 1),endpoint=not full); prof=np.asarray(prof,float); R=np.array(c)+prof[:,0][:,None,None]*(np.cos(a)[:,None]*M[0]+np.sin(a)[:,None]*M[1])+prof[:,1][:,None,None]*M[2]; return grid(R,cu=full)
def fill(cs,proj,h,inner=(),holes=(),wc=30.,soft=(),name='fill'):
    """faired surface through a closed chain of curves; inner = [(curve, crease 0..1, weight)]"""
    s=Patch(name,proj,h); 
    for c in cs: s.add(np.asarray(c,float) if not isinstance(c,str) else c,tol=h*.35)
    for c,k,w in inner: s.add(np.asarray(c,float),crease=k,w=w,tol=h*.35)
    s.holes=list(holes); s.mesh(); s.solve(it=2,wc=wc,wd=0,ws=0,quiet=True); return s
def pj(d,up=(0,0,1)):
    M=frame(d,up); return lambda P:np.asarray(P)@M[:2].T
def smooth(V,F,deg):
    """corner graph: normals shared over edges flatter than deg; positions welded first"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    q=np.round(V*200).astype(np.int64); _,w=np.unique(q,axis=0,return_inverse=True); w=w.ravel(); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; fn=np.cross(b-a,c-a); ar=np.linalg.norm(fn,axis=1); ok=ar>1e-7; F=F[ok]; fn=fn[ok]; ar=ar[ok]; u=fn/ar[:,None]; m=len(F); W=w[F]
    f=np.tile(np.arange(m),3); k=np.repeat(np.arange(3),m); A=W[f,k]; B=W[f,(k+1)%3]; lo,hi=np.minimum(A,B),np.maximum(A,B); ca=np.where(A<B,3*f+k,3*f+(k+1)%3); cb=np.where(A<B,3*f+(k+1)%3,3*f+k); key=lo.astype(np.int64)*(w.max()+1)+hi; o=np.argsort(key,kind='stable'); key=key[o]; s=np.where(key[1:]==key[:-1])[0]; i,j=o[s],o[s+1]; g=(u[f[i]]*u[f[j]]).sum(1)>np.cos(np.radians(deg)); i,j=i[g],j[g]
    n,l=connected_components(coo_matrix((np.ones(2*len(i)),(np.r_[ca[i],cb[i]],np.r_[ca[j],cb[j]])),shape=(3*m,)*2),directed=False); N=np.zeros((n,3)); np.add.at(N,l,np.repeat(fn,3,0)); P=np.zeros((n,3)); P[l]=V[F.ravel()]; src=np.zeros(n,int); src[l]=F.ravel(); return P,unit(N),l.reshape(-1,3),src
def finish(p):
    node,mat,V,F,N,uv,deg=p
    if N is not None: return node,mat,V,np.asarray(N,float),F,uv
    P,n,f,s=smooth(V,F,deg); return node,mat,P,n,f,(None if uv is None else np.asarray(uv)[s])
def blank(M,mat,pc,pn,sg,w=260/.988,h=55.5,t=1.6):
    """blank number plate: one flat face, uv 0..1 from the lower left corner as it is read; sg 1 = seen from behind the car"""
    pn=unit(pn); up=np.array([0,0,1.]); up=unit(up-pn*(up@pn)); r=np.array([-1.*sg,0,0]); u,v=np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,3)); u,v=u.ravel(),v.ravel(); V=pc+pn*t+r*((u-.5)*2*w)[:,None]+up*((v-.5)*2*h)[:,None]
    I=np.arange(27).reshape(3,9); a,b,c,d=I[:-1,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(),I[1:,:-1].ravel(); M.add('shell',mat,V,np.r_[np.c_[a,b,c],np.c_[a,c,d]],N=np.tile(pn,(27,1)),uv=np.stack([u,v],1))
