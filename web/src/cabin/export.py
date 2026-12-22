"""Everything -> ../../site/assets/cabin.glb.  Nodes: cabin, roof, rear, outer, mirror, driver (all mirrored with the car) and wheel (only moved)."""
import sys; sys.path.insert(0,'..')
import numpy as np,pickle,trimesh,time,os; from glbw import *; from run import K,ALL; from concurrent.futures import ProcessPoolExecutor as Pool     # unlike multiprocessing's, it stops with an error if a worker is killed
OUT=os.environ.get('OUT','../../site/assets/cabin.glb'); FAST=bool(os.environ.get('FAST'))
SHIFT=np.array([0,40.,35.]); WX=371.6; WN=('wheel','rim','hands','shoes')        # from the rear photo: how the dash sits to the seat
T=lambda A:np.stack([A[:,0],A[:,2],-A[:,1]],1)
TEX={'dash_top','dash_soft','hard_soft','door_top','door_insert','door_arm','leather_r','alc_r','carpet','mat','knit','headliner','headliner2','belt','suit','pillar','hub','wheel_lea','glove'}
def stitch(P,up,pitch=5.4,ln=3.9,r=.5):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(d[-1]/pitch); f=lambda t:np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1); a=np.arange(n)*pitch+1; A,B=f(a),f(a+ln); t=B-A; t/=np.linalg.norm(t,axis=1)[:,None]; up=np.asarray(up,float); up/=np.linalg.norm(up); s=np.cross(t,up); s/=np.linalg.norm(s,axis=1)[:,None]; u=np.cross(s,t); V,N,F=[],[],[]
    A=A+t*0; M=(A+B)/2+u*.35
    for q,cap in ((A-u*.35,0),(M,1),(B-u*.35,0)):
        for k in range(4): w=s*np.cos(k*np.pi/2+.785)+u*np.sin(k*np.pi/2+.785); V.append(q+w*r*(1 if cap else .55)); N.append(w)
    V=np.stack(V,1).reshape(-1,3); N=np.stack(N,1).reshape(-1,3); f=[]
    for ri in range(2):
        for k in range(4): a_,b_=ri*4+k,ri*4+(k+1)%4; f+=[(a_,b_,b_+4),(a_,b_+4,a_+4)]
    F=(np.array(f)[None]+np.arange(n)[:,None,None]*12).reshape(-1,3); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=np.where(((nn*N[F[:,0]]).sum(1)>0)[:,None],F,F[:,::-1]); return V,N,F
