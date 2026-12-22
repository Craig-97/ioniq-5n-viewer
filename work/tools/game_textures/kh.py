import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *; from survey import lap_points
from raceline import surface
Q=lap_points(C,L,14); Q=Q[Q[:,5]>0]
for s0,sd in((1079,-1),(634,-1),(728,1),(584,1),(757,-1),(300,-1),(515,-1),(1730,1),(1134,1)):
    z=(np.abs(Q[:,0]-s0)<2.5); q=Q[z]; l=q[:,1]*sd-col(hw,q[:,0]); m=np.sign(q[:,1])==sd; p=q[:,2]-261.51; y0=None; out=[]
    w=col(hw,q[:,0]); pl=col(HR,q[:,0])+col(HB,q[:,0])*q[:,1]+col(HC,q[:,0])*q[:,1]**2; off=np.median((q[:,2]-pl)[np.abs(l+1.5)<1])
    b=np.arange(-.5,3.01,.25)
    print(s0,sd,'kerb',round(float(ED[sd][0][s0]),1),'raw above the road plane, cm:',' '.join('  .' if (m&(np.abs(l-x)<.13)).sum()<2 else f'{np.median((q[:,2]-pl)[m&(np.abs(l-x)<.13)]-off)*100:3.0f}' for x in b),'| model:',' '.join(f'{float(surface(np.array([float(s0)]),np.array([(float(col(hw,s0))+x)*sd]))[0]-(col(HR,s0)+col(HB,s0)*(col(hw,s0)+x)*sd+col(HC,s0)*(col(hw,s0)+x)**2))*100:3.0f}' for x in b))
print('beyond the edge, m:',b)
