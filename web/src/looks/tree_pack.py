"""Eight sides of each tree into two pictures.  tree_pack.py SHOTDIR OUTDIR   rows: fir a, b, c, broadleaf 1, 2, long grass (7) + mast
gl_treesun.jpg: sqrt(sunlit colour / 2), gl_treesky.jpg: red = cover, green = sqrt(sky light / 1.2)"""
import sys,os,numpy as np,cv2,bpy
D,O=sys.argv[1:3]; W,H=256,512; A=np.zeros((H*6,W*8,3),'f4'); B=np.zeros_like(A)
def rd(f):
    im=bpy.data.images.load(f); w,h=im.size; a=np.empty(w*h*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1]; bpy.data.images.remove(im); return a
def bleed(c,a):          # colour runs on past the edge so that the edge does not go dark when shrunk
    n=c*a[...,None]; o=c.copy(); w=a.copy(); acc=n.copy(); den=a.copy()+1e-6; res=np.where(a[...,None]>.02,n/np.maximum(a,1e-6)[...,None],0); 
    for s in(1.5,4,12,40): k=cv2.GaussianBlur(n,(0,0),s); d=cv2.GaussianBlur(a,(0,0),s); f=k/np.maximum(d,1e-5)[...,None]; m=(res.sum(-1)==0)&(d>1e-3); res[m]=f[m]
    return res
GAIN={'fa':2.5,'fb':2.3,'fc':1.7,'br':2.6,'b2':2.6}          # the scans' leaves are darker than a sunlit crown seen from outside
for r,p in enumerate(('fa','fb','fc','br','b2')):
    for i in range(8):
        if not os.path.exists(f'{D}/{p}_sky_{i}.exr'): print('missing',p,i); continue
        s=rd(f'{D}/{p}_sun_{i}.exr'); k=rd(f'{D}/{p}_sky_{i}.exr'); a=np.clip((s[...,3]+k[...,3])/2,0,1); y,x=r*H,i*W; un=lambda q:np.where(q[...,3:]>.004,q[...,:3]/np.maximum(q[...,3:],.004),0)          # straight alpha
        cs=bleed(un(s),a)*GAIN[p]; ck=bleed(un(k),a)*GAIN[p]*1.15; A[y:y+H,x:x+W]=np.sqrt(np.clip(cs/2,0,1)); B[y:y+H,x:x+W,0]=a; B[y:y+H,x:x+W,1]=B[y:y+H,x:x+W,2]=np.sqrt(np.clip(ck@[.2126,.7152,.0722]/1.2,0,1))
        if i==0: print(p,'cover',a.mean().round(3),'sun',(cs*a[...,None]).sum((0,1))/a.sum(),'sky',(ck*a[...,None]).sum((0,1))/a.sum())
for i in range(7):
    f=f'{D}/g{i}_sun_{i%2*2+1}.exr'
    if not os.path.exists(f): print('missing grass',i); continue
    s=rd(f); k=rd(f.replace('sun','sky')); a=np.clip((s[...,3]+k[...,3])/2,0,1); y,x=5*H,i*W; un=lambda q:np.where(q[...,3:]>.004,q[...,:3]/np.maximum(q[...,3:],.004),0); cs=bleed(un(s),a); ck=bleed(un(k),a); A[y:y+H,x:x+W]=np.sqrt(np.clip(cs/2,0,1)); B[y:y+H,x:x+W,0]=a; B[y:y+H,x:x+W,1]=B[y:y+H,x:x+W,2]=np.sqrt(np.clip(ck@[.2126,.7152,.0722]/1.2,0,1))
# the mast keeps its drawn outline
o=cv2.imread('/home/user/ioniq5n-seat/web/site/assets/circuit_trees.jpg'); m=cv2.resize(o[768:1024,768:1024,2],(W,H),interpolation=cv2.INTER_CUBIC)/255.; A[5*H:,7*W:]=np.sqrt(.30*np.array([1.3,1.15,.95])/2); B[5*H:,7*W:,0]=np.clip(m,0,1); B[5*H:,7*W:,1:]=np.sqrt(.17/1.2)
jp=[1,84,cv2.IMWRITE_JPEG_OPTIMIZE,1]; cv2.imwrite(O+'/gl_treesun.jpg',(np.clip(A,0,1)[...,::-1]*255+.5).astype(np.uint8),jp); cv2.imwrite(O+'/gl_treesky.jpg',(np.clip(B,0,1)[...,::-1]*255+.5).astype(np.uint8),jp+[cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); a_=B[...,:1]; cv2.imwrite(O+'/v4.jpg',cv2.resize((np.clip(((A*A*2+B[...,1:2]**2*1.2*np.array([.86,1.06,.86]))*a_+(1-a_)*np.array([.5,.6,.8])),0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(1024,1536),interpolation=cv2.INTER_AREA))
