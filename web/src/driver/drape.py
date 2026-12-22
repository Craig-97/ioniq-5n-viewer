"""Sews the suit onto the body and sits down in it (cloth.c: position-based cloth; body and seat as solids). Then the wheel turns from one lock to the other and the cloth is kept at every step.
Out: k/drape_<name>.npz: P cloth, B body at each kept angle.   env: NAME, KEYS (degrees), SIT, REST, STEP, HOLD (frames), SUB, and cloth numbers"""
from figure import *
import ctypes,time,subprocess; from scipy.spatial import cKDTree
E=lambda k,d:type(d)(os.environ.get(k,d))
def paths(g,keys,sit,rest,step,hold):
    """list of (R, P, seat offset factor, key index or None) for each frame"""
    B=g.B; R1,P1,_=g.at(np.radians(keys[0])); par=[B.ix[B.par[b]] if B.par[b] else -1 for b in B.B]; loc=[Ro.from_matrix(R1[i] if p<0 else R1[p].T@R1[i]).as_rotvec() for i,p in enumerate(par)]; root0=B.h['root']; root1=np.array(g.P0['root']); O=[]; ss=lambda t:t*t*(3-2*t)
    for f in range(sit+1):
        t=ss(f/sit); G={}; R=[None]*len(par)
        for i,p in enumerate(par): L=Ro.from_rotvec(loc[i]*t).as_matrix(); R[i]=L if p<0 else R[p]@L; G[B.B[i]]=R[i]
        O.append((*B.pose(G,root0*(1-t)+root1*t),ss(min(1,max(0,(f-sit*.35)/(sit*.65)))),None))
    O+=[(R1,P1,1.,None)]*(rest-1)+[(R1,P1,1.,0)]
    for k in range(1,len(keys)):
        a0,a1=keys[k-1],keys[k]
        for f in range(1,step+1): a=a0+(a1-a0)*(f/step); O.append((*g.at(np.radians(a))[:2],1.,None))
        O+=[(O[-1][0],O[-1][1],1.,None)]*(hold-1)+[(O[-1][0],O[-1][1],1.,k)]
    return O
def solid(B):
    """the body as points with normals about 7 mm apart, without face, hands and toes: (vertex picks, weights)"""
    own=np.array([x.split('.')[0] for x in B.B])[B.W.argmax(1)]; bad=np.array([o.startswith(('head','finger','metacarpal','toe','jaw','oris','orbi','levator','temporalis','special','tongue','risorius','oculi','eye')) for o in own]); q=B.Q[~bad[B.Q].any(1)]; I=[];W=[]
    for a in (0,.25,.5,.75):
        for b in (0,.25,.5,.75): I.append(q); W.append(np.tile([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b],(len(q),1)))
    return np.concatenate(I),np.concatenate(W)
def seat(V1,F1):
    """points and normals of the seat's skin near the body, pressed in where the body rests on it"""
    from look import vn; import trimesh; z=np.load(K+'/seat.npz'); V=z['V']+[0,0,SEATZ]; T=trimesh.Trimesh(V,z['F'],process=False); N1=vn(V1,F1); KT=cKDTree(V1); p,f=trimesh.sample.sample_surface(T,260000,seed=2); n=T.face_normals[f]; d,j=KT.query(p); k=(d<.12); p,n=p[k],n[k]; d,j=KT.query(p,k=4)
    # only skin that looks at the body
    s=((V1[j].mean(1)-p)*n).sum(1)>-.004; p,n=p[s],n[s]; sel=np.unique(np.round(p/.007).astype(int),axis=0,return_index=True)[1]; p,n=p[sel],n[sel]; T2=cKDTree(p); _,m=T2.query(p,k=10); n=nz(n[m].mean(1)); p=p[m].mean(1)*.5+p*.5; p0=p.copy()
    for _ in range(10): d,j=KT.query(p,k=4); s=((p[:,None]-V1[j])*N1[j]).sum(-1).min(1); m=(s<.0085)&(d[:,0]<.10); p=p+N1[j].mean(1)*np.where(m,np.clip(.0085-s,0,.02),0)[:,None]
    print('seat points',len(p),'pressed mm',np.round(np.linalg.norm(p-p0,axis=1).max()*1000,1)); return p,n
