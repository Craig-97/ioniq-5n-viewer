"""Seat for the web: simplify every panel to a fixed mm error, merge by material, bake ambient occlusion per vertex."""
import ctypes,pickle,numpy as np,meshoptimizer as mo,trimesh,time,sys
from glbw import *
from ctypes import POINTER as _P,c_uint as _u,c_float as _f,c_size_t as _z,c_ubyte as _b
from meshoptimizer import simplifier as _s; _s.lib.meshopt_simplifyWithAttributes.argtypes=[_P(_u),_P(_u),_z,_P(_f),_z,_z,_P(_f),_z,_P(_f),_z,_P(_b),_z,_f,_u,_P(_f)]; _s.lib.meshopt_simplifyWithAttributes.restype=_z
M=pickle.load(open('../../refs/mesh.pkl','rb')); t0=time.time(); W=float(sys.argv[1]) if len(sys.argv)>1 else 1.; DRY=len(sys.argv)>2 and sys.argv[2]=='dry'; K=float(sys.argv[2]) if len(sys.argv)>2 and not DRY else 1.; OUTN=sys.argv[3] if len(sys.argv)>3 else 'seat.glb'
#           material group, max error mm
G=dict(leather=('leather',.12),leather_rear=('leather_rear',.18),alcantara=('alcantara',.16),alcantara_plain=('alcantara_plain',.3),thread_blue=('thread_blue',.2),thread_dark=('thread_dark',.24),trim_rear=('gloss',.05),plastic=('plastic',.12),plastic_lt=('plastic',.1),plate=('plate',.05),felt=('felt',.5),steel=('steel',.3),steel_dark=('steel',.3),logo_white=('logo_white',.02),logo_red=('logo_red',.02),logo_black=('plate',.02),badge=('badge',.02),badge_red=('logo_red',.02),press_red=('press_red',.05),webbing=('felt',.3),gloss=('gloss',.05))
def tri(f): return np.array([(q[0],q[i],q[i+1]) for q in f for i in range(1,len(q)-1)],np.uint32)
def cut(V,F,uv,w,at=.5):
    # cuts every triangle the line w=at runs through, so the silver and black parts meet on a smooth line; returns the two parts
    d=w-at; d=np.where(np.abs(d)<1e-6,1e-6,d); up=d>0; n=up[F].sum(1); X=F[(n==1)|(n==2)]; one=np.where(up[X].sum(1)[:,None]==1,up[X],~up[X]); r=one.argmax(1); X=np.stack([X[np.arange(len(X)),(r+i)%3] for i in range(3)],1)
    e=np.sort(np.concatenate([X[:,[0,1]],X[:,[0,2]]]),1); u,inv=np.unique(e,axis=0,return_inverse=True); inv=inv.ravel()+len(V); t=(d[u[:,0]]/(d[u[:,0]]-d[u[:,1]]))[:,None]
    P=np.concatenate([V,V[u[:,0]]*(1-t)+V[u[:,1]]*t]); Q=np.concatenate([uv,uv[u[:,0]]*(1-t)+uv[u[:,1]]*t]); a,b=inv[:len(X)],inv[len(X):]; tip=np.stack([X[:,0],a,b],1); base=np.concatenate([np.stack([a,X[:,1],X[:,2]],1),np.stack([a,X[:,2],b],1)]); q=up[X[:,0]]
    return P,Q,np.concatenate([F[n==3],tip[q],base[np.r_[~q,~q]]]),np.concatenate([F[n==0],tip[~q],base[np.r_[q,q]]])
def simp(V,F,uv,err,wn=.35,lock=False,W=1.,N=None):
    N=normals(V,F) if N is None else N; at=np.c_[N,uv/50.].astype('f'); dst=np.zeros(F.size,np.uint32); v=V.astype('f').copy()
    k=mo.simplify_with_attributes(dst,F.ravel().astype(np.uint32),v,at,np.array([W*wn]*3+[.1*W]*2,'f'),target_index_count=0,target_error=float(err),options=mo.SIMPLIFY_ERROR_ABSOLUTE|(mo.SIMPLIFY_LOCK_BORDER if lock else 0))
    F2=dst[:int(k)].reshape(-1,3); u,inv=np.unique(F2,return_inverse=True); return V[u],N[u],inv.reshape(-1,3),uv[u]
