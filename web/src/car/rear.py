"""tailgate, lamps band, bumper, diffuser, spoiler, rear glass (wheel frame, mm)"""
from panels import *; from scipy.interpolate import PchipInterpolator as PC, CubicSpline, make_splprep; from badges import *; from shapely.geometry import Polygon as SPoly
from onsurf import S as SK
R=pickle.load(open('rear4.pkl','rb'))
def fullpanel(V,F,N,crease,**k):
    """a half that touches x=0 becomes one panel over the centre line"""
    m=len(V); VV=np.vstack([V,V*[-1,1,1]]); mp=np.arange(m)+m; z=np.abs(V[:,0])<1e-6; mp[z]=np.arange(m)[z]; FF=np.vstack([F,mp[F][:,::-1]]); NN=np.vstack([N,(N*[-1,1,1])[:,::-1]]); cr=dict(crease); cr.update({tuple(sorted((int(mp[a]),int(mp[b])))):c for (a,b),c in crease.items()}); return panel(VV,FF,NN,crease=cr,**k)
def half(curves,proj,h,mid=None,**k):
    """faired half patch closed by the centre line"""
    s=Patch('half',proj,h); s.sym=True
    for c in curves: s.add(c,tol=h*.35)
    a,b=np.asarray(s.P[s.names and s.seg[-1][1]]),np.asarray(s.P[s.seg[0][0]]); t=np.linspace(0,1,max(3,int(np.linalg.norm(a-b)/h)))[:,None]; ids=s.add(a*(1-t)+b*t,w=0.,tol=h*.35)
    for i in ids: s.P[i][0]=0
    s.mesh(); s.solve(it=3,wc=30.,wd=0,ws=0,quiet=True); return s
