from panels import *
S=pickle.load(open('skin.pkl','rb')); B=S['body']; V,F=B['V'],B['F']; N=corner(V,F,B['crease'])
lab=regions(B); labL=regions(B,skip=('@cd',))
def at(p,part=0,l=None):
    """region that holds the point"""
    l=lab if l is None else l; c=V[F].mean(1); d=np.linalg.norm(c-np.array(p,float),axis=1)+1e6*(B['part']!=part); return l[d.argmin()]
def piece(i,**k): return panel(V,F[i],N[i],crease=B['crease'],**k)
def backing(names,w=9,dep=9.5):
    """dark strip behind the shut lines"""
    vn={}; 
    for f in range(len(F)):
        for c in range(3): vn[F[f,c]]=vn.get(F[f,c],0)+N[f,c]
    Q=[]
    for (a,b),n in B['sg'].items():
        if n in names: na,nb=unit(vn[a]),unit(vn[b]); t=unit(V[b]-V[a]); sa,sb=np.cross(na,t)*w,np.cross(nb,t)*w; Q.append(np.array([V[a]-na*dep-sa,V[a]-na*dep+sa,V[b]-nb*dep+sb,V[b]-nb*dep-sb]))
    Q=np.array(Q); k=np.arange(len(Q))[:,None]*4; return Q.reshape(-1,3),np.vstack([k+[0,2,1],k+[0,3,2]])
def build(M):
    P=lambda p,part=0,l=None:np.where((lab if l is None else l)==at(p,part,l))[0]
    q=dict(quarter=P((745,3300,600)),wing=P((896,418,474)),fdoor=P((902,1109,354)),rdoor=P((896,2209,430)),dflare=P((944,2652,285)),qflare=P((941,3109,426)),fflare=P((951,84,340),1),fang=P((850,-535,253),2),h1=P((909,1534,530)),h2=P((897,2632,594)),flow=P((915,1100,50)),rlow=P((910,2100,80)))
    for n,i in q.items():
        if n=='quarter': continue
        kw=dict(gap=1.9 if n in('fdoor','rdoor','wing') else 1.1,depth=11.); 
        if n in('h1','h2'): kw=dict(gap=.9,r=1.,depth=6.)
        M.add('shell','x_paint',*piece(i,**kw)[:2],N=piece(i,**kw)[2],mir=True)
    l=P((745,3300,600),0,labL); v,f,n=piece(l,gap=1.6); M.add('shell','x_paint',v,f,N=n)
    v,f,n=piece(q['quarter'],gap=1.6); M.add('shell','x_paint',v*[-1,1,1],f[:,::-1],N=n*[-1,1,1]); cd=P((836,3416,571)); v,f,n=piece(cd,gap=1.5); M.add('shell','x_paint',v*[-1,1,1],f[:,::-1],N=n*[-1,1,1])
    # bonnet: one panel across the centre line
    i=P((474,-256,591),3); m=len(V); VV=np.vstack([V,V*[-1,1,1]]); mp=np.arange(m)+m; z=np.abs(V[:,0])<1e-6; mp[z]=np.arange(m)[z]; FF=np.vstack([F[i],mp[F[i]][:,::-1]]); NNn=np.vstack([N[i],(N[i]*[-1,1,1])[:,::-1]]); cr=dict(B['crease']); cr.update({tuple(sorted((int(mp[a]),int(mp[b])))):c for (a,b),c in B['crease'].items()}); 
    v,f,n=panel(VV,FF,NNn,gap=1.9,depth=12.,crease=cr); M.add('shell','x_paint',v,f,N=n)
    v,f=backing(CUT-{'@vent','pilj'}); M.add('shell','x_dark',v,f,mir=True,deg=1)
    # flare outlet: a ramp that starts at the crease and dips to 24 mm
    i=P((925,2563,236)); fr=S; ids=np.unique(F[i]); r2=V[B['ids']['rf2']]; from scipy.spatial import cKDTree as KT
    ve=np.array(sorted({x for (a,b),nm in B['sg'].items() if nm=='@vent' for x in (a,b)})); d1=KT(r2).query(V)[0]; d2=KT(V[ve]).query(V)[0]; t=d1/(d1+d2+1e-9); vn=np.zeros_like(V); np.add.at(vn,F[i].ravel(),N[i].reshape(-1,3)); vn=unit(vn); W=V.copy(); W[ids]-=vn[ids]*np.interp(np.clip(t[ids],0,1),[0,.08,.36,.46,.6,1],[0,.6,4.5,8.5,16,30])[:,None]; M.add('shell','x_paint',W,F[i],mir=True)
    E=[(a,b) for l in loops_of(F[i]) for a,b in zip(l,l[1:]+l[:1]) if B['sg'].get(tuple(sorted((int(a),int(b)))))=='@vent']; a,b=np.array(E).T; q4=np.stack([V[a],V[b],W[b],W[a]],1).reshape(-1,3); k=np.arange(len(a))[:,None]*4; M.add('shell','x_dark',q4,np.vstack([k+[0,2,1],k+[0,3,2]]),mir=True)
    # three bridges across the outlet, rounded noses
    from onsurf import hit; from loops import rnd
    vb=V[np.array([(i,j) for i,j in E])].mean(1); vt=unit(V[b]-V[a])
    for p in hit('S34',[(1038.6,682.),(1026.4,700.6),(1018.8,719.4)]):
        i_=np.argsort(np.linalg.norm(vb-p,axis=1))[:2]; e=vb[i_].mean(0); t=vt[i_[0]]; j=np.linalg.norm(V-e,axis=1).argmin(); n=vn[j] if np.linalg.norm(vn[j])>.5 else np.array([1.,0,0]); t=unit(t-n*(t@n)); u=np.cross(n,t); u=u*np.sign(-u[1]); m=np.stack([u,np.cross(n,u),n]); q=rnd([(-10,-5.5),(9,-4.5),(9,4.5),(-10,5.5)],[1,4,4,1]); M.add('shell','x_paint',*slab(ccw(q),e-n*1.2,m,30,3.2,k=3),mir=True,deg=50)
    return M
if __name__=='__main__':
    M=build(Model()); pickle.dump(M.P,open('p_side.pkl','wb')); print(sum(len(p[3]) for p in M.P),'tris')