Y=lambda A:np.stack([A[:,0],A[:,2],-A[:,1]],1)     # Blender Z-up -> three.js Y-up
out={}; occ=[]; n0=n1=0
for d in M:
    V=np.asarray(d['v'],float); uv=np.asarray(d['uv'],float); F=tri(d['f']).astype(np.int64); n0+=len(F)
    if d['name'].startswith('N_rear'): F=F[:,::-1]        # the badge behind was drawn facing inwards
    k=np.flatnonzero(np.abs(V[:,0])<.05)                  # left and right halves meet on the centre line: join them, or a hairline shows
    if len(k)>8 and d['name'] in ('rear_shell','trim_front','trim_rear'):
        V=V.copy(); V[k,0]=0; _,first,inv=np.unique(np.round(V[k],2),axis=0,return_index=True,return_inverse=True); to=np.arange(len(V)); to[k]=k[first][inv.ravel()]; F=to[F]
    a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1); F=F[a>1e-7]
    if d['mat']=='trim': g,e='trim',.05
    else: g,e=G[d['mat']]
    if d['mat']=='trim':
        P,Q,A,B=cut(V,F,uv,np.asarray(d['attr'],float)); NN=normals(P,np.concatenate([A,B]))
        for nm,f in (('satin',A),('gloss',B)): p=simp(P,f,Q,e*min(K,3),lock=True,W=W,N=NN); out.setdefault(nm,[]).append(p); n1+=len(p[2]); occ.append((p[0],p[2]))
        continue
    if d['name'].startswith('N_') or d.get('flat') or len(F)<600: P=split_sharp(V,F,35,uv); V2,N2,F2,U2=P
    else:
        V2,N2,F2,U2=simp(V,F,uv,e*(1.6 if K>1 and g.startswith('thread') else K),W=.01 if g.startswith('thread') else W)
        if d['name'].startswith('centre_block'): V2,N2,F2,U2=split_sharp(V2,F2,50,U2)
    n1+=len(F2); occ.append((V2,F2))
    out.setdefault(g,[]).append((V2,N2,F2,U2))

for k,L in out.items(): print(k,sum(len(x[2]) for x in L),end=' ')
print(f'tris {n0} -> {n1}  {time.time()-t0:.0f}s')
if DRY: sys.exit()
o=0; OV,OF=[],[]
for v,f in occ: OV.append(v); OF.append(f+o); o+=len(v)
gr=np.array([[-3000,-3000,-4.],[3000,-3000,-4],[3000,3000,-4],[-3000,3000,-4]]); OV.append(gr); OF.append(np.array([[0,1,2],[0,2,3]])+o); occm=trimesh.Trimesh(Y(np.concatenate(OV))*.001,np.concatenate(OF),process=False)
g=GLB(); pr=[]; TEX={'leather','leather_rear','alcantara','alcantara_plain'}
for k,L in out.items():
    o=0; V,N,F,U=[],[],[],[]
    for v,n,f,u in L: V.append(v); N.append(n); F.append(f+o); U.append(u); o+=len(v)
    V,N,F,U=map(np.concatenate,(V,N,F,U)); V,N=Y(V)*.001,Y(N); f2=mo.optimize_vertex_cache
    A=ao(V,N,occm,rays=72); print(k,len(V),len(F),'ao',A.min().round(2),A.mean().round(2),f'{time.time()-t0:.0f}s',flush=True); pr.append((k,V,N,F,U if k in TEX else None,A))
g.mesh('seat',pr); g.save('../assets/'+OUTN); import os; print(os.path.getsize('../assets/'+OUTN)/1e6,'MB')
