"""python holdov.py OUT photo:box:width …  outline of the finished car.glb (red) and its material borders (yellow) on the photos kept out of the fit"""
import sys,json,numpy as np,cv2,ph,fit,final_chk_lib as L
Cm=json.load(open('hold2.json')); import rhd; bx=[rhd.load('car.glb',False),rhd.load('car.glb',True)]; R=[]
for it in sys.argv[2:]:
    k,b,Wd=it.split(':'); b=[float(v) for v in b.split(',')]; Wd=int(Wd); c=np.array(Cm[k]); box=bx[k in ('U11','O10')]; a,z,_=ph.crop(k,b,Wd,.4); a=a.copy(); H,Wi=a.shape[:2]; Z=np.full((H,Wi),1e9); I=np.zeros((H,Wi),int); ids={}
    from scipy.spatial.transform import Rotation as Ro
    M=Ro.from_rotvec(c[:3]).as_matrix()
    for nd,m,W,F in box:
        if nd=='shade' : continue
        g=m.split('#')[0]; g={'x_frit':'d','x_gloss':'d','x_black':'d','x_void':'d','x_rubber':'d','x_glass_d':'d','x_glass_s':'d','x_glass_f':'d','x_ink':'d','x_satin':'d'}.get(g,g); i=ids.setdefault(g,len(ids)+1)
        p=((fit.cam(np.repeat(c[None],len(W),0),W)-[b[0],b[1]])*z); d=(W-c[3:6])@M.T[:,2] if 0 else np.linalg.norm(W-c[3:6],axis=1); T=p[F]; D=d[F]
        aa,bb=T[:,1]-T[:,0],T[:,2]-T[:,0]; n=aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0]; ok=(np.abs(n)>1e-6)&(T.max(1)>0).all(1)&(T.min(1)<[Wi,H]).all(1)
        for t,dd in zip(T[ok],D[ok]):
            x0,y0=np.floor(t.min(0)).astype(int).clip(0); x1,y1=np.minimum(np.ceil(t.max(0)).astype(int)+1,[Wi,H])
            if x1<=x0 or y1<=y0: continue
            X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); A=t[1]-t[0]; B=t[2]-t[0]; q=A[0]*B[1]-A[1]*B[0]; PX,PY=X-t[0,0],Y-t[0,1]; u=(PX*B[1]-PY*B[0])/q; v=(A[0]*PY-A[1]*PX)/q; s=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)
            if not s.any(): continue
            e=dd[0]+u*(dd[1]-dd[0])+v*(dd[2]-dd[0]); zz=Z[y0:y1,x0:x1]; ii=I[y0:y1,x0:x1]; s&=e<zz; zz[s]=e[s]; ii[s]=i
    E=np.zeros((H,Wi),bool); E[:,1:]|=I[:,1:]!=I[:,:-1]; E[1:]|=I[1:]!=I[:-1]; o=np.zeros((H,Wi),bool); o[:,1:]|=(I[:,1:]==0)!=(I[:,:-1]==0); o[1:]|=(I[1:]==0)!=(I[:-1]==0); a[E]=(0,255,255); a[o]=(0,0,255); R.append(a)
w=max(r.shape[1] for r in R); cv2.imwrite(sys.argv[1],np.vstack([np.hstack([r,np.zeros((r.shape[0],w-r.shape[1],3),'u1')]) for r in R]),[1,92])
