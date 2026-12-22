import json,numpy as np,fit,ba,g5v; from curves import CV; from scipy.optimize import least_squares
np.set_printoptions(precision=1,suppress=True,linewidth=200)
# camera
P,Q,Pe,Qe=g5v.P,g5v.Q,g5v.Pe,g5v.Qe
def f(c):
    e=(fit.cam(np.repeat(c[None],len(P),0),P)-Q).ravel(); e2=fit.cam(np.repeat(c[None],len(Pe),0),Pe)-Qe
    return np.r_[e,e2[:4,1]*2,(e2[0,0]-e2[1,0])*0,e2[4:,1]*.5,(c[7]-502)/40,(c[8]-750)/25,c[9]/1e-5,(c[4]-13500)/100]
c=least_squares(f,g5v.C0,x_scale=np.r_[1e-3,1e-3,1e-3,10,100,10,30,5,5,.01],loss='soft_l1').x; e=fit.cam(np.repeat(c[None],len(P),0),P)-Q; print('cam',c,'marks med %.2f p90 %.2f'%(np.median(np.linalg.norm(e,axis=1)),np.percentile(np.linalg.norm(e,axis=1),90)))
D=json.load(open('fit_b1.json')); D['C']['G5']=c.tolist(); X=D['X']; C=D['C']; M=json.load(open('marks_b1.json')); T=json.load(open('traces.json')); ba.fill(M,C,X,[p for p in C]); V={k:fit.reV(np.array(D['V'][k]),CV[k][2]) if k in D['V'] else fit.initV(X,k) for k in CV if CV[k][1][0] in X and CV[k][1][-1] in X}
F=fit.Fit(M,T,X,C,list(C),V,cpr=15,kpr=.006,st=.5,sm=.6,freecam=False); F.solve(40,0); F.report(4); F.dump('fit_n.json'); N=json.load(open('fit_n.json'))
d=sorted(((np.linalg.norm(np.array(N['X'][n])-np.array(D['X'][n])),n) for n in D['X']),reverse=True); print([(n,round(a,1)) for a,n in d[:14]])
A=json.load(open('fit_b1.json'))
for k in ('sU','sL','rf1','ar1','br'):
    for DD in (A,N): W=fit.basis(len(DD['V'][k]),200)@np.array(DD['V'][k]); print(k,W[::22].round(0).astype(int).tolist())
S=json.load(open('sil_b1.json')); G=json.load(open('silg5.json')); L=np.array(G['L']); R=np.array(G['R'])
Lt=[(598,351.2),(594,352.5),(590,354),(585,356.5),(580,359.4),(575,363.5),(571,367.5),(569,370),(566,375),(563,380),(560,385),(557.2,390)]; Rt=[(906,349.8),(910,350.8),(915,352.7),(920,355.3),(925,359.2),(930,363.8),(933,367),(935,369.5),(938,374.5),(941,380),(944,385),(947.5,390.5)]
L=L[abs(L[:,1]-472)>1]
for t,s in ((Lt,(L,'')),(Rt,(R,'-'))):
    q=s[0]; S['G5:'+s[1]+'qt']=[list(a) for a in t]+q[(q[:,1]>393)&(q[:,1]<482)].tolist(); S['G5:'+s[1]+'fl']=q[(q[:,1]>482)].tolist()
json.dump(S,open('sil.json','w'))
