"""the faired skin cut into panels: shut lines with rounded rims, creases with a small radius"""
import pickle,numpy as np; from kit import *; from view import corner
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
CUT={'dfg','dmg1','dmgs','dmg2','dmg3','drg1','drgs','drg2','drg3','bon1','bon2','bon3','flF','flR','rf1','rf2','pilj','cr1','cr2','cr3','@h1','@h2','@cd','@vent','@joint','@slot'}
def regions(S,cut=CUT,skip=()):
    F=S['F']; e={}
    for f,t in enumerate(F):
        for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): e.setdefault((min(a,b),max(a,b)),[]).append(f)
    r=[];c=[]
    for k,l in e.items():
        if len(l)==2 and not (S['sg'].get(k) in cut and S['sg'].get(k) not in skip): r.append(l[0]); c.append(l[1])
    n,lab=connected_components(coo_matrix((np.ones(len(r)),(r,c)),shape=(len(F),)*2),directed=False); return lab
def loops_of(F):
    """boundary half edges, each with its next and previous neighbour"""
    H={(int(a),int(b)) for t in F for a,b in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))}; B=[(a,b) for a,b in H if (b,a) not in H]; nx={}
    for a,b in B: nx.setdefault(a,[]).append(b)
    L=[]; used=set()
    for a,b in B:
        if (a,b) in used: continue
        l=[a]; p=a; q=b; used.add((a,b))
        while q!=a and len(l)<1e5:
            l.append(q); c=[k for k in nx[q] if (q,k) not in used]
            if not c: break
            used.add((q,c[0])); p,q=q,c[0]
        L.append(l)
    return L
def panel(V,F,N,gap=2.,r=1.4,depth=11.,crease={},soft=1.6,free=(),wide=None,k=3):
    """V,F part of the skin, N corner normals (f,3,3). Returns V,F,N with the rim; free = set of vertex pairs without rim (joined to a mirrored half); wide(p)->gap at a point"""
    # 1 creases: open them and put a narrow strip in
    m=len(F); used,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,3); V=V[used]; old=used; mp={int(o):i for i,o in enumerate(used)}; cr={(mp[a],mp[b]) for (a,b),c in crease.items() if c<.5 and a in mp and b in mp}; cr={tuple(sorted(e)) for e in cr}
    par=np.arange(3*m)
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    ed={}
    for f in range(m):
        for c in range(3): i,j=int(F[f,c]),int(F[f,(c+1)%3]); ed.setdefault((min(i,j),max(i,j)),[]).append((f,c if i<j else (c+1)%3,(c+1)%3 if i<j else c))
    sharp=[]
    for e,l in ed.items():
        if len(l)==2:
            (f,a,b),(g,c,d)=l
            if e in cr and (N[f].mean(0)@N[g].mean(0))<.99985: sharp.append((e,l)); continue
            par[fd(3*f+a)]=fd(3*g+c); par[fd(3*f+b)]=fd(3*g+d)
    root=np.array([fd(i) for i in range(3*m)]); u,G=np.unique(root,return_inverse=True); G=G.reshape(-1,3); W=np.zeros((len(u),3)); W[G.ravel()]=V[F.ravel()]; NN=np.zeros((len(u),3)); np.add.at(NN,G.ravel(),N.reshape(-1,3)); NN=unit(NN); src=np.zeros(len(u),int); src[G.ravel()]=F.ravel()
    B=[e for l in loops_of(G) for e in zip(l,l[1:]+l[:1])]; isout=lambda a,b:len(ed.get((min(src[a],src[b]),max(src[a],src[b])),[0]))==1
    fr={tuple(sorted((mp[a],mp[b]))) for a,b in free if a in mp and b in mp}
    # inward direction for every border vertex of the opened mesh, from its border edges
    acc={}
    for a,b in B:
        t=W[b]-W[a]; n=unit(NN[a]+NN[b]); i=unit(np.cross(n,t)); o=isout(a,b); s=tuple(sorted((int(src[a]),int(src[b])))); w=0. if (o and s in fr) else (gap+r if o else soft/2)
        if wide and o and w: w=wide(.5*(W[a]+W[b]))+r
        for v in (a,b): acc.setdefault(v,[]).append((i,w))
    mv=np.zeros_like(W)
    for v,l in acc.items():
        A=np.array([x for x,_ in l]); w=np.array([y for _,y in l]); 
        if len(l)==1: mv[v]=A[0]*w[0]; continue
        # smallest move with move.i = w for the edges
        q=np.linalg.lstsq(np.vstack([A,NN[v][None]*1.]),np.r_[w,0],rcond=.2)[0]; L=np.linalg.norm(q); mv[v]=q*min(1,3*max(w.max(),.1)/max(L,1e-9))
    P=W+mv; outF=[G]; oV=[P]; oN=[NN]; n0=len(P)
    # crease strips
    if sharp:
        q=[]
        for e,((f,a,b),(g,c,d)) in sharp: q+=[(G[f,a],G[g,c],G[g,d]),(G[f,a],G[g,d],G[f,b])]
        q=np.array(q); fn=np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]]); bad=(fn*NN[q].sum(1)).sum(1)<0; q[bad]=q[bad][:,::-1]; outF.append(q[np.linalg.norm(fn,axis=1)>1e-6])
        byv={}
        for e,((f,a,b),(g,c,d)) in sharp:
            for v,(x,y) in ((e[0],(G[f,a],G[g,c])),(e[1],(G[f,b],G[g,d]))): byv.setdefault(v,set()).update((x,y))
        for v,s in byv.items():
            s=list(s)
            if len(s)>=3: M=frame(NN[s].mean(0)); c=P[s].mean(0); an=np.arctan2((P[s]-c)@M[1],(P[s]-c)@M[0]); o=[s[i] for i in np.argsort(an)]; outF.append(np.array([(o[0],o[i],o[i+1]) for i in range(1,len(o)-1)]))
    # rims
    E=[(a,b) for a,b in B if isout(a,b) and tuple(sorted((int(src[a]),int(src[b])))) not in fr]
    if E and depth>0:
        E=np.array(E); vs=np.unique(E); ix=-np.ones(len(P),int); ix[vs]=np.arange(len(vs)); d=np.zeros((len(vs),3)); 
        for i,v in enumerate(vs): L=[x for x,w in acc[v] if w>soft]; L=L or [x for x,_ in acc[v]]; s=np.sum(L,0); s=s-NN[v]*(s@NN[v]); s=unit(s); d[i]=-s/max(.35,np.mean([s@x for x in L])) 
        n=NN[vs]; b0=P[vs]; ring=[(np.arange(len(vs))*0+vs)]; o=len(P)
        for a in np.linspace(0,np.pi/2,k+1)[1:]: oV.append(b0+d*r*np.sin(a)-n*r*(1-np.cos(a))); oN.append(unit(n*np.cos(a)+unit(d)*np.sin(a))); ring.append(np.arange(len(vs))+o); o+=len(vs)
        oV.append(b0+d*r-n*depth); oN.append(unit(d)); ring.append(np.arange(len(vs))+o); o+=len(vs)
        a,b=ix[E[:,0]],ix[E[:,1]]
        for p,q in zip(ring,ring[1:]): outF.append(np.stack([p[a],q[a],q[b]],1)); outF.append(np.stack([p[a],q[b],p[b]],1))
    return np.vstack(oV),np.vstack(outF),np.vstack(oN)
