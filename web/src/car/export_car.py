"""p_*.pkl -> car.glb.  Nodes: shell, glass_out, lamps, wipers, wheel_fl wheel_fr wheel_rl wheel_rr (origin at the hub).
Metres, seat-world, y up, like cabin.glb: the centre line of the car is x = 0.  COLOR_0: red = nearby shade, green = share of the material's own colour."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.environ.get('SRC','/home/user/ioniq5n-seat/web/src')]
import numpy as np,pickle,glob,trimesh,time,json,struct,meshoptimizer as mo; from glbw import GLB,ao; from kit import finish; import wheel as wh
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
OUT=os.environ.get('OUT','car.glb'); K=os.environ.get('K',HERE)
SX=.988; TIE=np.array([0,-1673.,float(os.environ.get('DZ',44))]); SHIFT=np.array([0,40.,35.]); ROAD=-344.
MAP={'x_apron':'x_black#1.5','x_dark':'x_void','x_lampback':'x_void','x_rimg':'x_rim','x_cap':'x_rim#.8','x_nut':'x_silver#.45','x_bolt':'x_silver#.6','x_caliper':'x_red','x_cut':'x_cut'}
def name(m,node):
    b,_,f=m.partition('#'); f=float(f or 1)
    if b in MAP and not(b=='x_cut' and node=='wheel'): b2,_,g=MAP[b].partition('#'); b,f=b2,f*float(g or 1)
    if b=='x_cut' and node!='wheel': b='x_silver'
    if b=='x_rim' and node!='wheel': b,f='x_black',f
    if b=='x_rim' and node=='wheel' and m.startswith('x_rim') and not m.startswith('x_rimg'): f*=.62
    if b=='x_ink' and node=='wheel': b,f='x_rim',f*.4
    return b,f
T=lambda A:np.stack([A[:,0],A[:,2],-A[:,1]],1)
fn=lambda V,F:np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
def comps(V,F):
    _,w=np.unique(np.round(V*100).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); f=w[F]; k=w.max()+1; _,c=connected_components(coo_matrix((np.ones(3*len(f)),(f.ravel(),np.roll(f,-1,1).ravel())),shape=(k,k)),directed=False); return c[f[:,0]]
def orient(P,occ,rng,own_=()):
    """turn sheets whose hidden side is in front; P = list of [V,N,F]; mm"""
    D=np.array([[a,b,c] for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1) if (a,b,c)!=(0,0,0)],float); D/=np.linalg.norm(D,axis=1)[:,None]; jobs=[]; 
    for i,(V,N,F) in enumerate(P):
        if i in own_: continue
        c=comps(V,F); n=fn(V,F); ar=np.linalg.norm(n,axis=1); ok=ar>1e-3
        for k in np.unique(c):
            j=np.where((c==k)&ok)[0]
            if len(j)==0: continue
            j=rng.choice(j,min(24,len(j)),p=ar[j]/ar[j].sum(),replace=len(j)<24); jobs.append((i,k,V[F[j]].mean(1),n[j]/ar[j][:,None],ar[j]))
    O=np.concatenate([j[2] for j in jobs]); Nn=np.concatenate([j[3] for j in jobs]); own=np.repeat(np.arange(len(jobs)),[len(j[2]) for j in jobs]); s=np.zeros((len(O),2)); R=RI(occ)
    for q,sg in enumerate((1,-1)):
        for d in D:
            dn=(Nn*sg)@d; m=dn>.15; o=O[m]+Nn[m]*sg*.25; h=np.full(m.sum(),20.); l,r,_=R.intersects_location(o,np.repeat(d[None],len(o),0),multiple_hits=False); h[r]=np.sqrt(np.minimum(np.linalg.norm(l-o[r],axis=1),1500)/1500); s[m,q]+=dn[m]*h   # open sky counts most: the hollow body is roomy too
    a=np.bincount(own,s[:,0]); b=np.bincount(own,s[:,1]); flip={}; 
    for t,j in enumerate(jobs):
        if b[t]>a[t]*1.12+1e-6: flip.setdefault(j[0],set()).add(j[1])
    nf=0; na=0
    for i,(V,N,F) in enumerate(P):
        c=comps(V,F); 
        if i in flip: m=np.isin(c,list(flip[i])); F=F.copy(); F[m]=F[m][:,::-1]; nf+=m.sum()
        # normals must look the same way as the faces
        n=fn(V,F); d=np.einsum('ij,ij->i',n,N[F].sum(1)); vc=np.zeros(len(V),int); vc[F.ravel()]=np.repeat(c,3); sb=np.bincount(c,d,minlength=c.max()+1); bad=sb<0; N=np.where(bad[vc][:,None],-N,N); na+=bad.sum(); P[i]=[V,N,F]
    return P,nf,na
def simp(V,N,F,err,w=7.):
    """fewer triangles: at most err mm off, and err/w off in the normal (0.05 mm, 0.4 degrees)"""
    import ctypes as ct; from meshoptimizer.simplifier import lib; f=lib.meshopt_simplifyWithAttributes; p=ct.c_void_p; z=ct.c_size_t; f.argtypes=[p,p,z,p,z,z,p,z,p,z,p,z,ct.c_float,ct.c_uint,p]; f.restype=z
    _,k,w_=np.unique(np.round(np.c_[V*500,N*60]).astype(np.int64),axis=0,return_index=True,return_inverse=True); F=w_.ravel()[F]; V,N=V[k],N[k]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    _,k,w_=np.unique(np.round(V*500).astype(np.int64),axis=0,return_index=True,return_inverse=True); V=V[k][w_.ravel()]     # exactly the same place across a crease
    V=np.ascontiguousarray(V,'<f4'); N=np.ascontiguousarray(N,'<f4'); I=np.ascontiguousarray(F.ravel(),'<u4'); dst=np.zeros_like(I); W=np.full(3,w,'<f4'); q=lambda a:a.ctypes.data
    n=f(q(dst),q(I),len(I),q(V),len(V),12,q(N),12,q(W),3,None,12,float(err),mo.SIMPLIFY_ERROR_ABSOLUTE,None); F=dst[:n].reshape(-1,3).astype(np.int64); u,i=np.unique(F.ravel(),return_inverse=True); return V[u].astype(float),N[u].astype(float),i.reshape(-1,3)
ERR={'x_paint':.135,'x_gloss':.16,'x_dark':.4,'x_glass':.05,'x_ink':.05,'x_disc':.15,'x_satin':.1,'x_black':.28}
def split(V,N,F,s,*X):
    """split the marked edges (one flag per face edge, alike on both sides); X = more values per corner"""
    e=np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); q=np.sort(e[s],1); u,i=np.unique(q,axis=0,return_inverse=True); i=i.ravel(); M=np.full(s.shape,-1,np.int64); M[s]=len(V)+i; a,b=u.T; V=np.r_[V,(V[a]+V[b])/2]; n=N[a]+N[b]; N=np.r_[N,n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]]; X=[np.r_[x,(x[a]+x[b])/2] for x in X]; c=s.sum(1); out=[F[c==0]]
    for k in range(3):
        r=(c==1)&s[:,k]; f=np.roll(F[r],-k,1); m=M[r,k]; out+=[np.c_[f[:,0],m,f[:,2]],np.c_[m,f[:,1],f[:,2]]]
        r=(c==2)&~s[:,k]; f=np.roll(F[r],-k,1); m1,m2=M[r,(k+1)%3],M[r,(k+2)%3]; out+=[np.c_[f[:,2],m2,m1],np.c_[f[:,0],f[:,1],m1],np.c_[f[:,0],m1,m2]]
    r=c==3; f=F[r]; m=M[r]; out+=[np.c_[f[:,0],m[:,0],m[:,2]],np.c_[m[:,0],f[:,1],m[:,1]],np.c_[m[:,2],m[:,1],f[:,2]],m]; return [V,N,np.concatenate(out)]+X
def alike(V,F,s):
    """the same edge mark on both sides, also across split corners"""
    e=np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); _,w=np.unique(np.round(V*200).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); g=np.sort(w[e],2); g=g[...,0].astype(np.int64)*(w.max()+1)+g[...,1]; return np.isin(g,np.unique(g[s]))
def fine(V,N,F,lim=140.):
    """split long edges so that shade stored at the corners can follow; neighbours split alike"""
    for _ in range(5):
        e=np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); l=np.linalg.norm(V[e[...,0]]-V[e[...,1]],axis=2); s=np.round(l,3)>lim; ar=np.linalg.norm(fn(V,F),axis=1)/2; s=s&alike(V,F,s&(ar>2500)[:,None])
        if not s.any(): break
        V,N,F=split(V,N,F,s)
    return V,N,F
def shade_split(V,N,F,U,A,occ,off,tol=.13,least=16.,go=3):
    """more corners where the baked shade changes quickly, so that it does not smear over a large face"""
    for _ in range(go):
        e=np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); l=np.linalg.norm(V[e[...,0]]-V[e[...,1]],axis=2); s=(np.abs(A[e[...,0]]-A[e[...,1]])>tol)&(l>least)&(np.linalg.norm(fn(V,F),axis=1)>200)[:,None]
        if not s.any(): break
        n0=len(V); V,N,F,U,_a=split(V,N,F,alike(V,F,s),U,A); A=np.r_[A,ao((V[n0:]+off)*.001,N[n0:],occ,rays=RAYS,dist=.55,eps=.0015)]
    return V,N,F,U,A
RAYS=128; PLATES=[]
def load():
    """[(node, material, share of colour, V, N, F)] in the wheel frame, true width"""
    out=[]
    for f in ('side','front','rear','glass','mirror','sill','under','wipers','apron'):
        for p in pickle.load(open(f'{K}/p_{f}.pkl','rb')):
            nd,mat,V,N,F,uv=finish(p)
            if mat.startswith('x_plate_'): PLATES.append((mat,np.asarray(V)*[SX,1,1],N,F,uv)); continue
            V=V*[SX,1,1]; N=N/[SX,1,1]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; 
            if len(F): b,g=name(mat,nd); out.append([nd,b,g,V,N,F,mat.split('#')[0]])
    W=pickle.load(open(f'{K}/whl.pkl','rb')); q,u=np.sin(wh.CAMB),np.cos(wh.CAMB); LEAN=np.array([[u,0,-q],[0,1,0],[q,0,u]])
    def turn(L,ph,sd,node,org):
        for p in L:
            nd,mat,V,N,F,uv=finish(p); c,s=np.cos(ph),np.sin(ph); Q=LEAN@np.array([[1,0,0],[0,c,-s],[0,s,c]]); V=(V@Q.T)*[sd,1,1]+org; N=(N@Q.T)*[sd,1,1]; b,g=name(mat,'wheel' if node.startswith('wheel') else node); out.append([node,b,g,V,N,F if sd>0 else F[:,::-1],mat.split('#')[0]])
    ph=np.radians(14.4); hub=lambda sd,y:np.array([sd*wh.XC,y,0.])
    for sd,n in ((1,'wheel_l'),(-1,'wheel_r')): turn(W['wheel'],ph,sd,n,np.zeros(3)); turn(W['tyre'],0,sd,n,np.zeros(3))
    turn(W['cap'],0,1,'wheel_l',np.zeros(3)); B=[(a,b,np.asarray(V)*[1,-1,1],F[:,::-1],None if N is None else N*[1,-1,1],uv,d) for a,b,V,F,N,uv,d in W['cap']]; turn(B,0,-1,'wheel_r',np.zeros(3))
    for sd in (1,-1): turn(W['hf'],0,sd,'shell',hub(sd,0)); turn(W['hr'],0,sd,'shell',hub(sd,3000))
    turn(W['bf'],0,1,'shell',hub(1,0)); c=42.; B=[(a,b,np.asarray(V)*[1,1,-1]+[0,0,2*c],F[:,::-1],None if N is None else N*[1,1,-1],uv,d) for a,b,V,F,N,uv,d in W['bf']]; turn(B,0,-1,'shell',hub(-1,0))
    return out
class Car(GLB):
    def group(s,name,child_mesh,pos):
        """a node at pos that shows an existing quantised mesh node again"""
        m=s.n[child_mesh]; s.n.append(dict(name=name+'_mesh',mesh=m['mesh'],translation=m['translation'],scale=m['scale'])); s.n.append(dict(name=name,translation=[float(x) for x in pos],children=[len(s.n)-1])); return len(s.n)-1
    def save(s,path,roots):
        while len(s.b)%4: s.b.append(0)
        use=[]; go=lambda i:(use.append(i),[go(c) for c in s.n[i].get('children',[])]); [go(i) for i in roots]; ix={o:k for k,o in enumerate(use)}
        s.n=[dict(s.n[o],**({'children':[ix[c] for c in s.n[o]['children']]} if 'children' in s.n[o] else {})) for o in use]; roots=[ix[r] for r in roots]
        j=json.dumps(dict(asset=dict(version='2.0',generator='glbw'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=roots)],nodes=s.n,meshes=s.me,materials=s.m,accessors=s.a,bufferViews=s.v,buffers=[dict(byteLength=len(s.b))]),separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(s.b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(s.b),0x004E4942)+bytes(s.b))
if __name__=='__main__':
    t0=time.time(); L=load(); rng=np.random.default_rng(1); org={'wheel_l':[np.array([wh.XC,0,0.]),np.array([wh.XC,3000.,0])],'wheel_r':[np.array([-wh.XC,0,0.]),np.array([-wh.XC,3000.,0])]}
    def world(L,glass=False):
        Vs,Fs,n=[],[],0
        for nd,b,g,V,N,F,_ in L:
            if not glass and nd=='shell' and b in('x_gloss','x_silver','x_red','x_ink','x_white') and np.ptp(V,0).max()<230: continue
            if b.startswith('x_lens') or not glass and b.startswith('x_glass'): continue
            for o in org.get(nd,[np.zeros(3)]): Vs.append(V+o); Fs.append(F+n); n+=len(V)
        return np.vstack(Vs),np.vstack(Fs)
    occ=trimesh.Trimesh(*world(L,True),process=False); q,nf,na=orient([[l[3]+org.get(l[0],[np.zeros(3)])[0],l[4],l[5]] for l in L],occ,rng,{i for i,l in enumerate(L) if l[6] in('x_tyre','x_apron')})
    for i,l in enumerate(L):
        if l[6]=='x_tyre':
            V,N,F=q[i]; V=V-org[l[0]][0]; c=comps(V,F); n=fn(V,F); m=V[F].mean(1); r=np.hypot(m[:,1],m[:,2])[:,None]; o=np.stack([m[:,0]*.6,m[:,1]*(1-285/r[:,0]),m[:,2]*(1-285/r[:,0])],1); s=np.bincount(c,(n*o).sum(1)); b=s[c]<0; F=F.copy(); F[b]=F[b][:,::-1]; vn=np.zeros_like(V); d=(fn(V,F)*N[F].sum(1)).sum(1); vb=np.zeros(len(V),bool); vb[F[d<0].ravel()]=True; q[i]=[q[i][0],np.where(vb[:,None],-N,N),F]; print('tyre faces turned',b.sum())
    for l,(V,N,F) in zip(L,q): l[4]=N; l[5]=F
    print('faces turned',nf,'normals turned',na,'before',sum(len(l[5]) for l in L)); 
    for l in L:
        e=ERR.get(l[6],ERR.get(l[6][:7],.08)) if not l[0].startswith('wheel') else .04; m=len(l[5]); 
        if m>8: l[3:6]=simp(*l[3:6],e*float(os.environ.get('LOD',1.07)),7. if l[6]!='x_dark' else .5)
    import collections; cn=collections.Counter(); 
    for l in L: cn[l[0],l[6]]+=len(l[5])
    print('after thinning',sum(cn.values()),cn.most_common(14)); G={}
    for nd,b,g,V,N,F,_ in L:
        if nd=='shell' and b in('x_paint','x_black','x_satin','x_gloss'): V,N,F=fine(V,N,F)
        G.setdefault((nd,b),[]).append((V,N,F,np.full(len(V),g)))
    oV,oF=world(L); road=np.array([[-4000,-4000,ROAD],[4000,-4000,ROAD],[4000,7000,ROAD],[-4000,7000,ROAD]],float); occ=trimesh.Trimesh(np.vstack([oV,road])*.001,np.vstack([oF,np.array([[0,1,2],[0,2,3]])+len(oV)]),process=False)
    g=Car(); g.n=[]; tot=0; roots=[]; idx={}; calls=0; rep={}
    for nd in ('shell','lamps','glass_out','wipers','wheel_l','wheel_r'):
        pr=[]; 
        for (n,b),Q in sorted(G.items()):
            if n!=nd or b=='x_tyre': continue      # the tyre is drawn by the page (tyre.js); here it only casts shade
            c=np.cumsum([0]+[len(x[0]) for x in Q]); V,N,U=[np.concatenate([x[i] for x in Q]) for i in(0,1,3)]; F=np.concatenate([x[2]+o for x,o in zip(Q,c)]); W=V+org.get(nd,[np.zeros(3)])[0]
            A=ao(W*.001,N,occ,rays=RAYS,dist=.55,eps=.0015) if not b.startswith(('x_glass','x_lens','x_void')) else np.ones(len(V));
            if nd=='shell' and b in('x_paint','x_gloss','x_satin','x_accent'): V,N,F,U,A=shade_split(V,N,F,U,A,occ,org.get(nd,[np.zeros(3)])[0])
            off=(TIE+SHIFT) if not nd.startswith('wheel') else 0
            pr.append((b,T(V+off)*.001,T(N),F,None,np.stack([A,U],1))); rep[nd,b]=len(F)
        if nd=='shell':
            for b,V,N,F,uv in PLATES: pr.append((b,T(V+off)*.001,T(N),F,np.asarray(uv)*2048.,np.stack([ao(V*.001,N,occ,rays=RAYS,dist=.55,eps=.0015),np.ones(len(V))],1)))
        i=g.mesh(nd,pr); idx[nd]=i; k=sum(len(x[3]) for x in pr); m=2 if nd.startswith('wheel') else 1; tot+=k*m; calls+=len(pr)*m; print(nd,k,[(x[0],len(x[3])) for x in pr])
        if not nd.startswith('wheel'): roots.append(i)
    # what the car takes from the light on the road under it: red = open sky left over
    far=np.r_[np.geomspace(1,900,9),1500,2300,3300]; gx=np.r_[-far[::-1]-1000,np.linspace(-1000,1000,26),far+1000]; gy=np.r_[-far[::-1]-900,np.linspace(-900,3850,50),far+3850]; V=np.stack([np.repeat(gx,len(gy)),np.tile(gy,len(gx)),np.full(len(gx)*len(gy),ROAD+3)],1); q=np.arange(len(V)).reshape(len(gx),len(gy)); a,b,c,d=q[:-1,:-1].ravel(),q[1:,:-1].ravel(),q[1:,1:].ravel(),q[:-1,1:].ravel(); F=np.r_[np.c_[a,b,c],np.c_[a,c,d]]
    N=np.tile([0,0,1.],(len(V),1)); A=ao(V*.001,N,trimesh.Trimesh(oV*.001,oF,process=False),rays=160,dist=6.,eps=.004); e=np.minimum(np.minimum(V[:,0]-gx[0],gx[-1]-V[:,0]),np.minimum(V[:,1]-gy[0],gy[-1]-V[:,1])); A=1-(1-A)*np.clip(e/600,0,1)
    roots.append(g.mesh('shade',[('x_shade',T(V+TIE+SHIFT)*.001,T(N),F,None,np.stack([A,A],1))])); tot+=len(F); calls+=1
    for n,m,o in (('wheel_fl','wheel_l',0),('wheel_rl','wheel_l',1),('wheel_fr','wheel_r',0),('wheel_rr','wheel_r',1)): roots.append(g.group(n,idx[m],T((org[m][o]+TIE+SHIFT)[None])[0]*.001))
    g.save(OUT,roots); print(tot,'triangles',calls,'draw calls',os.path.getsize(OUT)//1024,'kB',round(time.time()-t0,1),'s')
