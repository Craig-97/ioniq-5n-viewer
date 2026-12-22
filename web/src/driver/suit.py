"""The suit's light mesh (the draped cloth itself), its corrective shapes, and its two pictures. In: k/drape_<DRAPE>.npz, k/drape_<FINE>.npz, k/suituv.npz. Out: k/suit.npz, k/suit_n.npy, k/suit_c.npy"""
from panels import *; from bake import *; from look import vn; from figure import Figure
SIZE=int(os.environ.get('SUITPX',2048)); DR=os.environ.get('DRAPE','f1'); FI_=os.environ.get('FINE','u1')
NAVY=lin(np.array([33,38,49])/255); DARK=lin(np.array([22,24,28])/255); BLUE=lin(np.array([100,134,168])/255); RED=lin(np.array([156,34,41])/255)
def many(V,Q,n):
    for _ in range(n): V,Q,_a=subdiv(V,Q)
    return V,Q
def child(q,s,t,m,n):
    """quad index and place in it, after n subdivisions of m quads"""
    q=q.copy(); s=s.copy(); t=t.copy(); 
    for _ in range(n):
        k=np.where(t<.5,np.where(s<.5,0,1),np.where(s<.5,3,2)); s2=np.choose(k,[2*s,2*t,2*(1-s),2*(1-t)]); t2=np.choose(k,[2*t,2*(1-s),2*(1-t),2*s]); q=k*m+q; s,t=np.clip(s2,0,1),np.clip(t2,0,1); m*=4
    return q,s,t
def at(X,Q,q,s,t): a=Q[q]; return X[a[:,0]]*((1-s)*(1-t))[:,None]+X[a[:,1]]*(s*(1-t))[:,None]+X[a[:,2]]*(s*t)[:,None]+X[a[:,3]]*((1-s)*t)[:,None]
def box(x,y,cx,cy,hx,hy,r): qx,qy=np.abs(x-cx)-hx+r,np.abs(y-cy)-hy+r; return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
g1=lambda d,w: np.exp(-(d/w)**2)
def stitch(d,s,off,p=.0036):
    """a sewn line at distance off: a shallow furrow with the thread lying in it"""
    e=d-off; return -.00055*g1(e,.0016)+.00065*g1(e,.0007)*sm(-.25,.35,np.sin(2*np.pi*s/p))
