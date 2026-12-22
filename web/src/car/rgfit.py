"""cross-section of the rear glass from its outline beyond the side fins (S34 left, S55b right): y(x,z)=y0(z)-S(z)(x/xi)^p(z)  -> rgfit.pkl"""
import numpy as np,pickle; from tri2p import ray; from scipy.optimize import least_squares
FX=pickle.load(open('finfix.pkl','rb')); I=np.vstack([FX['I'][FX['I'][:,2]>835],[[716,3368,800],[720,3400,777]]]); I=I[np.argsort(I[:,2])]
import sys; DY,DX,PM=map(float,sys.argv[1:4]) if len(sys.argv)>1 else (3,7,1.8)
yi=lambda z:np.interp(z,I[:,2],I[:,1])-DY; xi=lambda z:np.interp(z,I[:,2],I[:,0])-DX
EQ=dict(S34=[(1203.6,557),(1207,559.3),(1210,561.5),(1214.5,564),(1219,566.5),(1223.5,569)],S55b=[(350,373.5),(343,377.6),(335,382),(312.5,395.7)])
IN=dict(S34=[(1167,513.5),(1170,519),(1175,525.5),(1180,531),(1190,543),(1197,551.3)],S55b=[(376,341),(374,345),(370,350),(362,359.5),(355,367.7)])
Y0=lambda q,z:3578-q[0]*(z-771)/280-q[1]*4*(z-771)*(1051-z)/280**2
PW=lambda q,z:PM+np.logaddexp(0,(q[2]+q[3]*(z-771)/280-PM)*4)/4
def gap(q,k,uv):
    o,d=ray(k,uv); sg=1 if k=='S34' else -1; x=np.linspace(0,.985*690,400); P=o+d*((sg*x-o[0])/d[0])[:,None]; z=P[:,2]; ok=x<xi(z)*.985; f=P[:,1]-(Y0(q,z)-(Y0(q,z)-yi(z))*np.clip(x/xi(z),0,1)**PW(q,z)); f=np.where(ok,f,9e9); j=f.argmin(); return f[j],x[j],z[j]
def res(q):
    r=[gap(q,k,u)[0]*.7 for k,L in EQ.items() for u in L]; r+=[min(gap(q,k,u)[0],0)*.7 for k,L in IN.items() for u in L]; sf=lambda x,z:Y0(q,z)-(Y0(q,z)-yi(z))*(x/xi(z))**PW(q,z); r+=[(sf(1,803)-3530)*.2,(sf(392,794)-3510)*.2]; return np.array(r+[(q[0]-275)*.05,(q[1])*.02,(q[2]-2.4)*2,(q[3])*2])
R=least_squares(res,[270,0,2.3,0],diff_step=1e-3); q=R.x; print('rise %.0f sag %.1f p %.2f %+.2f'%tuple(q))
for k,L in list(EQ.items())+list(IN.items()): print(k,' '.join('%.0f(x%.0f z%.0f)'%gap(q,k,u) for u in L))
print('centre',[(z,round(Y0(q,z))) for z in (771,830,900,960,1046,1064)]); pickle.dump(q,open('rgfit.pkl','wb'))

sf=lambda x,z:Y0(q,z)-(Y0(q,z)-yi(z))*(x/xi(z))**PW(q,z); print('under the wiper',sf(1,803),sf(392,794)); print('p',[(z,round(PW(q,z),2)) for z in (771,850,950,1046)])
pickle.dump(dict(q=q,I=I,DY=DY,DX=DX,PM=PM),open('rgfit.pkl','wb'))
