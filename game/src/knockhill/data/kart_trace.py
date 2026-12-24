"""Outlines read off the brightness of the open laser survey (tile NT0694, phases 4 and 5). usage, in game/src/knockhill: python data/kart_trace.py OUT_DIR/ LAZ_DIR"""
import sys; sys.path.insert(0,'.')
import numpy as np,cv2,osm
from scipy.ndimage import gaussian_filter1d as G1,map_coordinates,median_filter
O=sys.argv[1]; B=(30,-135); R=.2; I=np.load(O+'int.npy'); I=cv2.GaussianBlur(I,(0,0),1.2)
def rs(P,st=.5):
    P=np.r_[P,P[:1]]; u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=int(round(u[-1]/st)); q=np.arange(n)*u[-1]/n; return np.stack([np.interp(q,u,P[:,i]) for i in(0,1)],1),u[-1]/n
f=lambda P:map_coordinates(I,[(P[...,1]-B[1])/R-.5,(P[...,0]-B[0])/R-.5],order=1,mode='nearest')
C,ds=rs(osm.way(88284572)[:-1]); C=G1(C,5,axis=0,mode='wrap'); hw=np.full(len(C),3.4)
t=np.arange(-6.5,6.51,.1)
for it in range(14):
    T=np.roll(C,-2,0)-np.roll(C,2,0); T/=np.hypot(*T.T)[:,None]; N=np.stack([T[:,1],-T[:,0]],1); V=f(C[:,None]+N[:,None]*t[None,:,None]); g=np.gradient(V,axis=1); lim=1.8 if it>2 else 3.2
    L=np.zeros(len(C)); Q=L.copy()
    for i in range(len(C)):
        w=np.exp(-((t-hw[i])/lim)**2); L[i]=t[np.argmax(g[i]*w*(t>.8))]; w=np.exp(-((t+hw[i])/lim)**2); Q[i]=t[np.argmax(-g[i]*w*(t<-.8))]
    L=G1(median_filter(L,15,mode='wrap'),4,mode='wrap'); Q=G1(median_filter(Q,15,mode='wrap'),4,mode='wrap'); mid=(L+Q)/2; w_=(L-Q)/2; C=C+N*(mid*.6)[:,None]; C=G1(C,3,axis=0,mode='wrap'); C,ds=rs(C); n=len(C); hw=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(w_)),w_)
hw=G1(hw,6,mode='wrap'); T=np.roll(C,-2,0)-np.roll(C,2,0); T/=np.hypot(*T.T)[:,None]; N=np.stack([T[:,1],-T[:,0]],1); np.savez(O+'kart_line.npz',C=C,hw=hw)
k=np.unwrap(np.arctan2(*T.T)); k=G1(np.gradient(k)/ds,4,mode='wrap'); print('length',round(n*ds,1),'width',(2*hw).min().round(2),(2*hw).mean().round(2),(2*hw).max().round(2),'tightest radius',round(1/np.abs(k).max(),1))
S=1.6/R; im=cv2.resize((np.clip(np.load(O+'int.npy'),0,1)*255).astype(np.uint8),None,fx=1.6,fy=1.6); im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
for sd,c in((1,(0,255,0)),(-1,(0,128,255)),(0,(255,0,255))): cv2.polylines(im,[np.round((C+N*(hw*sd)[:,None]-[B[0],B[1]])*S).astype(np.int32).reshape(-1,1,2)],True,c,2)
for i in range(0,n,40): p=np.round((C[i]-[B[0],B[1]])*S).astype(int); cv2.putText(im,str(round(i*ds)),tuple(int(v) for v in p),0,.45,(0,255,255),1)
cv2.imwrite(O+'trace.png',im[320:880])
