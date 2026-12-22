import numpy as np,json,ba
from onsurf import pr
D=json.load(open('fit.json'))
def ray(k,q):
    m=k[0]=='-'; k=k.lstrip('-'); o,d=ba.rays(D['C'][k],np.array([q],float)); s=[-1,1,1] if m else [1,1,1]; return o*s,d[0]*s/np.linalg.norm(d[0])
def tri(a,b):
    o1,d1=ray(*a);o2,d2=ray(*b); n=np.cross(d1,d2); A=np.stack([d1,-d2,n],1); s=np.linalg.solve(A,o2-o1); return (o1+d1*s[0]+o2+d2*s[1])/2,s[2]*np.linalg.norm(n)
