import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from osm import *; import numpy as np, cv2
from survey import lap_points
D=np.load(KH+'track.npz'); n=len(D['h']); L=float(D['L']); C=D['C']; hw=D['hw']; t=(np.roll(C,-1,0)-np.roll(C,1,0)); t/=np.hypot(*t.T)[:,None]; nl=np.stack([t[:,1],-t[:,0]],1)
a,b=640,860; Q=lap_points(C,L,45); m=(Q[:,0]>a-30)&(Q[:,0]<b+30); Q=Q[m]; s=np.clip(Q[:,0]*n/L,0,n-1); i=s.astype(int); f=(s-i)[:,None]; P=(C[i]*(1-f)+C[(i+1)%n]*f)+(nl[i]*(1-f)+nl[(i+1)%n]*f)*Q[:,1:2]
S=C[a:b]; lo=S.min(0)-28; hi=S.max(0)+28; k=8; W,H=((hi-lo)*k).astype(int); im=np.zeros((H,W),'f4'); wt=np.zeros((H,W),'f4'); g=Q[:,5]>0
px=((P[g]-lo)*k).astype(int); v=Q[g,3]/2200.; ok=(px[:,0]>=0)&(px[:,1]>=0)&(px[:,0]<W)&(px[:,1]<H); np.add.at(im,(px[ok,1],px[ok,0]),np.clip(v[ok],0,1.2)); np.add.at(wt,(px[ok,1],px[ok,0]),1)
im=cv2.GaussianBlur(im,(0,0),2.2)/(cv2.GaussianBlur(wt,(0,0),2.2)+1e-4); I=np.clip(im*200,0,255).astype(np.uint8); I=cv2.cvtColor(I,cv2.COLOR_GRAY2BGR); J=I.copy()
q=lambda p:np.round((p-lo)*k).astype(np.int32).reshape(-1,1,2)
for sg in(1,-1): cv2.polylines(J,[q(C[a-30:b+30]+nl[a-30:b+30]*(hw[a-30:b+30]*sg)[:,None])],False,(60,120,255),2,cv2.LINE_AA)
cv2.polylines(J,[q(C[a-30:b+30]+nl[a-30:b+30]*D['rl'][a-30:b+30][:,None])],False,(80,220,80),1,cv2.LINE_AA)
for e in range(a,b,20): p=q(C[e])[0,0]; cv2.putText(J,str(e),tuple(int(x) for x in p),0,.5,(255,255,0),1,cv2.LINE_AA)
print(W,H,len(P)); O=np.hstack([I,J]) if W<H*1.3 else np.vstack([I,J]); cv2.imwrite('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/chic.png',O); print(O.shape,'heading in/out',[(e,round(float(np.degrees(np.arctan2(t[e,0],-t[e,1]))%360),1),round(float(hw[e]*2),1)) for e in range(a,b,10)])
