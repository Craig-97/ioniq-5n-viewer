# how far out from the road edge the painted pattern (one pair per 4.0 m along the kerb) reaches: strength of that period per 0.3 m of width, noise = strength at other periods
import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *; from survey import lap_points
Q=lap_points(C,L,16); Q=Q[Q[:,5]>0]; O=np.arange(.15,4.,.3); print('offset      ',' '.join(f'{o:4.2f}' for o in O))
KL=kerb_len()
for sd in(1,-1):
    for a,b in kerb_runs(sd):
        q=Q[(Q[:,1]*sd>0)&(Q[:,0]>=a+1)&(Q[:,0]<=b-1)]; e=q[:,1]*sd-col(hw,q[:,0]); k=(q[:,0]-a)*1.; out=[]
        for o in O:
            z=np.abs(e-o)<.2; y=q[z,3]; 
            if z.sum()<25: out.append('   .'); continue
            y=np.clip(y-np.median(y),-2.2*y.std(),2.2*y.std()); y-=y.mean(); g=lambda p:abs((y*np.exp(2j*np.pi*k[z]/p)).sum())/np.sqrt((y*y).sum()*1); f=max(g(p) for p in(3.9,4.,4.1)); out.append(f'{f:4.1f}')
        print({1:'L',-1:'R'}[sd],f'{a:4d}-{b:4d} ',' '.join(out),' drawn',KERB[sd][[i for i,r in enumerate(KERB[sd]) if r[0]==a][0]][2:4])
