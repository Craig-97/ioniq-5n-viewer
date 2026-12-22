# cmpgt.py DIR OUT.jpg EXPOSURE i,j : reference beside viewer picture, same exposure and film curve; prints brightness ratios by region
import sys,numpy as np,cv2,json,os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import bpy
d,out,ex=sys.argv[1],sys.argv[2],float(sys.argv[3]); C=json.load(open(d+'/cap.json')); W,H=C['PW'],C['PH']
def exr(f):
    i=bpy.data.images.load(f); i.colorspace_settings.name='Non-Color'; a=np.empty(W*H*4,'f4'); i.pixels.foreach_get(a); return a.reshape(H,W,4)[::-1]
def film(x):   # AgX-like base curve is not needed to compare: plain filmic shoulder
    x=np.maximum(x,0)*ex; return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)
rows=[]
for i in sys.argv[4].split(','):
    g=exr(f'{d}/g{i}.exr'); r=np.fromfile(f'{d}/v{i}.f32','f4').reshape(H,W,4)[::-1]; L=[]
    for q in (g,r): a=np.clip(q[...,3:],0,1); L.append(film(q[...,:3])*a+(1-a)*.62)
    rows.append(np.hstack(L)); lg,lr=[q[...,:3]@[.2126,.7152,.0722] for q in(g,r)]; m=(g[...,3]>.99)&(r[...,3]>.99)
    print('view',i,'median ref %.4f viewer %.4f'%(np.median(lg[m]),np.median(lr[m])),'log2 ratio spread %.2f'%np.std(np.log2((lr[m]+1e-4)/(lg[m]+1e-4))))
    R=np.log2((cv2.blur(np.where(m,lr,0),(100,100))+1e-5)/(cv2.blur(np.where(m,lg,0),(100,100))+1e-5))[50::100,50::100]; print(np.round(R,1))
cv2.imwrite(out,(np.vstack(rows)[...,::-1]*255).astype('u1'),[1,92])
