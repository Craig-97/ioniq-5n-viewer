import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
from survey import lap_points
Q=lap_points(C,L,14); Q=Q[Q[:,5]>0]; out={}
for sd in(1,-1):
    for a,b in kerb_runs(sd):
        l=Q[:,1]*sd-col(hw,Q[:,0]); m=(Q[:,0]>a)&(Q[:,0]<b)&(l>.15)&(l<.9); s=Q[m,0]; u=np.interp(s,np.arange(n+1)*ds,KU[sd])-42; v=np.clip(Q[m,3],*np.percentile(Q[m,3],[3,97])); v=v-np.polyval(np.polyfit(u,v,3),u); f=lambda x:(v*np.exp(-2j*np.pi*u/x)).sum()/np.sqrt((v**2).sum()); P=np.linspace(3.85,4.15,121); g=np.array([abs(f(x)) for x in P]); z=f(4.0); u0=(-np.angle(z)/2/np.pi*4)%4; ok=abs(z)>2.3
        print(sd,a,b,'strength at 4.00 m',round(abs(z),1),'best',round(P[g.argmax()],2),round(g.max(),1),'white middle at',round(u0,2),'' if ok else '(unclear)')
        if ok: out[(sd,a)]=round(float((u0-2)%4),2)
print('KPH='+repr(out).replace(' ',''))