def pins(B,V,Wt):
    h=B.h; w=np.zeros(len(V))
    for S in 'LR':
        a,b=h['lowerarm01.'+S],h['wrist.'+S]; d=nz(b-a); t=(V-b)@d; k=Wt[:,[B.ix['lowerarm02.'+S],B.ix['wrist.'+S]]].sum(1)>.5; w=np.where(k,np.maximum(w,np.clip((t+.034)/.012,0,1)),w)
        a,b=h['lowerleg01.'+S],h['foot.'+S]; d=nz(b-a); t=(V-b)@d; k=Wt[:,[B.ix['lowerleg02.'+S],B.ix['foot.'+S]]].sum(1)>.5; w=np.where(k,np.maximum(w,np.clip((t+.040)/.006,0,1)),w)
    p,d,r=__import__('pattern').cuts(B)[-1]; t=(V-p)@d; k=Wt[:,[B.ix[x] for x in ('neck01','neck02','neck03','spine01')]].sum(1)>.55; return np.where(k,np.maximum(w,np.clip((t+.030)/.012,0,1)),w)
def cloth(level):
    """the pattern, each level with edges half as long"""
    z=np.load(K+'/pattern.npz'); V,Q,Wt=z['V'],z['Q'],z['W']
    for _ in range(level): V,Q,Wt=subdiv(V,Q,Wt)
    e=np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1); return V,Q,Wt,np.unique(e[e[:,0]!=e[:,1]],axis=0)
def lib():
    so=K+'/cloth.so'; c=HERE+'/cloth.c'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c): subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',so,c,'-lm'])
    return ctypes.CDLL(so)