def boxuv(V,N,F):
    """uv in mm from the main direction of each face; vertices split where that changes"""
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); ax=np.abs(n).argmax(1); key=F*3+ax[:,None]; u,inv=np.unique(key.ravel(),return_inverse=True); vi,a=u//3,u%3; P=V[vi]; uv=np.where((a==0)[:,None],P[:,[1,2]],np.where((a==1)[:,None],P[:,[0,2]],P[:,[0,1]])); return P,N[vi],inv.reshape(-1,3),np.clip(uv,-2040,2040)
def outward(V,F,N):
    """closed shells that were built inside out get their faces turned round"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,w=np.unique(np.round(V*100).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); f=w[F]; k=w.max()+1; ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])
    _,c=connected_components(coo_matrix((np.ones(3*len(f)),(f.ravel(),np.roll(f,-1,1).ravel())),shape=(k,k)),directed=False); fc=c[f[:,0]]; m=c.max()+1; g=f[ok]
    E=np.sort(np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]],1); _,i,n=np.unique(E[:,0]*k+E[:,1],return_inverse=True,return_counts=True); op=np.bincount(np.tile(fc[ok],3),n[i.ravel()]!=2,minlength=m)
    vol=np.bincount(fc,np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]])),minlength=m); bad=(op==0)&(vol<-6); b=bad[fc]
    if b.any():
        F=np.where(b[:,None],F[:,::-1],F)
        if N is not None:
            N=np.array(N,float); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); s=np.bincount(fc,np.einsum('ij,ij->i',fn,N[F].sum(1)),minlength=m); N[(bad&(s<0))[c[w]]]*=-1
    return F,N
def prep(m):
    D={}
    for o in pickle.load(open(K+m+'.pkl','rb')):
        n,mat,V,F,N,uv,deg=o; V=np.asarray(V,float)
        if uv is not None and isinstance(uv,str) and uv=='stitch': V,N,F=stitch(V,deg); mat='thread_blue'; uv=None
        else:
            F=np.asarray(F,np.int64); ok=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)>1e-6; F=F[ok]; F,N=outward(V,F,N)
            U=np.asarray(uv,float) if (uv is not None and not isinstance(uv,str)) else None
            if N is None: V,N,F,U2=split_sharp(V,F,deg,U); U=U2
            if U is not None: U=U*(1 if mat.startswith('wheel') else 2048)
            elif mat in TEX or (isinstance(uv,str) and uv=='box'): V,N,F,U=boxuv(V,N,F)
            uv=U
        D.setdefault((n,mat),[]).append((V,N,F,uv))
    return D
def fine(V,N,F,U,lim=60.,big_=900.):
    """splits long edges so that light stored at the corners can follow what it falls on; neighbours split alike, so no cracks"""
    for _ in range(6):
        e=np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); l=np.linalg.norm(V[e[...,0]]-V[e[...,1]],axis=2); s=np.round(l,3)>lim
        ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2; big=s&(ar>big_)[:,None]     # only broad faces ask for a split, but whoever shares the edge splits too
        _,w=np.unique(np.round(V*200).astype(np.int64),axis=0,return_inverse=True); w=w.ravel(); g=np.sort(w[e],2); g=g[...,0]*(w.max()+1)+g[...,1]; s=s&np.isin(g,np.unique(g[big]))
        if not s.any(): break
        q=np.sort(e[s],1); u,i=np.unique(q,axis=0,return_inverse=True); i=i.ravel(); M=np.full(s.shape,-1,np.int64); M[s]=len(V)+i; a,b=u[:,0],u[:,1]
        V=np.r_[V,(V[a]+V[b])/2]; n=N[a]+N[b]; N=np.r_[N,n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]]; U=None if U is None else np.r_[U,(U[a]+U[b])/2]; c=s.sum(1); out=[F[c==0]]
        for k in range(3):
            r=(c==1)&s[:,k]; f=np.roll(F[r],-k,1); m=M[r,k]; out+=[np.c_[f[:,0],m,f[:,2]],np.c_[m,f[:,1],f[:,2]]]
            r=(c==2)&~s[:,k]; f=np.roll(F[r],-k,1); m1,m2=M[r,(k+1)%3],M[r,(k+2)%3]; out+=[np.c_[f[:,2],m2,m1],np.c_[f[:,0],f[:,1],m1],np.c_[f[:,0],m1,m2]]     # edge k is the short one
        r=c==3; f=F[r]; m=M[r]; out+=[np.c_[f[:,0],m[:,0],m[:,2]],np.c_[m[:,0],f[:,1],m[:,1]],np.c_[m[:,2],m[:,1],f[:,2]],m]; F=np.concatenate(out)
    return V,N,F,U
if __name__=='__main__':
    t0=time.time(); G={}
    with Pool(int(os.environ.get('JOBS',4))) as p:
        for D in p.map(prep,ALL):
            for k,v in D.items(): G.setdefault(k,[]).extend(v)
        # which way does each open sheet face?  Toward the points people sit and look from.
        C=[(k,i,v) for k,L in G.items() if k[0] not in('outer','arm_u','arm_l') and not k[1].startswith(('dec','scr','thread')) for i,v in enumerate(L)]; av=np.concatenate([v[0] for _,_,v in C]); n0=np.cumsum([0]+[len(v[0]) for _,_,v in C]); af=np.concatenate([v[2]+n for (_,_,v),n in zip(C,n0)]); wh=np.concatenate([np.full(len(v[0]),WX if k[0] in WN else 0) for k,_,v in C]); av=av+np.c_[wh,0*wh,0*wh]
        from trimesh.ray.ray_pyembree import RayMeshIntersector; RI=RayMeshIntersector(trimesh.Trimesh(av*.001,af,process=False)); EY=np.array([(0,-250,880),(-371,-150,900),(371,-150,900),(0,500,900),(-371,-300,480),(371,-300,480),(0,-420,700),(-371,-700,300),(371,-800,300),(0,-560,1050)])*.001; fl=[]
        for (k,i,(v,nn,f,u)) in C:
            e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); q=np.round(v*200).astype(np.int64); _,w=np.unique(q,axis=0,return_inverse=True); w=w.ravel(); e=np.sort(w[np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]],1); _,c=np.unique(e,axis=0,return_counts=True)
            if (c==1).sum()<8 or k[1].startswith(('tab','logo')): continue
            rs=np.random.default_rng(0).choice(len(f),min(len(f),160),replace=False); c=(v[f[rs]].mean(1)+[WX if k[0] in WN else 0,0,0])*.001; m=np.cross(v[f[rs,1]]-v[f[rs,0]],v[f[rs,2]]-v[f[rs,0]]); m/=np.linalg.norm(m,axis=1)[:,None]+1e-12; vote=0
            for y in EY: d=y-c; l=np.linalg.norm(d,axis=1); d/=l[:,None]; g=np.sign((d*m).sum(1)); ok=np.abs((d*m).sum(1))>.12; hit=np.full(len(c),np.inf); loc,ir,_=RI.intersects_location(c+m*g[:,None]*.0015,d,multiple_hits=False); hit[ir]=np.linalg.norm(loc-c[ir],axis=1); vote+=(g*ok*(hit>l-.02)).sum()
            if vote<0: G[k][i]=(v,-nn,f[:,::-1],u); fl.append((k[1],int(vote)))
        print('turned round',len(fl),fl[:14])
        M={}
        for (n,m),L in G.items():
            V,N,F,U,c=[],[],[],[],0
            for v,nn,f,u in L:
                if n in ('cabin','centre','roof','rear') and not m.startswith(('dec','scr','thread','glass','glow')): v,nn,f,u=fine(v,nn,f,u)
                V.append(v); N.append(nn); F.append(f+c); U.append(u if u is not None else np.zeros((len(v),2))); c+=len(v)
            V,N,F,U=map(np.concatenate,(V,N,F,U)); hasuv=any(u is not None for *_,u in L); w=V+(np.array([WX,0,0]) if n in WN else 0)+SHIFT
            local=V+(0 if n.startswith('arm') else np.array([0,40.,35.])); M[(n,m)]=(T(local)*.001,T(N),F,U if hasuv else None,T(w)*.001)
    import gi,json; from glbread import load_xf; AL=json.load(open('albedo.json')); hide=('glass','mirror'); soft=('driver','hands','shoes','arm_u','arm_l')
    P={k:(W,N,F,k[0] not in soft and k[1] not in hide and not k[1].startswith(('dec','scr','thread','glow'))) for k,(V,N,F,U,W) in M.items() if k[0] not in ('arm_u','arm_l') and not (k[0]=='outer' and k[1]!='hood') and not k[1].startswith('glass')}
    sv,sf=load_xf('../../site/assets/seat_lo.glb'); L,C=gi.solve(P,lambda k:AL.get(k[1],.03),[(sv+[sx,0,z],sf,.024) for sx,z in ((-.371,0),(.371,.07))],K if os.path.isdir(K) else os.path.dirname(K),int(os.environ.get('JOBS',4)))
    gi.savegrid(C,os.path.join(os.path.dirname(OUT),'light.bin')); AO,GI={},{}
    for k,v in M.items():
        n=len(v[0]); AO[k]=np.ones((n,2))*(np.array([.8,.4]) if k[0].startswith('arm') else 1.); GI[k]=None
        if k in L:
            AO[k]=np.stack([L[k][0]]*2,1)
            if k[0] in ('cabin','centre','roof','rear','mirror'): GI[k]=gi.pack(*L[k])
    g=GLB(); tot=0
    for node in ('cabin','centre','roof','rear','outer','mirror','wheel','rim','hands','shoes','driver','arm_u','arm_l'):
        pr=[(m,V,N,F,U,AO[(n,m)],GI[(n,m)]) for (n,m),(V,N,F,U,W) in sorted(M.items()) if n==node]
        if pr: g.mesh(node,pr); k=sum(len(q[3]) for q in pr); tot+=k; print(node,k,len(pr),'materials')
    g.save(OUT); print(tot,'triangles',os.path.getsize(OUT)//1024,'kB',round(time.time()-t0,1),'s'); print(sorted({m for _,m in M}))
