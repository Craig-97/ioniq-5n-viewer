import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from osm import *; import numpy as np
from scipy.ndimage import gaussian_filter1d as G1
D=np.load(KH+'track.npz'); n=len(D['h']); L=float(D['L']); ds=L/n; k=D['kR']; s=np.arange(n)*ds
C=D['C']; t=(np.roll(C,-1,0)-np.roll(C,1,0)); t/=np.hypot(*t.T)[:,None]; nl=np.stack([t[:,1],-t[:,0]],1); R=C+nl*D['rl'][:,None]; dR=np.hypot(*(np.roll(R,-1,0)-np.roll(R,1,0)).T)/2
hr=D['ht']+D['camber']*D['rl']; gr=(np.roll(hr,-1)-np.roll(hr,1))/2/dR; kv=G1(np.roll(gr,-1)-np.roll(gr,1),3,mode='wrap')/2/dR; bank=-np.sign(k)*D['camber']*np.clip(np.abs(k)/.004,0,1)
g=9.81; M=2235+85           # kerb weight and driver, kg
def speed(mu,pw=448e3*.90,launch=.80,brake=.92,cda=.88):
    ka=np.abs(k); v=np.minimum(np.sqrt((mu+bank)*g/np.maximum(ka-mu*kv,1e-4)),72.)
    use=lambda v,i:np.sqrt(max(0.,1-min(1.,(v*v*ka[i]/((mu+bank[i]+mu*kv[i]*v*v/g)*g)))**2))      # grip left over from cornering
    for _ in range(3):
        for i in range(n): j=(i+1)%n; a=min(launch*mu*g*use(v[i],i),pw/M/max(v[i],5))-.5*1.22*cda/M*v[i]**2-.013*g-g*gr[i]; v[j]=min(v[j],np.sqrt(max(v[i]**2+2*a*dR[i],1)))
        for i in range(n)[::-1]: j=(i+1)%n; a=brake*mu*g*use(v[j],i)+.5*1.22*cda/M*v[j]**2+g*gr[i]; v[i]=min(v[i],np.sqrt(v[j]**2+2*a*dR[i]))
    v=G1(v,3,mode='wrap'); return v,(dR/v).sum()
print('now',(dR/D['v']).sum().round(2))
lo,hi=.7,1.6
for _ in range(14): m=(lo+hi)/2; v,T=speed(m); lo,hi=(m,hi) if T>58.8 else (lo,m)
print('grip',round(m,3),'lap',T.round(2),'km/h',(v.min()*3.6).round(),(v.max()*3.6).round(),'mph',(v.min()*2.237).round(),(v.max()*2.237).round())
import json
for nm,q in json.loads(str(D['names'])): i=int(q/ds); w=v[np.arange(i-40,i+40)%n]; print(nm,'slowest',(w.min()*2.237).round(),'mph;',end=' ')
for m2 in(.95,1.0,1.05,1.1): print('\ngrip',m2,'lap',speed(m2)[1].round(2),end='')
# straight-line check: 0-100 and 0-200 km/h with these numbers
u=.1;tt=0;r={}
while u<55.6 and tt<30: a=min(.80*m*g,448e3*.90/M/max(u,5))-.5*1.22*.88/M*u*u-.013*g; u+=a*.005; tt+=.005; r.setdefault(int(u*3.6),tt)
print('\n0-100',r.get(100),'0-200',r.get(199)); np.save('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/v_new.npy',v)
