"""faired patches through the measured curves (wheel frame, mm, left half)"""
import json,numpy as np,triangle,scipy.sparse as sp,scipy.sparse.linalg as sl
import ba,fit
from scipy.spatial import cKDTree
D=json.load(open('fit.json')); X={k:np.array(v,float) for k,v in D['X'].items()}; CAM={k:np.array(v) for k,v in D['C'].items()}
from curves import CV
X['zA']=X['shA']=np.array([903.,545,490])
CV=dict(CV,bcr=('c',['bonP','bcF'],8))
def spl(n,m=400): V=np.array(D['V'][n]); return fit.basis(len(V),m)@V
def resamp(P,h=None,n=None):
    P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=n or max(2,int(round(s[-1]/h))+1); t=np.linspace(0,s[-1],n); return np.stack([np.interp(t,s,P[:,i]) for i in range(P.shape[1])],1)
def curve(n,h):
    """measured curve by name (its nodes become vertices), or a polyline"""
    if not isinstance(n,str): return resamp(np.asarray(n,float),h)
    P=spl(n,600); s=np.linspace(0,1,600); K=[k for k in CV[n][1] if k in X]; at=[0 if k==CV[n][1][0] else 599 if k==CV[n][1][-1] else int(np.linalg.norm(P-X[k],axis=1).argmin()) for k in K]; o=np.argsort(at); at=[at[i] for i in o]; E=np.array([X[K[i]]-P[a] for i,a in zip(o,at)]); Q=P.copy()
    for a,e in zip(at,E): Q+=e*np.clip(1-abs(s-s[a])*6,0,1)[:,None]**2
    out=[]
    for a,b in zip(at,at[1:]):
        if b>a: out.append(resamp(Q[a:b+1],h)[:-1])
    return np.vstack(out+[Q[at[-1]][None]])