def detail(C,P0,lab):
    """height (m), colour, roughness-ish weight for texels at standing places P0 with panel labels lab"""
    p,g=C.fold(P0); L=lab%10; arm=L<2; tor=(L==2)|(L==3); col=np.tile(NAVY,(len(p),1)); h=np.zeros(len(p)); x,y,z=P0.T; ax=p[:,0]; al,lat,out=C.arm(p); hol=C.hole(p); clr=C.collar(P0); zs=C.zs(y); wst=C.waist(P0); soft=np.zeros(len(p)); tot=C.LU+C.LL
    def put(m,c): col[:]=col*(1-m[:,None])+c*m[:,None]
    e=.0008                                                                     # softness of a colour edge
    # stripe down the outside of the sleeve, between two seams
    o=arm&(out>0); m=o*sm(e,-e,np.abs(lat)-.0110)*sm(.0030,.0042,hol); put(m,BLUE); m=o*sm(e,-e,np.abs(np.abs(lat)-.0142)-.0016)*sm(.0030,.0042,hol); put(m,RED); h+=o*sm(.002,.006,hol)*(-.0007*g1(np.abs(lat)-.0170,.0012)-.0005*g1(np.abs(lat)-.0116,.0010)+stitch(np.abs(lat),al,.0205))
    # underarm seam of the sleeve
    h+=(arm&(out<0))*(-.0011*g1(lat,.0014)+stitch(np.abs(lat),al,.0055))
    # stretch panel round the back of the shoulder, knitted in ribs, with a gusset under the arm
    back=(z<zs-.018); sp=sm(e,-e,box(hol,y,-.034,.56,.030,.115,.02))*(L==3); gu=sm(e,-e,box(al,lat,.035,0,.045,.045,.03))*(arm&(out<0)); k=np.maximum(sp,gu); put(k,DARK); rib=np.abs(np.sin(np.pi*np.where(arm,al,y)/.0052)); h+=k*(.0011*rib-.0006); soft=np.maximum(soft,k)
    # armhole with a light blue piping
    ah=(arm|(tor&(y>.46)))&(hol>-.03)&(hol<.03); s=np.arctan2(p[:,2]-.02,p[:,1]-.56)*.085; h+=ah*(-.0010*g1(hol+.0026,.0012)-.0010*g1(hol-.0026,.0012)+.0011*g1(hol,.0014)+stitch(hol,s,-.0080)+stitch(hol,s,.0080)); put(ah*sm(.0021,.0011,np.abs(hol)),BLUE)
    # side and shoulder seams
    d=z-zs; h+=(tor&(hol<-.002))*(-.0011*g1(d,.0014)+stitch(d,np.where(y>.58,ax,y),-.0060)+stitch(d,np.where(y>.58,ax,y),.0060))
    # waist: a gathered elastic band
    ang=np.arctan2(x,z-.03)*.15; w=(tor|(L>3)&(L<6)); band=sm(.024,.019,np.abs(wst)); n1=noise(np.stack([ang*0,y,ang],1),55.,3); h+=w*band*(.0011*np.sin(2*np.pi*(ang/.0125+.35*n1))*(.7+.5*n1)); 
    for q in (-.021,-.007,.007,.021): h+=w*stitch(wst,ang,q,.0042)*1.2
    # lower back: a stretch insert
    k=sm(e,-e,box(x,y,0,.285,.115,.045,.012))*(L==3); put(k,DARK); h+=k*(.0011*np.abs(np.sin(np.pi*y/.0052))-.0006)
    # zip under a flap, a little to the right of the middle
    fr=(L==2)|((L==4)&(y>.02)); f=fr*(clr<-.012); e1=x+.021; e2=x-.017; k=sm(-.0009,.0009,e1)*sm(.05,.0,e2)*f; h+=.0021*k*sm(.0,.004,e1+.0)*1.0-.0010*f*g1(e1+.0012,.0012); h+=f*(stitch(e1,y,.0050)+stitch(e1,y,.0085)+stitch(x,y,.0185))
    # shoulder straps
    sh_=(tor|(L==6))&(y>.52); st=box(ax,z-zs,.1385,.0,.0475,.0215,.008); k=sm(.0007,-.0007,st)*sh_; h+=.0024*sm(.0012,-.0012,st)*sh_-.0008*g1(st-.0016,.0012)*sh_; put(k,BLUE*.92); put(k*sm(.0006,-.0006,-st-.0052),NAVY*1.15); put(k*sm(.0006,-.0006,np.abs(st+.0078)-.0009),RED); h+=k*(stitch(-st,ax+z,.0045))
    # collar: seam at its foot, bound upper edge, tab in front
    c=(L==6); s=np.arctan2(x,z-.05)*.075; h+=(-.0012*g1(clr+.010,.0014)+stitch(clr,s,-.0155)+c*stitch(clr,s,-.0045))*((clr>-.03)); 
    top=c*sm(.0215,.0225,clr); put(top,BLUE); h+=c*(-.0008*g1(clr-.022,.0010)); tb=box(s,clr,-.012,.0075,.034,.0118,.006); k=c*sm(.0007,-.0007,tb); h+=c*.0024*sm(.0012,-.0012,tb)-c*.0008*g1(tb-.0016,.0012)+k*stitch(-tb,s+clr,.0035); put(k*.55,DARK)
    # legs: seam inside, knitted ankles
    dx,dz=C.leg(p); lg=(L==4)|(L==5); h+=(lg&(dx<0)&(y<.03))*(-.0011*g1(dz,.0014)+stitch(np.abs(dz),y,.0055)); h+=(lg&(y>.0))*(-.0011*g1(x,.0014)*((z<.02)|(y<.02)))
    k=lg*sm(-.700,-.704,y); put(k,DARK); a2=np.arctan2(dx,dz)*.05; h+=k*.0009*np.abs(np.sin(np.pi*a2/.0045)); k=arm*sm(tot-.052,tot-.050,al); a2=np.arctan2(lat,out)*.034; put(k,DARK); h+=k*.0009*np.abs(np.sin(np.pi*a2/.0042))-arm*.0010*g1(al-tot+.052,.0014)+arm*stitch(al,a2,tot-.057)
    # knee and elbow panels: just a seam line round them
    k=box(al,lat,C.LU+.01,0,.085,.052,.03); h+=(arm&(out<0))*0; return h,col,soft
