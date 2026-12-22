"""nose panel, headlamps, slatted strip, lower fascia, flap, blades, side vents, corner panels, splitter (wheel frame, mm)"""
from panels import *; from badges import *; from skin import closest
from scipy.interpolate import PchipInterpolator as PC, make_splprep; import json,ba
SK=pickle.load(open('skin.pkl','rb')); FC=pickle.load(open('front_curves.pkl','rb')); P1={k:np.array(v) for k,v in json.load(open('front1.json')).items()}; SL=np.load('slots.npy'); CAMS=json.load(open('fit.json'))['C']
d=lambda y,z:np.array([0,y,z],float); bs=lambda n:SK['body']['V'][np.array(SK['body']['ids'][n])]
P1.update(B1=np.array([452,-826,133.]),B2=np.array([664,-792,-94.]),B3=np.array([575,-729,127.]),B4=np.array([800,-641,-50.]))
def sm(P,n=80,s=None): P=np.asarray(P,float); return make_splprep(P.T,s=len(P)*(.6 if s is None else s))[0](np.linspace(0,1,n)).T
yx=lambda C:(lambda x:np.interp(x,C[:,0],C[:,1]),lambda x:np.interp(x,C[:,0],C[:,2]))
def out(v,f,dr): 
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]).sum(0); return f if n@np.asarray(dr,float)>0 else f[:,::-1]
def put(M,mat,R,dr,node='shell',mir=True,deg=35,**k): v,f=grid(np.asarray(R)); M.add(node,mat,v,out(v,f,dr),mir=mir,deg=deg,**k)
def nose(M):
    """black panel between the lamps and the lamp lenses in the same surface"""
    T=bs('bnF'); T=T[np.argsort(T[:,0])]; B=sm(FC['stT'],120); B[0,0]=0; ty,tz=yx(T); by,bz=yx(B); XE=868.
    def S(x,t,off=0.):
        x,t=np.broadcast_arrays(np.asarray(x,float),np.asarray(t,float)); t_=np.stack([x,ty(x)+1.5,tz(x)-5.],-1); b=np.stack([x,by(x),bz(x)+1.5],-1); P=t_*(1-t[...,None])+b*t[...,None]; n=unit(np.stack([np.interp(x,[0,428,700,868],[0,.12,.9,2.2]),-np.ones_like(x),.32+0*x],-1)); return P+n*(5*np.sin(np.pi*t)*np.interp(x,[0,840,880],[1,1,.2])+off)[...,None]
    t=np.linspace(0,1,9); g=lambda a,b,n:S(np.linspace(a,b,n)[:,None],t[None],0)
    v,f=grid(S(np.linspace(-426.5,426.5,61)[:,None]*0+np.abs(np.linspace(-426.5,426.5,61))[:,None],t[None])*1.); xx=np.repeat(np.linspace(-426.5,426.5,61),9); v[:,0]=xx; f=out(v,f,(0,-1,0)); n=corner(v,f,{}); v,f,n=panel(v,f,n,gap=0,r=1.2,depth=9.); M.add('shell','x_gloss',v,f,N=n)
    v,f=grid(g(429.5,XE,46)); M.add('lamps','x_lens',v,out(v,f,(0,-1,0)),mir=True,deg=60)
    # rim of the lens and dark box behind it
    rim=[S(np.linspace(429.5,XE,46),0*np.ones(46)),S(np.linspace(429.5,XE,46),0*np.ones(46),-26)]; put(M,'x_lampback',rim,(0,0,-1),'lamps'); rim=[S(np.linspace(429.5,XE,46),np.ones(46)),S(np.linspace(429.5,XE,46),np.ones(46),-26)]; put(M,'x_lampback',rim,(0,0,1),'lamps')
    put(M,'x_gloss',[S(np.full(9,428.),t,-1.),S(np.full(9,428.),t,-14)],(1,0,0))
    # camera and N badge (car's right)
    o=S(0.,.28); M.add('shell','x_black',*lathe([(0,1.6),(5,1.6),(5.6,1),(6,0),(12,0),(12.6,-.6),(12.6,-4)],o+d(-.6,0),(0,-1,.3),32))
    r,q=ba.rays(CAMS['S02'],np.array([[605.6,577.7]])); x=-(r+q[0]*((-790-r[1])/q[0,1]))[0]; z=(r+q[0]*((-790-r[1])/q[0,1]))[2]; t_=np.interp(z,[bz(x),tz(x)][::1],[1,0]); o=S(x,t_)*[-1,1,1]; nn=np.cross(S(x+5,t_)-S(x-5,t_),S(x,t_-.1)-S(x,t_+.1)); nn=nn*np.sign(-nn[1])*[-1,1,1]; N_=nbadge(64.)
    for k,m in (('sil','x_cut'),('red','x_red'),('bar','x_black')): plate(M,'shell',m,N_[k],o,nn,t=2.6 if k=='sil' else 1.8,sink=3,r=.6)
    lamp(M,S,ty,tz,by,bz)
    return S
