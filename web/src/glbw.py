"""Tiny GLB writer: quantised positions (uint16), int16 normals, int16 UVs, uint8 AO in COLOR_0.  Input in metres, Y up (three.js axes)."""
import json,struct,numpy as np
class GLB:
    def __init__(s): s.b=bytearray(); s.v=[]; s.a=[]; s.me=[]; s.n=[]; s.m=[]; s.mi={}
    def _acc(s,arr,ct,ty,target=None,norm=False,stride=None,mm=False,share=None):
        if share is not None: s.a.append(dict(bufferView=s.a[share]['bufferView'],byteOffset=6,componentType=ct,count=len(arr),type=ty,normalized=True)); return len(s.a)-1     # the spare fourth number of an earlier list
        while len(s.b)%4: s.b.append(0)
        o=len(s.b); s.b+=arr.tobytes(); bv=dict(buffer=0,byteOffset=o,byteLength=arr.nbytes)
        if target: bv['target']=target
        if stride: bv['byteStride']=stride
        s.v.append(bv); a=dict(bufferView=len(s.v)-1,componentType=ct,count=len(arr) if ty!='SCALAR' else arr.size,type=ty)
        if norm: a['normalized']=True
        if mm is not None and mm is not False: a['min'],a['max']=mm
        s.a.append(a); return len(s.a)-1
    def mat(s,name):
        if name not in s.mi: s.mi[name]=len(s.m); s.m.append(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[.5,.5,.5,1])))
        return s.mi[name]
    def mesh(s,name,prims,extras=None):
        """prims: list of (material, V, N, F, uv|None, ao|None); one shared quantisation box per mesh"""
        A=np.concatenate([p[1] for p in prims]); lo=A.min(0); ext=float((A.max(0)-lo).max()) or 1.; P=[]
        for m,V,N,F,uv,ao,*gi in prims:
            q=np.zeros((len(V),4),'<u2'); q[:,:3]=np.round((V-lo)/ext*65535)
            if gi and gi[0] is not None: q[:,3]=gi[0][3]
            at={'POSITION':s._acc(q,5123,'VEC3',34962,True,8,(( q[:,:3].min(0)).tolist(),(q[:,:3].max(0)).tolist()))}
            n=np.zeros((len(V),4),'<i2'); n[:,:3]=np.round(np.clip(N,-1,1)*32767); at['NORMAL']=s._acc(n,5122,'VEC3',34962,True,8)
            if uv is not None: at['TEXCOORD_0']=s._acc(np.round(np.clip(np.asarray(uv)/2048,-1,1)*32767).astype('<i2'),5122,'VEC2',34962,True,4)   # mm / 2048
            if gi and gi[0] is not None: at['COLOR_0']=s._acc(gi[0][0],5121,'VEC4',34962,True,4); at['_PA']=s._acc(gi[0][1],5120,'VEC4',34962,True,4); at['_PB']=s._acc(gi[0][2],5120,'VEC4',34962,True,4); at['_PD']=s._acc(q,5123,'SCALAR',share=at['POSITION'])
            elif ao is not None: c=np.full((len(V),4),255,'u1'); A_=np.asarray(ao); A_=A_ if A_.ndim==2 else np.stack([A_,A_],1); c[:,0]=np.round(np.clip(A_[:,0],0,1)*255); c[:,1]=np.round(np.clip(A_[:,1],0,1)*255); c[:,2]=c[:,0]; at['COLOR_0']=s._acc(c,5121,'VEC4',34962,True,4)
            I=np.asarray(F).ravel(); P.append(dict(attributes=at,indices=s._acc(I.astype('<u2' if len(V)<65536 else '<u4'),5123 if len(V)<65536 else 5125,'SCALAR',34963),material=s.mat(m)))
        s.me.append(dict(name=name,primitives=P)); s.n.append(dict(name=name,mesh=len(s.me)-1,translation=[float(x) for x in lo],scale=[ext]*3,**({'extras':extras} if extras else {}))); return len(s.n)-1
    def save(s,path):
        while len(s.b)%4: s.b.append(0)
        j=json.dumps(dict(asset=dict(version='2.0',generator='glbw'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=list(range(len(s.n))))],nodes=s.n,meshes=s.me,materials=s.m,accessors=s.a,bufferViews=s.v,buffers=[dict(byteLength=len(s.b))]),separators=(',',':')).encode()
        j+=b' '*(-len(j)%4); open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(s.b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(s.b),0x004E4942)+bytes(s.b))
