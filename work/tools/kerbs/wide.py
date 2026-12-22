import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *; from survey import lap_points; import cv2
from shapely.geometry import Point
Q=lap_points(C,L,34); Q=Q[(Q[:,5]>0)&(np.abs(Q[:,1])<33)]; k=5; W=32; print(len(Q))
NX0,NZ0=45-512.,190-512.
def bil(A,px,py): return cv2.remap(A,np.asarray(px,np.float32),np.asarray(py,np.float32),cv2.INTER_LINEAR)
x_=np.arange(0,2040.)
def at(s,l):
    i=np.asarray(s)%n; T=np.roll(C,-1,0)-np.roll(C,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.stack([T[:,1],-T[:,0]],1); f=lambda A:np.stack([np.interp(i,np.arange(n+1),np.r_[A[:,c],A[0,c]]) for c in(0,1)],-1); return f(C)+f(N)*np.asarray(l)[...,None]
Z=np.load(KH+'near.npz'); grav=Z['grav'].astype(np.float32); hard=Z['hard'].astype(np.float32)
def strip(a,b):
    d=(Q[:,0]-a)%L; m=d<(b-a); q=Q[m]; w,h=int((b-a)*k),int(2*W*k); i=(d[m]*k).astype(int).clip(0,w-1); j=((W-q[:,1])*k).astype(int).clip(0,h-1); N=np.bincount(j*w+i,minlength=w*h).reshape(h,w).astype(np.float32); S_=np.bincount(j*w+i,weights=q[:,3],minlength=w*h).reshape(h,w).astype(np.float32)
    g=lambda M:cv2.GaussianBlur(M,(0,0),2.); I=g(S_)/np.maximum(g(N),1e-3); I[g(N)<.02]=0; J=(np.clip((I-900)/900,0,1)*255).astype(np.uint8); J=cv2.cvtColor(J,cv2.COLOR_GRAY2BGR)
    s=a+(np.arange(w)+.5)/k; l=W-(np.arange(h)+.5)/k; S2,L2=np.meshgrid(s,l); P=at(S2,L2); G=bil(grav,P[...,0]-NX0-.5,P[...,1]-NZ0-.5); H=bil(hard,P[...,0]-NX0-.5,P[...,1]-NZ0-.5)
    for M,c in((G,(0,140,255)),(H,(255,0,255))): cn,_=cv2.findContours((M>0).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(J,[c_ for c_ in cn if len(c_)>40],-1,c,1)
    x=np.arange(a,b,.5); Y=lambda y:np.stack([(x-a)*k,(W-y)*k],1).astype(np.int32).reshape(-1,1,2)
    for sd in(1,-1):
        cv2.polylines(J,[Y(col(hw,x)*sd)],False,(0,230,255),1); w_=col(ED[sd][0],x); ap=col(ED[sd][1],x)
        for t in range(len(x)-1):
            if w_[t]>.15: y0=(W-(col(hw,x[t:t+1])[0]+w_[t]+ap[t])*sd)*k; cv2.line(J,(int((x[t]-a)*k),int(y0)),(int((x[t+1]-a)*k),int(y0)),(255,120,0),2)
    for t in range(int(np.ceil(a/20)*20),int(b),20): cv2.putText(J,str(t%2040),(int((t-a)*k),12),0,.45,(80,80,255),1); cv2.line(J,(int((t-a)*k),14),(int((t-a)*k),20),(80,80,255),1)
    return J
s_,l_,_=frenet(at(np.array([100.,700.]),np.array([5.,5.]))); print('side check',s_,l_)
R=[strip(a,a+260) for a in range(0,2040,255)]; cv2.imwrite('w1.jpg',np.vstack(R[:4])); cv2.imwrite('w2.jpg',np.vstack(R[4:])); print(R[0].shape)
