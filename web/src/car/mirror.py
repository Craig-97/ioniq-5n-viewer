"""outside mirror (left one, mirrored for the right): cap, indicator strip, lower shell with camera, arm, glass -> p_mirror.pkl"""
from kit import *; import pickle,sys; from scipy.interpolate import make_splprep,PchipInterpolator as PC
def sp(P,n,s=0):
    P=np.array(P,float); f,u=make_splprep(P.T,s=s,k=3); t=np.linspace(0,1,400); return resamp(f(t).T,n=n)
NS=61
# plan outline from the inner rear corner round the front to the outer rear corner, widest line of the cap
B=sp([(906,888),(893,835),(880,778),(868,722),(866,699),(877,688),(905,687),(945,700),(995,725),(1043,772),(1075,822),(1092,867),(1093,893)],NS)
s=np.linspace(0,1,NS)
# where each section meets the top: starts at the inner rear, runs along the crest to the outer rear
T=sp([(915,863,836),(910,838,837.5),(906,818,838.5),(905,808,839),(910,805,839.5),(925,807,839.5),(950,813,838),(985,824,834),(1015,836,829),(1038,849,823.5),(1048,861,819.5),(1049,866,817)],NS)
def sec(p,q,z0,m,ex,ey):
    a=np.linspace(0,np.pi/2,m)[:,None]; w=1-np.cos(a)**ex; h=np.sin(a)**ey; xy=p[None]*(1-w)+q[None,:2]*w; return np.hstack([xy,z0+(q[2]-z0)*h])
def cap(M,z0=741.):
    ex=np.interp(s,[0,.2,.35,.6,.85,1],[1.,1.,1.05,1.0,.95,.95]); ey=np.interp(s,[0,.2,.35,.6,.85,1],[.75,.8,.92,.95,.92,.9]); m=17
    S=np.array([sec(B[i],T[i],z0,m,ex[i],ey[i]) for i in range(NS)])  # (NS,m,3)
    V,F=grid(S); M.add('shell','x_gloss',V,F,deg=70)
    # crest to rear top edge
    r0=S[0,-1]; r1=S[-1,-1]; u=np.linspace(0,1,NS)[:,None]; rear=r0*(1-u)+r1*u; rear[:,1]-=0*u[:,0]; rear[:,2]+=5.5*np.sin(np.pi*u[:,0]); top=S[:,-1]; k=np.linspace(0,1,7)[:,None,None]; g=top[None]*(1-k)+rear[None]*k; g[...,2]+=2.2*np.sin(np.pi*k[...,0])*np.sin(np.pi*u[:,0])[None]; V,F=grid(g[:, ::1]); M.add('shell','x_gloss',V,F,deg=70)
    return np.vstack([S[0],rear[1:-1],S[-1][::-1]])   # rear rim from inner bottom over the top to outer bottom
