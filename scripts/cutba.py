"""Final joint solve of the cut-out: outlines + inner edges + points + 7 cameras."""
import numpy as np,pickle,curves as cu,cutfit as cf,cuttri as ct
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Rot
d=pickle.load(open('../refs/cut.pkl','rb')); IN=pickle.load(open('../refs/cutin.pkl','rb')); T=pickle.load(open('../refs/traces.pkl','rb')); C0=pickle.load(open('../refs/curves.pkl','rb'))[0]
MV=['K25','U30','U51','S12','G','U57R','K54L']; MAC=MV[:3]; S=np.array([100,.01,.01,.01,1,1,1,.01,1,1]); PXS=dict(K25=5,U30=4.4,U51=5.1,S12=2.5,G=1.2,U57R=1.35,K54L=.92,B56=1,K28=1.3,U57L=1)
PO={k:dict(v) for k,v in ct.PO.items() if k not in('BF_t','PL_t','GR','gpw','c3','PC_t')}; PO['c2']['U51']=(567,1045); PO['BF_b'].pop('U57R'); PO['BF_b']['U57R']=(1471.3,477)
CU={k:(dict(o),i) for k,(o,i) in ct.CU.items()}; CU['TE']=(dict(K25=[(363,738),(366,725),(375,705),(385,680),(393,662)],U30=[(689,592),(685,583),(685,570),(686,555)]),[(166,-12,-5),(164,-12,5),(160,-12,15)]); CU['GP'][0]['S12']=CU['GP'][0]['S12'][2:]
CU['RE'][0].pop('K25')
NC=dict(GP=11,RD=11,CR=11,CI=11,CL=7,PA=5,TE=5,RE=10); nm=list(CU); Bs={k:cu.basis(NC[k],np.linspace(0,1,160)) for k in nm}; B=cu.basis(14,np.linspace(0,1,220))
def seed(k):
    if k in IN and k not in('TE','RE'): q=cu.basis(len(IN[k]),np.linspace(0,1,200))@IN[k]
    else:
        i=np.array(CU[k][1],float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(i,axis=0),axis=1))]; t=np.linspace(0,s[-1],200); q=np.stack([np.interp(t,s,i[:,j]) for j in range(3)],1)
    return np.linalg.lstsq(np.r_[cu.basis(NC[k],np.linspace(0,1,200)),1e-2*np.diff(np.eye(NC[k]),2,axis=0)],np.r_[q,np.zeros((NC[k]-2,3))],rcond=None)[0]
Q0={k:seed(k) for k in nm}; pn=list(PO); X0={k:np.array(IN[k],float) for k in pn}
OUTL=[(v,c,p) for v,c,s,p in T if c in('tr','rt') and v in cf.Hh]+[(k[:3],c,cf.snap(k[:3],p)) for k,(c,p) in cf.OL.items()]
TR=[(k,v,cf.dens(p,4.)) for k in nm for v,p in CU[k][0].items()]
oC=84; oM=oC+10*len(MV); oQ={}; o=oM
for k in nm: oQ[k]=o; o+=3*NC[k]
oP={}
for k in pn: oP[k]=o; o+=3
oB=o; N=o+3
def full(c): X=B@c; return np.r_[X[::-1]*[-1,1,1],X]
def un(x): return dict(tr=x[:42].reshape(14,3),rt=x[42:84].reshape(14,3)),{v:x[oC+10*i:oC+10+10*i]*S for i,v in enumerate(MV)},{k:x[oQ[k]:oQ[k]+3*NC[k]].reshape(-1,3) for k in nm},{k:x[oP[k]:oP[k]+3] for k in pn},x[oB:]
def nres(u,p):
    dd,k=cKDTree(u).query(p); a=np.clip(k-1,0,None); b=np.clip(k+1,None,len(u)-1); t=u[b]-u[a]; t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; e=u[k]-p; end=(k==0)|(k==len(u)-1); return e[:,0]*-t[:,1]+e[:,1]*t[:,0],(e*t).sum(1)*end