planP=PC([0,200,406,584,612,772,800,830],[3726,3719.5,3694,3646,3636,3566,3547,3520]); sh=lambda x:planP(np.abs(x))-3726
def surf(x,z,c,plan=sh):
    """point on a surface with centre profile c(z) and the plan shape"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); return np.stack([x,c(z)+plan(x),z],-1)
def patchgrid(M,mat,X0,X1,Z0,Z1,c,nx,nz,node='shell',mir=True,deg=35,plan=sh,flip=False,**k):
    """rectangle in x,z (borders may be functions of the other) on such a surface"""
    u=np.linspace(0,1,nx); v=np.linspace(0,1,nz); f=lambda a,t:a(t) if callable(a) else np.full_like(t,a); g=[]
    for q in v: x=np.linspace(0,1,nx)*(f(X1,np.array([q]))[0]-f(X0,np.array([q]))[0])+f(X0,np.array([q]))[0]; z=f(Z0,x)*(1-q)+f(Z1,x)*q; g.append(surf(x,z,c,plan))
    V,F=grid(np.array(g)); M.add(node,mat,V,F,mir=mir,deg=deg,flip=flip,**k); return np.array(g)
X_SPE=np.array([556,3232,1101.])
RFV=lambda n:SK['roof']['V'][np.array(SK['roof']['ids'][n[0]])].copy()
from scipy.interpolate import make_smoothing_spline as SMS
# plan of the black bumper face, measured on the 14 reflector tiles, the tow cover and the vent corner (S43 with G5)
_px=np.array([0,120,200,406,547,573,590,607,625,642,659,676,693,710,727,745,761,779,796,815,838,850.]); _py=-np.array([0,2.3,7,28,51,58,62,66,70,74.5,78.5,82.5,88,93.5,99,106,113,120,127,136,148,155.])
_ps=SMS(np.r_[-_px[:0:-1],_px],np.r_[_py[:0:-1],_py],lam=2e4); FC=PC([140,158,186,234,300,322,340],[3806,3797,3774,3738,3722,3724,3728]); FS=PC([130,150,170,191,215,248,308,325,340],[3789,3785,3779,3771,3765,3758,3736,3729,3724])
def bump(x,z):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); u=np.clip((np.abs(x)-330)/300,0,1); u=u*u*u*(10-15*u+6*u*u); return np.stack([x,FC(z)*(1-u)+FS(z)*u+_ps(np.abs(x))-_ps(0.),z],-1)
def bnorm(x,z): e=2.; a=bump(x+e,z)-bump(x-e,z); b=bump(x,z+e)-bump(x,z-e); n=np.cross(a,b); n=n/np.linalg.norm(n); return n*np.sign(n[1])
BVE=np.array([[809,3589,514],[823,3586,400],[841,3580,325],[843,3587,308],[838,3612,248],[828,3636,185],[814.5,3645,164]])
def build(M):
    B=SK['body']; RF=SK['roof']; V,F=RF['V'],RF['F']; N=corner(V,F,RF['crease']); lab=regions(RF); c=V[F].mean(1); at=lambda p:lab[np.linalg.norm(c-np.array(p,float),axis=1).argmin()]
    D0_=spl('dk0',80); D0_[0]=B['V'][B['ids']['x11'][-1]]; D0_[-1,0]=0; GT=glass(M,D0_)
    # roof, spoiler
    for p in ((200,1900,1230),(250,3200,1130)): i=lab==at(p); v,f,n=fullpanel(V,F[i],N[i],RF['crease'],gap=1.8,depth=13.); M.add('shell','x_paint',v,f,N=n)
    vn=np.zeros_like(V); np.add.at(vn,F.ravel(),N.reshape(-1,3)); vn=unit(vn); from scipy.spatial import cKDTree as KT
    d=lambda y,z:np.array([0,y,z]); T=R['TE']; PE=paintedge(); C_=PE[np.abs(PE[:,0]-533).argmin()]; e=resamp(np.vstack([C_,PE[PE[:,0]<530]]),n=44); tx=np.clip(e[:,0],100,517); yT=np.interp(tx,T[:,0],T[:,1])-3; zT=np.interp(tx,T[:,0],T[:,2])+4; bl_=np.clip((e[:,0]-470)/63,0,1); FX=pickle.load(open('finfix.pkl','rb')); T0=FX['K'][0]
    tip=np.stack([e[:,0],yT*(1-bl_)+(T0[1]+(533-e[:,0])*.42)*bl_,zT*(1-bl_)+(T0[2]+.6+(533-e[:,0])*.13)*bl_],1); dn=1.
    SBZ=lambda x:np.interp(x,[97,214,303,363,423,483],[1084,1079.5,1075,1072.4,1069,1066.])
    # the slots go right through: painted floor from their front edge down to the glass, black underside of the blade above it
    zc=lambda P:P; sl=[V[RF['ids']['@slot']]]; q=sl[0]; fr=q[(q[:,1]<np.interp(q[:,0],[30,300,540],[2950,2935,2866]))]; fr=fr[np.argsort(fr[:,0])]; bk=q[(q[:,1]>=np.interp(q[:,0],[30,300,540],[2950,2935,2866]))]; bk=bk[np.argsort(bk[:,0])]; xs=np.linspace(30,548,42)
    iy=lambda Q,k:np.interp(xs,Q[:,0],Q[:,k]); f0=np.stack([xs,iy(fr,1),iy(fr,2)],1); b0=np.stack([xs,iy(bk,1),iy(bk,2)],1); GY=3292-50*(xs/581)**2.4; gt=np.stack([xs,GY-1,SBZ(xs)],1)
    g=[]; 
    for t in np.linspace(0,1,9): p=f0*(1-t)+gt*t; p[:,2]=(f0[:,2]-10)*(1-t)+gt[:,2]*t-14*np.sin(np.pi*t); g.append(p)
    g=np.array([f0+d(-3,-8)]+g[1:]); v,f=grid(g); M.add('shell','x_paint',v,f[:,::-1],mir=True,deg=60)
    ll=np.stack([xs,GY,np.full(len(xs),1064.)],1); gl_=np.stack([xs,np.interp(xs,GT[:,0],GT[:,1])-4,np.interp(xs,GT[:,0],GT[:,2])+1],1); v,f=grid(np.array([g[-1]+d(-4,.3),g[-1]+d(.6,-.2),g[-1]+d(1.4,-1.4),np.where(np.arange(3)==2,np.minimum(ll,g[-1]-d(0,2.5)),ll+d(2.2,0)),ll+d(-3,-1.5),np.minimum(gl_,ll+d(-4,2))])); f=f if np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])[1]>0 else f[:,::-1]; M.add('shell','x_gloss',v,f,mir=True,deg=35)
    tpi=lambda k:np.interp(xs,tip[::-1,0],tip[::-1,k]); tb=np.stack([xs,np.where(xs<100,np.interp(xs,[32,100],[3322,tpi(1)[xs>100][0]]),tpi(1)),np.where(xs<100,np.interp(xs,[32,100],[1066,tpi(2)[xs>100][0]]),tpi(2))],1)
    un=[b0+d(1.4,-12),b0*.6+tb*.4+d(0,-24),b0*.2+tb*.8+d(0,-24),tb+d(-24,-22.5)]; v,f=grid(np.array(un)); M.add('shell','x_black',v,f,mir=True,deg=50)
    for i in (0,-1):   # end walls of the slots
        G=g[:,i]; U=np.array([u_[i] for u_ in un]); w=rows(np.vstack([q[np.abs(q[:,0]-xs[i]).argsort()[:1]]*0+f0[i],G[1:]]),np.vstack([b0[i],U]),n=10); v,f=grid(w); M.add('shell','x_black',v,f,mir=True,flip=i==0)
    for lo_,hi_ in ((0,101),(488,560)):   # the slot is shut inboard of 100 and outboard of 490
        k_=(xs>=lo_)&(xs<=hi_); w=np.array([un[-1][k_]+d(8,0),(un[-1]*.5+g[-1]*.5)[k_]+d(6,0),g[-1][k_]+d(1,-1)]); v,f=grid(w); f=f if np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1].sum()>0 else f[:,::-1]; M.add('shell','x_gloss',v,f,mir=True,deg=30)
    # black trailing lip: from the paint edge back to the tip and round under
    rowsL=[e+d(1.5,-1.5),e*.5+tip*.5+d(0,1.5),tip+d(-3,.2),tip+d(-.8,-.3),tip+d(0,-1.4),tip+d(.8,-4),tip+d(1.8,-14.6),tip+d(1.2,-16.3),tip+d(-.6,-17.),tip+d(-13,-18.4)*dn,tip+d(-15.5,-21.6)*dn,tip+d(-17,-22.6)*dn,tip+d(-24,-22.6)*dn]; v,f=grid(np.array(rowsL)); M.add('shell','x_gloss',v,f,mir=True,deg=50)
    w=np.array([r[-1] for r in rowsL]); 
    for nm in ('@joint','wedge','spo1_','spo2_'):   # dark strips under the joints
        i=RF['ids'][nm]; c_=V[i]; tn_=unit(np.gradient(c_,axis=0)); sd=unit(np.cross(tn_,vn[i])); q=c_-vn[i]*11; v,f=grid(np.array([q-sd*12,q+sd*12])); M.add('shell','x_dark',v,np.vstack([f,f[:,::-1]]),mir=True,deg=1)
    # third brake lamp in the notch
    tl=np.array([72,3345,1104.]); bl=np.array([17,3326,1054.]); L=np.array([[-72,3345,1104],[-17,3326,1054],[17,3326,1054],[72,3345,1104.]]); nn=unit(np.cross(L[1]-L[0],L[3]-L[0])); nn=nn*np.sign(nn[1]); m0=frame(nn); ctr=L.mean(0); q=(L-ctr)@m0[:2].T
    M.add('lamps','x_red',*slab(offset(ccw(q),2.2),ctr+nn*1.5,m0,14,1.5)); M.add('shell','x_gloss',*slab(offset(ccw(q),5),ctr-nn*4,m0,30,2.))
    A=rowsL[3][-1]; Ab=rowsL[8][-1]; lt,lb,ob=np.array([75,3347,1106.]),np.array([19,3328,1050.5]),np.array([29,3324,1038.])   # blade end, lamp corners, outer foot
    t_=np.linspace(0,1,9)[:,None]; k_=np.linspace(0,1,5)[:,None]; inn=np.vstack([A*(1-k_)+lt*k_,(lt*(1-t_)+lb*t_)[1:]]); u_=np.linspace(0,1,len(inn))[:,None]**1.25; ou=Ab*(1-u_)+ob*u_; cx=lambda w:w*[-1,1,1]
    inn=np.vstack([inn,[[0,3328,1050.5]]]); ou=np.vstack([ou,[[0,3324,1038.]]]); wall=inn-np.array([5,0,3.])*np.r_[np.zeros(5),np.ones(9)][:,None]
    v,f=grid(np.array([inn*0+wall+d(-16,0),inn+d(-1.5,0),inn,ou,ou+d(-3,-.8),ou+d(-45,8)])); f=f if np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1].sum()>0 else f[:,::-1]; M.add('shell','x_gloss',v,f,mir=True,deg=32)
    from shapely.geometry import Polygon as PG
    m1=frame(unit(np.array([0,.94,-.34]))); M.add('shell','x_black',*slab(np.array(PG([(-28,-10),(28,-10),(30,10),(-30,10)]).buffer(2).exterior.coords)[:-1],np.array([4,3279,1034.]),m1,34,2.)); M.add('shell','x_gloss',*lathe([(0,1.2),(5,1.),(7.5,.2),(8,-3)],np.array([4,3279.5,1033.]),np.array([0,.94,-.34]),24))   # reversing camera, measured in S43 and G5
    # deck
    tg=spl('tgu',120); j=np.linalg.norm(tg-X['tgSu'],axis=1).argmin(); bod=B['V'][np.array(B['ids']['x11'])]; bod=bod[np.argsort(-bod[:,2])]
    D0,D1=spl('dk0',80),spl('dk1',80); D0[0]=bod[0]; D1[0]=bod[-1]; D0[-1,0]=D1[-1,0]=0; s=half([D0[::-1],bod,D1],lambda P:np.stack([P[:,0],-P[:,1]*.7+P[:,2]*.7],1),16); nm=corner(s.V,s.F,{}); 
    if (nm.mean((0,1))[2])<0: s.F=s.F[:,::-1]; nm=-corner(s.V,s.F[:,::-1],{})
    v,f,n=fullpanel(s.V,s.F,nm,{},gap=1.8,depth=7.,r=2.2); M.add('shell','x_paint',v,f,N=n); s_=s
    # face under the deck edge, painted, then the shadow gap over the lamps
    D2=spl('dk2',80); D2[0]=X['tgT']; a,b=resamp(D1,n=60),resamp(D2,n=60); v,f=grid(np.array([a+d(-2.5,-2.5),b+d(1.,1.5),b+d(-14,1.)])); M.add('shell','x_paint',v,f,mir=True,deg=25)
    # lamp band
    q1=spl('qr1',200); xe=PC(q1[::-1,2],q1[::-1,0]); ye=PC(q1[::-1,2],q1[::-1,1]); zt=lambda x:np.interp(np.abs(x),b[::-1,0],b[::-1,2])-4; zb=lambda x:np.full_like(np.asarray(x,float),549.); lam=lambda z:3726+(625-z)*.13-.0; EX=797.
    def band(mat,dy,x0,x1,node='shell',nx=46,nz=8,z0=None,z1=None,**k):
        return patchgrid(M,mat,x0,x1,z0 or zb,z1 or zt,lambda z:lam(z)+dy,nx,nz,node=node,**k)
    band('x_lens',0,0,596.4,'lamps',60,6); band('x_lens',0,599.6,EX-18,'lamps',20,6); band('x_lampback',-17,0,EX,'lamps',60,3,z0=lambda x:np.full_like(np.asarray(x,float),542.),z1=lambda x:zt(x)+16)
    # outer end of the lamp turns to the quarter
    zz=np.linspace(549,636,9); a=surf(np.full(9,EX-18),zz,lam); c_=np.stack([xe(zz)-2,ye(zz)+3,zz],1); g=[a*(1-t)+c_*t+np.outer(np.full(9,4*t*(1-t)*7),[.5,.8,0]) for t in np.linspace(0,1,7)]; v,f=grid(np.array(g)); M.add('lamps','x_lens',v,f[:,::-1],mir=True); v2=v-np.array([8,14,0]); M.add('lamps','x_lampback',v2,f[:,::-1],mir=True)
    for (o,mt) in ((598,'x_black'),):  # dividing gap
        zz=np.linspace(515,638,6); g=[surf(np.full(6,o+sx),zz,lambda z:lam(z)+dy) for sx,dy in ((-1.6,-1.),(-1.6,-16),(1.6,-16),(1.6,-1.))]; v,f=grid(np.array(g)); M.add('shell',mt,v,f,mir=True)
    pix(M,lam)
    # silver strip
    sT,sB=lambda x:np.full_like(np.asarray(x,float),545.),PC([0,300,597,807,840],[493,505.5,518,526,527]); top=lambda x:surf(x,sT(x),lambda z:lam(545)+0*z)+d(3,0); 
    def strip(xs,mat,off=0,node='shell',mir=True):
        a=top(xs)+d(off,off*.6); yb=PC([0,200,406,597,700,807],[3761,3753,3727,3676,3631,3578])(np.abs(xs)); b=np.stack([xs,yb+off,sB(np.abs(xs))-off*.4],1); v,f=grid(np.array([a+d(-16,1.5),a+d(-1.5,.8),a+d(0,-.8),a*.5+b*.5+d(1.,1.),b+d(0,1.2),b+d(-1.2,-.4),b+d(-22,-2)])); M.add(node,mat,v,f,deg=28,mir=mir)
    strip(np.linspace(14,595.5,50),'x_silver'); strip(np.linspace(600.5,807,16),'x_silver'); strip(np.linspace(-12,12,3),'x_accent',1.2,mir=False)
    e0=np.array([[809,3558,545],[807,3578,527.]]); e1=np.array([[xe(545)-3,ye(545)+2,545],[xe(527)-3,ye(527)+2,527]]); v,f=grid(np.array([[e0[0]+d(-14,2),e1[0]+d(-14,2)],[e0[0],e1[0]],[e0[1],e1[1]],[e0[1]+d(-20,-2),e1[1]+d(-20,-2)]])); M.add('shell','x_silver',v,f,mir=True,deg=25)
    v,f=grid(np.array([surf(np.linspace(0,807,50),sB(np.linspace(0,807,50))-dz,lambda z:3750+dy+0*z) for dz,dy in ((-6,-8),(8,-9))])); M.add('shell','x_black',v,f,mir=True)
    # painted lower panel: tailgate part and side parts
    pT=lambda x:sB(np.abs(x))-3.5; pB=PC([0,300,597,829],[337,332,324,315]); ctrP=PC([310,325,400,480,500,530],[3762,3763,3767,3764,3762,3760]); xo=lambda q:829-33*q
    def lower(x0,x1,nx,full=False):
        g=[]
        for q in np.linspace(0,1,9):
            x=np.linspace(x0 if not callable(x0) else x0(q),x1 if not callable(x1) else x1(q),nx); z=pB(np.abs(x))*(1-q)+pT(x)*q; g.append(surf(x,z,lambda z:ctrP(z)))
        V,F=grid(np.array(g)); n=corner(V,F,{}); F,n=(F,n) if n.mean((0,1))[1]>0 else (F[:,::-1],-corner(V,F,{})[:,::-1]); return V,F,n
    v,f,n=panel(*lower(-595.6,595.6,70),gap=0.,depth=12.,r=2.); M.add('shell','x_paint',v,f,N=n); v,f,n=panel(*lower(599.6,xo,16),gap=0.,depth=12.,r=2.); M.add('shell','x_paint',v,f,N=n,mir=True)
    # black bumper face under it, number plate area, light bar ledge
    sv=resamp(R['sv'],n=50); 
    fc=PC([140,158,186,234,300,322,340],[3806,3797,3774,3738,3722,3724,3728]); xs=np.linspace(0,1,50); xE=lambda z:np.interp(z,[150,165,298,330,512],[735,817,833,828,797])
    g=[]; xs=np.r_[np.linspace(0,.9,44),np.linspace(.915,1,8)]; bv=lambda z,c:np.interp(-np.asarray(z,float),-BVE[:,2],BVE[:,c])
    for q in np.linspace(0,1,14):
        x=xs*bv(164+q*154,0); zb_=np.interp(x,[0,567,700,735,815],[158,158,157.5,158,164]); zt_=pB(np.minimum(x,829))+3; z=zb_*(1-q)+zt_*q; y=bump(x,z)[:,1]; w=np.clip((x-803)/(x[-1]-803),0,1); w=w*w*(3-2*w); y=y+w*(bv(z,1)-y[-1]*1.)*1.; g.append(np.stack([x,y,z],1))
    g=np.array(g); xs=np.linspace(0,1,50); s0=np.stack([xs*735,np.interp(xs*735,[0,300,567,690,723,740],[3812,3803,3778,3753,3742,3728]),np.interp(xs*735,[0,567,690,723,740],[128,128,126,118,106])],1); O=s0
    m_=g[0,:,0]<=736; g[0,m_,1]=np.minimum(g[0,m_,1],np.interp(g[0,m_,0],s0[:,0],s0[:,1])-14); face(M,g); FACE=g; global FACEB; FACEB=g[0].copy(); g0_=np.stack([xs*735,np.interp(xs*735,g[0,:,0],g[0,:,1]),np.interp(xs*735,g[0,:,0],g[0,:,2])],1); g=np.array([g0_])
    # orange line: along the edge, round the corner and down
    # outer side of the line: the edge on top, then the leg measured in S34+S43 and G5+S43 (mean of both)
    RX=pickle.load(open('rearfix.pkl','rb')); q=RX['o'][RX['o'][:,0]>690]; g5=RX['og']; g5=g5[g5[:,2]<100]; q[:,:2]=[(np.array([np.interp(-w[2],-g5[:,2],g5[:,c]) for c in (0,1)])+w[:2])/2 if w[2]<100 else w[:2] for w in q]
    ol=np.vstack([s0[s0[:,0]<650]+[0,0,4.5],q[::3]]); ol=make_splprep(ol.T,s=len(ol)*2.)[0](np.linspace(0,1,120)).T; ol[0,0]=0; t=unit(np.gradient(ol,axis=0)); out=unit(np.cross(t,[0,1.,0])); out=out if out[0,2]>0 else -out; ln=ol-out*4.5
    if out[0,2]<0: out=-out
    M.add('shell','x_accent',*grid(np.array([ln+out*4.5+d(-9,0),ln+out*4.5+d(0,0),ln+out*3.7+d(1.4,0),ln-out*3.7+d(1.4,0),ln-out*4.5,ln-out*4.5+d(-9,0)])),mir=True,deg=40)
    dif(M,ln,out,O); cheek(M,s0,g,ln,out,xe,ye); extras(M,lam,fc,ctrP,s0,D0,D1); back(M)
    return M
TILES=[(795.6-34.23*k,201.6) for k in range(7)]+[(778.7-34.25*k,180.) for k in range(7)]
def face(M,g):
    """black bumper face (rows g) as one sheet with the square openings of the reflectors, which sit 5 mm deep"""
    from scipy.interpolate import LinearNDInterpolator as LI
    from shapely.geometry import box as bx
    xe_=lambda z:np.interp(z,g[:,-1,2],g[:,-1,0]); ye_=lambda z:np.interp(z,g[:,-1,2],g[:,-1,1])
    def fy(x,z):
        y=bump(x,z)[:,1]; e=xe_(z); w=np.clip((x-803)/np.maximum(e-803,1),0,1); w=w*w*(3-2*w); y=y+w*(ye_(z)-bump(e,z)[:,1]); lo=np.interp(x,g[0,:,0],g[0,:,1]); zl=np.interp(x,g[0,:,0],g[0,:,2]); return y+(lo-bump(x,zl)[:,1]-np.interp(x,[0,803,815],[0,0,1])*(ye_(zl)-bump(xe_(zl),zl)[:,1]))*np.clip(1-(z-zl)/10,0,1)*(x<760)
    R3=lambda q:np.stack([q[:,0],fy(q[:,0],q[:,1]),q[:,1]],1)
    def nrm(q): e=1.5; a=R3(q+[e,0])-R3(q-[e,0]); b=R3(q+[0,e])-R3(q-[0,e]); n=np.cross(b,a); return unit(n*np.sign(n[:,[1]]))
    o=np.vstack([g[0][:,[0,2]],g[1:,-1][:,[0,2]],g[-1][::-1][1:][:,[0,2]],g[::-1,0][1:-1][:,[0,2]]]); o=resamp(np.vstack([o,o[:1]]),h=14)[:-1]; H=[np.array(bx(x-8.5,z-8.3,x+8.5,z+8.3).buffer(-2.6).buffer(2.6,quad_segs=3).exterior.coords)[:-1] for x,z in TILES]
    v,f=tri2([ccw(o)]+[ccw(offset(ccw(h),-.7))[::-1] for h in H],17); V=R3(v); N=nrm(v); fn=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]])[:,1]; f=np.where((fn>0)[:,None],f,f[:,::-1]); M.add('shell','x_gloss',V,f,N=N,mir=True)
    for h,(x,z) in zip(H,TILES):
        h=ccw(h); q0,q1=offset(h,-.7),offset(h,-.2); n=nrm(h); W=[R3(q0),R3(q1)-n*.25,R3(h)-n*.9,R3(h)-n*6]; vv,ff=grid(np.array(W),cu=True); c=vv.mean(0); fn=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]); s_=(fn*(c-vv[ff].mean(1))).sum(); ff=ff if s_>0 else ff[:,::-1]; M.add('shell','x_gloss',vv,ff,mir=True,deg=50)
        b=np.array([(x-10,z-10),(x+10,z-10),(x+10,z+10),(x-10,z+10)]); B=R3(b)-nrm(b)*4.6; M.add('lamps','x_red',B,[[0,2,1],[0,3,2]],mir=True)
def pix(M,lam):
    """the lamp's square pixels, true pitch; lit frame, dark middle, grey field across the tailgate"""
    acc={}; 
    def tile(x0,x1,z0,z1,mat,dy=-9,b=1.2):
        g=lambda x,z,y:surf(x,z,lambda q:lam(q)+y); a=np.array([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],float); c=a.mean(0); i=a+np.sign(c-a)*b; P=np.vstack([g(i[:,0],i[:,1],dy),g(a[:,0],a[:,1],dy-b),g(a[:,0],a[:,1],dy-8)]); f=[(0,1,2),(0,2,3)]
        for r in (0,4):
            for k in range(4): p,q=r+k,r+(k+1)%4; f+=[(p,p+4,q+4),(p,q+4,q)]
        f=np.array(f); acc.setdefault(mat,[]).append((P,f)); m=np.array([-1,1,1]); acc[mat].append((P*m,f[:,::-1]))
    zr=[618.2,602.7,587.2,571.9]
    for xs,n in (((612.5,772),10),((406.5,584.5),11)):
        p=(xs[1]-xs[0])/n
        for r in range(4):
            for k in range(n): x=xs[0]+p*(k+.5); lit=r in(0,2) or (r==1 and k in(0,n-1)); tile(x-p*.43,x+p*.43,zr[r]-6.6,zr[r]+6.6,'x_tail' if lit else 'x_tail_off')
    p=406.5/25
    for r in range(4):
        for k in range(25): x=p*(k+.5); tile(x-p*.42,x+p*.42,zr[r]-6.4,zr[r]+6.4,'x_pixel',-11)
    for x0,x1 in ((3,583.5),(613,772)):
        xs=np.linspace(x0,x1,int((x1-x0)/25)+2); g=np.array([surf(xs,np.full(len(xs),z),lambda q:lam(q)+y) for z,y in ((556.4,-12),(556.4,-6),(560.6,-6),(560.6,-12))]); acc.setdefault('x_tail',[]).append(grid(g)); v,f=grid(g); acc['x_tail'].append((v*[-1,1,1],f[:,::-1]))
    for m,L in acc.items(): M.add('lamps',m,*cat(L),deg=30)
