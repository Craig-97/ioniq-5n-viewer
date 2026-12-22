"""small outlines on the side: handles, charge door, flare vent, read in S34/S55b and dropped on the skin -> loops.json"""
import json,numpy as np
try: from onsurf import *
except Exception: pass
from skin import resamp
def rnd(P,r,k=5):
    """closed polygon with rounded corners; r per corner"""
    P=np.asarray(P,float); n=len(P); r=np.broadcast_to(r,n); out=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u=(a-b)/np.linalg.norm(a-b); v=(c-b)/np.linalg.norm(c-b); th=np.arccos(np.clip(u@v,-1,1)); d=min(r[i]/np.tan(th/2),.45*np.linalg.norm(a-b),.45*np.linalg.norm(c-b)); p0,p1=b+u*d,b+v*d
        for t in np.linspace(0,1,k+1): out.append((1-t)**2*p0+2*t*(1-t)*b+t*t*p1)
    return np.array(out)
if __name__=='__main__':
    z=2.8846; q=lambda L:[(280+x/z,390+y/z) for x,y in L]
    out={}
    cd=hit('S55b',q([(46,113),(227,117),(224,131),(138,214),(79,218)]),sg=-1); out['cd']=cd.tolist()
    out['h1']=[X_:=None][:0]
    D_=D['X']
    for n,c in (('h1',['h1ft','h1rt','h1rb','h1fb']),('h2',['h2ft','h2rt','h2rb','h2fb'])): out[n]=[D_[k] for k in c]
    vent=[(1036,670.2),(1047.8,670.8),(1038,683),(1026,700),(1019,719),(1016.6,728),(1005.6,732),(1009.5,712),(1016,695),(1024,682)]
    out['vent']=hit('S34',vent).tolist()
    for k,v in out.items(): print(k,np.array(v).round().tolist())
    json.dump(out,open('loops.json','w'))
