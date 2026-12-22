import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
from survey import lap_points
import cv2
a,b=1590,1770; Q=lap_points(C,L,30); m=(Q[:,0]>a-20)&(Q[:,0]<b+20); Q=Q[m]; print('columns',Q.shape[1],'range of brightness',np.percentile(Q[:,3],[5,50,95]))
P=at(Q[:,0],Q[:,1]); S_=at(np.arange(a,b),np.zeros(b-a)); lo=S_.min(0)-20; hi=S_.max(0)+20; k=11; W,H=((hi-lo)*k).astype(int); im=np.zeros((H,W),'f4'); wt=im.copy(); g=Q[:,5]>0; px=((P[g]-lo)*k).astype(int); v=Q[g,3]/2200.; ok=(px[:,0]>=0)&(px[:,1]>=0)&(px[:,0]<W)&(px[:,1]<H); np.add.at(im,(px[ok,1],px[ok,0]),np.clip(v[ok],0,1.3)); np.add.at(wt,(px[ok,1],px[ok,0]),1)
im=cv2.GaussianBlur(im,(0,0),2.4)/(cv2.GaussianBlur(wt,(0,0),2.4)+1e-4); I=cv2.cvtColor(np.clip(im*200,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR); J=I.copy(); q=lambda p:np.round((p-lo)*k).astype(np.int32).reshape(-1,1,2); s=np.arange(a-15,b+15,.5)
for sd in(1,-1):
    h=col(hw,s); w=col(ED[sd][0],s); cv2.polylines(J,[q(at(s,h*sd))],False,(60,120,255),2,cv2.LINE_AA)
    for i in np.where(w[:-1]>.05)[0]: cv2.line(J,tuple(int(x) for x in q(at(s[i:i+1],(h[i]+w[i])*sd))[0,0]),tuple(int(x) for x in q(at(s[i+1:i+2],(h[i+1]+w[i+1])*sd))[0,0]),(255,220,0),2,cv2.LINE_AA)
for e in range(a,b,10): cv2.putText(J,str(e),tuple(int(x) for x in q(at(np.array([e]),np.zeros(1)))[0,0]),0,.75,(0,255,255),2,cv2.LINE_AA)
O=np.hstack([I,J]) if W<H*1.3 else np.vstack([I,J]); cv2.imwrite(SC_:='/tmp/claude-0/s/702872811153/scratchpad/w_gfx/hair.png',O); print(O.shape)

hh=col(hw,np.arange(1600,1760)); 
t=np.roll(C,-2,0)-np.roll(C,2,0); hd=np.unwrap(np.arctan2(t[:,0],-t[:,1])); kk=np.gradient(G1(hd,2))*n/L; ii=lambda s:int(s*n/L)%n
for s_ in range(1620,1716,3):
    # raw survey: where on the right the brightness jumps (asphalt dark to paint/grass)
    z=np.abs(Q[:,0]-s_)<.8; lb=np.arange(-9,-2.4,.25); r=np.array([np.median(Q[z&(np.abs(Q[:,1]-x)<.2),3]) if (z&(np.abs(Q[:,1]-x)<.2)).sum()>2 else np.nan for x in lb])
    print(s_,'half',round(float(col(hw,s_)),2),'radius',round(1/kk[ii(s_)],1),' '.join('  .' if np.isnan(x) else f'{int(x/20):3d}' for x in r))
print('lat',' '.join(f'{x:4.1f}' for x in lb))
