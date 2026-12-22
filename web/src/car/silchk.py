"""signed distance model outline - photo outline (px, + = model outside), per outline, over the whole exported skin"""
import sys,pickle,json,numpy as np,fit; from skin import outline
np.set_printoptions(precision=1,suppress=True,linewidth=200)
C=json.load(open('fit.json'))['C']; S=json.load(open('sil.json'))
import patches as pt
K=[]
for f in (pt.side,pt.flare,pt.bonnet,pt.roof): K+=f().sil
for fn in sys.argv[1:]:
    o=pickle.load(open(fn,'rb')); V=np.vstack([o['body']['V'],o['roof']['V']]); print(fn)
    keys={json.dumps(S[k][:1]):k for k in S}
    for (k,sg,q,nn,w) in K:
        px=fit.cam(np.repeat(np.array(C[k])[None],len(V),0),V*[sg,1,1]); tt=np.stack([-nn[:,1],nn[:,0]],1); e=[]
        for p,a,tg in zip(q,nn,tt):
            d=px-p; m=np.where((abs(d@tg)<2.5)&(np.abs(d@a)<60))[0]; e.append((d[m]@a).max() if len(m) else np.nan)
        e=np.array(e); print('  ',k,'+-'[sg<0],q[0].round(0),'>',q[-1].round(0),'med|e| %.2f p90 %.2f |'%(np.nanmedian(abs(e)),np.nanpercentile(abs(e),90)),e[::max(1,len(e)//14)])