def run():
    name=E('NAME','t'); keys=[float(x) for x in E('KEYS','0').split(',')]; sit,rest,step,hold=E('SIT',90),E('REST',60),E('STEP',20),E('HOLD',14); t0=time.time(); g=Figure(); B=g.B; V,Q,Wt,Ed=cloth(E('LEVEL',0)); fr_=paths(g,keys,sit,rest,step,hold) if not E('UP','') else [(*g.at(np.radians(a))[:2],1.,(i if f==hold-1 else None)) for i,a in enumerate(keys) for f in range(hold)]; n=len(fr_); sit,rest=(0,1) if E('UP','') else (sit,rest); L=lib(); nv=len(V)
    from look import vn; bi,bw=solid(B); pts=lambda b:((b[bi]*bw[...,None]).sum(1),nz((vn(b,B.F)[bi]*bw[...,None]).sum(1)))
    b_end=B.skin(*fr_[sit+rest-1][:2]); sp,sn=seat(b_end,B.F) if E('SEAT',1) else (np.zeros((1,3))+9,np.zeros((1,3))); off=np.array([0,-.18,-.45])
    # springs. Lengthwise and crosswise threads are stiff, the diagonal gives. SL: extra length along the limbs
    G=rests(B,V,Wt,Ed); l0r=np.linalg.norm(V[Ed[:,0]]-V[Ed[:,1]],axis=1)*G; dg=np.concatenate([Q[:,[0,2]],Q[:,[1,3]]]); e=np.concatenate([Ed,dg]).astype(np.int32); l0=np.r_[np.linalg.norm(V[Ed[:,0]]-V[Ed[:,1]],axis=1)*G,np.linalg.norm(V[dg[:,0]]-V[dg[:,1]],axis=1)*rests(B,V,Wt,dg)]; ce=np.r_[np.full(len(Ed),E('CE',2e-8)),np.full(len(dg),E('CS',4e-7))]; rng=np.random.default_rng(0); o=rng.permutation(len(e)); e,l0,ce=e[o].copy(),l0[o].copy(),ce[o].copy()
    nb=[[] for _ in range(nv)]; [ (nb[a].append(b),nb[b].append(a)) for a,b in Ed ]; tr=[]
    for v,N in enumerate(nb):                                                   # opposite neighbours on a grid line
        N=np.array(N); d=nz(V[N]-V[v]); c=d@d.T; used=set()
        for i in np.argsort(c.min(1)):
            j=int(c[i].argmin()); 
            if c[i,j]<-.55 and i not in used and j not in used: tr.append((v,N[i],N[j])); used|={i,j}
    tr=np.array(tr); mp={}; [mp.setdefault((v,a),b) for v,a,b in tr]; [mp.setdefault((v,b),a) for v,a,b in tr]; tr2=[]                 # the same two steps away: this gives the cloth its thickness
    for v,a,b in tr:
        a2,b2=mp.get((a,v)),mp.get((b,v))
        if a2 is not None and b2 is not None: tr2.append((v,a2,b2))
    tr2=np.array(tr2)
    # long threads that only pull: they carry a tug quickly along the cloth
    def far_(v,a,k):
        L_=[v,a]
        while len(L_)<=k:
            c=mp.get((L_[-1],L_[-2])); 
            if c is None: return None
            L_.append(c)
        return L_
    le={tuple(sorted((a,b))):l for (a,b),l in zip(Ed.tolist(),l0r)}; tet,tl=[],[]
    for k in ((3,7) if E('LEVEL',0)==0 else (4,9,18)):
        for (v,a) in mp:
            if v>a and k>4: continue
            L_=far_(v,a,k)
            if L_ is None or L_[0]>L_[-1]: continue
            tet.append((L_[0],L_[-1])); tl.append(sum(le[tuple(sorted(q))] for q in zip(L_[:-1],L_[1:]))*1.004)
    e=np.concatenate([e,np.array(tet,np.int32)]); l0=np.r_[l0,tl]; ce=np.r_[ce,np.full(len(tet),-E('CT',2e-8))]; o=rng.permutation(len(e)); e,l0,ce=e[o].copy(),l0[o].copy(),ce[o].copy()
    T=np.concatenate([tr,tr2]).astype(np.int32); b0=np.linalg.norm(V[T[:,0]]-.5*(V[T[:,1]]+V[T[:,2]]),axis=1); cb=np.r_[np.full(len(tr),E('CB',4e-5)),np.full(len(tr2),E('CB2',4e-5))]; o=rng.permutation(len(T)); T,b0,cb=T[o].copy(),b0[o].copy(),cb[o].copy()
    pw=pins(B,V,Wt); pi=np.where(pw>0)[0].astype(np.int32); im=np.where(pw>=.999,0.,1.); pwv=1-(1-pw[pi])**.25; sd=E('SD',.012 if not E('LEVEL',0) else .0068); far=lambda P:cKDTree(P).query_pairs(sd*1.5,output_type='ndarray')
    b=B.skin(*fr_[0][:2]); p1,n1=pts(b); r0=pts(B.V)[0]; x=V.copy(); x+=0; v=np.zeros_like(x); s1=sp+off*(1-fr_[0][2]); t1=B.skin(*fr_[0][:2],V,Wt)[pi]; KK=6; D=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_double)); I=lambda a:a.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); d=ctypes.c_double; out=[]; bod=[]; ts=time.time(); same=None
    print('points',nv,'springs',len(e),'bends',len(T),'body',len(bi),'frames',n,round(time.time()-t0),'s',flush=True); K0=E('REACH',.10)
    if E('UP',''): u=np.load(K+'/drape_'+E('UP','')+'.npz')
    if E('LOAD',''): q=np.load(K+'/state_'+E('LOAD','')+'.npz'); x=q['x'].copy(); v=q['v'].copy()
    for f in range(E('FROM',0),n):
        Rf,Pf,k,key=fr_[f]
        if E('UP','') and f%hold==0: x=u['P'][f//hold]; q=u['Q']; x,q,_=subdiv(x,q); x=x.copy(); v[:]=0; b=B.skin(Rf,Pf); p1,n1=pts(b); s1=sp+off*(1-k); t1=B.skin(Rf,Pf,V,Wt)[pi]; same=None
        p0,n0,s0,t0_=p1,n1,s1,t1; b=B.skin(Rf,Pf); p1,n1=pts(b); s1=sp+off*(1-k); t1=B.skin(Rf,Pf,V,Wt)[pi]
        KT=cKDTree(p1); dd,j=KT.query(x,k=24,workers=2); near=np.linalg.norm(r0[j]-V[:,None],axis=-1)<K0; A=np.full((nv,KK),-1,np.int32); S=A.copy(); 
        for M_,tgt,lim in ((near&(dd<.09),A,KK),(~near&(dd<.03),S,KK)): c=np.cumsum(M_,1); r,q=np.where(M_&(c<=lim)); tgt[r,c[r,q]-1]=j[r,q]
        lost=A[:,0]<0
        if lost.any(): dl,jl=cKDTree(r0).query(V[lost],k=KK); A[lost]=jl
        ds,ik=cKDTree(s1).query(x,k=5,workers=2); ik=np.where(ds<.03,ik,-1).astype(np.int32)
        if f%2==0 or f==0 or same is None: same=far(x); rd_=np.linalg.norm(V[same[:,0]]-V[same[:,1]],axis=1); same=same[rd_>sd*1.6].astype(np.int32).copy()
        damp=E('DAMP',2.) if f<sit else E('DAMP2',5.)
        L.frame(nv,D(x),D(v),D(im),len(e),I(e),D(l0),D(ce),len(T),I(T),D(b0),D(cb),KK,I(A),I(S),D(p0),D(p1),D(n0),D(n1),5,I(ik),D(s0),D(s1),D(sn),D(sn),len(pi),I(pi),D(pwv),D(t0_),D(t1),len(same),I(same),d(sd),d(E('DT',.04)),E('SUB',30),d(E('GRAV',8.)),d(damp),d(.0035),d(.003),d(E('MUB',.35)),d(E('MUS',.6)),d(.011**2),d(.011**2))
        if f%30==0 or key is not None:
            q=((x[:,None]-p1[A])*n1[A]).sum(-1).min(1); el=np.linalg.norm(x[e[:,0]]-x[e[:,1]],axis=1)/l0; el=el[ce>0]; print(f,round(time.time()-ts,1),'s self',len(same),'deep mm',np.round(np.quantile(q,[0,.01])*1000,1),'stretch',np.round(np.quantile(el,[.01,.5,.99,.999]),3),flush=True)
        if key is not None: out.append(x.copy()); bod.append(b); np.savez(K+f'/drape_{name}.npz',P=np.array(out),B=np.array(bod),keys=keys[:len(out)],Q=Q); 
        if E('DUMP',0) and f%E('DUMP',0)==0: np.save(K+f'/dump_{f}.npy',np.array([x,Q,b],dtype=object),allow_pickle=True)
        if key==0: np.savez(K+f'/state_{name}.npz',x=x,v=v)
def rests(B,V,Wt,e):
    """how much longer or shorter than the smooth pattern the cloth is cut along each thread"""
    m=(V[e[:,0]]+V[e[:,1]])/2; d=nz(V[e[:,1]]-V[e[:,0]]); w=(Wt[e[:,0]]+Wt[e[:,1]])/2; h=B.h; g=lambda *n:w[:,[i for i,b in enumerate(B.B) if b.split('.')[0] in n]].sum(1); s=np.ones(len(e))
    for S in 'LR':
        ax=nz(h['wrist.'+S]-h['lowerarm01.'+S]); k=g('lowerarm01','lowerarm02')*((m[:,0]>0)==(S=='L')); s*=1+E('SLL',.10)*k*np.abs(d@ax)**2; ax=nz(h['lowerarm01.'+S]-h['upperarm01.'+S]); k=g('upperarm01','upperarm02')*((m[:,0]>0)==(S=='L')); s*=1+E('SLU',.08)*k*np.abs(d@ax)**2
    s*=1+E('TOR',.05)*g('spine02','spine03','spine04','spine05')*np.abs(d[:,1])**2+E('LEG',.05)*g('upperleg01','upperleg02','lowerleg01','lowerleg02')*np.abs(d[:,1])**2
    y=h['spine04'][1]; s*=1-E('WAIST',.10)*np.exp(-((m[:,1]-y)/.014)**2)*g('spine02','spine03','spine04','spine05')*(1-np.abs(d[:,1])**2); return s
if __name__=='__main__': run()