def paintedge():
    """edge of the painted spoiler from the quarter joint round the corner to the notch"""
    W,T_=RFV(('wedge',)),RFV(('TEb',)); return np.vstack([W[:-1],T_])
def glass(M,D0):
    """rear glass, black frame, side fins under the spoiler"""
    B=SK['body']; fin=B['V'][np.array(B['ids']['fin'])]; fin=fin[np.argsort(-fin[:,2])]; d=lambda y,z:np.array([0,y,z]); FX=pickle.load(open('finfix.pkl','rb')); out_,inn_,K=[FX[k_] for k_ in 'OIK']
    foot=lambda C,p,z:np.vstack([C[C[:,2]>z],resamp(np.vstack([C[C[:,2]>z][-1],p]),n=5)[1:]])
    gr=foot(out_[out_[:,0]>=528],[740,3392,776],830); gi=foot(inn_[inn_[:,0]>=526],[724,3394,777],830); PE=paintedge(); T0=K[0]+[0,0,.6]
    # outer sheet of the fin: under the ridge that runs forward from the end of the lip
    m=np.linalg.norm(PE-(K[-1]+[0,-22,-4]),axis=1).argmin(); W0=PE[:m+1]+[0,0,-2]; a=resamp(fin,n=30); a=np.vstack([W0[:1],a[np.linalg.norm(a-W0[0],axis=1)>9]])
    def sheet(L,p,h):
        s_=fill(L,pj(p),h,wc=30.); c=np.cross(s_.V[s_.F[:,1]]-s_.V[s_.F[:,0]],s_.V[s_.F[:,2]]-s_.V[s_.F[:,0]]).sum(0); M.add('shell','x_gloss',s_.V,s_.F if c@np.array(p)>0 else s_.F[:,::-1],mir=True,deg=40)
        M.add('shell','x_dark',s_.V-unit(np.array(p,float))*7.,s_.F,mir=True,deg=60)   # solid from inside too: dark lining behind the skin
    KK=np.vstack([T0,K[2:]]); O_=resamp(gr,n=34)
    sheet([W0,np.vstack([W0[-1],KK[-1]]),KK[::-1],np.vstack([KK[0],O_[0]]),O_,np.vstack([O_[-1],a[-1]]),a[::-1]],(.75,.45,.5),20)
    c0=np.abs(PE[:,0]-533).argmin(); P2=PE[m:c0+1]+[0,0,-2]; sheet([P2[::-1],np.vstack([P2[0],KK[-1]]),KK[::-1],np.vstack([KK[0],P2[-1]])],(.35,.3,.9),14)   # top of the lip's corner
    # its rear face, about 10 mm wide, and the return towards the glass
    A,Bi=resamp(gr,n=46),resamp(gi,n=46); v,f=grid(np.array([A,A+(Bi-A)*.12+[-.2,.5,-.1],A*.12+Bi*.88+[0,.4,0],Bi,Bi+[-3,-3,-1.5],Bi+[-14,-24,-12]])); M.add('shell','x_gloss',v,f,mir=True,deg=40)
    b=gi[gi[:,2]<1067]
    f_=resamp(fin,n=40); t_=unit(np.gradient(f_,axis=0)); n_=unit(np.array([.75,.45,.5])); sd=unit(np.cross(t_,n_)); q=f_-n_*9; v,f=grid(np.array([q-sd*16,q+sd*16])); M.add('shell','x_dark',v,np.vstack([f,f[:,::-1]]),mir=True,deg=1)   # dark strip under the joint with the quarter panel
    # glass sheet, spanning ridge to ridge
    gb=resamp(D0,n=40); G=[]; top=np.array([0,3306,1046.]); 
    # its curve across the car is measured from its outline beyond the fins (rgfit.py)
    Q=pickle.load(open('rgfit.pkl','rb')); q_=Q['q']; side=resamp(b,n=26)[2:]; side=side-np.array([Q['DX'],Q['DY'],1]); zz=side[:,2]; t_=(zz-771)/280; my=3578-q_[0]*t_-q_[1]*4*t_*(1-t_); pw=Q['PM']+np.logaddexp(0,(q_[2]+q_[3]*t_-Q['PM'])*4)/4; s_=np.linspace(0,1,22)[:,None]
    g=np.stack([s_*side[:,0],my+(side[:,1]-my)*s_**pw,np.repeat(zz[None],22,0)],-1)
    g=np.concatenate([g,g[-1:]+unit(g[-1:]-g[-2:-1])*9.])   # the glass runs on under the fin, so no light shows between them
    v,f=grid(g); full=grid(np.concatenate([g[::-1]*[-1,1,1],g[1:]])); fl=full[1]; nn=np.cross(full[0][fl[:,1]]-full[0][fl[:,0]],full[0][fl[:,2]]-full[0][fl[:,0]]); fl=fl if nn[:,1].mean()>0 else fl[:,::-1]; M.add('glass_out','x_glass_d',full[0],fl,deg=60)
    # printed black border on the inside of the glass
    H=np.concatenate([g[::-1]*[-1,1,1],g[1:]]); m_,n_=H.shape[:2]; X_=np.abs(H[...,0]); lim=side[:,0]; I=np.arange(m_*n_).reshape(m_,n_)
    inn=lambda i:0
    ring(M,H,fl,n_)
    TOP=g[:,0].copy()
    # lower trim over the deck edge
    v,f=grid(np.array([gb+d(-12,12),gb+d(3,6),gb+d(5,1.),gb+d(2,-6)])); M.add('shell','x_rubber',v,f,mir=True,deg=40); return TOP
