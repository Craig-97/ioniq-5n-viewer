"""The car's three-point belt, once for each side of the door: webbing pulled tight over the finished suit in all steering positions, and over the seat; tongue in the car's buckle. Out: k/part_belt_l.npz (door on the driver's left), k/part_belt_r.npz"""
from figure import *; from bake import *; import trimesh
WD=.0465; TH=.0013
BUC=cab([127.5-371.6,-343,349]); AXB=nz(np.array([-.10,.95,.30])); ACR=nz(np.array([-np.sin(rd(8)),0,-np.cos(rd(8))])); A=cab([664-371.6,2,906]); LOW=np.array([.272,.205,.075])
def cutline(P0,n,m):
    s=trimesh.intersections.mesh_plane(m,n,P0); return s.reshape(-1,3)
def taut(a,b,up,meshes,off,keep):
    """shortest string from a to b over the front of the meshes, in the plane that holds a, b and the direction up"""
    e1=nz(b-a); n=nz(np.cross(e1,up)); e2=np.cross(n,e1); e2=e2 if e2@up>0 else -e2; Pp=np.concatenate([cutline(a,n,m) for m in meshes]); Pp=Pp[keep(Pp)]; u,v=(Pp-a)@e1,(Pp-a)@e2; L=np.linalg.norm(b-a); k=(u>0)&(u<L)&(v>0); pts=np.concatenate([[[0,0]],np.stack([u[k],v[k]],1),[[L,0]]]); o=np.lexsort((-pts[:,1],pts[:,0])); H=[]
    for p in pts[o]:
        while len(H)>1 and (H[-1][0]-H[-2][0])*(p[1]-H[-2][1])-(H[-1][1]-H[-2][1])*(p[0]-H[-2][0])>=0: H.pop()
        H.append(p)
    H=np.array(H); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]; t=np.linspace(0,1,241)*s[-1]; q=np.stack([np.interp(t,s,H[:,0]),np.interp(t,s,H[:,1])],1); g=gf(q,[4,0],mode='nearest'); q=np.where((np.arange(241)[:,None]>3)&(np.arange(241)[:,None]<237),np.maximum(g,0),q); q[:,1]+=off*np.minimum(1,np.minimum(t,s[-1]-t)/.02); return a+q[:,:1]*e1+q[:,1:]*e2,s[-1]
def strip(a,b,up,wa,wb,meshes,keep,n=46,ease=.09,w=WD):
    """webbing: three taut lines side by side; at the ends its width turns to wa, wb"""
    e=nz(b-a); wd=nz(np.cross(e,up)); L=[]
    for k in (-.5,-.25,0,.25,.5): c,l=taut(a+wd*k*w,b+wd*k*w,up,meshes,-.0045,keep); L.append(c)
    L=np.array(L); mid=L[2]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]; W_=nz(L[4]-L[0]); 
    # the webbing is stiff across its width: a straight line that clears all five
    T=nz(np.gradient(mid,axis=0)); N=nz(np.cross(T,W_)); N*=np.sign((N@up).sum()); c=mid.copy(); lift=np.max([((L[i]-mid-W_*(k*w))*N).sum(1) for i,k in enumerate((-.5,-.25,0,.25,.5))],0); c=c+N*np.clip(gf(lift,5),0,.012)[:,None]
    wa=wa*np.sign(wa@W_[0]); wb=wb*np.sign(wb@W_[-1]); ka,kb=sm(ease,0,s)[:,None],sm(s[-1]-ease,s[-1],s)[:,None]; W_=nz(W_*(1-ka-kb)+wa*ka+wb*kb); W_=nz(W_-T*(W_*T).sum(1)[:,None]); N=np.cross(T,W_); N*=np.sign((N@up).sum()); t=np.linspace(0,s[-1],n); ip=lambda X:np.stack([np.interp(t,s,X[:,i]) for i in range(3)],1); return ip(c),nz(ip(W_)),nz(ip(N)),t