def lamp(M,S,ty,tz,by,bz):
    """two lit U shapes at their measured depth, pixel walls between them, projector boxes"""
    def U(a,b,z0,z1,lw,rw,h,dep=26,tilt=0.):
        """a,b = lower corners (x,y) left/right"""
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); u=np.r_[(b-a)/L,0]; n=np.array([u[1],-u[0],0.]); n=n*np.sign(-n[1]); W=np.stack([u,[0,0,1.],n]); g=Polygon([(0,0),(L,0),(L,z1-z0),(L-rw,z1-z0),(L-rw,h),(lw,h),(lw,z1-z0),(0,z1-z0)]); O=np.r_[a,z0]
        v,f=slab(np.array(g.exterior.coords)[:-1],O,W,dep,.8,k=1); M.add('lamps','x_drl',v,out(v,f,n),mir=True,deg=30)
        # recessed dark box inside the U with a lens unit
        w,hh=L-lw-rw,z1-z0-h; q=lambda x,y,z:O+u*x+np.array([0,0,1.])*y+n*z; r0=np.array([q(lw,h,1-dep),q(L-rw,h,1-dep),q(L-rw,z1-z0+14,1-dep),q(lw,z1-z0+14,1-dep)]); r1=np.array([q(lw+4,h+4,-62),q(L-rw-4,h+4,-62),q(L-rw-4,z1-z0+12,-62),q(lw+4,z1-z0+12,-62)]); v,f=grid(np.array([r0,r1]),cu=True); M.add('lamps','x_lampback',v,np.vstack([f,f[:,::-1]]),mir=True,deg=20); v=r1; M.add('lamps','x_lampback',v,out(v,np.array([(0,1,2),(0,2,3)]),n),mir=True)
        c=q(lw+w/2,h+hh*.52,-50); pw=min(w*.62,86); fr=box(-pw/2,-hh*.36,pw/2,hh*.36).buffer(-2).buffer(2); v,f=slab(np.array(fr.exterior.coords)[:-1],c,W,12,1.5); M.add('lamps','x_lampgrid',v,out(v,f,n),mir=True)
        k=2 if pw<70 else 3
        for i in range(k): cc=c+u*((i-(k-1)/2)*pw/k*.94)+n*1.; ph=np.linspace(-.5,.5,7); R_=[cc+u*(np.sin(p_)*pw/k*.8)+n*(np.cos(p_)-np.cos(.5))*pw/k*1.4+np.array([0,0,1.])[None]*np.array([[-hh*.27],[hh*.27]]) for p_ in ph]; v,f=grid(np.array(R_)); M.add('lamps','x_projector',v,out(v,f,n),mir=True,deg=60)
    U((446,-677),(631,-682),357,421,24,23,20.5,dep=20); U((656,-481),(843,-469),369,430,24,22,21,dep=26)
    def wall(p,q,z0,z1,nx,nz,flip=False):
        """pixel wall: small raised squares on a plane from p to q"""
        p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); u=np.r_[(q-p)/L,0]; n=np.array([u[1],-u[0],0.]); n=n if n[0]*(-1 if flip else 1)>0 else -n; V=[];F=[]
        for i in range(nx):
            for j in range(nz):
                x0,x1=(i+.07)*L/nx,(i+.93)*L/nx; a0,b0=(z0[0]*(1-(i+.5)/nx)+z0[1]*(i+.5)/nx),(z1[0]*(1-(i+.5)/nx)+z1[1]*(i+.5)/nx); y0,y1=a0+(b0-a0)*(j+.07)/nz,a0+(b0-a0)*(j+.93)/nz; c_=lambda e,h:[np.r_[p,0]+u*x+np.array([0,0,y])+n*h for x,y in ((x0+e,y0+e),(x1-e,y0+e),(x1-e,y1-e),(x0+e,y1-e))]; o=len(V); V+=c_(0,0)+c_(.9,1.6); F+=[(o+4,o+5,o+6),(o+4,o+6,o+7)]
                for k in range(4): m=(k+1)%4; F+=[(o+k,o+m,o+4+m),(o+k,o+4+m,o+4+k)]
        V=np.array(V); F=np.array(F); 
        c=np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]]); F=F if c@n>0 else F[:,::-1]; M.add('lamps','x_lampgrid',V,F,mir=True,deg=20)
        B=np.array([np.r_[p,z0[0]-3],np.r_[q,z0[1]-3],np.r_[q,z1[1]+3],np.r_[p,z1[0]+3]])-n*.5; M.add('lamps','x_lampback',B,out(B,np.array([(0,1,2),(0,2,3)]),n),mir=True)
    wall((633,-663),(654,-470),(352,360),(424,431),20,10); wall((445,-680),(434,-748),(350,342),(420,419),7,9)
    # floor: bright lip under the outer U, dark shelf under the inner one; back wall
    x=np.linspace(431,640,20); put(M,'x_lampback',[np.stack([x,by(x)+3,bz(x)+3],1),np.stack([x,np.interp(x,[431,446,633],[-685,-677,-650])+0,np.full(20,351.)],1)],(0,0,1),'lamps',deg=20)
    x=np.linspace(640,656,3); put(M,'x_lampback',[np.stack([x,by(x)+3,bz(x)+3],1),np.stack([x,[-640,-560,-484],[352,357,362.]],1)],(0,0,1),'lamps')
    x=np.linspace(656,846,16); y2=np.interp(x,[656,843],[-486,-455]); put(M,'x_lampgrid',[np.stack([x,np.minimum(by(x)+4,y2-1),bz(x)+4],1),np.stack([x,y2,np.full(16,367.)],1)],(0,0,1),'lamps',deg=20)
    x=np.linspace(431,868,40); zb=np.interp(x,[431,868],[424,440]); put(M,'x_lampback',[np.stack([x,ty(x)+4,tz(x)-7],1),np.stack([x,np.interp(x,[431,446,633,655,843,868],[-690,-677,-650,-486,-455,-400]),np.interp(x,[431,633,656,868],[424,424,433,441])],1)],(0,0,-1),'lamps')
    # outer end: dark trim with the small fin
    a=np.array([[845,-456,368],[846,-456,434]]); b=np.array([[866,-420,386],[868,-420,440]]); put(M,'x_lampback',[a,b],(-.3,-1,0),'lamps')
    x=np.array([850,861,871.]); put(M,'x_silver',[np.stack([x,[-448,-425,-398],[432,435.5,440]],1),np.stack([x,[-452,-429,-398],[429.5,434,440]],1)],(0,-1,0),'lamps')