def ring(M,mat,Q,rows,node='shell',**k): V,F=grid(np.array([Q*[1,1,1]+r for r in rows])); M.add(node,mat,V,F,**k)
def build(M):
    m0=len(M.P); rim=cap(M)
    # band under the cap: indicator lens outside/front, black elsewhere
    n_=unit(np.stack([np.gradient(B[:,1]),-np.gradient(B[:,0])],1)); n_*=np.sign(((B-B.mean(0))*n_).sum(1))[:,None]; b=lambda o,z:np.hstack([B+n_*o,np.full((NS,1),z)])
    i0=int(np.argmin(np.linalg.norm(B-[1003,738],axis=1))); 
    g=np.array([b(0,741.),b(-1.6,740.4),b(-1.6,739.6)]); V,F=grid(g); M.add('shell','x_black',V,F)
    for a,c,mat,node in ((0,i0+1,'x_gloss','shell'),(i0,NS,'x_ind','lamps')):
        g=np.array([b(-1.6,739.8),b(-.4,739.2),b(.1,736),b(-.4,731.8),b(-1.6,731.)])[:,a:c]; V,F=grid(g); M.add(node,mat,V,F,deg=50)
    for k in np.linspace(i0+1,NS-2,15):   # reflector steps behind the clear strip
        i=int(k); q=np.array([b(.16,738.4)[i],b(.16,732.6)[i]]); t=unit(b(0,0)[i+1]-b(0,0)[i]); V=np.array([q[0]-t*.7,q[1]-t*.7,q[1]+t*.7,q[0]+t*.7]); M.add('lamps','x_lampback',V,np.array([[0,1,2],[0,2,3],[0,2,1],[0,3,2]]))
    # lower shell
    g=np.array([b(-1.6,731),b(-3.2,730.6),b(-3.2,729.2),b(0,728.6)]); V,F=grid(g); M.add('shell','x_dark',V,F)
    U=sp([(948,882,690),(925,850,688),(904,820,687),(896,800,687),(905,790,686.5),(925,790,686),(960,796,686),(1000,812,687.5),(1030,832,690),(1045,850,693),(1050,866,696),(1052,876,700)],NS)
    ex=np.interp(s,[0,.08,.25,.5,.8,1],[1.9,1.5,.8,.75,.95,1.]); ey=np.interp(s,[0,.08,.25,.5,.8,1],[1.9,1.6,1.25,1.25,1.1,1.]); S=np.array([sec(B[i]+n_[i]*(-.5),U[i],728.6,13,ex[i],ey[i]) for i in range(NS)]); V,F=grid(S); M.add('shell','x_gloss',V,F,deg=70)
    u=np.linspace(0,1,NS)[:,None]; r=S[0,-1]*(1-u)+S[-1,-1]*u; k=np.linspace(0,1,5)[:,None,None]; g=S[:,-1][None]*(1-k)+r[None]*k; V,F=grid(g); M.add('shell','x_gloss',V,F,deg=70)
    low=np.vstack([S[-1],r[1:-1][::-1],S[0][::-1]])  # rear outline of the lower shell, outer to inner
    # rear face: rim, bezel, glass. loop = cap rim then lower shell
    L=np.vstack([rim,low]); d=np.r_[True,np.linalg.norm(np.diff(L,axis=0),axis=1)>.6]; L=L[d]; c=L.mean(0); A=resamp(np.vstack([L,L[:1]]),n=121)[:-1]
    def plane(P): q=np.c_[P[:,0],P[:,2],np.ones(len(P))]; return np.linalg.lstsq(np.c_[A[:,0],A[:,2],np.ones(len(A))],A[:,1],rcond=None)[0]@q.T
    ins=lambda d,dy,k=0.: np.stack([q:=offset(ccw(A[:,[0,2]]),d)[:,0],0*q,offset(ccw(A[:,[0,2]]),d)[:,1]],1)+np.array([0,1,0])*(plane(np.stack([offset(ccw(A[:,[0,2]]),d)[:,0],0*A[:,0],offset(ccw(A[:,[0,2]]),d)[:,1]],1))+dy)[:,None]
    A0=A if (ccw(A[:,[0,2]])[0]==A[0,[0,2]]).all() else A[::-1]
    R=[A0,A0*.35+ins(.8,1.4)*.65,ins(1.9,1.9),ins(3.2,1.4),ins(4.2,-1),ins(5.,-6)]; V,F=grid(np.array(R),cu=True); a,b_,c_=V[F[0]]; fl=np.cross(b_-a,c_-a)[1]<0; M.add('shell','x_black',V,F,deg=50,flip=fl)
    q=R[-1][:,[0,2]]; q=np.array(Po_(q)); v,f=tri2([resamp(np.vstack([q,q[:1]]),n=90)[:-1]],14); W=np.stack([v[:,0],plane(np.stack([v[:,0],0*v[:,0],v[:,1]],1))-8.+((v[:,0]-980)**2+(v[:,1]-765)**2)/2600.*.6+3.,v[:,1]],1); M.add('shell','x_mirror',W,f[:,::-1] if np.cross(W[f[0,1]]-W[f[0,0]],W[f[0,2]]-W[f[0,0]])[1]<0 else f,deg=60)
    # camera under the shell
    V,F=lathe([(0,.6),(5.2,.2),(6,-1.2),(7.5,-1.2),(9,-.4),(12.5,-2),(18,-9),(23,-17)],(1038,834,681.5),(0.05,-.15,-1),28); V=V; M.add('shell','x_black',V,F,deg=40)
    # arm to the door
    def se(x,y0,y1,z0,z1,r,yaw=0):
        a=np.linspace(0,2*np.pi,33)[:-1]; e=2/3.4; cy,cz=(y0+y1)/2,(z0+z1)/2; return np.stack([np.full(32,x)+0*a,cy+(y1-y0)/2*np.sign(np.cos(a))*np.abs(np.cos(a))**e,cz+(z1-z0)/2*np.sign(np.sin(a))*np.abs(np.sin(a))**e],1)
    X_=[se(955,712,800,692,727,1),se(925,692,784,689,728.4,1),se(895,680,768,691,729,1),se(868,670,755,696,729,1),se(845,661,748,699,729,1),se(826,653,744,699,728.5,1),se(812,646,747,695,729.5,1),se(800,636,756,688,735,1)]
    V,F=grid(np.array(X_),cu=True); a,b_,c_=V[F[40]]; M.add('shell','x_gloss',V,F,deg=60,flip=(np.cross(b_-a,c_-a)@(V[F[40]].mean(0)-[V[F[40]].mean(0)[0],712,712]))<0)
    CC=np.array([975,800,745.])
    for i in range(m0,len(M.P)-1):   # turn every part outwards
        p=list(M.P[i]); v,f=p[2],p[3]; n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); c=np.array([1038,834,700.]) if (len(f)==336) else CC
        if p[1]!='x_lampback' and ((n*(v[f].mean(1)-c)).sum(1)>0).mean()<.5: p[3]=f[:,::-1]; M.P[i]=tuple(p)
    # passenger's side: the housing is swung back about its pivot (mirpose2.py). Housings go into the node that the viewer turns round for right-hand drive; the arm stays with the body
    n=len(M.P)-m0; o=[]
    for i,p in enumerate(M.P[m0:]): arm=i==n-1; nd=p[0] if arm else 'wipers'; o+=[(nd,)+tuple(p[1:]),(nd,p[1],(p[2] if arm else swing(p[2]))*[-1,1,1],p[3][:,::-1],p[4],p[5],p[6])]
    M.P[m0:]=o
def swing(V,q=(6.85,-.13,-.44,-14.14,14.48,1.72),P0=np.array([945,742,740.])):
    from scipy.spatial.transform import Rotation as Ro; return (np.asarray(V)-P0)@Ro.from_euler('zyx',q[:3],degrees=True).as_matrix().T+P0+np.array(q[3:])
def Po_(q):
    from shapely.geometry import Polygon; g=Polygon(q).buffer(-6).buffer(6); g=max(g.geoms,key=lambda a:a.area) if hasattr(g,'geoms') else g; return np.array(g.exterior.coords)[:-1]
if __name__=='__main__':
    M=Model(); build(M); pickle.dump(M.P,open('p_mirror.pkl','wb')); print(sum(len(p[3]) for p in M.P),'tris'); 
    for p in M.P[::2]: v,f=p[2],p[3]; n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); print(p[1],len(f),'out %.2f'%((n*(v[f].mean(1)-[975,800,745])).sum(1)>0).mean())
