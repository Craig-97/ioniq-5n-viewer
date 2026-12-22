"""Fit symmetric 3D B-spline seam curves (seat frame, mm) to the snapped traces in all views, refining cameras."""
import numpy as np, pickle, sys
from scipy.interpolate import BSpline
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import cKDTree
import ba, ba2
x=np.load('../refs/ba2.npy'); P,cam,xL,xR,xc,pose,k28=ba2.unpack(x)
CAM={}
for v,ph in (('B56','B56'),('S12','S12'),('G','G'),('K28','K28')): pass
def sc(v,s):
    f,rv,t=cam[v]; y,z,pi_,ya,ro=pose[(v,s)]; xx={'L':xL,'R':xR}[s]
    if v=='U57': xx={'L':-xR,'R':-xL}[s]
    R0=ba2.seatR(pi_,ya,ro); Rc=Rot.from_rotvec(rv); return np.r_[f,(Rc*R0).as_rotvec(),Rc.apply([xx,y*1000,z*1000])+t,0,0,0]
for v in ('S12','G','K28'): f,rv,t=cam[v]; CAM[v]=np.r_[f,rv,t,0,0,0]
CAM['B56']=sc('B56','L'); CAM['U57R']=sc('U57','R'); CAM['U57L']=sc('U57','L'); CAM['K54L']=sc('K54','L')
Hh=dict(K28=1267,B56=1267,S12=1267,G=1425,U57R=1268,U57L=1268,K54L=1267)
OB={'K28':ba2.O['K28R'],'B56':ba2.O['B56L'],'S12':ba2.O['S12'],'G':ba2.O['G'],'U57R':ba2.O['U57R'],'U57L':ba2.O['U57L'],'K54L':ba2.O['K54L']}
def project(c,X,h,jac=False):
    R=Rot.from_rotvec(c[1:4]).as_matrix(); q=X@R.T+c[4:7]; f=c[0]; a=q[:,0]/q[:,2]; b=q[:,1]/q[:,2]; r2=(a*a+b*b)*(f/950)**2; g_=1+c[7]*r2; u=np.stack([f*a*g_+950+c[8],f*b*g_+h/2+c[9]],1)
    if not jac: return u
    J=np.zeros((len(X),2,3)); J[:,0,0]=f/q[:,2]; J[:,0,2]=-f*q[:,0]/q[:,2]**2; J[:,1,1]=f/q[:,2]; J[:,1,2]=-f*q[:,1]/q[:,2]**2
    return u,(J@R)*(1+3*c[7]*r2*.67)[:,None,None]
# curve specs: n ctrl, type: 'c' starts on centre line (x=0, smooth), 'l' loop half (both ends on centre), 'o' open; init view + plane y
SPEC=dict(cr=(16,'c'),ds=(16,'c'),hp=(9,'c'),bg=(15,'c'),tr=(14,'l'),rt=(14,'l'),ins=(9,'o'),ch=(8,'o'),sh=(5,'o'),kp=(9,'o'),sw=(6,'o'),dbx=(4,'o'),be=(8,'c'))
INIT=dict( # rough mm half-curves (x,y,z), z rel. to plate bottom
 cr=[(0,10,390),(40,8,385),(85,5,340),(100,0,250),(110,-15,150),(160,-15,80),(225,-15,20),(230,-40,-60),(210,-70,-140),(220,-90,-240),(240,-100,-340),(240,-80,-450),(215,-30,-560)],
 ds=[(0,40,395),(50,38,385),(95,35,335),(110,30,250),(125,25,150),(170,25,80),(240,20,20),(255,0,-60),(245,-20,-140),(255,-35,-240),(270,-40,-340),(265,-30,-450),(240,0,-560)],
 hp=[(0,-5,370),(35,-8,365),(60,-12,320),(72,-18,230),(76,-20,140),(70,-19,48)],
 bg=[(0,75,350),(40,75,348),(70,72,290),(90,70,200),(130,68,110),(200,65,40),(235,60,0),(235,60,-100),(225,60,-200),(240,60,-300),(250,60,-400)],
 tr=[(0,-5,45),(60,-12,45),(120,-30,40),(165,-48,18),(184,-58,-10),(178,-55,-25),(120,-35,-25),(60,-15,-23),(0,-5,-22)],
 rt=[(0,60,65),(80,58,65),(140,50,55),(175,30,20),(182,20,-10),(170,25,-22),(100,45,-22),(50,60,-22),(0,62,-22)],
 ins=[(175,-53,-24),(178,-58,-60),(165,-55,-130),(155,-50,-220),(160,-50,-320),(165,-40,-430),(150,0,-560)],
 ch=[(107,-25,-23),(104,-25,-100),(98,-20,-220),(98,-15,-350),(100,-5,-480),(90,20,-590)],
 sh=[(102,-26,48),(104,-30,80),(112,-25,110),(122,-19,134)],
 kp=[(235,60,-140),(200,68,-145),(165,75,-190),(160,78,-230),(175,75,-290),(185,72,-370),(188,65,-470),(180,60,-560)],
 sw=[(80,70,-30),(95,72,-80),(120,75,-150),(150,78,-220),(180,76,-290)],
 dbx=[(170,-8,82),(165,20,75),(160,45,65)],
 be=[(0,60,-545),(60,60,-543),(120,60,-545),(170,58,-560),(200,55,-565)])