def strip(M):
    """the slatted strip that runs round under the lamps"""
    T=sm(FC['stT'],200); lat=bs('lat'); lat=lat if lat[0,2]<lat[-1,2] else lat[::-1]; B=np.vstack([sm(FC['stB'],60)[:-1],lat]); B=sm(B,240,.3); T[0,0]=B[0,0]=0
    ix=lambda C,x:np.interp(x,C[:,0],np.linspace(0,1,len(C))); at=lambda C,u:np.stack([np.interp(u,np.linspace(0,1,len(C)),C[:,i]) for i in range(3)],-1)
    k=40; uT,uB=ix(T,730.),ix(B,741.)
    def pr(a):
        """a in 0..1.4: 0..1 = x 0..735, beyond = round the lamp's end"""
        a=np.asarray(a,float); x=np.minimum(a,1)*735; ut=np.where(a<=1,ix(T,x),uT+(a-1)/.4*(1-uT)); ub=np.where(a<=1,ix(B,x*1.008),uB+(a-1)/.4*(1-uB)); return at(T,ut),at(B,ub)
    ut0,ub0=ix(T,735.),ix(B,741.); uT,uB=ut0,ub0
    def S(a,t,off=0.):
        a,t=np.broadcast_arrays(np.asarray(a,float),np.asarray(t,float)); p,q=pr(a); q=q+np.stack([0*a,0*a+1.,0*a+2.],-1); P=p*(1-t[...,None])+q*t[...,None]; e=1e-2; p1,q1=pr(np.minimum(a+e,1.4)); p0,q0=pr(np.maximum(a-e,0)); tg=unit((p1+q1)-(p0+q0)); w=q-p; n=unit(np.cross(tg,w)); n=n*np.where((n@np.array([.5,-1,.5]))>0,1,-1)[...,None]; wd=np.linalg.norm(w,axis=-1); return P+n*((.09*wd)*4*t*(1-t)+off)[...,None]
    # plate with slots in (a,t): unit a = 735 mm, t scaled to 62 mm so that triangles are regular
    KA,KT=735.,62.; L=[]; xs=np.array([s[0] for s in SL]); W=3.75
    for i,x in enumerate(xs): 
        a=x*KA/735; sh=np.interp(x,[0,500,700],[0,1.5,4.]); t0,t1=np.interp(x,[0,600,701],[.10,.12,.14])*KT,np.interp(x,[0,600,701],[.84,.82,.80])*KT; q=np.array([(a-W-sh,t0),(a+W-sh,t0),(a+W+sh,t1),(a-W+sh,t1)]); L.append(rnd2(q,1.7,2))
    x0=16.2; n1=34; top=[(x,0) for x in np.linspace(x0,KA,n1)]+[(x,0) for x in np.linspace(KA,1.4*KA,26)[1:]]; bot=[(x,KT) for x in np.linspace(1.4*KA,KA,26)]+[(x,KT) for x in np.linspace(KA,x0,n1)[1:]]; sideE=[(1.4*KA,KT*s) for s in (.33,.67)]; sideI=[(x0,KT*s) for s in (.67,.33)]; outl=np.array(top+sideE+bot+sideI,float)
    v,f=tri2([outl]+[l[::-1] for l in L],15); mp=lambda v,off=0.:S(v[:,0]/KA,v[:,1]/KT,off); V=mp(v); f=out(V,f,(.3,-1,.3)); n=vn_(V,f); 
    # rims: outer edge rounded back, slot walls
    M_=[(V,f,n)]; 
    e=outl; R0=mp(e); lo=[R0]; N0=[n[:len(e)]]; inw=np.zeros_like(R0); cen=mp(np.c_[e[:,0],np.where(e[:,1]<1,3,np.where(e[:,1]>KT-1,KT-3,e[:,1]))]); dd=unit(R0-cen); r=2.2
    for an in np.radians([30,60,90]): lo.append(R0+dd*r*np.sin(an)-N0[0]*r*(1-np.cos(an))); N0.append(unit(N0[0]*np.cos(an)+dd*np.sin(an)))
    lo.append(R0+dd*r-N0[0]*12); N0.append(dd); g,h=grid(np.array(lo),cu=True); nn=np.array(N0).reshape(-1,3); fn=np.cross(g[h[:,1]]-g[h[:,0]],g[h[:,2]]-g[h[:,0]]); h=np.where(((fn*nn[h].sum(1)).sum(1)<0)[:,None],h[:,::-1],h); M_.append((g,h,nn))
    for l in L:
        a=mp(l); m=len(l); c=l.mean(0); nr=n[len(outl):][:0]; nv=np.array([n[np.linalg.norm(v-q,axis=1).argmin()] for q in l]); ce=mp(c[None])[0]; di=ce-a; di=unit(di-nv*(di*nv).sum(1)[:,None]); wd_=[a,a+di*.5-nv*.5,a+di*.7-nv*11]; g,h=grid(np.array(wd_),cu=True); nn=np.vstack([unit(nv+di),di,di]); fn=np.cross(g[h[:,1]]-g[h[:,0]],g[h[:,2]]-g[h[:,0]]); h=np.where(((fn*nn[h].sum(1)).sum(1)<0)[:,None],h[:,::-1],h); M_.append((g,h,nn))
    o=0; VV=[];FF=[];NN=[]
    for a,b,c in M_: VV.append(a);FF.append(b+o);NN.append(c);o+=len(a)
    M.add('shell','x_satin',np.vstack(VV),np.vstack(FF),N=np.vstack(NN),mir=True)
    a=np.linspace(0,1.02,40)[:,None]; put(M,'x_dark',S(a,np.linspace(.02,.98,5)[None],-9.),(0,-1,.4))
    # orange centre piece
    xs=np.linspace(-15,15,5); t=np.linspace(0,1,9); G=S(np.abs(xs)[:,None]/735,t[None],.8); G[:,:,0]=xs[:,None]; v,f=grid(G); f=out(v,f,(0,-1,.4)); v,f,n=panel(v,f,corner(v,f,{}),gap=.2,r=1.2,depth=10); M.add('shell','x_accent',v,f,N=n)
    return S,B