def make(gr,a,b):
    from scipy.interpolate import make_splprep
    P=np.vstack([a,gr[::6],b]); return make_splprep(np.asarray(P,float).T,s=20)[0](np.linspace(0,1,60)).T
def ring(M,H,fl,n_):
    """printed border on the inside of the glass: wide along the top, running out to nothing at the foot of the fins. Inner edge traced in G5 (1500 px wide), carried onto the glass through the solved camera"""
    from shapely.geometry import Polygon; from shapely.ops import unary_union; from prj import pr
    from scipy.interpolate import LinearNDInterpolator as LI,NearestNDInterpolator as NI
    m=H.shape[0]; P=H.reshape(-1,3); uv=np.stack([P[:,0],P[:,2]],1); e=np.vstack([H[0],H[1:,-1],H[-1][::-1][1:],H[::-1,0][1:-1]]); pl=Polygon(e[:,[0,2]]).buffer(0)
    T=np.array([(750,371.6),(735,371.8),(713,372),(690,372.4),(670,373.4),(650,374.6),(632,376),(620,377.2),(610,378.8),(600,381.2),(590,384.6),(580,390),(573,396.6),(567,404),(562,411),(555,421),(550,429),(546.5,436.5),(543,446)],float)
    px=pr('G5',P)[:,:2]; s=np.sign(np.median(P[px[:,0]<px[:,0].mean(),0])); k=P[:,0]*s>-60; I=np.array(LI(px[k],uv[k])(T)); ok=~np.isnan(I[:,0]); I[~ok]=NI(px[k],uv[k])(T[~ok]); I[:,0]=np.abs(I[:,0])*(np.arange(len(I))>1); I=np.vstack([I[1:],[I[-1,0]+40,600]])
    I=np.vstack([I[:1],resamp(np.c_[I[1:,0],I[1:,0]*0,I[1:,1]],22)[:,[0,2]]]); print('border top',I[0],'side at z 900',np.interp(900,I[::-1,1],I[::-1,0]))
    day=Polygon(np.vstack([I,(I*[-1,1])[::-1]])).buffer(0); full_=pl.buffer(-1); g=full_.difference(day).buffer(-.6).buffer(.6); foot=full_.intersection(day).difference(full_.intersection(day).buffer(-14)).intersection(Polygon([(-900,600),(900,600),(900,790),(-900,790)]))
    g=unary_union([g,foot]); acc=[]
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.area<200: continue
        L=[resamp(np.array(r.coords),24)[:-1] for r in [q.exterior,*q.interiors]]; v,f=tri2([ccw(L[0])]+[ccw(l)[::-1] for l in L[1:]],38); acc.append((v,f))
    v,f=cat(acc); v=np.asarray(v)[:,:2]; y=LI(uv,P[:,1])(v); y=np.where(np.isnan(y),NI(uv,P[:,1])(v),y); W=np.stack([v[:,0],y-3.,v[:,1]],1); nn=np.cross(W[f[:,1]]-W[f[:,0]],W[f[:,2]]-W[f[:,0]]); f=f if nn[:,1].mean()>0 else f[:,::-1]; M.add('shell','x_frit',W,f,deg=80)