def tuck(B,C,d,V0,W):
    """the last centimetres of the sleeves and legs lie close to the skin, inside the glove and the boot"""
    from scipy.spatial import cKDTree; O=d['P'].copy(); p,g=C.fold(V0); al,_,_=C.arm(p); tot=C.LU+C.LL; arm=W[:,C.ia].sum(1)>.6; k=arm*sm(tot-.086,tot-.062,al); leg=W[:,C.il].sum(1)>.6; k2=leg*sm(-.630,-.660,V0[:,1])
    for i in range(len(O)):
        b=d['B'][i]; n=vn(b,B.F); D,j=cKDTree(b).query(O[i],k=6); w=1/(D+.002)**2; w/=w.sum(1)[:,None]; c=(b[j]*w[...,None]).sum(1); m=nz((n[j]*w[...,None]).sum(1)); h=((O[i]-c)*m).sum(1); O[i]-=m*(np.maximum(0,h-.0045)*np.maximum(k,k2))[:,None]
    return O
def soften(X,Q,rounds=40):
    """cloth of three layers takes no knife edge: where the faces round a corner turn more than about 55 degrees, they are evened out"""
    from scipy.sparse import coo_matrix; X=X.copy(); E=np.unique(np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0); n=len(X); A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,)*2).tocsr(); g=np.asarray(A.sum(1)).ravel(); cnt=np.bincount(E.ravel(),minlength=n); Fe=np.bincount(Q.ravel(),minlength=n); rim=Fe<cnt; mx=0
    for r in range(rounds):
        f=nz(np.cross(X[Q[:,2]]-X[Q[:,0]],X[Q[:,3]]-X[Q[:,1]])); s=np.zeros((n,3)); [np.add.at(s,Q[:,i],f) for i in range(4)]; c=1-np.linalg.norm(s,axis=1)/np.maximum(Fe,1); w=sm(.07,.22,c)*~rim; w=np.maximum(w,.7*(A@w)/g*~rim); X+=(.5*w)[:,None]*((A@X)/g[:,None]-X); mx=max(mx,(w>.3).sum())
    return X
