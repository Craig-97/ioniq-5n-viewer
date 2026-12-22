import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
import numpy as np
from layout import *
from survey import lap_points
Q=lap_points(C,L,14); Q=Q[Q[:,5]>0]
for sd in(1,-1):
    for a,b,kw,aw,c in KERB[sd]:
        if b-a<14: continue
        l=Q[:,1]*sd-col(hw,Q[:,0]); m=(Q[:,0]>a)&(Q[:,0]<b)&(l>.15)&(l<.9); s=Q[m,0]
        ss=np.arange(a,b,.25); p=at(ss,(col(hw,ss)+.5)*sd); al=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.interp(s,ss,al); v=Q[m,3]; v=np.clip(v,*np.percentile(v,[3,97])); 
        # remove slow trend
        tr=np.poly1d(np.polyfit(u,v,3)); v=v-tr(u); P=np.linspace(1.2,6,481); pw=np.array([abs((v*np.exp(-2j*np.pi*u/x)).sum())/np.sqrt((v**2).sum()*len(v)) for x in P]); o=np.argsort(-pw)[:1]; pk=[i for i in range(1,480) if pw[i]>pw[i-1] and pw[i]>=pw[i+1]]; pk=sorted(pk,key=lambda i:-pw[i])[:3]
        print(sd,a,b,'length',round(al[-1],1),'points',m.sum(),'pitch m (strength):',[(round(P[i],2),round(float(pw[i]*np.sqrt(len(v))),1)) for i in pk])