def solid(c,W_,N,t,w=WD,h=TH):
    """rounded flat section. -> V, N, F, uv in mm/2048 as the cabin's webbing has it"""
    # upper and lower side are cut into the same triangles, else the lower one comes through the upper where the webbing turns
    A_=[-.485,-.16,.16,.485]; S=[(a,.5) for a in A_]+[(a,-.5) for a in A_[::-1]]; P=np.concatenate([c+W_*(a*w)+N*(b*h) for a,b in S]); NN=np.concatenate([nz(W_*(np.sign(a)*(.75 if abs(a)>.4 else 0))+N*np.sign(b)) for a,b in S]); n=len(c); m=len(S); F=[]
    for r in range(m):
        i=np.arange(n-1)+n*r; j=np.arange(n-1)+n*((r+1)%m); F+=[np.stack([i,i+1,j+1],1),np.stack([i,j+1,j],1)] if r<4 else [np.stack([i,i+1,j],1),np.stack([i+1,j+1,j],1)]
    F=np.concatenate(F); f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F=F if (f*NN[F].mean(1)).sum()>0 else F[:,::-1]; uv=np.concatenate([np.stack([t*1000,np.full(n,a*w*1000+200*(b<0))],1) for a,b in S])/2048; return P,NN,F,uv
def boxr(c,R,h,r):
    """box with bevelled edges"""
    m=trimesh.creation.box(2*(np.array(h)-r)); hull=trimesh.convex.convex_hull(np.concatenate([m.vertices+d for d in np.vstack([np.eye(3),-np.eye(3)])*r])); m=hull; f=m.faces; V=m.vertices[f].reshape(-1,3); N=np.repeat(m.face_normals,3,0); return c+V@R.T,N@R.T,np.arange(len(V)).reshape(-1,3)
def press(P,Q,strips,arm):
    """the cloth of the body gives way under the webbing, in every steering position; a sleeve that comes near lies over it"""
    from scipy.spatial import cKDTree; P=P.copy(); moved=np.zeros(P.shape[1],bool); mx=up=0
    for c,W_,N,t in strips:
        T=cKDTree(c); low=t>(.42 if t[-1]>.85 and c[0,1]>.8 else 0.); m=(t>.03)&(t<t[-1]-.05)
        for k in range(len(P)):
            d,i=T.query(P[k]); r=P[k]-c[i]; a,b=np.abs((r*W_[i]).sum(1)),(r*N[i]).sum(1); lim=-.0014+np.maximum(0,a-WD/2)**2*45.; q=m[i]&(d<.07)&(a<WD/2+.022)&(b>lim)&(b<.045)&~(arm&low[i]); l2=.0045-np.maximum(0,a-WD/2)**2*45.; u=m[i]&(d<.07)&(a<WD/2+.022)&(b<l2)&(b>-.050)&arm&low[i]; P[k][u]+=N[i[u]]*(l2-b)[u][:,None]; moved|=u; up=max(up,(l2-b)[u].max() if u.any() else 0); P[k][q]-=N[i[q]]*(b-lim)[q][:,None]; moved|=q; mx=max(mx,(b-lim)[q].max() if q.any() else 0)
    print('sleeve lifted over the belt, at most mm',round(up*1000)); return P,moved,mx
