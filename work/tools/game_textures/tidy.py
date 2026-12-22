import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
import line; from line import *
import geo
d=np.load(KH+'line.npz'); 
if os.path.exists(KH+'origin.npy'): E_,N_=np.load(KH+'origin.npy')[:2]
import track; C=np.stack([(d['EN'][:,0]-E0)/K,-(d['EN'][:,1]-N0)/K],1); L=float(d['L']); hw=d['hw']; n=len(C)
T,N=nrm(C); k=curv(C,2.); q=1-hw*np.abs(k); s=np.arange(n)*L/n
low=np.where(q<.55)[0]; print('n',n,'L',L,'places where the inside edge is pinched (speed share <.55):',[(int(a),round(float(q[a]),2)) for a in low[::3]])
Q=lap_points(C,L,16); C2,L2,h2,E=hairpin(C,L,hw,Q); k2=curv(C2,2.); q2=1-h2*np.abs(k2); a,b=1600,1740
print('L',L,L2,'moved max',np.abs(cKDTree(C).query(C2[a:b])[0]).max(),'pinch',q2[a:b].min(),'tightest middle radius',1/np.abs(k2[a:b]).max(),'widest',2*h2[a:b].max(),2*hw[a:b].max())
im=cv2.imread(SCR+'w_gfx/hair.png')[:,:1480].copy() if 0 else cv2.imread('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/hair.png')[:,:1480].copy()
sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill'); import layout; S_=layout.at(np.arange(1590,1770),np.zeros(180)); lo=S_.min(0)-20; k=11; c=lambda p:np.round((p-lo)*k*16).astype(np.int32).reshape(-1,1,2)
im=cv2.resize(im,None,fx=1,fy=1); J=im.copy(); T2,N2=nrm(C2); r=np.arange(1590,1750)
off=np.array([0.,0.])
for sd,col in((1,(60,120,255)),(-1,(60,120,255))): cv2.polylines(J,[c(C2[r]+N2[r]*(sd*h2[r])[:,None])],False,col,2,cv2.LINE_AA,4)
cv2.polylines(J,[c(C2[r])],False,(80,220,80),1,cv2.LINE_AA,4); cv2.polylines(J,[c(E[-1])],False,(255,220,0),1,cv2.LINE_AA,4)
for x in r[::2]: cv2.line(J,tuple(int(v) for v in c(C2[x])[0,0]//16),tuple(int(v) for v in c(C2[x]-N2[x]*h2[x])[0,0]//16),(120,200,120),1,cv2.LINE_AA)
cv2.imwrite('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/hair2.jpg',cv2.resize(J[0:900,250:1250],None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC)); print('first point',C2[0],C[0])