def rnd2(P,r,n=2):
    from loops import rnd; return rnd(np.asarray(P,float),r,n)
def vn_(V,F): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; return unit(N)
def fascia(M):
    U=sm(FC['stB'],60); U[0,0]=0; m=sm(FC['fsM'],60,3.); m[0,0]=0; L=sm(FC['fsB'],60,3.); L[0,0]=0; n=60; s=np.linspace(0,1,n); at=lambda C,x:np.stack([x,np.interp(x,C[:,0],C[:,1]),np.interp(x,C[:,0],C[:,2])],1); u=at(U,s*703)+d(5,-3); md=at(m,s*791); lo=at(L,s*794); md[-1]=lo[-1]+[-3,-2,6]; w=np.clip((s-.86)/.14,0,1)[:,None]; md=md*(1-w)+(lo+d(-6,10))*w
    rw=[]
    for t in np.linspace(0,1,9): P=u*(1-t)+md*t; b=7*np.sin(np.pi*t)*(1-.6*s); rw.append(P+np.stack([b*.25*s,-b,0*b],1))
    rw+=[md+d(1.2,-3),md*.5+lo*.5+d(0,-2.),lo,lo+d(5,.5),lo+d(75,4)]; G=np.array(rw); ex=[]; f1=bs('fa1'); f1=f1[np.argsort(f1[:,2])]
    for r in G: e=r[-1]; q=np.array([np.interp(e[2],f1[:,2],f1[:,0]),np.interp(e[2],f1[:,2],f1[:,1]),e[2]]); k=max(q[1]-e[1],0); ex.append([e*.5+q*.5+[1.,-1.5,0],q+[-2.2,1.5,0],q+[-6,12,0],q+[-40,60,0]])
    G0=G; G=np.concatenate([G,np.array(ex)],1); full=np.concatenate([(G[:,::-1]*[-1,1,1]),G[:,1:]],1); v,f=grid(full); M.add('shell','x_gloss',v,out(v,f[:2*full.shape[1]*8],(0,-1,0)) if 0 else (f if np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])[1]<0 else f[:,::-1]),deg=32)
    # plate and sensors
    w,h=260/.988,55.5; pc=np.array([0,-889,171.]); pn=np.array([0,-1,.04]); blank(M,'x_plate_f',pc,pn,-1); plate(M,'shell','x_gloss',box(-w-4,-h-4,w+4,h+4).buffer(-5).buffer(5).difference(box(-w-.3,-h-.3,w+.3,h+.3)),pc,pn,t=2.2,sink=7,r=.6); plate(M,'shell','x_black',box(-w+30,-h+8,w-30,h-12),pc+d(6,0),pn,t=1.,sink=40,r=.5)
    for x in (338,600):
        t=.62; i=np.argmin(abs(s*745-x)); o=G[5,i]; n_=np.cross(G[5,i+1]-G[5,i-1],G[6,i]-G[4,i]); n_=n_*np.sign(-n_[1])
        for sg in (1,-1): M.add('shell','x_black',*lathe([(0,1.6),(7.5,1.6),(8,1.2),(8,-1),(9.2,-1),(9.6,.6),(12,.3),(12.4,-2)],o*[sg,1,1],n_*[sg,1,1],28))
    return G
