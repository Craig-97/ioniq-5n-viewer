"""Baking helpers: texel lookup, normals in the frame three.js builds from screen derivatives, height fields, occlusion, padding, unwrapping."""
from common import *
import ctypes,subprocess
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf
def raster(uv,F,w,h):
    """uv (glTF: v down) per vertex. -> (h,w) triangle ids, (h,w,3) weights"""
    so=K+'/raster.so'; c=HERE+'/raster.c'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c): subprocess.check_call(['gcc','-O3','-shared','-fPIC','-o',so,c,'-lm'])
    L=ctypes.CDLL(so); t=(uv[F]*[w,h]).astype(np.float64).copy(); i=np.zeros(w*h,np.int32); b=np.zeros((w*h,3),np.float32); L.raster(len(F),t.ctypes.data_as(ctypes.c_void_p),w,h,i.ctypes.data_as(ctypes.c_void_p),b.ctypes.data_as(ctypes.c_void_p)); return i.reshape(h,w),b.reshape(h,w,3)
def frames(V,N,uv,F):
    """per triangle: gradients of u and v on the plane (world units), for tangent frames"""
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; e1,e2=b-a,c-a; d1,d2=uv[F[:,1]]-uv[F[:,0]],uv[F[:,2]]-uv[F[:,0]]; return e1,e2,d1,d2
def tangents(V,uv,F,tid,n):
    """three.js getTangentFrame at texels: T, B (scaled as there) for unit normals n. v runs down in glTF, and three uses uv as given"""
    e1,e2,d1,d2=frames(V,None,uv,F); e1,e2,d1,d2=e1[tid],e2[tid],d1[tid],d2[tid]
    # three: q0=dFdx(p), q1=dFdy(p), T = cross(q1,n)*du/dx + cross(n,q0)*du/dy ; any pair of independent steps gives the same direction up to the sign of the pair's turn
    g=np.cross(e1,e2); s=np.sign((g*n).sum(-1))[:,None]; q1=np.cross(e2,n); q0=np.cross(n,e1); T=(q1*d1[:,:1]+q0*d2[:,:1])*s; B=(q1*d1[:,1:]+q0*d2[:,1:])*s; det=np.maximum((T*T).sum(1),(B*B).sum(1)); k=1/np.sqrt(det+1e-30); return T*k[:,None],B*k[:,None]
def to_tangent(T,B,n,m):
    """solve T x + B y + n z = m"""
    M=np.stack([T,B,n],-1); r=np.linalg.solve(M+np.eye(3)*1e-9,m[...,None])[...,0]; return nz(r)
def pad(img,mask,r=12):
    """fill texels outside the islands with the nearest inside"""
    d,(y,x)=edt(~mask,return_indices=True); return img[y,x]
def unwrap(V,Q,seam,scale=None,margin=.004,rot='CARDINAL',method='ANGLE_BASED',merge=None):
    """Blender's unwrapping. seam: bool per unique edge list E (n,2). scale(island face ids)->factor. Returns uv per face corner (nq,4,2), v down, island id per face"""
    import bpy,bmesh; bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('u'); fs=[tuple(q) if q[3]!=q[2] else tuple(q[:3]) for q in Q.tolist()]; me.from_pydata((V*10).tolist(),[],fs); ob=bpy.data.objects.new('u',me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    E,s=seam; S={tuple(sorted(e)) for e in E[s].tolist()}
    for e in me.edges: e.use_seam=tuple(sorted(e.vertices)) in S
    me.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method=method,margin=0.0); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # islands
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; nq=len(Q); ed={}
    r,c=[],[]
    for f,q in enumerate(fs):
        for a,b in zip(q,q[1:]+q[:1]):
            k=(a,b) if a<b else (b,a)
            if k in S: continue
            if k in ed: r.append(ed[k]); c.append(f)
            else: ed[k]=f
    n,isl=connected_components(coo_matrix((np.ones(len(r)),(r,c)),shape=(nq,nq)),False); ls=np.array([p.loop_start for p in me.polygons]); lt=np.array([p.loop_total for p in me.polygons]); lay=me.uv_layers[0].data; u=np.zeros(len(me.loops)*2,'f4'); lay.foreach_get('uv',u); u=u.reshape(-1,2).astype(float); li=np.repeat(isl,lt)
    if scale is not None:
        for i in range(n): m=li==i; u[m]=(u[m]-u[m].mean(0))*scale(np.where(isl==i)[0])+u[m].mean(0)
    lay.foreach_set('uv',u.astype('f4').ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,rotate_method=rot,scale=True,margin_method='FRACTION',margin=margin,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    lay=me.uv_layers[0].data; lay.foreach_get('uv',(w:=np.zeros(len(me.loops)*2,'f4'))); w=w.reshape(-1,2).astype(float); w[:,1]=1-w[:,1]; o=np.zeros((nq,4,2)); 
    for k in range(4): o[:,k]=w[ls+np.minimum(k,lt-1)]
    return o,isl
def split(Q,uvq):
    """cut vertices where their uvs differ: -> source vertex of each new one, new quads, uv"""
    k=np.round(uvq.reshape(-1,2)*65535).astype(np.int64); key=np.concatenate([Q.reshape(-1,1),k],1); u,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); return u[:,0],inv.reshape(-1,4),uvq.reshape(-1,2)[ix]