def res(x,rep=False):
    c,m,q,X,rb=un(x); L={k:full(v) for k,v in c.items()}; r=[]; st={}; cam=lambda v:m.get(v,d['CAM'].get(v))
    for v,cn,p in OUTL: e,_=nres(cu.project(cam(v),L[cn],cf.Hh[v]),p); e=e/PXS[v]; r.append(e*np.sqrt(50/len(p))*(1.3 if v in MAC else 1)); st[(v,cn)]=np.r_[st.get((v,cn),[]),np.abs(e)]
    for k,v,p in TR: s=ct.SD[v]; w=ct.cv(v); e,t=nres(cu.project(cam(w),Bs[k]@q[k]*[s,1,1],cf.Hh[w]),p); e=e/PXS[w]; r+= [e*np.sqrt(20/len(p)),t/PXS[w]*np.sqrt(20/len(p))*.5]; st[(v,k)]=np.abs(e)
    for k in pn:
        for v,p in PO[k].items(): e=(cu.project(cam(v),(X[k]*[ct.SD[v],1,1])[None],cf.Hh[v])[0]-p)/PXS[v]; r.append(e*2.5); st[(v,k)]=np.array([np.hypot(*e)])
    LG,IX=cf.LG,cf.IX
    for v in MAC:
        Y=np.c_[LG[IX,0],np.full(7,-1.4),LG[IX,1]] if v!='U51' else np.c_[-LG[IX,0]*rb[2],np.full(7,rb[0]*10),(LG[IX,1]-15)*rb[2]+15+rb[1]]; e=(cu.project(m[v],Y,cf.Hh[v])-cf.PT[v])/PXS[v]; r.append(e.ravel()*3); st[(v,'N')]=np.hypot(*e.T)
    for i,v in enumerate(MV):
        z=(m[v]-d['CAM'][v]); r.append(np.r_[z[0]/300,z[7]/.03,m[v][8:]/25]*.5 if v in MAC else z/np.array([60,.01,.01,.01,15,15,40,.02,6,6])*.7)
    for k,a in c.items():
        r+=[.1*np.diff(a,2,axis=0).ravel(),.25*np.diff(a,3,axis=0).ravel(),100*np.r_[a[0,0],a[-1,0],a[1,1:]-a[0,1:],a[-2,1:]-a[-1,1:]],((a-C0[k])*[.08,.03,.08]).ravel()]
    for k,a in q.items(): r+=[.06*np.diff(a,2,axis=0).ravel(),.15*np.diff(a,3,axis=0).ravel(),((a-Q0[k])*.01).ravel()]
    re=Bs['RE'][::16]@q['RE']; R=B@c['rt']; R=R[(R[:,2]>-15)]; r.append((re[:,1]-(np.interp(-re[:,0],-R[:,0],R[:,1])-4))*.4)
    te=q['TE']; r.append((te[0]-X['c2'])*1.); r.append((q['TE'][:,1]+12)*.1)
    r.append([(rb[0]-4.65)*3,(rb[1]-1.2)*.5,(rb[2]-1)*50]); return st if rep else np.concatenate([np.ravel(a) for a in r])
if __name__=='__main__':
    x0=np.concatenate([d['C']['tr'].ravel(),d['C']['rt'].ravel()]+[d['CAM'][v]/S for v in MV]+[Q0[k].ravel() for k in nm]+[X0[k] for k in pn]+[d['rb']]); print(N,len(x0),len(res(x0)))
    from scipy.sparse import lil_matrix
    # structural sparsity by probing
    r0=res(x0); x=x0
    o_=least_squares(res,x0,loss='soft_l1',f_scale=.7,max_nfev=14,x_scale='jac'); x=o_.x; c,m,q,X,rb=un(x)
    st=res(x,True); by={}
    for (v,k),e in st.items(): by.setdefault(k,[]).append('%s %.2f/%.2f'%(v,np.median(e),np.percentile(e,90)))
    print('residuals in mm (median/p90)')
    for k,s in by.items(): print(' ',k,' '.join(s))
    np.set_printoptions(precision=1,suppress=True,linewidth=170); print('rb',rb)
    for v in MV: R=Rot.from_rotvec(m[v][1:4]).as_matrix(); print(v,'f%.0f'%m[v][0],'eye',-R.T@m[v][4:7],m[v][7:])
    for k in pn: print(k,X[k])
    for k in nm: print(k); print((cu.basis(NC[k],np.linspace(0,1,9))@q[k]))
    for k in c: print(k); print(cu.basis(14,np.linspace(0,1,17))@c[k])
    pickle.dump(dict(C=c,CAM={**d['CAM'],**m},Q=q,X=X,rb=rb),open('../refs/cutba.pkl','wb'))