def flap(M):
    """recess with the shutter tiles"""
    r,q=ba.rays(CAMS['S02'],np.array([[723,700],[789,700],[855,700],[920,700],[985,700]],float)); Y=-772.; X_=[(r+a*((Y-r[1])/a[1]))[0] for a in q]; zz=lambda v:(r+(lambda a:a*((Y-r[1])/a[1]))(ba.rays(CAMS['S02'],np.array([[789.,v]]))[1][0]))[2]
    w=X_[2]-X_[1]; c=(X_[0]+X_[1])/2*0; ed=[-w/2,w/2,w*1.5,w*2.5,w*3.5]; zb=zz(742.5); p=(zz(699.5)-zz(721)); T0=zz(699.5); T1=zz(688.5)
    for j,(a,b) in enumerate([(0,ed[1])]+[(ed[i],ed[i+1]) for i in range(1,4)]):
        z0=T0 if j%2==0 else T1; ys=lambda x:Y+22*(x/540)**2; b_=min(b,560)
        for k in range(-2,5):
            hi,lo=z0-p*k,z0-p*(k+1); hi=min(hi,150); lo=max(lo,zb-4)
            if hi-lo<6: continue
            xs=np.linspace(a+(1.6 if j else 0),b_-1.6,6); g=[np.stack([xs,ys(xs)+y,np.full(6,z)],1) for y,z in ((34,hi+8),(8,hi-1),(4,hi-4),(-3,lo+9),(-9,lo+4),(-9,lo+1.),(-2,lo),(14,lo+1))]; put(M,'x_gloss',g,(0,-1,0),deg=28)
            for xe,sx in ((a+1.6,-1),(b_-1.6,1)):
                if j or sx>0: e=np.array([q_[0 if sx<0 else -1] for q_ in g]); put(M,'x_black',[e,e+d(26,0)],(sx,0,0))
    put(M,'x_dark',[np.stack([x,Y+40+22*(x/540)**2,np.full(12,z)],1) for z,x in ((160,np.linspace(0,556,12)),(-60,np.linspace(0,632,12)))],(0,-1,0)); put(M,'x_dark',np.array([[[535,-742,-20],[640,-742,-20]],[[565,-748,-126],[690,-742,-126]]],float),(0,-1,0))
    return zb