def tris(Q): F=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); return F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
def ao(P,N,scene,n=96,far=.35,bias=.0015,seed=0,fall=True):
    """cosine-weighted share of open directions; hits further than far do not count (soft limit)"""
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; R=RI(trimesh.Trimesh(*scene,process=False)); rng=np.random.default_rng(seed); O=P+N*bias; A=np.zeros(len(P))
    for _ in range(n):
        q=rng.normal(size=P.shape); q=nz(nz(q)+N*1.0001); l,i,_t=R.intersects_location(O,q,multiple_hits=False); d=np.linalg.norm(l-O[i],axis=1); A[i]+=np.clip(1-d/far,0,1)**.5 if fall else d<far
    return 1-A/n
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def jpg(path,a,q,sub=0):
    from PIL import Image; Image.fromarray(np.clip(a*255+.5,0,255).astype('u1')).save(path,quality=q,subsampling=sub,optimize=True); return os.path.getsize(path)
def srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def noise(P,f,seed=0):
    """smooth value noise in 3D, -1..1"""
    r=np.random.default_rng(seed); T=r.uniform(-1,1,(32,32,32)); q=P*f; i=np.floor(q).astype(int); t=q-i; t=t*t*(3-2*t); o=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): o=o+T[(i[...,0]+a)%32,(i[...,1]+b)%32,(i[...,2]+c)%32]*(t[...,0] if a else 1-t[...,0])*(t[...,1] if b else 1-t[...,1])*(t[...,2] if c else 1-t[...,2])
    return o
def relief(VL,NL,F,uv,tid,bc,Nf,h,size,blur=.45,tilt=.15):
    """normal picture for a light mesh. Nf: true normals at the covered texels, h: extra height there (m). -> (h,w,3) in 0..1 and the padded height field"""
    w_,h_=size; m=tid>=0; T=tid[m]; b=bc[m].astype(float); H=np.zeros((h_,w_)); H[m]=h; H=pad(H,m); H=gf(H,blur); hu=np.zeros_like(H); hv=np.zeros_like(H); hu[:,1:-1]=(H[:,2:]-H[:,:-2])/2*w_; hv[1:-1]=(H[2:]-H[:-2])/2*h_
    inn=edt(m)>1.6; iy,ix=edt(~(m&inn),return_distances=False,return_indices=True); hu,hv=hu[iy,ix],hv[iy,ix]
    n=nz((NL[F[T]]*b[...,None]).sum(1)); e1,e2,d1,d2=[a[T] for a in frames(VL,None,uv,F)]; J=(n*np.cross(e1,e2)).sum(1)[:,None]; J=np.where(np.abs(J)<1e-14,1e-14,J); q1,q0=np.cross(e2,n),np.cross(n,e1); gu,gv=(q1*d1[:,:1]+q0*d2[:,:1])/J,(q1*d1[:,1:]+q0*d2[:,1:])/J
    Nd=nz(Nf-(hu[m][:,None]*gu+hv[m][:,None]*gv)); tT,tB=tangents(VL,uv,F,T,n); M=to_tangent(tT,tB,n,Nd); M[M[:,2]<tilt,2]=tilt; M=nz(M); im=np.zeros((h_,w_,3)); im[m]=M*.5+.5; return pad(im,m),H,m