def normals(V,F,sharp=None):
    """area/angle weighted vertex normals"""
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; fn=np.cross(b-a,c-a); N=np.zeros_like(V)
    l=np.linalg.norm(fn,axis=1)[:,None]+1e-20; u=fn/l
    for i in range(3):
        p,q,r=V[F[:,i]],V[F[:,(i+1)%3]],V[F[:,(i+2)%3]]; e1=q-p; e2=r-p; an=np.arccos(np.clip((e1*e2).sum(1)/(np.linalg.norm(e1,axis=1)*np.linalg.norm(e2,axis=1)+1e-20),-1,1)); np.add.at(N,F[:,i],u*an[:,None])
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-20)
def split_sharp(V,F,deg,uv=None):
    """split vertices where faces meet at more than deg; returns V,N,F,uv"""
    a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; fn=np.cross(b-a,c-a); ar=np.linalg.norm(fn,axis=1); fn=fn/(ar[:,None]+1e-20); cd=np.cos(np.radians(deg))
    key=np.round(V*1e4).astype(np.int64); _,w=np.unique(key,axis=0,return_inverse=True); w=w.ravel()
    inc=[[] for _ in range(w.max()+1)]
    for fi,t in enumerate(F):
        for k in range(3): inc[w[t[k]]].append((fi,k))
    nV,nN,nU=[],[],[]; nF=np.zeros_like(F); 
    for wi,L in enumerate(inc):
        idx=np.array([x[0] for x in L]); 
        for (fi,k) in L:
            g=idx[(fn[idx]@fn[fi])>cd]; n=(fn[g]*ar[g][:,None]).sum(0); n=n/(np.linalg.norm(n)+1e-20); v=F[fi,k]; nF[fi,k]=len(nV); nV.append(V[v]); nN.append(n); nU.append(uv[v] if uv is not None else (0,0))
    nV,nN,nU=map(np.array,(nV,nN,nU)); K=np.round(np.c_[nV*1e4,nN*500,nU*50]).astype(np.int64); _,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); return nV[i],nN[i],inv.ravel()[nF],(nU[i] if uv is not None else None)
def fib(n):
    i=np.arange(n)+.5; r=np.sqrt(i/n); t=np.pi*(1+5**.5)*i; return np.stack([r*np.cos(t),r*np.sin(t),np.sqrt(1-r*r)],1)     # cosine-weighted hemisphere
def ao(V,N,occ,rays=64,dist=.45,eps=.0012,seed=0):
    """ambient occlusion per vertex against trimesh occluder (needs embree); soft distance falloff"""
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    R=RayMeshIntersector(occ); D=fib(rays); rng=np.random.default_rng(seed); out=np.zeros(len(V)); s=np.where(N[:,2]>=0,1.,-1.); a=-1/(s+N[:,2]); b=N[:,0]*N[:,1]*a
    T=np.stack([1+s*N[:,0]**2*a,s*b,-s*N[:,0]],1); B=np.stack([b,s+N[:,1]**2*a,-N[:,1]],1); ph=rng.random(len(V))*2*np.pi; c,sn=np.cos(ph)[:,None],np.sin(ph)[:,None]; T,B=T*c+B*sn,B*c-T*sn; O=V+N*eps
    for d in D:
        dr=T*d[0]+B*d[1]+N*d[2]; h=np.full(len(V),np.inf)
        loc,ir,_=R.intersects_location(O,dr,multiple_hits=False); h[ir]=np.linalg.norm(loc-O[ir],axis=1); out+=np.clip(h/dist,0,1)**.6
    return out/len(D)