def blades(M):
    """satin blade from the fascia down and outwards, side vents, corner panel with its air slot"""
    B1,B2,B3,B4,B2b,B5=[P1[k] for k in ('B1','B2','B3','B4','B2b','B5')]; cpBl,cpBf,cpBm,cpBR,cpTL,cpTR,cpR1=[P1[k] for k in ('cpBl','cpBf','cpBm','cpBR','cpTL','cpTR','cpR1')]
    t=np.linspace(0,1,14)[:,None]; bow=lambda n:np.sin(np.pi*t)*n
    e0=(B1+d(8,8))*(1-t)+B2*t; e1=(B3+d(8,8))*(1-t)+B4*t; mid=(e0+e1)/2+np.array([5,-7,0]); R_=[e0+np.array([-13,62,4]),e0+np.array([-3,10,0]),e0+np.array([-.4,1.6,0]),e0+np.array([1.6,-.6,.4]),e0*.8+e1*.2+[2,-3.5,0],mid*.5+(e0+e1)/2*.5,e0*.2+e1*.8+[2,-3,0],e1+[-1.5,-1,-.5],e1+[1,1.,.3],e1+np.array([1,14,0]),e1+np.array([-22,95,0])]; put(M,'x_satin',R_,(.4,-1,.2),deg=40)
    # foot: from the fold B2-B4 outwards; its outer end turns into the corner panel
    q=np.linspace(0,1,14)[:,None]; bcv=lambda a,b,k:a*(1-q)+b*q+np.outer(4*q[:,0]*(1-q[:,0]),k); KL=P1['Kl']; Ko=np.array([892,-600,-84.]); lo=bcv(B2,Ko,[24,-22,0.]); hi=bcv(B4,cpBl+[-8,2,1],[4,-2,0]); foot=[lo+d(34,-2),lo+d(4,-3.),lo+d(.6,-1.6),lo+[0,-.6,1.2],lo*.72+hi*.28+d(-3,1),lo*.4+hi*.6+d(-2,2),lo*.1+hi*.9+d(-1,1.5),hi,hi+d(4,1),hi+np.array([-25,75,2])]; put(M,'x_satin',foot,(.3,-.6,.7),deg=40)
    # side vents: back wall and three shelves
    fa=bs('fa1'); fa=fa if fa[0,2]>fa[-1,2] else fa[::-1]; fz=lambda z:np.stack([np.interp(-z,-fa[:,2],fa[:,0]),np.interp(-z,-fa[:,2],fa[:,1])],-1)
    def shelf(z,dz=5):
        s=np.clip((B3[2]-z)/(B3[2]-B4[2]),0,1); a=B3*(1-s)+B4*s; b=fz(np.array([max(z,37.)]))[0]; b=np.array([b[0]-2,b[1]+(0 if z>37 else (37-z)*-.0),z]); a=np.array([a[0]-4,a[1]+12,z]); m=9; k=np.linspace(0,1,m)[:,None]; fr=a*(1-k)+b*k+np.outer(np.sin(np.pi*k[:,0]),[0,6,0]); bk=fr+np.array([-10,120,6]); put(M,'x_gloss',[fr+d(9,dz*.55),fr+d(3,dz*.5),fr+d(0,dz*.2),fr+d(0,-dz*.3),fr+d(3,-dz*.5),bk+d(0,-dz)],(0,-1,0),deg=30); put(M,'x_black',[bk,fr+d(9,dz*.55)],(0,0,1),deg=30)
    for z in (124,76.5,26.5): shelf(z)
    w=np.array([[[430,-640,z],[640,-600,z],[790,-540,z],[850,-470,z],[900,-400,z]] for z in (320,-120)],float); put(M,'x_dark',w,(0,-1,0)); pt=np.array([[x_,-790+.0004*(x_-540)**2+0*x_,140.] for x_ in (440,540,640)]); k_=fz(np.array([150.]))[0]; put(M,'x_gloss',[[ [560,-730,134],[640,-700,137],[720,-670,142],[k_[0]-4,k_[1]+6,146]],[[560,-600,150],[640,-590,150],[720,-560,150],[790,-540,150]]],(0,0,-1))
    # inner face behind the painted corner and the black edge that carries on below it
    a=np.array([[p_[0],p_[1],z] for z,p_ in zip(np.linspace(300,38,14),fz(np.linspace(300,38,14)))]); put(M,'x_black',[a+[-3,4,0],a+[-30,70,0]],(-1,-.4,0)); e=np.array([[876,-576,36],[872,-575,0],[868,-573,-44.]]); put(M,'x_gloss',[e+[-9,40,0],e+[-5,3,0],e+[0,0,0],e+[4,6,0],e+[-6,60,0]],(0,-1,0),deg=40)
    # corner panel: measured inner and outer edges, foot corner Q
    IN=P1['cpIN']; OUTb=P1['cpOUT']; Q=np.array([893,-561,-90.]); IN=np.vstack([[934,-435,224],IN[1:-1],cpBl]); lp=fill([resamp(np.vstack([OUTb[:1],IN[:1]]),h=20),resamp(IN,h=20),np.vstack([cpBl,Ko]),np.vstack([Ko,Q]),resamp(np.vstack([Q,cpBm]),h=20),np.vstack([cpBm,OUTb[-1:]]),resamp(OUTb,h=20)[::-1]],pj((.9,-.45,0)),17,wc=20.); c=np.cross(lp.V[lp.F[:,1]]-lp.V[lp.F[:,0]],lp.V[lp.F[:,2]]-lp.V[lp.F[:,0]]).sum(0); f=lp.F if c[0]>0 else lp.F[:,::-1]; v,f,n=panel(lp.V,f,corner(lp.V,f,{}),gap=0.,r=3.,depth=24.); M.add('shell','x_satin',v,f,N=n,mir=True)
    IN=resamp(IN,n=20)
    for sg in (1,-1): M.add('shell','x_black',*lathe([(0,1.6),(7.5,1.6),(8,1.2),(8,-1),(9.2,-1),(9.6,.6),(12,.3),(12.4,-2)],P1['cpS']*[sg,1,1]+[2.5*sg,0,0],(sg,-.25,0),28))
    # slot between the painted corner and the panel
    fo=bs('fa2'); fo=fo if fo[0,2]>fo[-1,2] else fo[::-1]; fo=resamp(fo,n=20); put(M,'x_black',[fo+[-2,2,-2],fo+[-24,34,-4],IN+[-28,24,0],IN+[-2,3,0]],(1,-.3,0),deg=30)
    top=np.array([fo[0]+[-2,2,-2],[932,-400,240],cpTR+[-3,4,8]]); t2=np.array([IN[0]+[-6,3,-2],[937,-395,224],cpTR+[-6,4,-6]]); put(M,'x_black',[top+[-30,2,46],top+[-16,1,16],top,(top+t2)/2+[-22,10,0],t2],(1,0,0),deg=30)
    return lo
