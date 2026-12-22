import numpy as np,cv2
import meas as m
from meas import *
def strip(c,view,t0,t1,side,half=14,mm=.2):
    t=np.linspace(t0,t1,600); p=b(c,t); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; S=np.arange(0,s[-1],mm); P=np.stack([np.interp(S,s,p[:,i]) for i in range(3)],1)
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; o=b('cr',np.interp(S,s,t)) if c=='ds' else b('ds',np.interp(S,s,t)); n=o-P; n-=(n*T).sum(1)[:,None]*T; n/=np.linalg.norm(n,axis=1)[:,None]
    q=np.arange(-half,half,mm); X=(P[None]+q[:,None,None]*n[None])*[side,1,1]; cam=CAM[view]; h=cu.Hh[view]
    im,_=sample({'U57R':'U57'}.get(view,view),cam,X,h); return im,S,q
def pitch(row,mm=.2):
    r=row-cv2.GaussianBlur(row[None].astype(float),(0,0),8/mm)[0]; r=r*np.hanning(len(r)); F=np.abs(np.fft.rfft(r,16384)); f=np.fft.rfftfreq(16384,mm); k=(f>.1)&(f<.4); i=np.argmax(F*k); return 1/f[i],F[i]/np.median(F[k])
out=[]
for c,v,t0,t1,sd in (('ds','B56',.45,.75,1),('ds','B56',.75,.95,1),('ds','S12',.35,.55,1),('ds','U57R',.15,.45,1),('ds','U57R',.15,.45,-1),('cr','B56',.4,.7,1),('cr','S12',.35,.55,1),('cr','G',.2,.45,-1),('cr','K28',.4,.7,1)):
    im,S,q=strip(c,v,t0,t1,sd); im=im.astype(float); hp=np.abs(im-cv2.GaussianBlur(im,(0,0),4)); prof=hp.mean(1); prof=cv2.GaussianBlur(prof[:,None],(0,0),2)[:,0]
    pk=[i for i in range(2,len(prof)-2) if prof[i]==prof[max(0,i-8):i+9].max()]; pk=sorted(pk,key=lambda i:-prof[i])[:3]
    print(c,v,sd,'len %.0f'%S[-1],[('q=%.1f'%q[i],'pitch %.2f'%pitch(im[i-1:i+2].mean(0))[0],'snr %.0f'%pitch(im[i-1:i+2].mean(0))[1]) for i in pk]); cv2.imwrite(f'../refs/g/st_{c}_{v}_{sd}_{t0}.png',cv2.normalize(im[:, :700],None,0,255,cv2.NORM_MINMAX)); out.append(cv2.resize(cv2.normalize(im[:,:700],None,0,255,cv2.NORM_MINMAX),(1400,280)))
cv2.imwrite('../refs/g/stitch.png',np.vstack(out))
