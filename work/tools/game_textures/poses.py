from fits import *
import sys; P_=json.load(open(SC+'w_gfx/fits.json')); o={}
for k in P_:
    C,R,U,F,f=pose(P_[k]); o[k]=dict(C=C.tolist(),R=R.tolist(),U=U.tolist(),F=F.tolist(),f=float(f),s=float(P_[k][0]),k=float(P_[k][7]) if len(P_[k])>7 else 0)
json.dump(o,open(SC+'w_kh/poses.json','w')); print({k:(round(v['s']),round(v['f']),v['k']) for k,v in o.items()})
