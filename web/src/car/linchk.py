"""per line: measured 3D curve against its photo traces, and the solved skin against the same"""
from skin import *; import sys,pickle
S=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'skin.pkl','rb')); rows={}
def res(n,P):
    o={}
    for ph_,T in TR.items():
        for sg in ('','-'):
            if sg+n in T:
                q=resamp(np.array(T[sg+n]),.5); p=fit.cam(np.repeat(CAM[ph_][None],len(P),0),P*[-1 if sg else 1,1,1]); d=cKDTree(q).query(resamp(p,1.))[0]; o[ph_+sg]=(np.median(d),d.max())
    return o
for b in ('body','roof'):
    for n,i in S[b]['ids'].items():
        if n in CV: a=res(n,curve(n,16)); c=res(n,S[b]['V'][i]); rows[n]=(max([v[0] for v in c.values()],default=0),a,c)
for n,(m,a,c) in sorted(rows.items(),key=lambda t:-t[1][0])[:16]: print(n,' '.join('%s %.1f>%.1f'%(k,a[k][0],c[k][0]) for k in a))
