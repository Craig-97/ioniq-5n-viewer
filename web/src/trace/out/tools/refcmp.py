# refcmp.py DIR w h exposure views OUT.jpg : reference | traced ; medians per region
import sys,numpy as np,cv2,os
import bpy
d,w,h,ex,vs,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5],sys.argv[6]; G=os.environ.get('GT','./gt')
def exr(f):
    i=bpy.data.images.load(f); i.colorspace_settings.name='Non-Color'; W,H=i.size; a=np.empty(W*H*4,'f4'); i.pixels.foreach_get(a); return a.reshape(H,W,4)[::-1]
def film(x): x=np.maximum(x,0)*ex; return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)
rows=[]
for i in vs.split(','):
    g=cv2.resize(exr(f'{G}/g{i}.exr'),(w,h),interpolation=cv2.INTER_AREA); t=np.fromfile(f'{d}/t{i}.f32','f4').reshape(h,w,4)[::-1].copy(); t[...,3]=1-np.clip(t[...,3]/.9,0,1)
    v=cv2.resize(np.fromfile(f'{G}/v{i}.f32','f4').reshape(500,800,4)[::-1],(w,h),interpolation=cv2.INTER_AREA)
    lg,lt,lv=[q[...,:3]@[.2126,.7152,.0722] for q in(g,t,v)]; m=(g[...,3]>.99)&(t[...,3]>.98)&(v[...,3]>.99)
    K=(9,9); bl=lambda q: cv2.blur(np.where(m,np.minimum(q,1.5),0).astype('f4'),K)/np.maximum(cv2.blur(m.astype('f4'),K),.05)
    lg,lt,lv=bl(lg),bl(lt),bl(lv)
    print('view',i,'median ref %.5f traced %.5f live %.5f | whole: traced %+.2f stops live %+.2f'%(*[np.median(q[m]) for q in(lg,lt,lv)],np.log2(np.median(lt[m])/np.median(lg[m])),np.log2(np.median(lv[m])/np.median(lg[m]))))
    ny,nx=5,8; R=np.full((ny,nx),np.nan)
    for a in range(ny):
        for b in range(nx):
            s=(slice(a*h//ny,(a+1)*h//ny),slice(b*w//nx,(b+1)*w//nx)); k=m[s]
            if k.sum()>.25*k.size: R[a,b]=np.log2((np.median(lt[s][k])+1e-6)/(np.median(lg[s][k])+1e-6))
    print(np.round(R,2)); f=R[~np.isnan(R)]; print('  median of |region| %.2f, within .3: %d of %d'%(np.median(abs(f)),(abs(f)<=.3).sum(),len(f)))
    rows.append(np.hstack([film(q[...,:3])*np.clip(q[...,3:],0,1)+(1-np.clip(q[...,3:],0,1))*.62 for q in (g,t)]))
cv2.imwrite(out,(np.vstack(rows)[...,::-1]*255).astype('u1'),[1,92])