def dif(M,ln,out,O):
    """diffuser: face under the orange line, fins, fog lamp, lower lip"""
    d=lambda y,z:np.array([0,y,z]); n=60; a=ln-out*4.5+d(-1.5,0); a=resamp(a,n=n); bt=resamp(R['bot'],n=30); 
    xs=np.linspace(0,1,n); low=np.stack([xs*800,np.interp(xs*800,[0,400,600,800],[3752,3735,3712,3650]),np.interp(xs*800,[0,800],[-60,-62])],1); lip=low+np.stack([xs*0,np.interp(xs,[0,.86,1],[4,3,-6]),np.interp(xs,[0,.86,1],[-10,-9,-1])],1); under=np.stack([xs*799,np.interp(xs*806,[0,400,620,740,806],[3738,3722,3694,3655,3628]),np.interp(xs,[0,.84,.93,1],[-80,-79,-75,-66.])],1)
    cav=np.stack([xs*770,np.interp(xs*770,[0,400,600,770],[3742,3725,3700,3640]),np.interp(xs*770,[0,770],[66,60])],1); deep=np.stack([xs*780,cav[:,1]-26,np.full(n,-35.)],1); deep2=deep+d(-24,-18)
    # keep every row inside the orange outline: rows follow the outline's side leg
    def clamp(P): 
        lim=np.interp(P[:,2],ln[::-1][:60,2],ln[::-1][:60,0]); q=P.copy(); k=lim.max(); q[:,0]=xs*np.minimum(lim-2,k); return q
    top=ln.copy(); topm=resamp(ln[:85]-out[:85]*2,n=n); topm[:,0]=np.linspace(0,topm[-1,0],n); zt=np.interp(topm[:,0],ln[:85,0],ln[:85,2]-3); yt=np.interp(topm[:,0],ln[:85,0],ln[:85,1]); topm[:,1]=yt-1; topm[:,2]=zt
    rowsD=[topm,topm*.55+clamp(cav)*.45+d(-9,0),clamp(cav),clamp(deep),clamp(deep2),clamp(low)+d(-3,3),clamp(low),clamp(lip)]; v,f=grid(np.array(rowsD)); dif_=len(M.P); M.add('shell','x_gloss',v,f,mir=True,deg=30)
    v,f=grid(np.array([clamp(lip),under,under+d(-150,-4),np.stack([xs*790,np.full(n,3436.),np.full(n,-80.)],1)])); M.add('shell','x_black',v,f,mir=True,deg=40)
    for x,w in ((398,7),(-398,7)):
        P=np.array([(3776,47),(3770,50),(3764,48),(3625,-60),(3726,-60)],float); O_=np.array([x+w,0,0.]); v,f=slab(P,O_,np.array([[0,1,0],[0,0,1],[1,0,0.]]),2*w,2.,back=True); M.add('shell','x_gloss',v,f)
    # fog lamp
    A=np.array([(3789,46),(3784,50),(3776,48),(3640,-60),(3758,-60)],float); v,f=slab(A,np.array([25.,0,0]),np.array([[0,1,0],[0,0,1],[1,0,0.]]),50,4.,back=True); M.add('shell','x_gloss',v,f)
    nn=unit(np.array([0,106,-29.])); M0=np.array([[-1.,0,0],np.cross(nn,[-1,0,0]),nn]); M0[1]*=np.sign(M0[1][2]); o=np.array([0,3776,-4.])+nn*3.4; r=np.array([(-11,-46),(11,-46),(11,46),(-11,46)],float); v,f=slab(r,o,M0,8,2.5); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]).sum(0); M.add('lamps','x_red',v,f if fn@nn>0 else f[:,::-1])
    # round openings beside the diffuser: dark, flush, with a thin rim; laid on the face behind them
    import trimesh; FV,FF=[np.asarray(q) for q in M.P[dif_][2:4]]; T_=trimesh.Trimesh(FV,FF,process=False); e_=R['exh']; Q=np.array([e_+[18*np.cos(t),60,18*np.sin(t)] for t in np.linspace(0,2*np.pi,9)[:-1]]); l,_,_=T_.ray.intersects_location(Q,np.tile([0,-1.,0],(8,1)),multiple_hits=False); c_=l.mean(0); nn=np.linalg.svd(l-c_)[2][2]; nn*=np.sign(nn[1])
    for sg in (1,-1):
        m_=np.array([sg,1,1]); M.add('shell','x_dark',*lathe([(0,.7),(19,.7)],c_*m_,nn*m_,28)); M.add('shell','x_black',*lathe([(18.6,.6),(19.2,1.5),(20.4,1.6),(21,.8),(21.2,-4)],c_*m_,nn*m_,28)); o_=(c_+np.array([-5.5,0,-6.]))*m_; o_=o_+nn*m_*.9; ax_=unit(nn+np.array([.25,0,.2]))*m_; M.add('shell','x_black#2.',*lathe([(7.6,1.2),(8.1,1.7),(8.7,1.6),(9,.6),(9,-6)],o_,ax_,24)); M.add('shell','x_black',*lathe([(0,1.4),(7.7,1.3)],o_,ax_,24))
