from bar import *
from layout import height,Y0
def along_ray(k,x,ys,Ds):
    C,d=ray(k,x,ys[0]); o=[]
    for D in Ds: X=C+d*D; g=float(height(X[0],X[2])-Y0); o.append((D,X[[0,2]].round(1).tolist(),[round(float(C[1]+ray(k,x,y)[1][1]*D-g),1) for y in ys]))
    return o
print('hut nhd3 x 480/507'); [print(x,along_ray('nhd3',x,(350,333),(60,70,76,82))) for x in(478,507)]
print('tree nhd3 x 510',along_ray('nhd3',510,(345,265),(70,80,90,100)))
print('zpd1 tree x 15',along_ray('zpd1',15,(320,215),(26,30,36,44)))
print('dash3 conifers over the stand',[along_ray('dash3',x,(446,436),(280,300)) for x in(860,900,930)])
# what stands behind the stand in the survey
A=np.array([-360.8,-55.0]);B=np.array([-313.8,-50.7]);e=(B-A)/np.hypot(*(B-A)); o=np.array([e[1],-e[0]]); C0=mid[1700,[0,2]]; o=o if (C0-A)@o<0 else -o
for d_ in range(8,60,3): print(d_,' '.join(f'{(lambda v:v if v>1 else 0)(float(height(*(A+e*t+o*d_),"dsm")-height(*(A+e*t+o*d_)))):4.1f}' for t in range(-40,60,4)))
t=np.load(SC+'w_track/kh/trees.npz')['T']; r=np.hypot(t[:,0]+335,t[:,1]+80)<60; print('trees near the stand',r.sum(),'first',t[r][:4].round(1).tolist(),'columns',t.shape)
import collections; q=t[r]; print(collections.Counter((q[:,4]).round(0)), 'heights',np.percentile(q[:,2],[5,50,95]).round(1)); w=q[np.argsort(-q[:,2])][:14]; print(w.round(1))
