import re
src=open('scr1.py').read(); 
import numpy as np,pickle,ba
from cfit import C
s=pickle.load(open('scr1.pkl','rb')); c=s['c']
def T(P): x,y=np.abs(P[:,0])/700,(P[:,1]-700)/400; return np.stack([1+0*x,y,y*y,x*x,x*x*y,x**4,x*x*y*y,y**3],1)
Z=lambda P:T(P)@c
def onz(ph,q,sg=1,off=0):
    o,d=ba.rays(C[ph],np.array(q,float)); d=d/np.linalg.norm(d,axis=1)[:,None]; o=o*[sg,1,1]; d=d*[sg,1,1]; z0=(700-o[2])/d[:,2]; out=[]
    for i in range(len(d)):
        t=np.linspace(z0[i]-900,z0[i]+400,2600); p=o+d[i]*t[:,None]; g=p[:,2]-Z(p)-off; k=np.where((g[:-1]>0)&(g[1:]<=0)&(np.abs(p[:-1,0])<800)&(p[:-1,1]>50)&(p[:-1,1]<1150))[0]; out.append(p[k[0]] if len(k) else [np.nan]*3)
    return np.array(out)
if __name__=='__main__':
    w1=onz('K67',[(589,540.7),(605,546.5),(624,552.5),(640,558),(655,564.5),(673.5,574)],1,19); w2=onz('K67',[(677,574),(700,573),(720,572.3),(740,571.5),(745,571.5),(765,571.5),(795,571.8),(817.5,571)],1,19); print(w1.round().tolist()); print(w2.round().tolist())
    a1=onz('K67',[(642,561),(650,568),(660,573),(675,579),(688,583.5),(700,586.5)],1,34); a2=onz('K67',[(760,573),(765,576.5),(780,578),(800,580),(820,581.5)],1,34); print(a1.round().tolist()); print(a2.round().tolist()); pickle.dump(dict(w1=w1,w2=w2,a1=a1,a2=a2),open('wip1.pkl','wb'))