def cheek(M,s0,face,ln,out,xe,ye):
    """black side of the rear bumper with its louvred strip, and the satin surround of the diffuser"""
    n=40; zq=np.linspace(527,327,14); q1=np.stack([xe(zq)-1.5,ye(zq)+1.5,zq],1); q2=np.array([X['qK'],X['qJ'],X['qB']])+[-1.,1.5,-1.5]; ar=R['arR'][::3]; ar=np.vstack([ar,[953,3412,-66]]); G=R['grv'][::-1]; low=np.array([[935,3420,-66],[900,3470,-62]])
    # vent strip
    # front edge triangulated in S34 and S43 (0.4 mm apart): it steps out to the ridge of the bumper corner
    A=np.array([[829,3568,512],[840,3563,451],[863,3554,384],[892.7,3545.2,308.4],[884,3573,240],[875.5,3601,173],[873.5,3606,165.]]); Bv=BVE; m_=46; pc_=lambda Q:PC([0,1,2,3],[0,1,2,3]) 
    zs=np.linspace(512,165,m_); a=np.stack([np.interp(-zs,-A[:,2],A[:,c]) for c in range(3)],1); b=np.stack([np.interp(-zs,-Bv[:,2],Bv[:,c]) for c in range(3)],1); dn=unit(np.cross(np.gradient(a,axis=0),b-a)); dn*=np.sign(dn[:,[1]]); dn=unit(sum(np.roll(dn,k_,0) for k_ in (-2,-1,0,1,2))*0+dn.mean(0)); rec=9.; q_=lambda t_,r_:a*(1-t_)+b*t_-dn*r_
    v,f=grid(np.array([a,q_(.0,rec+3),q_(.52,rec+3),q_(.56,24.),q_(.97,24.),b])); M.add('shell','x_black#.7',v,f,mir=True,deg=25)
    for k in range(1,m_-1): 
        v,f=tube(np.array([q_(.02,rec)[k],q_(.53,rec)[k]]),1.7,5); M.add('shell','x_gloss',v,f,mir=True)
    for z_ in (451,384,309,241):
        k=int(abs(zs-z_).argmin()); v,f=tube(np.array([q_(.0,3.)[k],q_(1.,3.)[k]]),2.6,6); M.add('shell','x_gloss',v,f,mir=True)
    # cheek: arch lip, rolled lower edge, rear edge measured in S34+S43, bottom line of the bumper face
    RX=pickle.load(open('rearfix.pkl','rb')); c_=RX['c']; c_=np.vstack([c_[c_[:,1]>3500],[[841,3480,-59.5],[846,3419,-69]]]); sp3=lambda P,k,s_:make_splprep(np.asarray(P,float).T,s=s_)[0](np.linspace(0,1,k)).T; ce=resamp(sp3(c_,200,60),n=56); CE=ce
    ar=R['arR'][R['arR'][:,2]>-16]; ar=np.vstack([ar[::3],ar[-1:]]); ar[0]=q2[2]; fr=np.array([[908,3422,-36],[884,3421,-51],[862,3420,-61]]); RD=A[3]
    fb=FACEB[(FACEB[:,0]>ce[0,0]+8)&(FACEB[:,0]<810)][::-1]+[0,-1.5,-1.]; gu=R['ckB'][(R['ckB'][:,1]>3435)&(R['ckB'][:,1]<3530)]
    s=fill([np.vstack([q1[:1],A[:1]]),A,np.vstack([A[-1:],Bv[-1:]]),np.vstack([Bv[-1:],fb,ce[:1]]),ce,np.vstack([ce[-1:],fr[::-1],ar[-1:]]),ar[::-1],np.vstack([ar[:1],q2[1:2]]),np.vstack([q2[1:2],q2[:1]]),q1[::-1]],pj((.75,.66,0)),14,inner=[(np.vstack([R['arI'][2:-7]]),.04,.5),(np.vstack([q2[1],RD]),.04,.5),(np.vstack([q2[0],RD]),.04,.3),(gu,.01,0.)],wc=8.); c=np.cross(s.V[s.F[:,1]]-s.V[s.F[:,0]],s.V[s.F[:,2]]-s.V[s.F[:,0]]).sum(0); cn=corner(s.V,s.F,s.crease); sg=np.sign(c[0]); F_=s.F if sg>0 else s.F[:,::-1]; cn=cn if sg>0 else -cn[:,::-1]; v,f,n_=panel(s.V,F_,cn,gap=0.,depth=16.,r=2.5,crease=s.crease); M.add('shell','x_gloss',v,f,N=n_,mir=True); CH=s
    # satin edge of the diffuser: ledge under the bumper face, round the corner, down the leg and on under the cheek up to the tyre, one sheet
    xt=np.linspace(0,ce[0,0]-14,40); tA=np.stack([xt,bump(xt,157.5)[:,1]-1.5,np.full(40,156.8)],1); cs=ce+unit(np.gradient(ce,axis=0))@np.zeros((3,3)); L=ln+out*4.7; e_=L[-1]
    tail=sp3(np.vstack([e_,e_+[2.5,-3,-6],[807.5,3634,-73],[809,3612,-79],[811,3560,-87.5],[813,3495,-97],[813,3429,-105]]),40,1)[2:]; B0=np.vstack([L,tail])
    # groove: the satin sheet starts 5 mm inside the cheek's edge
    nl=L[np.array([np.linalg.norm(B0-p,axis=1).argmin() for p in ce]).clip(0,len(L)-1)]; inw=unit(np.where((ce[:,1]>3560)[:,None],nl-ce,np.array([-.35,0,-1.]))); A0=ce+inw*5.+unit(np.cross(np.gradient(ce,axis=0),inw))*0; A0[:,:]+=np.array([-2.5,-2.5,0])
    A0=np.vstack([tA,sp3(A0,60,20)]); la=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A0,axis=0),axis=1))]; lb=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B0,axis=0),axis=1))]
    near=lambda Q,p,l:l[np.linalg.norm(Q-np.array(p,float),axis=1).argmin()]; KA=[(0,tA[0,1],157),(400,bump(400,157.5)[1],157),(660,bump(660,157.5)[1],157),(742,3670,137),(784,3631,67),(811,3586,-8),(822,3560,-34),(833,3514,-53),(846,3419,-69)]; KB=[(0,3812,132),(400,3795,132),(668,3760,131),(737,3737,112),(760,3722,74),(792,3683,-9),(804,3655,-55),(809,3612,-79),(813,3429,-105)]
    m_=130; u_=np.r_[np.linspace(0,near(A0,KA[2],la),40,endpoint=False),np.linspace(near(A0,KA[2],la),la[-1],m_-40)]; t=PC([near(A0,p,la) for p in KA],[near(B0,p,lb) for p in KB])(u_); A_=np.stack([np.interp(u_,la,A0[:,c]) for c in range(3)],1); B_=np.stack([np.interp(t,lb,B0[:,c]) for c in range(3)],1)
    W_=np.linalg.norm(A_-B_,axis=1)[:,None]; tg=unit(np.gradient((A_+B_)/2,axis=0)); no=unit(np.cross(tg,A_-B_)); no*=np.sign(no@np.array([.8,.4,.5]))[:,None]; bu=np.minimum(W_*.1,np.interp(la[-1]-(la[-1]-u_),[0,near(A0,KA[2],la),near(A0,KA[4],la),near(A0,KA[6],la),la[-1]],[4.,5.,7.,7.,2.5])[:,None])
    wt=np.interp(u_,[0,near(A0,KA[3],la)-20,near(A0,KA[4],la)-15],[1,1,0]); wt=(wt*wt*(3-2*wt))[:,None]; pr_=lambda u:no*(bu*4*u*(1-u)*(1.4-.8*u)*(1-wt)+wt*np.interp(u,[0,.03,.09,.13,.3,.6,1.],[0,3.2,6.6,7.,5.6,3.,0]))
    rw=[B_+[-5,-9,1],B_+[-1.2,-1.5,.3]]+[B_*(1-u)+A_*u+pr_(u) for u in (0.02,.06,.1,.14,.22,.34,.48,.62,.78,.9,1.)]+[A_-no*3+[0,-1,0],A_-no*16+[-4,-5,0]]
    v,f=grid(np.array(rw)); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); f=f if (fn@np.array([.8,.4,.5])).sum()>0 else f[:,::-1]; M.add('shell','x_gloss',v,f,mir=True,deg=50)
    import trimesh; TS=trimesh.Trimesh(v,f,process=False)
    for k in range(5):   # small outlets in the ledge
        x=560+33*k; i=int(np.abs((A_*.4+B_*.6)[:60,0]-x).argmin()); p=A_[i]*.4+B_[i]*.6; e=unit(np.array([0,.45,.9])); l,_,tr=TS.ray.intersects_location([p+e*40],[-e],multiple_hits=False); nn=TS.face_normals[tr[0]]; nn=nn*np.sign(nn[2])
        for sg in (1,-1): plate(M,'shell','x_dark',box(-9 if k<4 else -5,-3.4,9 if k<4 else 5,3.4),l[0]*[sg,1,1],nn*[sg,1,1],t=.4,sink=1.5,r=.05)
    # dark bottom of the groove, return of the arch lip
    k=ce[:,1]<3640; g1=ce[k]; g2=np.stack([np.interp(-g1[:,1],-A0[40:,1],A0[40:,c]) for c in range(3)],1); v,f=grid(np.array([g1+[-6,-4,-2],g1*.5+g2*.5+[-16,-9,0],g2+[-6,-4,-4]])); M.add('shell','x_dark',v,f,mir=True,deg=30)
    pa=np.vstack([ar[1:],fr,ce[-1:]]); v,f=grid(np.array([pa+[-3,3,1],pa+[-20,3,0],pa*[0,1,1]+[760,-2,0]])); f=f if np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]).sum(0)[1]<0 else f[:,::-1]; M.add('shell','x_black#.7',v,f,mir=True,deg=30)
    # turned-in underside and the end towards the tyre
    bb=B_[np.searchsorted(t,lb[len(L)+1]):]; v,f=grid(np.array([bb+[-1.2,-1.5,.3],bb+[-14,-2,2.],bb+[-60,-2,14.],bb+[-150,-2,18.]])); f=f if np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]).sum(0)[2]<0 else f[:,::-1]; M.add('shell','x_black',v,f,mir=True,deg=30)
    ec=np.array([A_[-1],B_[-1],B_[-1]+[-60,2,14],A_[-1]+[-60,2,0]]); M.add('shell','x_black',ec,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],mir=True,deg=5)
