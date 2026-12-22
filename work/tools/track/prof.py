import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from track import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
C=np.load(KH+'c0.npz')['C']; n=len(C); st=np.array([1.46,-63.76]); i0=np.argmin(np.hypot(*(C-st).T)); C=np.roll(C,-i0,0); print('start',C[0])
P,tg=lap(); T=cKDTree(C); h=dem(C[:,0],C[:,1]); k=curv(C)
fig,a=plt.subplots(3,1,figsize=(18,11)); a[0].plot(h); 
from scipy.ndimage import gaussian_filter1d as G1
a[0].plot(G1(h,15,mode='wrap')); h13=dem(C[:,0],C[:,1],13); a[0].plot(h13,lw=.5); a[0].grid(); a[1].plot(k); a[1].grid(); a[2].plot(np.gradient(G1(h,15,mode='wrap'))*100); a[2].grid(); a[2].set_ylabel('grade %')
q=0
for e,nm in tg:
    e=min(e,len(P)-1); j=T.query(P[e])[1]; [x.axvline(j,color='k',lw=.5) for x in a]; a[0].text(j,h.max(),str(nm),rotation=90,va='top',ha='right',fontsize=8); print(nm,j,round(h[j],1))
print(h.min(),h.max(),h.argmin(),h.argmax()); plt.tight_layout(); plt.savefig(KH+'out/prof.png',dpi=70)