def build():
    B=Body(); C=Cut(B); z=np.load(K+'/pattern.npz'); V0,Q,Wt=z['V'],z['Q'],z['W']; U=np.load(K+'/suituv.npz'); L=U['L']; d=np.load(K+f'/drape_{DR}.npz'); keys=d['keys']; k0=int(np.where(keys==0)[0][0]); nv=len(V0); src,Q2,uv=split(Q,U['uv']); F=tris(Q2); assert len(F)==2*len(Q)
    P,N=[],[]; d=dict(d); d['P']=tuck(B,C,d,V0,Wt); p0=np.array(d['P']); d['P']=np.array([soften(q,Q) for q in p0]); print('softened mm, 99th and largest per angle',[(round(float(np.quantile(e,.99)),1),round(float(e.max()))) for e in np.linalg.norm(d['P']-p0,axis=2)*1000])
    for q in d['P']: S2,q2=many(q,Q,2); P.append(S2[:nv]); N.append(vn(S2,tris(q2))[:nv])
    P,N=np.array(P),np.array(N); fr=sm(.02,.17,V0[:,1])[None,:,None]; P=P[k0]+(P-P[k0])*fr; N=nz(N[k0]+(N-N[k0])*fr); S=SIZE;       # the legs keep still while the arms move
    tid,bc=raster(uv,F,S,S); m=tid>=0; T=tid[m]; b=bc[m].astype(float); print('verts',len(src),'tris',len(F),'texels',m.sum())
    nq=len(Q); q=T%nq; two=T>=nq; s=np.where(two,b[:,1],b[:,1]+b[:,2]); t=np.where(two,b[:,1]+b[:,2],b[:,2])
    f2,Q_2=many(d['P'][k0],Q,2); n2=vn(f2,tris(Q_2)); a=child(q,s,t,nq,2); Nf=nz(at(n2,Q_2,*a)); r2,_=many(V0,Q,2); P0=at(r2,Q_2,*a)
    # fine wrinkles: what the finer cloth has beyond the smooth one
    u=np.load(K+f'/drape_{FI_}.npz'); u1,uq=u['P'][-1],u['Q']; from scipy.sparse import coo_matrix; E=np.concatenate([uq[:,[i,(i+1)%4]] for i in range(4)]); A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(u1),)*2).tocsr(); A.data[:]=1; Dg=np.asarray(A.sum(1)).ravel(); lo=u1.copy()
    for _ in range(14): lo=.4*lo+.6*(A@lo)/Dg[:,None]
    fine=((u1-lo)*vn(lo,tris(uq))).sum(1); lo2=fine.copy()
    for _ in range(20): lo2=.4*lo2+.6*(A@lo2)/Dg
    fine=fine-lo2
    for _ in range(4): fine=.4*fine+.6*(A@fine)/Dg          # the solver's own noise from one corner to the next
    fine=.0035*np.tanh(fine/.0035); f3,q3=many(np.repeat(fine[:,None],3,1),uq,2); fw=at(f3,q3,*child(q,s,t,nq,3))[:,0]; print('fine wrinkles mm',np.round(np.quantile(fine,[.02,.5,.98])*1000,2))
    h,col,soft=detail(C,P0,L[q]); h=h+fw*float(os.environ.get('FINEK','.55')); H=np.zeros((S,S)); H[m]=h; H=pad(H,m); H=gf(H,.45); hu=np.zeros_like(H); hv=np.zeros_like(H); hu[:,1:-1]=(H[:,2:]-H[:,:-2])/2*S; hv[1:-1]=(H[2:]-H[:-2])/2*S
    # texels next to an island's edge see padding on one side: take the slope from inside
    inn=edt(m)>1.6; hu=np.where(m&inn,hu,0); hv=np.where(m&inn,hv,0); iy,ix=edt(~(m&inn),return_distances=False,return_indices=True); hu,hv=hu[iy,ix],hv[iy,ix]
    VL,NL=P[k0][src],N[k0][src]; n=nz((NL[F[T]]*b[...,None]).sum(1)); e1,e2,d1,d2=[a[T] for a in frames(VL,None,uv,F)]; J=(n*np.cross(e1,e2)).sum(1)[:,None]; q1,q0=np.cross(e2,n),np.cross(n,e1); gu,gv=(q1*d1[:,:1]+q0*d2[:,:1])/J,(q1*d1[:,1:]+q0*d2[:,1:])/J
    Nd=nz(Nf-(hu[m][:,None]*gu+hv[m][:,None]*gv)); tT,tB=tangents(VL,uv,F,T,n); M=to_tangent(tT,tB,n,Nd); M[M[:,2]<.15,2]=.15; M=nz(M); im=np.zeros((S,S,3)); im[m]=M*.5+.5; im=pad(im,m)
    # occlusion inside the folds, at a quarter of the size, averaged over three steering angles so that no arm is burnt in
    R=S//4; t2,b2=raster(uv,F,R,R); m2=t2>=0; T2=t2[m2]; w2=b2[m2].astype(float); acc=0
    for kk in (k0-2,k0,k0+2):
        S2,q2=many(d['P'][kk],Q,1); vv,nn=P[kk][src],N[kk][src]; pp=(vv[F[T2]]*w2[...,None]).sum(1); no=nz((nn[F[T2]]*w2[...,None]).sum(1)); acc=acc+ao(pp+no*.001,no,(S2,tris(q2)),n=56,far=.10,bias=.002,seed=kk)/3
    O=np.zeros((R,R)); O[m2]=acc; O=pad(O,m2); O=gf(O,.6); import cv2; O=cv2.resize(O.astype('f4'),(S,S),interpolation=cv2.INTER_CUBIC); cav=np.clip(1-(gf(H,3.)-H)/.0013*.35,.55,1.12); dirt=1+.05*noise(P0,23.,1)+.03*noise(P0,71.,2); c=np.zeros((S,S,3)); c[m]=col*dirt[:,None]*(np.clip(O[m],0,1)**.8)[:,None]*cav[m][:,None]; c=pad(c,m)
    # bones and weights
    np.savez(K+'/suit.npz',P=P,N=N,src=src,F=F,uv=uv,W=Wt,keys=keys,L=L,Q=Q,Q2=Q2); np.save(K+'/suit_n.npy',im.astype('f4')); np.save(K+'/suit_c.npy',c.astype('f4')); print('occlusion',np.round(np.quantile(acc,[.02,.25,.5,.9]),2))
    print('jpg kB: normal',jpg(K+'/suit_n.jpg',im,int(os.environ.get('SUITQ',80)))//1000,'colour',jpg(K+'/suit_c.jpg',srgb(c),82,2)//1000)
if __name__=='__main__': build()
