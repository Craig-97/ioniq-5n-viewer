"""Quick clay pictures with embree: shade(parts, eye, target, fov, size) -> image. parts: [(V, F, colour, smooth?)]"""
import numpy as np,trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
def vn(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for i in range(3): np.add.at(N,F[:,i],n)
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-20)
def shade(parts,eye,tgt,fov=40,size=(900,900),ss=1,ao=12,sun=(-.5,1.,.6),up=(0,1,0),seed=0):
    V,F,C,N,o=[],[],[],[],0
    for p in parts:
        v,f,c=p[:3]; V.append(v); F.append(np.asarray(f)+o); N.append(p[3] if len(p)>3 and p[3] is not None else vn(v,np.asarray(f))); c=np.asarray(c,float); C.append(np.broadcast_to(c,(len(v),3)) if c.ndim==1 else c); o+=len(v)
    V,F,C,N=map(np.concatenate,(V,F,C,N)); R=RI(trimesh.Trimesh(V,F,process=False)); w,h=size; eye=np.asarray(eye,float); f=np.asarray(tgt,float)-eye; f/=np.linalg.norm(f); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); t=np.tan(np.radians(fov)/2)
    x,y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); d=f+x[...,None]*t*w/h*r+y[...,None]*t*u; d=(d/np.linalg.norm(d,axis=-1,keepdims=True)).reshape(-1,3); O=np.broadcast_to(eye,d.shape)
    l,i,k=R.intersects_location(O,d,multiple_hits=False); img=np.full((w*h,3),.55); 
    tri=V[F[k]]; b=trimesh.triangles.points_to_barycentric(tri,l); n=(N[F[k]]*b[...,None]).sum(1); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; c=(C[F[k]]*b[...,None]).sum(1); g=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); g/=np.linalg.norm(g,axis=1)[:,None]+1e-20
    fl=(g*d[i]).sum(1)>0; g[fl]*=-1; n=np.where(((n*g).sum(1)<0)[:,None],-n,n); P=l+g*1e-4; s=np.array(sun,float); s/=np.linalg.norm(s); L=np.maximum((n*s).sum(1),0)*~R.intersects_any(P,np.broadcast_to(s,P.shape)); rng=np.random.default_rng(seed); A=np.zeros(len(P))
    for _ in range(ao): q=rng.normal(size=P.shape); q/=np.linalg.norm(q,axis=1)[:,None]; q=q+n*1.001; q/=np.linalg.norm(q,axis=1)[:,None]; A+=~R.intersects_any(P,q)
    A/=ao; hw=nzv(s-d[i]); sp=np.maximum((n*hw).sum(1),0)**30*.12*(L>0); img[i]=c*(L[:,None]*1.0+A[:,None]*(.55+.2*n[:,1:2]))+sp[:,None]; return (np.clip(img,0,1)**(1/2.2)*255).astype('u1').reshape(h,w,3)
def nzv(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-20)
def save(path,ims,cols=3):
    from PIL import Image; h,w=ims[0].shape[:2]; R=(len(ims)+cols-1)//cols; S=np.zeros((h*R,w*cols,3),'u1')
    for k,i in enumerate(ims): S[k//cols*h:k//cols*h+h,k%cols*w:k%cols*w+w]=i
    Image.fromarray(S).save(path,quality=92)