def splitter(M,lo,zb):
    cpBm,cpBR,cpBf=P1['cpBm'],P1['cpBR'],P1['cpBf']; T=sm(FC['lpT'],160,2.); B=sm(FC['lpB'],160,2.); T[0,0]=B[0,0]=0; n=70
    st=sm(FC['spT'],40,2.)+d(-12,0); st[0,0]=0; E_=P1['upE']; up=np.vstack([st[st[:,0]<515],[[523,-826,-34.5],[550,-824,-73],[577,-822,-111.8],[664,-788,-112],[760,-716,-112.5],[830,-650,-112]],E_]); 
    s=np.linspace(0,1,n); e=np.sort(np.r_[np.linspace(0,938,n-3),523,550,577]); at=lambda C,x:np.stack([x,np.interp(x,C[:,0],C[:,1]),np.interp(x,C[:,0],C[:,2])],1); o_=np.argsort(up[:,0],kind='stable'); up=up[o_]; x=e; u=at(up,x); l=at(T,x)+d(0,1.5); m_=(u+l)/2; bulge=np.interp(x,[0,560,700,880,938],[0,0,1,3,4]); 
    kb=np.clip(np.minimum((x-505)/18,(600-x)/20),0,1)[:,None]; ks=np.clip((x-640)/200,0,1)[:,None]; W=[(u+d(60,3)*(1-kb)+np.array([34,56,4])*kb)*(1-ks)+(u+[-58,14,3])*ks,(u+d(4,1))*(1-ks)+(u+[-3,2.5,1])*ks,u+d(1,0),u+d(0,-1)]+[u*(1-t)+l*t+np.stack([0*x,-bulge*np.sin(np.pi*t),0*x],1) for t in (.12,.25,.5,.75,.92)]+[l,l+d(5,0)]
    # opening for the pockets: cut the band between two lines out of the face, x from 18 to 547
    pT,pB=sm(FC['pkT'],40,2.)+d(-10,0),sm(FC['pkB'],40,2.)+d(-7,0)
    Yf=face(M,u,l,pT,pB,x); kd=(x>523)&(x<=577); du=Yf(x[kd],u[kd,2])-u[kd,1]
    for w in W[:4]: w[kd,1]+=du
    put(M,'x_gloss',W[:4],(0,-.3,1),deg=30); k_=x>=577; put(M,'x_gloss',[w[k_] for w in W[3:]],(0,-1,.2),deg=40)
    # orange strip, proud of the splitter, joint at 661
    for a,b in ((0,660.6),(661.4,938)):
        xs=np.linspace(a,b,int((b-a)/14)+2); p=at(T,xs); q=at(B,xs); nx=np.interp(xs,[0,400,700,938],[0,.12,.7,1.2]); o=unit(np.stack([nx,-np.ones_like(nx),0*nx],1)); put(M,'x_accent',[p-o*8,p+o*1.5+d(0,-.3),p+o*2.8+d(0,-1.6),q+o*2.8+d(0,1.6),q+o*1.5+d(0,.3),q-o*8],(0,-1,0),deg=50)
    # underside
    q=at(B,x); sp=at(sm(FC['spB'],80,3.),np.minimum(x,936)); o=unit(np.stack([np.interp(x,[0,400,700,938],[0,.12,.7,1.2]),-np.ones(n),0*x],1)); put(M,'x_black',[q-o*1+d(0,.5),q*.6+sp*.4-d(0,6)-0*o,q*.2+sp*.8-d(0,3),sp,sp*[.97,1,1]+d(60,3),sp*[.94,1,1]+d(110,6)],(0,-.4,-1),deg=45)
    x_=np.linspace(560,900,24); a=at(up,x_); lo_=np.stack([np.interp(x_,lo[:,0],lo[:,i]) for i in range(3)],1); lo_[:,0]=x_; put(M,'x_black',[a+d(1,.5),a+d(38,3),lo_+d(36,-1)],(0,-1,0))
    # floor between splitter edge and shutters
    x=np.linspace(0,560,20); a=at(up,x)+d(3,1); put(M,'x_black',[a,np.stack([x,np.full(20,-735.),np.full(20,zb-8)],1)],(0,0,1))