def build():
    z=dict(np.load(K+'/suit.npz')); z.setdefault('P0',z['P']); z.setdefault('N0',z['N']); z['P']=z['P0'].copy(); z['N']=z['N0'].copy(); Q,L=z['Q'],z['L']; st=np.load(K+'/seat.npz'); seat=trimesh.Trimesh(st['V']+[0,0,SEATZ],st['F'],process=True); seat=trimesh.Trimesh(seat.vertices+seat.vertex_normals*.0072,seat.faces,process=False); body=(L%10>1); P=z['P']; ks=(3,4,5); chest=[trimesh.Trimesh(P[k],tris(Q[body]),process=False) for k in ks]; report=[]; ST=[]
    for side,name in ((1,'belt_l'),(-1,'belt_r')):
        M=np.array([side,1,1.]); a,low,bu,ax,ac=A*M,LOW*M,BUC*M,AXB*M,ACR*M; tip=bu+ax*.052; top=nz(np.array([.04*side,-.30,-.93]))
        C=strip(a,tip,nz(np.array([0,.30,.95])),top,ac,chest+[seat],lambda p:(p[:,1]>.36)&(p[:,1]<.95)&(np.abs(p[:,0])<.30)&(p[:,2]>-.03))
        D=strip(tip-ax*.004,low,nz(np.array([0,.88,.48])),ac,nz(np.array([0,.25,.97])),chest+[seat],lambda p:(p[:,2]>-.02)&(p[:,2]<.42)&(np.abs(p[:,0])<.30))
        ST+=[C,D]; V,N,F,uv=[],[],[],[]; o=0
        for q in (C,D): v,n,f,u=solid(*q); V.append(v); N.append(n); F.append(f+o); uv.append(u); o+=len(v)
        # tongue: moulded head with the slot the webbing runs through, steel blade down into the buckle
        w=nz(ac-ax*(ac@ax)); R=np.stack([np.cross(w,ax),w,ax],1); R=R if np.linalg.det(R)>0 else R*[-1,1,1]
        for c,h,r in ((bu+ax*.032,(.0042,.0275,.0105),.0022),(bu+ax*.049,(.0036,.0300,.0045),.0020),(bu+ax*.012,(.0011,.0100,.0130),.0004)): v,n,f=boxr(c,R,h,r); V.append(v); N.append(n); F.append(f+o); m_=np.argmax(np.abs(n@R),1); l_=(v-c)@R; uv.append(np.stack([np.where(m_==0,l_[:,1],l_[:,0]),np.where(m_==2,l_[:,1],l_[:,2])],1)*1000/2048/30+.3); o+=len(v)
        V,N,F,uv=map(np.concatenate,(V,N,F,uv)); W=np.ones((len(V),1)); np.savez(K+f'/part_{name}.npz',name=name,mat='belt',V=V,N=N,F=F,uv=uv,W=W,bones=np.array(['still']),side=side)
        report.append((V,F))
    arm=np.zeros(P.shape[1],bool); arm[Q[~body].ravel()]=True; P2,mv,mx=press(P,Q,ST,arm); print('cloth pressed:',mv.sum(),'corners, at most mm',round(mx*1000)); from look import vn
    for k in range(len(P)): n0,n1=vn(P[k],tris(Q)),vn(P2[k],tris(Q)); z['N'][k]=nz(z['N'][k]+n1-n0)
    z['P']=P2; np.savez(K+'/suit.npz',**z); P=P2; from scipy.spatial import cKDTree; m=trimesh.Trimesh(P[4],tris(Q),process=False); pts,fi=trimesh.sample.sample_surface(m,300000,seed=1); fn=m.face_normals[fi]; T=cKDTree(pts)
    for q,nm in zip(ST,('left chest','left lap','right chest','right lap')):
        d,i=T.query(q[0]); sg=((q[0]-pts[i])*fn[i]).sum(1); print(nm,'length',round(q[3][-1],3),'gap mm along it',np.round(sg[::4]*1000).astype(int))
    return report
if __name__=='__main__':
    from look import *; r=build(); z=np.load(K+'/suit.npz'); st=np.load(K+'/seat.npz'); h=np.load(K+'/helmetD.npz'); c=np.load(K+'/cabin.npz'); I=[]
    cc=c['V'][c['F']].mean(1); fz=c['F'][(np.abs(cc[:,0])<.29)&(np.abs(cc[:,0])>.2)&(cc[:,1]<.41)&(cc[:,2]>.2)&(cc[:,2]<.45)]
    for k,(V,F) in enumerate(r):
        parts=[(V,F,(.6,.25,.1)),(z['P'][4],tris(z['Q']),(.13,.2,.42)),(st['V']+[0,0,SEATZ],st['F'],(.3,.3,.32)),(h['V'],h['F'],(.7,.7,.7),h['N'])]+([(c['V'],fz,(.15,.15,.15))] if k==0 else []); x=1 if k==0 else -1
        for e,t,f in (((-.75*x,1.0,.9),(0,.62,.2),36),((.8*x,.9,.7),(.05*x,.62,.2),36),((-.55*x,.75,.35),(-.2*x,.43,.25),32),((0,1.7,.75),(0,.6,.2),30)): I.append(shade(parts,e,t,f,(640,640),ao=8))
    save(W+'/pics/belt.jpg',I,4)