def basis(n,t):
    k=np.r_[[0]*3,np.linspace(0,1,n-2),[1]*3]; return BSpline.design_matrix(np.clip(t,0,1-1e-9),k,3).toarray()
D=400
def reparam(pts,n):
    p=np.array(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,1,200); q=np.stack([np.interp(t*s[-1],s,p[:,i]) for i in range(3)],1); B=basis(n,t); return np.linalg.lstsq(np.r_[B,1e-2*np.diff(np.eye(n),2,axis=0)],np.r_[q,np.zeros((n-2,3))],rcond=None)[0]
MIR=np.array([-1,1,1.])
CROP={'K28','S12','G','K54L'}; FREE=30
def PRI(v):
    # prior precision in units of (CS)^-2 : focal, rot, trans, k1, principal point
    sf=(60 if v in('K54L','U57R','U57L') else 120)/20; pp=(60 if v in CROP else 6)/10
    return np.r_[1/sf**2,[1e-6]*3,[1e-6]*3,1/(1.5)**2,1/pp**2,1/pp**2]*2
def run(it=40,camfree=True,T=None,verbose=True,C=None,CAM=CAM,lam=.012):
    CAM={k:v.copy() for k,v in CAM.items()}; C=C or {k:reparam([(a,b+(.24*c if c<0 else -.1*c),c*(1 if c<0 else .77)) for a,b,c in INIT[k]],SPEC[k][0]) for k in SPEC}
    names=list(SPEC); off={};o=0
    for k in names: off[k]=o; o+=3*SPEC[k][0]
    vs=list(CAM); coff={v:o+10*i for i,v in enumerate(vs)}; N=o+10*len(vs)
    CS=np.array([20,.01,.01,.01,10,10,10.,.02,10,10]); CAM0={k:v.copy() for k,v in CAM.items()}
    Td={}
    for v,c,s,p in T: Td.setdefault((v,c),[]).append((s,p))
    Bd={k:basis(SPEC[k][0],np.linspace(0,1,D)) for k in names}
    for itn in range(it):
        A=np.zeros((N,N)); g=np.zeros(N); stat={}
        def acc(rows,r,w): # rows: list of (idx,mat)
            idx=np.concatenate([i for i,_ in rows]); J=np.concatenate([m for _,m in rows],1); Jw=J*w[:,None]; A[np.ix_(idx,idx)]+=J.T@Jw; g[idx]+=Jw.T@r
        def camJ(v,X,n):
            c=CAM[v]; u0=project(c,X,Hh[v]); M=np.zeros((len(X),10))
            for j in range(10): e=c.copy(); d=CS[j]*1e-3; e[j]+=d; M[:,j]=(((project(e,X,Hh[v])-u0)/d)*n).sum(1)*CS[j]
            return M
        for (v,c),ps in Td.items():
            if c not in SPEC: continue
            X=Bd[c]@C[c]; sets=[]
            for s,p in ps:
                Xs=np.concatenate([X,X*MIR]) if s==0 else (X if s>0 else X*MIR); sg=np.r_[np.ones(D),-np.ones(D)] if s==0 else np.full(D,float(s)); ix=np.r_[np.arange(D),np.arange(D)] if s==0 else np.arange(D)
                u,JX=project(CAM[v],Xs,Hh[v],True); d,k=cKDTree(u).query(p); 
                tan=np.gradient(u[:D],axis=0) if s!=0 else np.concatenate([np.gradient(u[:D],axis=0),np.gradient(u[D:],axis=0)]); tn=tan[k]; tn/=np.linalg.norm(tn,axis=1)[:,None]+1e-12; n=np.stack([-tn[:,1],tn[:,0]],1)
                e=u[k]-p; end=(ix[k]==0)|(ix[k]==D-1)
                r=(e*n).sum(1); 
                # points beyond the curve's end: also penalise along-tangent distance weakly
                sig=max(1.2,30*(0.9**itn)); w=1/(1+(r/sig/2)**2)**2
                H=(JX[k]*n[:,:,None]).sum(1)*np.stack([sg[k],np.ones(len(k)),np.ones(len(k))],1); B=Bd[c][ix[k]]
                Jc=(B[:,:,None]*H[:,None,:]).reshape(len(k),-1); idx=off[c]+np.arange(3*SPEC[c][0]); rows=[(idx,Jc)]
                if camfree and itn>FREE: rows.append((coff[v]+np.arange(10),camJ(v,Xs[k],n)))
                acc(rows,r,w); stat.setdefault((c,v),[]).append(np.abs(r))
                if end.any():
                    t_=tn[end]; rt=(e[end]*t_).sum(1); H=(JX[k][end]*t_[:,:,None]).sum(1)*np.stack([sg[k][end],np.ones(end.sum()),np.ones(end.sum())],1); B=Bd[c][ix[k][end]]
                    acc([(idx,(B[:,:,None]*H[:,None,:]).reshape(end.sum(),-1))],rt,np.full(end.sum(),.1/(1+(rt/10)**2)))
        # regularisation
        for c in names:
            n=SPEC[c][0]; D2=np.diff(np.eye(n),2,axis=0); D3=np.diff(np.eye(n),3,axis=0) if n>3 else D2
            for ax in range(3):
                idx=off[c]+3*np.arange(n)+ax
                for M,l in ((D2,lam*(1.5 if ax==1 else 1)),(D3,2.5*lam)): A[np.ix_(idx,idx)]+=M.T@M*l; g[idx]+=l*M.T@(M@C[c][:,ax])
            big=1e3
            def pin(i,ax,val,j=None):
                a=off[c]+3*i+ax
                if j is None: A[a,a]+=big; g[a]+=big*(C[c][i,ax]-val)
                else:
                    b=off[c]+3*j+ax; r=C[c][i,ax]-C[c][j,ax]; A[a,a]+=big; A[b,b]+=big; A[a,b]-=big; A[b,a]-=big; g[a]+=big*r; g[b]-=big*r
            if SPEC[c][1] in 'cl': pin(0,0,0); pin(1,1,0,0); pin(1,2,0,0)
            if SPEC[c][1]=='l': pin(n-1,0,0); pin(n-2,1,0,n-1); pin(n-2,2,0,n-1)
        for v in vs:
            i=coff[v]+np.arange(10); 
            if camfree and itn>FREE:
                pr=PRI(v); A[i,i]+=pr; g[i]+=pr*(CAM[v]-CAM0[v])/CS
            else: A[i,i]+=1e6
            if camfree and itn>FREE:
                ob=OB[v]; X=ba.pts(P,ob); uv=np.array([o_[:2] for o_ in ob.values()]); w0=np.array([ba2.W.get(k,1) for k,_ in ob])
                for ax in (0,1):
                    n=np.zeros((len(X),2)); n[:,ax]=1; r=project(CAM[v],X,Hh[v])[:,ax]-uv[:,ax]; acc([(i,camJ(v,X,n))],r,w0**2*3/(1+(r/3)**2)**2)
        A[np.arange(o),np.arange(o)]+=1e-6
        dx=-np.linalg.solve(A,g); st=min(1,60/np.abs(dx[:o]).max())
        for c in names: C[c]=C[c]+st*dx[off[c]:off[c]+3*SPEC[c][0]].reshape(-1,3)
        for v in vs: CAM[v]=CAM[v]+st*dx[coff[v]:coff[v]+10]*CS
    if verbose:
        for c in names: print(c,' '.join(f"{v}:{np.median(np.concatenate(r)):.2f}/{np.percentile(np.concatenate(r),90):.1f}" for (cc,v),r in stat.items() if cc==c))
        for v in vs: print(v,'f %.0f->%.0f'%(CAM0[v][0],CAM[v][0]),'k1 %.3f pp %.1f %.1f'%tuple(CAM[v][7:]))
    return C,CAM
if __name__=='__main__':
    T=pickle.load(open('../refs/traces.pkl','rb')); C,CAM2=run(90,True,T)
    pickle.dump((C,CAM2,P),open('../refs/curves.pkl','wb'))
    for c in C:
        X=basis(SPEC[c][0],np.linspace(0,1,9))@C[c]; print(c,' '.join('(%.0f,%.0f,%.0f)'%tuple(a) for a in X))