def back(M):
    """dark inner skin so that no gap shows daylight"""
    xs=np.linspace(0,1,24); R_=[]
    for z,y,xm in ((640,3680,770),(545,3690,790),(500,3730,790),(325,3722,810),(170,3752,806),(70,3730,745),(-40,3690,770),(-70,3640,790)): x=xs*xm; R_.append(np.stack([x,y-24+sh(x)*1.02,np.full(24,z)],1))
    v,f=grid(np.array(R_)); M.add('shell','x_dark',v,f,mir=True)
def extras(M,lam,fc,ctrP,s0,D0,D1):
    d=lambda y,z:np.array([0,y,z]); sl=lambda f,z:(f(z+4)-f(z-4))/8
    # letters on the lamp, 3.25 mm per photo pixel there
    for c_,x in zip('IONIQ5',(704.05,720.4,740.7,756.9,773.0,793.3)): X_=-(x-750.75)*3.255; h=26.5 if c_!='5' else 28.; e=1e-3; n=np.array([-(sh(X_+4)-sh(X_-4))/8,1,-sl(lam,590)]); plate(M,'lamps','x_gloss',letter(c_,h,5.4),surf(X_,578.5,lam),n,t=1.2,sink=.6,r=.3)
    # emblem on the deck, N on the tailgate (car's right)
    hc=np.array([0,3661,707.]); a,b=D0[-1],D1[-1]; tn=unit(a-b); n=np.array([0,-tn[2],tn[1]]); n=n*np.sign(n[2]); hc[2]=np.interp(hc[1],[a[1],b[1]],[a[2],b[2]])
    plate(M,'shell','x_gloss',hbadge(),hc,n,up=tn,t=2.2,sink=4,r=.8)
    nx=-(912.75-750.75)*3.255-13; nz=370.; o=surf(nx,nz,ctrP); n=np.array([-(sh(nx+4)-sh(nx-4))/8,1,-sl(ctrP,nz)]); N_=nbadge(59.)
    for k,m in (('sil','x_cut'),('red','x_red'),('bar','x_black')): plate(M,'shell',m,N_[k],o,n,t=3. if k=='sil' else 2.,sink=3,r=.6)
    # number plate
    w,h=260/.988,55.5; q=np.array([[x_,fc(z_)-(sh(0)-sh(x_)),z_] for x_ in (0,130,255) for z_ in np.linspace(168,288,25)]); t_=.30; g_=unit(np.array([0,1,t_])); pc=g_*((q@g_).max()+3.)+[0,0,0]; pc=pc+unit(np.array([0,-t_,1]))*((229-pc[2])/unit(np.array([0,-t_,1]))[2]); pn=g_; print('plate',pc.round(1),fc(229.)); blank(M,'x_plate_r',pc,pn,1); plate(M,'shell','x_gloss',box(-w-4,-h-4,w+4,h+4).buffer(-5).buffer(5).difference(box(-w-.3,-h-.3,w+.3,h+.3)),pc,pn,t=2.2,sink=26,r=.6); plate(M,'shell','x_black',box(-w-1,-h-1,w+1,h+1),pc-unit(pn)*2.,pn,t=1.,sink=24,r=.1)
    # plate lamps
    for x in (70,-70): q=np.array([x,3731,303.]); plate(M,'shell','x_gloss',box(-20,-9,20,9).buffer(2),q+d(-1,0),(0,.55,-.8),t=2.5,sink=6,r=.8); plate(M,'lamps','x_pixel',box(-15,-6,15,6),q+d(-1,0),(0,.55,-.8),t=3.,sink=.4,r=.4)
    M.add('shell','x_black',*lathe([(0,3),(5,3),(6,2),(7,0),(9.5,0),(10.5,-1),(10.5,-8)],(0,3734,325.),(0,.9,-.45),24))
    # reflectors, sensors, tow cover, small outlets in the ledge
    for sg in (1,-1):
        for x,z in ((362,229.),): o=bump(x*sg,z); n=bnorm(x*sg,z); M.add('shell','x_black',*lathe([(0,2.4),(7.5,2.4),(8,2),(8,-1),(9,-1),(9.4,1),(14,.6),(15,-3)],o+n*1.2,n,28))
        o=R['sen']*[sg,1,1]+[-3*sg,-1,0]; M.add('shell','x_black',*lathe([(0,2.4),(7.5,2.4),(8,2),(8,-1),(9,-1),(9.4,1),(14,.6),(15,-3)],o,(.8*sg,.6,0),28))
        x=526*sg; o=bump(x,186); n=bnorm(x,186); q=box(-22,-20,22,20).buffer(3); plate(M,'shell','x_dark',q.difference(q.buffer(-1.4)),o,n,t=.8,sink=1,r=.05)
    # wiper: covered arm with its hinge at the centre, blade towards the car's right
    P=np.array([[17,3557,829],[-20,3549,838.5],[-60,3542,844],[-129,3537,846.5],[-203,3532,845.5],[-282,3527.5,838],[-350,3526,826.5],[-392,3530,812]]); P=make_splprep(P.T,s=0)[0](np.linspace(0,1,40)).T-np.array([0,.76,.65])*7; w=np.interp(np.linspace(0,1,40),[0,.06,.3,.75,1],[14,19.5,20,16,7]); nn=np.array([0,.76,.65]); dn=np.array([0,.62,-.78]); sec=[(-.03,-.7),(.03,.35),(.3,1.),(.6,1.05),(1.5,.8),(1.75,.5),(1.8,-.7)]
    for i0,i1 in ((0,10),(10,31),(31,40)):   # hinge cover, arm, blade cap
        k_=np.arange(i0,i1); e=np.zeros(len(k_)); 
        if i0: e[0]=-1.2
        if i1<40: k_=np.r_[k_,i1]; e=np.r_[e,0.]
        P2,w2=P[k_].copy(),w[k_].copy(); t_=unit(P[min(i1,39)]-P[i0]); P2[0]+=t_*(1.4 if i0 else 0); G=np.stack([P2+np.outer(w2*a_,dn)+np.outer(w2*b_*.55,nn) for a_,b_ in sec]); v,f=grid(G); f=f if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])@nn).sum()>0 else f[:,::-1]; M.add('shell','x_black',v,f,deg=38)
    k_=np.arange(10,40); B_=P[k_]+np.outer(np.interp(k_,[10,14,24,34,39],[47,49,49,34,13]),dn)-nn*9; hh=np.interp(k_,[10,12,34,39],[9,12.5,12,7]); s_=[(-1.,.3),(-.9,.62),(.1,.7),(.8,.55),(1.,.2),(1.,-.5),(-1,-.5)]
    G=np.stack([B_+np.outer(hh*a_,dn)+np.outer(hh*b_*.8,nn) for a_,b_ in s_]); v,f=grid(G); f=f if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])@nn).sum()>0 else f[:,::-1]; M.add('shell','x_rubber',v,f,deg=40); M.add('shell','x_rubber',*tube(B_+np.outer(hh*.2,dn)+nn*9.5,1.3,6)); M.add('shell','x_rubber',*tube(B_-nn*10,1.6,6)); M.add('shell','x_gloss',*lathe([(0,16),(11,16),(14,12),(14,-20)],(8,3558,803),(0,.75,.66),24))
if __name__=='__main__':
    M=build(Model())
    from skin import curve; qe=np.vstack([curve('tgu',6),curve('qr1',6)]); qe=qe[np.argsort(qe[:,2])]; 
    for i,p in enumerate(M.P):   # the lamp's back wall ends inside the painted corner
        if p[1]=='x_lampback' and np.abs(p[2][:,0]).max()>700 and p[2][:,1].max()>3600: v=np.array(p[2]); lim=np.interp(v[:,2],qe[:,2],qe[:,0])-9; v[:,0]=np.sign(v[:,0])*np.minimum(np.abs(v[:,0]),lim); q=list(p); q[2]=v; M.P[i]=tuple(q)
    pickle.dump(M.P,open('p_rear.pkl','wb')); print(sum(len(p[3]) for p in M.P),'tris',sorted({p[1] for p in M.P}))