def cavity(H,k=1.,lo=.55,hi=1.12,r=3.): return np.clip(1-(gf(H,r)-H)/.0013*.35*k,lo,hi)
def pad(img,mask,r=14):
    """texels outside the islands: the nearest inside, and an even tone further away (packs smaller)"""
    d,(y,x)=edt(~mask,return_indices=True); o=img[y,x]; far=d>r; o[far]=img[mask].mean(0); return o
def thin(V,N,F,uv,target,wn=.6,lock=None):
    """fewer triangles, corners stay a subset. -> kept vertex numbers, triangles"""
    from meshoptimizer.simplifier import lib; fn=lib.meshopt_simplifyWithAttributes; vp,sz=ctypes.c_void_p,ctypes.c_size_t; fn.argtypes=[vp,vp,sz,vp,sz,sz,vp,sz,vp,sz,vp,sz,ctypes.c_float,ctypes.c_uint,vp]; fn.restype=sz; idx=np.ascontiguousarray(F.ravel(),dtype=np.uint32); out=np.zeros_like(idx); p=np.ascontiguousarray(V,dtype=np.float32); at=np.ascontiguousarray(np.concatenate([N,uv*2],1),dtype=np.float32); w=np.array([wn]*3+[.3]*2,np.float32); lk=None if lock is None else np.ascontiguousarray(lock,dtype=np.uint8)
    n=fn(out.ctypes.data,idx.ctypes.data,len(idx),p.ctypes.data,len(p),12,at.ctypes.data,at.shape[1]*4,w.ctypes.data,len(w),None if lk is None else lk.ctypes.data,target*3,.2,0,None); f=out[:n].reshape(-1,3); u,i=np.unique(f,return_inverse=True); return u,i.reshape(-1,3).astype(int)
def relief2(VL,NL,F,uv,Nfi,Hi,m0,blur=.45,tilt=.15):
    """as relief, for a light mesh that has other triangles than the fine one: Nfi, Hi: true normals and extra height as padded pictures, m0 where they are real"""
    h_,w_=Hi.shape; tid,bc=raster(uv,F,w_,h_); m=tid>=0; T=tid[m]; b=bc[m].astype(float); H=gf(Hi,blur); hu=np.zeros_like(H); hv=np.zeros_like(H); hu[:,1:-1]=(H[:,2:]-H[:,:-2])/2*w_; hv[1:-1]=(H[2:]-H[:-2])/2*h_; iy,ix=edt(~(edt(m0)>1.6),return_distances=False,return_indices=True); hu,hv=hu[iy,ix],hv[iy,ix]
    n=nz((NL[F[T]]*b[...,None]).sum(1)); e1,e2,d1,d2=[a[T] for a in frames(VL,None,uv,F)]; J=(n*np.cross(e1,e2)).sum(1)[:,None]; J=np.where(np.abs(J)<1e-14,1e-14,J); q1,q0=np.cross(e2,n),np.cross(n,e1); gu,gv=(q1*d1[:,:1]+q0*d2[:,:1])/J,(q1*d1[:,1:]+q0*d2[:,1:])/J
    Nd=nz(Nfi[m]-(hu[m][:,None]*gu+hv[m][:,None]*gv)); tT,tB=tangents(VL,uv,F,T,n); M=to_tangent(tT,tB,n,Nd); M[M[:,2]<tilt,2]=tilt; M=nz(M); im=np.zeros((h_,w_,3)); im[m]=M*.5+.5; return pad(im,m),H,m
def picture(m,a): o=np.zeros(m.shape+a.shape[1:]); o[m]=a; return o
