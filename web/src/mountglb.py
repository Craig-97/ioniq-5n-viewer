"""Mount parts -> one GLB, each part a named node in its own axes (page poses them)."""
import numpy as np,trimesh,ctypes,meshoptimizer as mo,os; from glbw import *
S='../../mount/src/stl/'; Y=lambda A:np.stack([A[:,0],A[:,2],-A[:,1]],1)*.001; g=GLB(); tot=0
for n in ('front_plate','rear_plate','front_pad','rear_pad','arm','slider','clamp_bar','head','fork','knob','camera','bolt_m8','bolt_m6','bolt_m5_30','nut_m8','washer_m8','nut_m6','nut_m5','thumbscrew'):
    m=trimesh.load(S+n+'.stl'); V=np.asarray(m.vertices); F=np.asarray(m.faces).astype(np.int64)
    if len(F)>4000 or n in('slider','arm','head'): d=np.zeros(F.size,np.uint32); k=mo.simplify(d,F.ravel().astype(np.uint32),V.astype('f').copy(),target_index_count=0,target_error=.03,options=mo.SIMPLIFY_ERROR_ABSOLUTE); F=d[:int(k)].reshape(-1,3).astype(np.int64); u,i=np.unique(F,return_inverse=True); V,F=V[u],i.reshape(-1,3)
    V,N,F,_=split_sharp(V,F,30); Nm=Y(N)*1000; Vm=Y(V); A=ao(Vm,Nm,trimesh.Trimesh(Vm,F,process=False),40,.03,eps=.0002); g.mesh(n,[(n,Vm,Nm,F,None,.35+.65*A)]); tot+=len(F); print(n,len(F),end=' ')
g.save('../assets/mount.glb'); print('\n',tot,'triangles',os.path.getsize('../assets/mount.glb')//1024,'kB')
