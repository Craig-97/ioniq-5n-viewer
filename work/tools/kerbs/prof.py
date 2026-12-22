# cross-section of the kerbs in the survey: height above the line of the road edge, every 0.25 m, averaged over short runs
import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *; from survey import lap_points
Q=lap_points(C,L,16); Q=Q[Q[:,5]>0]; off=np.arange(-1.,4.01,.25)
print('from-to    ',' '.join(f'{o:5.2f}' for o in off))
for sd in(1,-1):
    for a,b in kerb_runs(sd):
        q=Q[(Q[:,1]*sd>0)&(Q[:,0]>=a-12)&(Q[:,0]<=b+12)]; e=q[:,1]*sd-col(hw,q[:,0])
        nb=max(1,round((b-a+16)/10)); E=np.linspace(a-8,b+8,nb+1)
        for u,w in zip(E[:-1],E[1:]):
            z=(q[:,0]>=u)&(q[:,0]<w); r=z&(e>-3)&(e<-.3); A=np.stack([np.ones(r.sum()),q[r,0]-u,e[r]],1); c=np.linalg.lstsq(A,q[r,2],rcond=None)[0]
            h=q[z,2]-(c[0]+c[1]*(q[z,0]-u)+c[2]*e[z]); p=[h[np.abs(e[z]-o)<.14] for o in off]; print({1:'L',-1:'R'}[sd],f'{u:4.0f}-{w:4.0f}  ',' '.join('    .' if len(x)<3 else f'{np.median(x)*100:5.1f}' for x in p))
