"""Small signed-distance toolkit: smooth solids in mm -> clean light meshes with true normals."""
import numpy as np,meshoptimizer as mo; from skimage.measure import marching_cubes as mc
from scipy.interpolate import PchipInterpolator
rad=np.radians
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def L(v): return np.sqrt((v*v).sum(-1))
def rot(rx=0,ry=0,rz=0):
    a,b,c=rad(rx),rad(ry),rad(rz); X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]); Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]); return Z@Y@X
def loc(X,c,R=None): q=X-np.asarray(c,float); return q if R is None else q@R          # into the frame whose columns are R
def rbox(q,s,r): d=np.abs(q)-(np.asarray(s,float)/2-r); return L(np.maximum(d,0))+np.minimum(d.max(-1),0)-r
def capsule(X,a,b,ra,rb=None): a,b=np.array(a,float),np.array(b,float); rb=ra if rb is None else rb; d=b-a; t=np.clip(((X-a)@d)/(d@d),0,1); return L(X-a-t[...,None]*d)-(ra+(rb-ra)*t)
def cyl(q,r,h,k=1.,ax=1): o=[i for i in range(3) if i!=ax]; return smax(np.hypot(q[...,o[0]],q[...,o[1]])-r,np.abs(q[...,ax])-h/2,k)
def torus(q,R,r,ax=1): o=[i for i in range(3) if i!=ax]; return np.hypot(np.hypot(q[...,o[0]],q[...,o[1]])-R,q[...,ax])-r
def poly2(u,v,P):
    """signed distance to a closed polygon"""
    P=np.asarray(P,float); sh=u.shape; p=np.stack([u.ravel(),v.ravel()],1); out=np.empty(len(p)); B=np.roll(P,-1,0); e=B-P; ee=(e*e).sum(1)
    for i in range(0,len(p),200000):
        q=p[i:i+200000,None]-P[None]; t=np.clip((q*e).sum(-1)/ee,0,1); d=q-e*t[...,None]; m=(d*d).sum(-1).min(1); c1=p[i:i+200000,1:2]>=P[:,1]; c2=p[i:i+200000,1:2]<B[:,1]; cr=e[:,0]*q[...,1]-e[:,1]*q[...,0]; s=((c1&c2&(cr>0))|(~c1&~c2&(cr<0))).sum(1)%2; out[i:i+200000]=np.sqrt(m)*np.where(s==1,-1,1)
    return out.reshape(sh)
def rnd(P,r,n=6,closed=True):
    """round the corners of a polyline; r one value or one per point"""
    P=np.asarray(P,float); N=len(P); r=np.broadcast_to(r,(N,)); O=[]
    for i in range(N):
        if (not closed and i in (0,N-1)) or r[i]<=0: O.append(P[i]); continue
        a,b,c=P[i-1],P[i],P[(i+1)%N]; u,w=a-b,c-b; lu,lw=np.linalg.norm(u),np.linalg.norm(w); u/=lu; w/=lw; th=np.arccos(np.clip(u@w,-1,1)); t=min(r[i]/np.tan(th/2),lu*.48,lw*.48); s,e=b+u*t,b+w*t
        for k in np.linspace(0,1,n): O.append((1-k)**2*s+2*k*(1-k)*b+k*k*e)
    return np.array(O)
def rrect(w,h,r,n=6): x,y=w/2,h/2; return rnd([(x,-y),(x,y),(-x,y),(-x,-y)],min(r,x*.98,y*.98),n)
def mesh(f,lo,hi,h,err=.12,simp=True):
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); d=np.concatenate([f(G[i:i+24]) for i in range(0,len(G),24)]).astype('f4'); V,F,_,_=mc(d,0.); V=V*h+np.array(lo,float); g=grad(f,V,h*.3); s=f(V); V=V-g*np.clip(s,-h,h)[:,None]
    F=F[:,::-1] if (np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])*g[F[:,0]]).sum()<0 else F
    if simp: D=np.zeros(F.size,np.uint32); k=mo.simplify(D,F.ravel().astype(np.uint32),V.astype('f').copy(),target_index_count=0,target_error=err,options=mo.SIMPLIFY_ERROR_ABSOLUTE); F=D[:int(k)].reshape(-1,3).astype(np.int64); u,i=np.unique(F,return_inverse=True); V,F=V[u],i.reshape(-1,3)
    return V,F,grad(f,V,min(.35,h*.2))
def grad(f,V,e): g=np.stack([f(V+np.eye(3)[i]*e)-f(V-np.eye(3)[i]*e) for i in range(3)],1); return g/(np.linalg.norm(g,axis=1)[:,None]+1e-12)
def grid(S,closed=False):
    S=np.asarray(S,float); m,n=S.shape[:2]; N=n if closed else n-1; i,j=np.meshgrid(np.arange(m-1),np.arange(N),indexing='ij'); a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; F=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]); return S.reshape(-1,3),F
def loft(keys,xs,r,n=6):
    """sections {x:[(y,z),..]} with equal point counts, corner radii r, blended smoothly along x"""
    k=sorted(keys); A=np.array([keys[i] for i in k],float); f=PchipInterpolator(k,A,axis=0) if len(k)>1 else (lambda x:A[0]); return np.array([np.c_[np.full(len(q),x),q] for x in xs for q in [rnd(f(np.clip(x,k[0],k[-1])),r,n,False)]])
def sweep(path,r,n=12,flat=1.,up=(0,0,1),caps=True):
    p=np.asarray(path,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; b=np.cross(t,np.asarray(up,float)); b/=np.linalg.norm(b,axis=1)[:,None]+1e-9; w=np.cross(b,t); a=np.linspace(0,2*np.pi,n,endpoint=False); r=np.broadcast_to(r,(len(p),)); return p[:,None]+r[:,None,None]*(b[:,None]*np.cos(a)[None,:,None]+flat*w[:,None]*np.sin(a)[None,:,None])
def curve(P,n):
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(d,P)(np.linspace(0,d[-1],n))