class Patch:
    def __init__(s,name,proj,h): s.name,s.proj,s.h=name,proj,h; s.P=[]; s.w=[]; s.seg=[]; s.crease={}; s.fix=[]; s.soft=[]; s.softn=[]; s.sil=[]; s.holes=[]; s.sym=False; s.ids={}; s.mk=[]; s.names=[]; s.wfx=dict(dit1=12.,dit2=12.,dl1=8.,belt=8.,fin=4.,sU=4.,sL=4.)
    def pt(s,p,tol):
        if s.P:
            d=np.linalg.norm(np.array(s.P)-p,axis=1); i=d.argmin()
            if d[i]<tol: return int(i)
        s.P.append(np.array(p,float)); s.w.append(1.); return len(s.P)-1
    def add(s,n,w=1.,crease=None,rev=False,tol=None,h=None,name=None):
        """crease: None = border; number = stiffness across the line, 0 sharp .. 1 smooth, or (start,end)"""
        P=curve(n,h or s.h); P=P[::-1] if rev else P; tol=tol or s.h*.55; a=s.pt(P[0],tol); b=s.pt(P[-1],tol); ids=[a]
        s.names.append(n if isinstance(n,str) else name or 'x%d'%len(s.names))
        for p in P[1:-1]: s.P.append(p); s.w.append(w); ids.append(len(s.P)-1)
        ids.append(b)
        for k,(i,j) in enumerate(zip(ids,ids[1:])):
            if i==j: continue
            s.seg.append((i,j)); s.mk.append(len(s.names)+1)
            if crease is not None: c=crease if np.isscalar(crease) else np.interp(k/(len(ids)-2),np.linspace(0,1,len(crease)),crease); s.crease[tuple(sorted((i,j)))]=float(c)
        s.ids[n if isinstance(n,str) else name or 'x%d'%len(s.ids)]=ids; return ids
    def mesh(s,area=.55,q=28):
        P=np.array(s.P); uv=s.proj(P); d=dict(vertices=uv,segments=np.array(s.seg),segment_markers=np.array(s.mk)[:,None])
        if s.holes: d['holes']=np.array([s.proj(np.array([h]))[0] for h in s.holes])
        t=triangle.triangulate(d,f'pq{q}a{area*s.h**2:.1f}YYQ'); s.uv=t['vertices']; s.F=t['triangles']; s.sg={tuple(sorted(map(int,e))):s.names[int(m)-2] for e,m in zip(t['segments'],t['segment_markers'].ravel()) if m>1}; assert np.allclose(s.uv[:len(uv)],uv)
        used=np.unique(s.F); 
        if len(used)<len(s.uv): m=-np.ones(len(s.uv),int); m[used]=np.arange(len(used)); 
        # start: harmonic fill
        n=len(s.uv); s.nb=len(P); E=np.unique(np.sort(np.vstack([s.F[:,[0,1]],s.F[:,[1,2]],s.F[:,[2,0]]]),1),axis=0); W=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); L=sp.diags(np.asarray(W.sum(1)).ravel())-W
        fr=np.arange(len(P),n); V=np.zeros((n,3)); V[:len(P)]=P; V[fr]=sl.spsolve(L[fr][:,fr].tocsc(),-(L[fr][:,:len(P)]@P)).reshape(-1,3); s.V=V; return s
    def hinges(s):
        F=s.F; he={}
        for f,(a,b,c) in enumerate(F):
            for i,j,k in ((a,b,c),(b,c,a),(c,a,b)): he.setdefault((min(i,j),max(i,j)),[]).append(k)
        return he
    def solve(s,it=1,wc=1.,wd=.3,ws=.15,flatw=None,reg=1e-6,wf=8.,dens=None,quiet=False):
        """minimise thin plate energy + springs to the curves (wc), soft points (wd), outlines (ws)"""
        he=s.hinges(); K=np.array(list(he.keys())); FL=[he[tuple(k)] for k in K]; h=s.h
        for _ in range(it):
            V=s.V; rows=[];cols=[];vals=[]; rx=[]; r=0; vx=[]
            cot=lambda u,v:(u*v).sum(-1)/np.maximum(np.linalg.norm(np.cross(u,v),axis=-1),1e-9)
            I=[i for i,f in enumerate(FL) if len(f)==2]; a=K[I]; f2=np.array([FL[i] for i in I]); x0,x1=V[a[:,0]],V[a[:,1]]; x2,x3=V[f2[:,0]],V[f2[:,1]]
            cw=np.array([s.crease.get(tuple(k),1.) for k in a]); 
            def rowset(x0,x1,x2,x3):
                e0=x1-x0; e1=x2-x0; e2=x3-x0; e3=x2-x1; e4=x3-x1; c1=cot(e0,e1); c2=cot(e0,e2); c3=cot(-e0,e3); c4=cot(-e0,e4); A=(np.linalg.norm(np.cross(e0,e1),axis=1)+np.linalg.norm(np.cross(e0,e2),axis=1))/2
                return np.stack([c3+c4,c1+c2,-c1-c3,-c2-c4],1)*np.sqrt(3/A)[:,None]
            C=rowset(x0,x1,x2,x3)*np.sqrt(cw)[:,None]*h; idx=np.c_[a,f2]; m=len(C); R=np.repeat(np.arange(m),4)
            A=[sp.coo_matrix((C.ravel(),(R,idx.ravel())),(m,len(V)))]; Ax=[A[0]]; b=[np.zeros((m,3))]
            if s.sym:
                I=[i for i,f in enumerate(FL) if len(f)==1 and abs(V[K[i]][:,0]).max()<1e-3]
                if I:
                    a=K[I]; k=np.array([FL[i][0] for i in I]); M=V[k]*[-1,1,1]; C=rowset(V[a[:,0]],V[a[:,1]],V[k],M)*h; m=len(C); R=np.repeat(np.arange(m),3)
                    A.append(sp.coo_matrix((np.c_[C[:,0],C[:,1],C[:,2]+C[:,3]].ravel(),(R,np.c_[a,k].ravel())),(m,len(V)))); Ax.append(sp.coo_matrix((m,len(V)))); b.append(np.zeros((m,3)))
            H=sp.vstack(A).tocsr(); Hx=sp.vstack(Ax).tocsr(); Q=(H.T@H); Qx=(Hx.T@Hx); n=len(V)
            # full 3n system (soft normal constraints couple the components)
            BIG=sp.block_diag([Qx,Q,Q]).tolil() if 0 else sp.block_diag([Qx,Q,Q]).tocsr(); rhs=np.zeros(3*n)
            wv=np.zeros(n); T=V.copy(); wv[:s.nb]=np.array(s.w)*wc; T[:s.nb]=s.P; 
            for i in s.fix: wv[i]=1e4
            wv+=reg; diag=np.tile(wv,3); 
            if s.sym: c=np.where(abs(V[:,0])<1e-3)[0]; diag[c]+=1e6
            else: c=[]
            t=T.copy(); t[c,0]=0; rhs+=diag*t.T.ravel()
            BIG=BIG+sp.diags(diag); G=[];g=[]
            wt=getattr(s,'wt',0)
            if wt:   # along the surface the lines are held harder than across it
                nb=s.nb; N_=s.vnormals()
                E_=np.unique(np.sort(np.vstack([s.F[:,[0,1]],s.F[:,[1,2]],s.F[:,[2,0]]]),1),axis=0); Wn=sp.coo_matrix((np.ones(2*len(E_)),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(n,n)).tocsr()+sp.eye(n)
                for _k in range(4): N_=Wn@N_; N_/=np.maximum(np.linalg.norm(N_,axis=1),1e-9)[:,None]
                M3=(np.eye(3)[None]-N_[:nb,:,None]*N_[:nb,None,:])*(wt*(np.array(s.w)>0)*np.minimum(1,np.array(s.w)))[:,None,None]
                if s.sym: M3[np.abs(V[:nb,0])<1e-3]=0
                r_,c_=np.meshgrid(range(3),range(3),indexing='ij'); ix=np.arange(nb)[:,None,None]; BIG=BIG+sp.coo_matrix((M3.ravel(),((ix+r_[None]*n).ravel(),(ix+c_[None]*n).ravel())),(3*n,3*n)).tocsr(); T_=np.zeros((n,3)); T_[:nb]=np.einsum('nij,nj->ni',M3,np.array(s.P)); rhs+=T_.T.ravel()
            # soft points: signed distance along the normal
            vn=s.vnormals()
            BR=[]; Bg=[]
            def rowsof(I,L,N3,val,w):
                """constraint N3.(sum L_j V[I_j]) = val"""
                k=len(I); c=np.concatenate([I,I+n,I+2*n],1); v=np.concatenate([L*N3[:,[0]],L*N3[:,[1]],L*N3[:,[2]]],1)*np.sqrt(w)[:,None]; BR.append(sp.coo_matrix((v.ravel(),(np.repeat(np.arange(k),c.shape[1]),c.ravel())),(k,3*n))); Bg.append(val*np.sqrt(w))
            sets=[(nm,np.array(i)[:,None],np.ones((len(i),1))) for nm,i in s.ids.items() if nm in CV]
            if s.soft:
                tr=cKDTree(s.V[s.F].mean(1))
                for (P,w),nm in zip(s.soft,s.softn):
                    _,ii=tr.query(P,k=12); I=[];LL=[]
                    for p,cand in zip(P,ii):
                        best=None
                        for f in cand:
                            q,l=closest(p,s.V[s.F[f]]); dd=np.linalg.norm(p-q)
                            if best is None or dd<best[0]: best=(dd,f,l)
                        I.append(s.F[best[1]]); LL.append(best[2])
                    sets.append((nm,np.array(I),np.array(LL)))
            s.sets=sets; tot=[]
            for nm,I,L in sets:
                P=(s.V[I]*L[:,:,None]).sum(1)
                for ph_,Tq in TR.items():
                    for sg in ('','-'):
                        if sg+nm not in Tq: continue
                        q=np.array(Tq[sg+nm]); M=np.array([-1 if sg else 1,1,1.]); c=np.repeat(CAM[ph_][None],len(P),0); p=fit.cam(c,P*M); d,j=cKDTree(q).query(p); tg=q[np.minimum(j+3,len(q)-1)]-q[np.maximum(j-3,0)]; tg/=np.maximum(np.linalg.norm(tg,axis=1),1e-9)[:,None]; nn=np.stack([-tg[:,1],tg[:,0]],1); e=((p-q[j])*nn).sum(1); al=((p-q[j])*tg).sum(1)
                        J=np.stack([((fit.cam(c,P*M+dx)-p)*nn).sum(1) for dx in np.eye(3)*.5],1)/.5*M; sc=1/np.linalg.norm(J,axis=1); J*=sc[:,None]; ok=(np.abs(al)<1.5)&(np.abs(e)<8); w=wd*ok/(1+(e/1.2)**2); tot.append(np.abs(e[ok])); rowsof(I,L,J,(J*P).sum(1)-e*sc,w)
            if wf>0:
                T3=[(a,b,c) for nm,i in s.ids.items() if nm in CV for a,b,c in zip(i,i[1:],i[2:])]
                if T3: t=np.array(T3); l0=np.linalg.norm(V[t[:,1]]-V[t[:,0]],axis=1); l1=np.linalg.norm(V[t[:,2]]-V[t[:,1]],axis=1); ok=np.minimum(l0,l1)>2; t,l0,l1=t[ok],l0[ok],l1[ok]; m=len(t); ww=np.array([s.wfx.get(nm,1.) for nm,i in s.ids.items() if nm in CV for _ in zip(i,i[1:],i[2:])])[ok]; cc=np.stack([l1,-(l0+l1),l0],1)/((l0+l1)/2)[:,None]*np.sqrt(wf*ww)[:,None]; cf=sp.coo_matrix((cc.ravel(),(np.repeat(np.arange(m),3),t.ravel())),(m,n)).tocsr(); cf=cf.T@cf; BIG=BIG+sp.block_diag([cf]*3)
            err=[]
            for k,sg,q,nn,w in s.sil:
                M=np.array([sg,1,1.]); c=np.repeat(CAM[k][None],n,0); px=fit.cam(c,s.V*M); tt=np.stack([-nn[:,1],nn[:,0]],1); gap=np.linalg.norm(np.diff(q,axis=0),axis=1).mean()
                for p,a,tg in zip(q,nn,tt):
                    d=px-p; m=np.where(np.abs(d@tg)<max(gap,2.5))[0]
                    if len(m)==0: continue
                    v=m[(d[m]@a).argmax()]; e=d[v]@a; err.append(e)
                    if abs(e)>25: continue
                    J=np.array([(fit.cam(CAM[k][None],(s.V[v]*M+dx)[None])[0]-px[v])@a for dx in np.eye(3)*.5])/.5*M; sc=1/np.linalg.norm(J); G.append((np.array([v,v+n,v+2*n]),J*sc,np.sqrt(w*ws))); g.append((J@s.V[v]-e)*sc*np.sqrt(w*ws))
            if BR and wd>0: BB=sp.vstack(BR).tocsr(); BIG=BIG+BB.T@BB; rhs+=BB.T@np.concatenate(Bg)
            if G:
                R=np.concatenate([np.full(len(c),i) for i,(c,_,_) in enumerate(G)]); Cc=np.concatenate([c for c,_,_ in G]); Vv=np.concatenate([v*w for _,v,w in G]); GG=sp.coo_matrix((Vv,(R,Cc)),(len(G),3*n)).tocsr(); BIG=BIG+GG.T@GG; rhs+=GG.T@np.array(g)
            s.V=sl.spsolve(BIG.tocsc(),rhs).reshape(3,n).T; s.err=np.array(err)
            if s.sym: s.V[c_:=np.where(abs(V[:,0])<1e-3)[0],0]=0
        if quiet: return s
        d=np.linalg.norm(s.V[:s.nb]-np.array(s.P),axis=1)[np.array(s.w)>0]
        print(s.name,'verts',n,'tris',len(s.F),'curve residual med %.2f p95 %.2f max %.2f mm'%(np.median(d),np.percentile(d,95),d.max()),'| outline px med %.2f p90 %.2f'%(np.median(abs(s.err)),np.percentile(abs(s.err),90)) if len(s.err) else ''); return s
    def vnormals(s):
        n=np.cross(s.V[s.F[:,1]]-s.V[s.F[:,0]],s.V[s.F[:,2]]-s.V[s.F[:,0]]); N=np.zeros_like(s.V); [np.add.at(N,s.F[:,i],n) for i in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def closest(p,t):
    a,b,c=t; ab,ac,ap=b-a,c-a,p-a; d1,d2,d3,d4,d5=ab@ab,ab@ac,ac@ac,ap@ab,ap@ac; den=d1*d3-d2*d2+1e-12; v=(d3*d4-d2*d5)/den; w=(d1*d5-d2*d4)/den; l=np.array([1-v-w,v,w])
    if (l>=0).all(): return l@t,l
    best=None
    for i,j in ((0,1),(1,2),(2,0)):
        e=t[j]-t[i]; u=np.clip((p-t[i])@e/(e@e),0,1); q=t[i]+u*e; dd=((p-q)**2).sum()
        if best is None or dd<best[0]: l=np.zeros(3); l[i]=1-u; l[j]=u; best=(dd,q,l)
    return best[1],best[2]
SIL=json.load(open('sil.json'))
def outline(key,sg=1,n=None,trim=(0,None),out=None,step=6,w=1.):
    """traced outline -> samples + outward normals; out = a point direction (image) that is outside"""
    k=key.split(':')[0]; q=resamp(np.array(SIL[key]),step); i0,i1=trim; q=q[i0:i1]; t=np.gradient(q,axis=0)
    from scipy.ndimage import uniform_filter1d as uf
    q=uf(q,3,axis=0,mode='nearest'); t=uf(t,5,axis=0,mode='nearest'); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.stack([-t[:,1],t[:,0]],1); nn*=np.sign(nn@np.array(out,float))[:,None]; return (k,sg,q,nn,w)

TR=json.load(open('traces.json'))
def check(s,show=8):
    """how far the solved surface lines are from the lines traced in the photos (px)"""
    L={n:s.V[i] for n,i in s.ids.items() if n in CV}; tr=cKDTree(s.V)
    for (P,w),n in zip(s.soft,s.softn):
        vn=s.vnormals(); _,i=tr.query(P); L[n]=P-((P-s.V[i])*vn[i]).sum(1)[:,None]*vn[i]
    R=[]
    for n,P in L.items():
        if len(P)<3: continue
        for ph_,T in TR.items():
            for sg in ('','-'):
                if sg+n in T:
                    q=np.array(T[sg+n]); p=fit.cam(np.repeat(CAM[ph_][None],len(P),0),P*[-1 if sg else 1,1,1]); p=resamp(p,1.5); d,_=cKDTree(q).query(p); o=np.sign(((p-q[cKDTree(q).query(p)[1]])).sum(1)); R.append((ph_,sg+n,np.median(d),np.percentile(d,90)))
    m=np.array([r[2] for r in R]); print('   lines vs photos px: med %.2f p90 %.2f |'%(np.median(m),np.percentile(m,90)),' '.join('%s:%s %.1f/%.1f'%r for r in sorted(R,key=lambda r:-r[2])[:show])); return R

def weld(name,ps):
    """one mesh from several patches that share curves (same sampling)"""
    J=Patch(name,None,ps[0].h); P=np.vstack([p.V for p in ps]); off=np.cumsum([0]+[len(p.V) for p in ps]); isb=np.concatenate([np.arange(len(p.V))<p.nb for p in ps]); tr=cKDTree(P); rep=np.arange(len(P))
    for i,j in sorted(tr.query_pairs(.05)): 
        if isb[i] and isb[j]: rep[j]=rep[i]
    u=np.unique(rep); order=np.r_[u[isb[u]],u[~isb[u]]]; new=-np.ones(len(P),int); new[order]=np.arange(len(order)); mp=new[rep]
    J.V=P[order]; J.nb=int(isb[u].sum()); J.P=list(J.V[:J.nb].copy()); w=np.concatenate([np.r_[p.w,np.zeros(len(p.V)-p.nb)] for p in ps]); J.w=list(w[order][:J.nb]); J.F=np.vstack([mp[p.F+o] for p,o in zip(ps,off)]); J.part=np.concatenate([np.full(len(p.F),i) for i,p in enumerate(ps)])
    for p,o in zip(ps,off):
        for (a,b),c in p.crease.items(): k=tuple(sorted((int(mp[a+o]),int(mp[b+o])))); J.crease[k]=min(c,J.crease.get(k,9))
        J.sg=getattr(J,'sg',{}); J.sg.update({tuple(sorted((int(mp[a+o]),int(mp[b+o])))):nm for (a,b),nm in p.sg.items()})
        for n,i in p.ids.items(): J.ids[n]=[int(mp[q+o]) for q in i]

        J.soft+=p.soft; J.softn+=p.softn; J.sil+=p.sil; J.sym|=p.sym
    return J
def setcrease(J,name,c):
    i=J.ids[name]
    for k,(a,b) in enumerate(zip(i,i[1:])): J.crease[tuple(sorted((a,b)))]=float(c if np.isscalar(c) else np.interp(k/max(len(i)-2,1),np.linspace(0,1,len(c)),c))
