import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from osm import *; import numpy as np, json
D=np.load(KH+'track.npz'); n=len(D['h']); L=float(D['L']); ds=L/n; v=D['v']; C=D['C']; t=(np.roll(C,-1,0)-np.roll(C,1,0)); t/=np.hypot(*t.T)[:,None]; nl=np.stack([t[:,1],-t[:,0]],1); R=C+nl*D['rl'][:,None]; dR=np.hypot(*(np.roll(R,-1,0)-np.roll(R,1,0)).T)/2
T=np.r_[0,np.cumsum(dR/v)]; hd=(np.degrees(np.arctan2(t[:,0],-t[:,1])))%360; print('lap',T[-1])
print(json.loads(str(D['names'])))
for s0 in (10,30,50,70):
    for dt in (0,22,42): 
        q=(T[int(s0)]+dt)%T[-1]; i=np.searchsorted(T,q)-1; print('start',s0,'t',dt,'s',i,'heading',round(hd[i]),'mph',round(v[i]*2.237),end=' | ')
    print()
print('heading 222 at', [int(i) for i in np.where(np.abs((hd-222+180)%360-180)<6)[0][::8]])