def face(M,u,l,pT,pB,x):
    """front face of the splitter for x<575 with the two pockets"""
    from shapely.geometry import Polygon as PG
    at=lambda C,x:np.stack([x,np.interp(x,C[:,0],C[:,1]),np.interp(x,C[:,0],C[:,2])],1); X1=577.
    uz=lambda x:np.interp(x,u[:,0],u[:,2]); lz=lambda x:np.interp(x,l[:,0],l[:,2]); uy=lambda x:np.interp(x,u[:,0],u[:,1]); ly=lambda x:np.interp(x,l[:,0],l[:,1])
    ut=lambda x:np.interp(np.minimum(x,515),u[:,0],u[:,2]); uv=lambda x:np.interp(np.minimum(x,523),u[:,0],u[:,1])
    def Y(x,z): t=(ut(x)-z)/(ut(x)-lz(x)); a=np.interp(x,pT[:,0],pT[:,1]); b=np.interp(x,pB[:,0],pB[:,1]); ta=.10; tb=np.interp(x,[0,547],[.80,.84]); return np.where(t<ta,uv(x)+(a-uv(x))*np.clip(t,0,1)/ta,np.where(t<tb,a+(b-a)*(t-ta)/(tb-ta),b+(ly(x)-b)*(np.minimum(t,1)-tb)/(1-tb)))
    xs=np.sort(np.r_[np.linspace(0,X1,44),523.]); o=np.vstack([np.c_[xs,uz(xs)],np.c_[xs,lz(xs)][::-1],[(0,lz(0)+(uz(0)-lz(0))*k) for k in (.1,.19,.3,.45,.6,.75,.88,.91)]])
    hx0,hx1=np.linspace(9,514,30),np.linspace(547,9,30); h=np.vstack([np.c_[hx0,np.interp(hx0,pT[:,0],pT[:,2])],np.c_[hx1,np.interp(hx1,pB[:,0],pB[:,2])]]); hp=PG(h).buffer(-9).buffer(9); h=np.array(hp.exterior.coords)[:-1]; h=resamp(np.vstack([h,h[:1]]),12)[:-1]
    v,f=tri2([ccw(o),ccw(h)[::-1]],9); V=np.stack([v[:,0],Y(v[:,0],v[:,1]),v[:,1]],1); M.add('shell','x_gloss',V,out(V,f,(0,-1,0)),mir=True,deg=30)
    H=np.stack([h[:,0],Y(h[:,0],h[:,1]),h[:,1]],1); c=H.mean(0); q=PG(h).buffer(-5); g=resamp(np.array(q.exterior.coords),n=len(h)+1)[:-1]; g=g[(np.arange(len(g))+np.linalg.norm(g-h[0],axis=1).argmin())%len(g)]; 
    if np.linalg.norm(g[5]-h[5])>np.linalg.norm(g[-5]-h[5]): g=np.roll(g[::-1],1,0)
    G=np.stack([g[:,0],Y(g[:,0],g[:,1])+13,g[:,1]],1); v,f=grid(np.array([H,H*.92+G*.08,G]),cu=True); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); w=(fn*(c-v[f].mean(1))).sum(1)<0; f=np.where(w[:,None],f[:,::-1],f); M.add('shell','x_gloss',v,f,mir=True,deg=62)
    v,f=tri2([ccw(g)],30); V=np.stack([v[:,0],Y(v[:,0],v[:,1])+13,v[:,1]],1); M.add('shell','x_gloss',V,out(V,f,(0,-1,0)),mir=True,deg=30); return Y
def build(M):
    nose(M); strip(M); fascia(M); zb=flap(M); lo=blades(M); splitter(M,lo,zb)
    # emblem on the bonnet
    a,b,c=np.array([[0,-745,453],[0,-676,505.5],[0,-710,481.]]); tn=unit(b-a); n=np.array([0,-tn[2],tn[1]]); n=n*np.sign(n[2])
    plate(M,'shell','x_ink',hbadge(187,90),c,n,up=tn,t=3.2,sink=9,r=.8)
    return M
if __name__=='__main__':
    M=build(Model()); pickle.dump(M.P,open('p_front.pkl','wb')); print(sum(len(p[3]) for p in M.P),'tris',sorted({p[1] for p in M.P}))
