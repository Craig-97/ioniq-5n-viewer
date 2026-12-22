import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
D=np.load(KH+'track.npz'); v=D['v']; rl=D['rl']; h_=D['hw']; nl=np.stack([(lambda t:t[:,1]/np.hypot(*t.T))(np.roll(C,-1,0)-np.roll(C,1,0)),(lambda t:-t[:,0]/np.hypot(*t.T))(np.roll(C,-1,0)-np.roll(C,1,0))],1); R=C+nl*rl[:,None]; dR=np.hypot(*(np.roll(R,-1,0)-R).T); T=np.r_[0,np.cumsum(dR/v)]; at_=lambda s:np.interp(s,np.arange(n+1)*ds,T)
print('lap',T[-1],'top km/h',v.max()*3.6,'at',v.argmax())
for a,b,t in((10.7,1457,42),): print('from',a,'to',b,'model s',round(at_(b)-at_(a),2),'dashcam',t,'+-1')
print('s at 22 s after 10.7:',np.interp(at_(10.7)+22,T,np.arange(n+1)*ds),' (+-1 s:',np.interp(at_(10.7)+21,T,np.arange(n+1)*ds),np.interp(at_(10.7)+23,T,np.arange(n+1)*ds))
i=[j for j in range(n) if v[j]==v[max(0,j-25):j+26].min()]; print('slowest',[(j,round(v[j]*3.6),round(1/D['kR'][j]),round(float(rl[j]),1),round(float(h_[j]),1)) for j in i]); i=[j for j in range(n) if v[j]==v[max(0,j-40):j+41].max()]; print('fastest',[(j,round(v[j]*3.6)) for j in i])
