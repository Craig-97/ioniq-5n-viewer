"""Photos and their solved cameras.  All pixel numbers: 1500 px wide frame, right-hand-drive photos already mirrored, lens bend included."""
import json,os,numpy as np,cv2; from scipy.spatial.transform import Rotation as Ro
H=os.path.dirname(os.path.abspath(__file__)); REF='/home/user/ioniq5n-seat/refs/'
C=json.load(open(H+'/cams.json')); PH=json.load(open(H+'/photos.json'))
def bend(u,k): return u*(1+k*(u*u).sum(-1,keepdims=True))
def unbend(d,k):
    u=d.copy()
    for _ in range(8): u=d/(1+k*(u*u).sum(-1,keepdims=True))
    return u
def proj(v,X):
    """mm points -> photo pixels, and depth"""
    c=np.array(C[v]); q=Ro.from_rotvec(c[:3]).apply(np.atleast_2d(np.asarray(X,float))-c[3:6]); return c[[8,7]]+c[6]*bend(q[:,:2]/q[:,2:],c[9]),q[:,2]
def ray(v,x,y):
    c=np.array(C[v]); u=unbend((np.array([[x,y]],float)-c[[8,7]])/c[6],c[9])[0]; d=Ro.from_rotvec(c[:3]).inv().apply([u[0],u[1],1]); return c[3:6],d/np.linalg.norm(d)
def photo(v,w=3000):
    p=PH[v]; im=cv2.imread(REF+p['file'],cv2.IMREAD_REDUCED_COLOR_2 if w<=3000 else cv2.IMREAD_COLOR); im=cv2.resize(im,(w,round(w*p['h']/1500)),interpolation=cv2.INTER_AREA); return im[:,::-1].copy() if p['mirror']<0 else im
def flat(v,im):
    """photo with the lens bend taken out, to lay a render over it"""
    c=np.array(C[v]); s=im.shape[1]/1500; X,Y=np.meshgrid(np.arange(im.shape[1])/s,np.arange(im.shape[0])/s); u=np.stack([(X-c[8])/c[6],(Y-c[7])/c[6]],-1); d=bend(u,c[9])*c[6]+c[[8,7]]; return cv2.remap(im,(d[...,0]*s).astype('f4'),(d[...,1]*s).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def tone(im,t=.36): a=im/255.; m=np.clip(np.median(a),.03,.9); return (np.clip(a**(np.log(t)/np.log(m)),0,1)*255).astype('u1')
