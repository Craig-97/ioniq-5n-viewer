"""Steering wheel, column, stalks and gear selector.  Everything is measured from photographs in the wheel's own mm:
x to the car's left, y toward the driver, z up along the rim, origin in the centre of the rim.  Never mirrored, only moved."""
from sdf import *
C0=np.array([0.,-685.,681.]); RW=rot(rx=23.)
def out(q): return np.asarray(q)@RW.T+C0
def unit(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def pchip(P): P=np.array(sorted(P),float); f=PchipInterpolator(P[:,0],P[:,1]); return lambda x:f(np.clip(x,P[0,0],P[-1,0]))
def side(P,s): return np.asarray(P,float)*[s,1]
# ---- the rim tube: outer edge a true circle of 184.5, inner edge 165-d by clock angle (0 = +x, 90 = top)
_d=pchip([(-92,12.5),(-75,12.5),(-60,11.5),(-50,11.9),(-40,12.4),(-30,13.7),(-15,16),(0,17),(20,17),(30,16.8),(40,15.4),(50,13.2),(60,12.7),(92,12.5)])
def clock(t): t=np.degrees(t)%360; return np.where(t>270,t-360,np.where(t>90,180-t,t))
def tube(t): d=_d(clock(t)); return (349.5-d)/2,(19.5+d)/2                          # centre radius, half width; half depth 17.6 about y=2
YC,HB=1.6,17.4
# ---- the plane the switch blocks lie in
AP,BP,CP=-19.72,.2616,-.0746; KP=np.sqrt(1+BP*BP+CP*CP)
def pod_y(x,z,w=0.): return AP+BP*np.abs(x)+CP*z+w*KP
def pod_w(q): return (q[...,1]-pod_y(q[...,0],q[...,2]))/KP
def pod_n(s): return unit((-BP*s,1,-CP))
BO=[(82,28.6),(104,27.8),(126.8,26.8),(133.7,23.7),(144.2,17.6),(147.6,13.9),(148.7,9.7),(148.7,-4),(147.1,-9.7),(139,-15.5),(131,-20.8),(125.3,-22.6),(120.5,-23.3),(82,-23.6)]
BI=[(78,25.1),(83,25.),(104,24.8),(120.5,24.5),(125.3,23.7),(131,21.2),(140,16.3),(142.9,13.4),(143.8,10.3),(143.8,-2.9),(142.6,-6.8),(133.7,-11.8),(125.3,-15.8),(120.5,-16.8),(83,-16.8),(78,-16.8)]
# ---- airbag cover: front face with creases at x=+-48, z=22 and z=-30, running back to a deep edge
def arc(P,m=36):
    """support lines (slope, offset) of a convex profile y=H(u)"""
    P=np.array(sorted(P),float); f=PchipInterpolator(P[:,0],P[:,1]); u=np.linspace(P[0,0],P[-1,0],m); y=f(u); k=np.minimum.accumulate(np.gradient(y,u)) if y[-1]<y[0] else np.minimum.accumulate(np.gradient(y,u)); return u,y,k
HT=arc([(22,28.7),(26,27),(31,23.),(36,17),(41,9.),(45,0),(49,-11.5),(53,-26.),(56.5,-43),(58.7,-60)]); HB_=arc([(-90,-36),(-86,-14),(-80,2),(-72,12.6),(-60,20.5),(-45,25.9),(-30,28.6)]); HD=arc([(49,29.5),(53,24.),(57,15.5),(60,5.),(63,-13),(65.6,-50)]); HL=arc([(57,29.8),(62,27),(70,16.5),(75,3.5),(78.6,-16),(80,-28)])
def sup(H,u,y):
    U,Y,K=H; f=np.full(u.shape,-1e3)
    for a,b,k in zip(U,Y,K): f=np.maximum(f,(y-b-k*(u-a))/np.sqrt(1+k*k))
    return f
def hub_f(q):
    x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]
    f=y-(28.6-.0006*x*x-.0006*(z+4)**2); s=np.maximum((x-48)*.89+(y-28.3)*.456,(x-61.6)*.914+(y-1.8)*.405); lo=np.clip((-22-z)/36,0,1); h=smax(f,s,1.6+11*lo); h=smax(h,sup(HT,z+.0019*x*x-1.2,y),2.6); h=smax(h,sup(HD,.697*x+.717*z,y),4.); h=smax(h,sup(HL,.797*x-.604*z,y),9.); return smax(h,sup(HB_,z,y),9.)
YB=pchip([(-90,-13),(-60,-16),(-20,-18),(0,-26),(20,-32),(35,-45),(50,-54),(60,-57)])
def lathe(prof,C,u,n=40,a0=0.,r=1.):
    """turned part: profile (distance along u, radius)"""
    p=np.asarray(prof,float); u=unit(u); a=unit(np.cross([0,0,1.] if abs(u[2])<.9 else [1.,0,0],u)); b=np.cross(u,a); t=a0+np.linspace(0,2*np.pi,n,endpoint=False); S=C+p[:,0][:,None,None]*u+p[:,1][:,None,None]*(np.cos(t)[None,:,None]*a+np.sin(t)[None,:,None]*b); V,F=grid(S,True); g=np.gradient(p,axis=0); nn=(-g[:,1])[:,None,None]*u+g[:,0][:,None,None]*(np.cos(t)[None,:,None]*a+np.sin(t)[None,:,None]*b); m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); s=(m*nn.reshape(-1,3)[F[:,0]]).sum(); return V,(F if s>0 else F[:,::-1])
def tubeV(P,r,n=6,closed=False,up=(0,1,0)):
    P=np.asarray(P,float); 
    if closed: P=np.r_[P,P[:1]]
    V,F=grid(sweep(P,r,n,1.,up),True); c=np.repeat(P,n,0); m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); s=(m*(V-c)[F[:,0]]).sum(); return V,(F if s>0 else F[:,::-1])
def quad(o,ex,ey,nx=1,ny=1,f=None):
    """printed sheet: o top-left corner as read, ex to the right, ey down; f bends it"""
    u,v=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1),indexing='ij'); P=np.asarray(o,float)+u[...,None]*np.asarray(ex,float)+v[...,None]*np.asarray(ey,float); P=P if f is None else f(P); V,F=grid(P); return V,F,None,np.stack([u,v],-1).reshape(-1,2)
def parts():
    O=[]
    def put(m,V,F,N=None,uv='box',deg=35,node='rim'): O.append((node,m,out(V),F,None if N is None else np.asarray(N)@RW.T,uv,deg))
    def fix(m,V,F,N=None,uv='box',deg=35): put(m,V,F,N,uv,deg,'wheel')
    # ============ leather: rim tube with the two spokes grown out of it, one skin, ray-marched from the tube's centre line
    SL=[(108,27.6),(172,29.5),(172,-31),(140,-29.5),(126,-26.6),(108,-24)]
    BOI=rnd([(80,27)]+[(x-1.3,z-.8 if z>0 else z+.8) for x,z in BO[1:-1]]+[(80,-22)],3)
    def lea(q):
        t=np.arctan2(q[...,2],q[...,0]); R=np.hypot(q[...,0],q[...,2]); Rc,a=tube(t); u,v=(R-Rc)/a,(q[...,1]-YC)/HB; k=np.sqrt(u*u+v*v)+1e-6; g=np.sqrt((u/k/a)**2+(v/k/HB)**2); T=(k-1)/g
        x=np.abs(q[...,0]); w=pod_w(q); S=smax(poly2(x,q[...,2],rnd(SL,[4,1,1,9,9,4])),np.abs(w+12.5)-11.6,9.); S=smax(S,np.abs(q[...,1]-1)-17.,6.); return smax(smin(T,S,10.),-smax(poly2(x,q[...,2],BOI),-w-13.,1.),1.2)
    th=np.r_[np.arange(-59,-26,3.3),np.arange(-26,27,1.45),np.arange(27.4,61.4,3.4),61.4]; f=(th+59)/120.4
    XS=lambda R,sg:np.degrees(np.arccos((82.+(R-150)*.10 if sg>0 else 80.)/R))*sg          # the seams run almost straight up, at x = 80..86
    allt=[('wheel_perf',f,lambda R:XS(R,-1),lambda R:XS(R,1)),('wheel_lea',np.linspace(0,1,18),lambda R:XS(R,1),lambda R:180-XS(R,1)),('wheel_perf',1-f[::-1],lambda R:180-XS(R,1),lambda R:180-XS(R,-1)),('wheel_lea',np.linspace(0,1,20),lambda R:180-XS(R,-1),lambda R:360+XS(R,-1))]
    ph=np.r_[np.linspace(-np.pi/2,np.pi/2,14)[:-1],np.linspace(np.pi/2,1.5*np.pi,21)]                                          # the wrap starts at the back
    for m,f_,e0,e1 in allt:
        Ra=168.5+16*np.cos(ph)[None]; t=np.radians(e0(Ra)+(e1(Ra)-e0(Ra))*f_[:,None]); Rc,_=tube(t); c=np.stack([Rc*np.cos(t),0*t+YC,Rc*np.sin(t)],-1); e=np.stack([np.cos(t),0*t,np.sin(t)],-1); d=np.cos(ph)[None,:,None]*e+np.sin(ph)[None,:,None]*np.array([0,1.,0])
        s=np.zeros(d.shape[:2])+6
        for _ in range(70): s=s+np.clip(-lea(c+d*s[...,None])*.8,-5,5)
        P=c+d*s[...,None]
        E=.4; N=np.stack([lea(P+np.eye(3)[i]*E)-lea(P-np.eye(3)[i]*E) for i in range(3)],-1); N/=np.linalg.norm(N,axis=-1)[...,None]
        # leather is tucked into a seam at each end of the section
        P[0]-=N[0]*1.; P[-1]-=N[-1]*1.; V,F=grid(P); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (n*N.reshape(-1,3)[F[:,0]]).sum()>0 else F[:,::-1]
        ds=np.linalg.norm(np.diff(P,axis=1),axis=-1); cu=np.c_[np.zeros(len(P)),np.cumsum(ds,1)]; k0=int(np.argmin(np.abs(ph-0.))); U=np.stack([168*t,cu-cu[:,[k0]]],-1)
        put(m,V,F,N.reshape(-1,3),U.reshape(-1,2))
        if m=='wheel_perf':
            for k in (0,-1): q=P[k]+N[k]*.95; V,F=tubeV(q[:-1],.42,4,True,(np.cos(t[k,16]),.01,np.sin(t[k,16]))); put('gap',V,F,None,None)
    # cross stitching along the inside: two rows of stitches laced together
    def inner(a,p):
        a=np.radians(np.asarray(a,float)); Rc,_=tube(a); c=np.stack([Rc*np.cos(a),0*a+YC,Rc*np.sin(a)],-1); d=np.cos(p)[...,None]*np.stack([np.cos(a),0*a,np.sin(a)],-1)+np.sin(p)[...,None]*np.array([0,1.,0]); s=np.zeros(a.shape)+15.
        for _ in range(40): s=s-lea(c+d*s[...,None])*.8
        return c+d*(s+.25)[...,None]
    sg=[]; dl=np.degrees(6.2/152)
    for a0,a1 in ((19.5,160.5),(199.5,250.5),(289.5,340.5)):
        A=np.arange(a0,a1,dl)
        for k,a in enumerate(A):
            h=.27
            for s in (-1,1): sg+=[(a+.18*dl,a+.82*dl,s*h,s*h)]
            sg+=[(a-.12*dl,a+.62*dl,-h*.92,h*.92) if k%2 else (a-.12*dl,a+.62*dl,h*.92,-h*.92),(a+.38*dl,a+1.12*dl,-h*.92,h*.92) if k%2 else (a+.38*dl,a+1.12*dl,h*.92,-h*.92)][:2 if k%1==0 else 1]
    sg=np.array(sg); A0,A1,B0,B1=sg.T; q=[inner(A0+(A1-A0)*f,np.pi+B0+(B1-B0)*f) for f in (0,.5,1)]; VV,FF=[],[]; o=0
    for i in range(len(sg)): 
        p=np.array([q[0][i],q[1][i],q[2][i]]); c=unit([-p[1][0],0,-p[1][2]]); V,F=tubeV(p+c*np.array([[0],[.3],[0]]),[.26,.40,.26],3,False,(0,1,0.01)); VV.append(V); FF.append(F+o); o+=len(V)
    put('thread_lace',np.concatenate(VV),np.concatenate(FF),None,None,60)
    # ============ airbag cover
    V,F,N=mesh(lambda q:smax(hub_f(q),YB(q[...,2])-q[...,1],1.2),(-74,-60,-90),(74,31,61),1.9,.065); put('hub',V,F,N)
    def drape(P,lift=.12):                                         # lay a sheet on the cover, straight along y
        P=P.copy(); P[...,1]=30.
        for _ in range(40): P[...,1]-=hub_f(P)*.9
        P[...,1]+=lift; return P
    V,F,N,U=quad((14.,0,-39.),(-28,0,0),(0,0,-20),8,6,drape); put('dec_airbag',V,F,None,U)
    # ============ switch blocks
    for s in (-1,1):
        bo=rnd(side(BO,s),[1.5,0,5,5,5,3,3,3,3,5,5,5,3,1.5],4); bi=rnd(side(BI,s),[0,0,0,4,4,4,2.5,2.5,2.5,2.5,4,4,4,3,0,0],4); n=pod_n(s); lo=lambda a,b,y0,z0,y1,z1:((min(s*a,s*b),y0,z0),(max(s*a,s*b),y1,z1))
        def bez(q): w=pod_w(q); A=poly2(q[...,0],q[...,2],bo); B=poly2(q[...,0],q[...,2],bi); top=w-1.2-np.clip(-A*.10,0,.5); return smax(smax(smax(A,top,1.6),-w-15,1.),-smax(B,-(w+7.2),.4),.55)
        V,F,N=mesh(bez,*lo(80,150.5,-20,-25.5,24,30.5),1.1,.06); put('pod_frame',V,F,N)
        # bright line round the inside edge of the frame
        P=np.array([(x,pod_y(x,z,1.5),z) for x,z in bi if abs(x)>82.2]); P=P if s>0 else P; V,F=tubeV(P,.42,5,False,n); put('satin',V,F,None,None)
        # recess floor and the dark throat between block and cover; the frame's upper band runs on, lower, to the cover
        V,F,N=mesh(lambda q:smax(poly2(np.abs(q[...,0]),q[...,2],[(58,26),(145,25.5),(145,-17.6),(58,-26)]),np.abs(pod_w(q)+10.5+1.7*np.clip(82-np.abs(q[...,0]),0,30))/(1+.9*(np.abs(q[...,0])<82))-3.2,.6),*lo(57,146,-50,-28,14,28),2.6,.12); put('gap',V,F,N,None)
        V,F,N=mesh(lambda q:smax(poly2(np.abs(q[...,0]),q[...,2],rnd([(58,18),(66,19.2),(80.5,24.6),(84,25),(84,28.4),(80,28.4),(64,25.8),(56,25)],[0,4,4,0,0,4,4,0])),np.abs(pod_w(q)+6.6+.95*np.clip(82.5-np.abs(q[...,0]),0,30))/1.35-4.6,1.2),*lo(55,85,-40,16,9,30),1.3,.055); put('pod_frame',V,F,N)
        V,F,N=mesh(lambda q:smax(poly2(np.abs(q[...,0]),q[...,2],rnd([(58,-1),(80,-1.5),(78.5,-14.5),(66,-22),(58,-22)],2)),np.abs(pod_w(q)+6.+1.9*np.clip(81.-np.abs(q[...,0]),0,30))/1.9-1.6,1.),*lo(60,83,-44,-24,6,1),1.4,.06); put('paddle',V,F,N,None)
        # keys: two above, the block with the rollers, two below
        up=[(82.5,22.4),(111.3,22.4),(111.3,12.9),(82.5,12.9)]; uo=[(112.2,22.4),(119.5,21.8),(125.3,21.),(131,18.7),(141,12.9),(112.2,12.9)]; mid=[(82.5,11.7),(142.2,11.7),(142.2,-4.8),(82.5,-4.8)]; li=[(82.5,-5.9),(111.3,-5.9),(111.3,-15.2),(82.5,-15.2)]; lo_=[(112.2,-5.9),(140.8,-6.),(133.7,-10),(125.8,-13.5),(120.5,-14.8),(112.2,-15.2)]
        def keys(q):
            w=pod_w(q); x=np.abs(q[...,0]); z=q[...,2]; f=9.
            for P_,r,h in ((up,.7,-1.),(uo,[.7,5,5,5,1,.7],-1.),(mid,.8,-1.5),(li,.7,-1.),(lo_,[.7,1,5,5,5,.7],-1.)): f=np.minimum(f,smax(poly2(x,z,rnd(P_,r)),w-h,.55))
            return smax(smax(f,-w-9,.3),-smax(poly2(x,z,rnd([(97.4,9.4),(134,9.4),(134,-2.8),(97.4,-2.8)],.7)),-w-9.5,.3),.35)
        V,F,N=mesh(keys,*lo(82,143.5,-18,-16.5,18.5,23.5),.8,.09); put('key_black',V,F,N,None)
        # rollers. They are the same way round in both blocks, not mirrored
        zc,wc,rr=3.3,-6.9,7.3; ax=unit((1,s*BP,0)); ax=ax*1.; up_=unit(np.cross(n,ax)) ; base=lambda xl:np.array([xl,pod_y(xl,zc,wc),zc])
        smooth,plain,kn=((133,119.4),(118.7,113.1),(112.4,98)) if s>0 else ((-98,-112),(-112.6,-118.2),(-118.9,-133.2))
        def drum(x0,x1,rf,nu,na,mat,deg=30):
            xs,rs,sh=rf(x0,x1); h=1.05 if na==43 else 1.3; a=np.linspace(-h,h,na); X=np.array(xs); Pn=np.array([base(x) for x in X]); up=np.cross(ax,n); up=unit(up); S=Pn[:,None]+rs(a)[...,None]*(np.cos(a)[None,:,None]*n+np.sin(a)[None,:,None]*up); V,F=grid(S); c=V[F].mean(1); m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); k=(m*(c-np.array([base(0)*0+np.array([x,pod_y(x,zc,wc),zc]) for x in c[:,0]]))).sum(); put(mat,V,F if k>0 else F[:,::-1],None,None,deg)
        def r_smooth(x0,x1):
            xs=np.linspace(x0,x1,8); e=np.minimum(np.abs(xs-x0),np.abs(xs-x1)); xs=np.r_[x0,x0+(x1-x0)*.05,np.linspace(x0+(x1-x0)*.10,x0+(x1-x0)*.9,3),x1-(x1-x0)*.05,x1]; k=np.array([-1.6,-.35,0,0,0,-.35,-1.6])
            return xs,(lambda a:rr+.8+k[:,None]-.95*np.abs(np.cos(a*3.1+.55))[None,:]**.7),0
        def r_plain(x0,x1): xs=np.array([x0,x0+(x1-x0)*.08,x1-(x1-x0)*.08,x1]); return xs,(lambda a:np.array([-1.,0,0,-1.])[:,None]+rr-.1+0*a[None]),0
        def r_kn(x0,x1):
            nb=7; W=(x1-x0)/nb; xs=[];lv=[];ix=[]
            for i in range(nb): 
                for f,l in ((.03,0),(.16,1),(.86,1),(.99,0)): xs.append(x0+W*(i+f)); lv.append(l); ix.append(i)
            lv=np.array(lv); ix=np.array(ix)
            def rs(a): p=.2; ph_=((a[None]/p+.5*(ix[:,None]%2))%1); t=((ph_>.2)&(ph_<.8))*1.; return rr-.35+.95*lv[:,None]*t
            return np.array(xs),rs,0
        drum(*smooth,r_smooth,0,36,'roller'); drum(*plain,r_plain,0,16,'roller'); drum(*kn,r_kn,0,43,'roller',20)
        ex=np.array([-61.,-s*BP*61,0]); o=(s*143 if s>0 else -82.,0,24.); o=np.array([o[0],pod_y(o[0],24.,-.85),24.]); V,F,N,U=quad(o,ex,(0,-CP*42,-42)); put('dec_wpad'+'RL'[s>0],V,F,None,U)
        # ======== coloured tab: a sculpted cap on a dark wedge
        A=np.array([[1,81.9,47.6],[1,87.5,32.2],[1,105.1,45.9],[1,123.4,30.1]]); k=np.linalg.lstsq(A,np.array([-3.2,.5,4.1,10.4]),rcond=None)[0]; kn_=np.sqrt(1+k[1]**2+k[2]**2)
        T=rnd(side([(81.6,47.8),(107.6,46.6),(124.6,30.6),(121.5,29.3),(87.2,31.6)],s),[2.6,7,2.2,2.,2.6],6); tw=lambda q:(q[...,1]-(k[0]+k[1]*np.abs(q[...,0])+k[2]*q[...,2]))/kn_
        V,F,N=mesh(lambda q:(lambda w,p:smax(smax(p,w-.5+.0016*(np.abs(q[...,0])-100)**2*.5,2.3),-w-4.2,.5))(tw(q),poly2(q[...,0],q[...,2],T)),*lo(79.5,127,-12,27.5,15,50),.95,.025); put('tab_drive' if s>0 else 'tab_ngb',V,F,N,None)
        V,F,N=mesh(lambda q:(lambda w,p:smax(smax(p+.8+np.clip(-w-4,0,30)*.16,w+3.8,.6),-w-21,2.5))(tw(q),poly2(q[...,0],q[...,2],T)),*lo(79.5,127,-32,27,10,49),1.6,.05); put('gloss',V,F,N,None)
        V,F,N=mesh(lambda q:rbox(loc(q,(s*101,tw(np.array([s*101,0,30.]))*-1*kn_-9,29.5)),(26,12,8),2),*lo(86,116,-14,24,8,35),1.8,.06); put('satin_dark',V,F,N,None)
        w=17.; xc=98.5; o=np.array([s*xc+w/2,0,38.9+w*.2]); o[1]=k[0]+k[1]*abs(o[0])+k[2]*o[2]+.72*kn_; V,F,N,U=quad(o,(-w,-s*k[1]*w,0),(0,-k[2]*w*.4,-w*.4)); put('dec_wtab'+'RL'[s>0],V,F,None,U)
        # ======== round button with the bright ring, on its barrel; soft shell behind
        c=np.array([s*77.6,.6,-67.7]); bn=unit((-.24*s,1,.06)); B=lambda m,p,nn=44:put(m,*lathe(p,c,bn,nn),None,None,32)
        B('button',[(.45,0),(.5,5),(.8,9.6),(1.35,12.6),(1.3,13.1),(.4,13.3)],40); B('satin',[(.3,13.1),(1.35,13.3),(1.45,13.7),(.2,14.0)],40); B('glow_white',[(.3,14.),(1.55,14.3),(1.9,15.2),(1.5,16.1),(.4,16.25)],48); B('gloss',[(.4,16.2),(1.4,16.4),(1.3,17.),(.3,17.5),(-2.4,17.7)],48); B('satin',[(-2.4,17.5),(-2.5,18.),(-4.4,18.),(-4.6,17.3)],48)
        # barrel with grip notches
        t=np.linspace(0,2*np.pi,97); g=(np.abs(((t/(2*np.pi)*8)%1)-.5)<.2); a=unit(np.cross([0,0,1.],bn)); b=np.cross(bn,a); S=[]
        for y,r,nt in ((-4.4,17.1,0),(-7,17.1,0),(-7.6,17.1,1),(-15,17.1,1),(-15.6,17.1,0),(-24,16.6,0),(-30,15,0)): R=r-1.5*nt*g; S.append(c+y*bn+R[:,None]*(np.cos(t)[:,None]*a+np.sin(t)[:,None]*b))
        V,F=grid(np.array(S)); m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (m*(V[F[:,0]]-c-((V[F[:,0]]-c)@bn)[:,None]*bn)).sum()>0 else F[:,::-1]; put('hard',V,F,None,None,28)
        w=9.6; ex=unit(np.cross(bn,[0,0,1.]))*1.; ex=ex if ex[0]<0 else -ex; ey=np.cross(ex,bn); ey=ey if ey[2]<0 else -ey; o=c+bn*.78-ex*w/2-ey*w/2; V,F,N,U=quad(o,ex*w,ey*w); put('dec_wbtn'+'RL'[s>0],V,F,None,U)
        # ======== paddle: a satin blade with a curved front edge, its dark side running back, an arm to the hub
        pa=curve([(114,-63,51),(119,-57,49),(129,-46,43),(136,-40,33),(139.3,-39,18),(139.8,-40,1),(138.8,-40.5,-15),(136,-41,-26.5),(129.5,-42,-33.5),(118.5,-43.5,-41)],30); tt=np.linspace(0,1,30); wd=5+10*np.clip(tt/.2,0,1); wd=np.where(tt>.55,np.clip(pa[:,0]-114.5,3,22),wd); pa=pa*[s,1,1]; dp=pchip([(0,3),(.15,9),(.3,16),(.6,17),(1,16)])(tt)
        S=[]
        for i,p in enumerate(pa): inw=np.array([-s,-.18,-.12+.25*(1-tt[i])]); inw/=np.linalg.norm(inw); q=[p+[-s*2.4,-dp[i],0],p+[s*.1,-dp[i],0],p+[s*.9,-3.5,0],p+[s*.2,-.9,0],p+[-s*1.6,0,0],p+inw*6+[0,-.4,0],p+inw*wd[i]+[0,-.9,0],p+inw*(wd[i]+.7)+[0,-1.8,0],p+inw*wd[i]+[0,-3,0],p+[-s*3.6,-4.2,0]]; S.append(q)
        S=np.array(S); S=np.concatenate([S[:1].mean(1,keepdims=True).repeat(S.shape[1],1),S,S[-1:].mean(1,keepdims=True).repeat(S.shape[1],1)]); V,F=grid(S,True); ce=np.repeat(S.mean(1),S.shape[1],0); m=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (m*(V-ce)[F[:,0]]).sum()>0 else F[:,::-1]; put('paddle',V,F,None,None,28)
        V,F,N=mesh(lambda q:smax(rbox(loc(q,(s*98,-66,-5.5),rot(rz=s*14)),(74,24,28),4),-(np.hypot(np.abs(q[...,0])-112,q[...,2]+26)-14),3.),*lo(56,137,-90,-16,-44,15),2.,.08); put('paddle',V,F,N,None)
        V,F,N=mesh(lambda q:cyl(loc(q,(s*120,-56,-1)),5.2,10,1.,0),*lo(113,127,-63,-8,-49,6),1.3,.05); put('satin_dark',V,F,N,None)
        o=np.array([s*123+4.5,-46.6,36.]); V,F,N,U=quad(o,(-9,s*-1.6,0),(0,0,-9)); put('dec_wpdl'+'RL'[s>0],V,F,None,U)
    # ============ lower spoke: a V-shaped satin band round a dished opening
    vo=[(50,-64),(46,-78),(42.5,-88),(39.6,-96),(37.2,-114),(35.1,-127.8),(33,-140.4),(30,-148.2),(21,-160.8),(16.8,-165.6),(12.6,-167.7),(0,-168.3)]; vi=[(41,-64),(37.4,-78),(34.6,-88),(32.4,-99.6),(30,-115.8),(27.6,-133.8),(25.8,-142.2),(22.8,-148.8),(15,-159.6),(11.4,-161.4),(0,-161.8)]; op=[(14,-64),(13.5,-104.4),(13.5,-124.8),(12.3,-130),(9,-136.8),(6,-141),(0,-141.9)]
    sym=lambda P:np.array(list(P)+[(-x,z) for x,z in P[::-1][1:]],float); VO,VI,OP=sym(vo),sym(vi),sym(op); vy=pchip([(-170,22.6),(-150,22.3),(-135,20.4),(-118,16.),(-104,10.4),(-94,4.),(-84,-6),(-74,-17),(-64,-24)])
    def even(P,n=71):
        P=rnd(P,4,4,False); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; w=np.linspace(-1,1,n); w=(np.sign(w)*np.abs(w)**.8+1)/2; return np.stack([np.interp(w*t[-1],t,P[:,i]) for i in (0,1)],1)
    o_,i_,p_=even(VO),even(VI),even(OP); wd=np.linalg.norm(o_-i_,axis=1)[:,None]; R=[]
    for d,h in ((0,-24),(0,-1.1),(.3,-.35),(1.,0)): q=o_+(i_-o_)*d/wd; R.append((q,h))
    for d,h in ((-1.,0),(-.3,-.3),(.1,-1.6)): q=i_+(i_-o_)*d/wd; R.append((q,h))
    for f in (.12,.3,.5,.7,.88,1.): R.append((i_+(p_-i_)*f,-1.6-13.3*f**.9))
    R.append((p_,-26.)); S=np.array([[(x,vy(z)+h,z) for x,z in q] for q,h in R]); face=lambda V,F:F if (np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])[:,1]).sum()>0 else F[:,::-1]
    for a,b,mt in ((0,1,'spoke'),(1,3,'satin'),(3,4,'spoke'),(4,6,'satin'),(6,len(R)-1,'spoke')):
        V,F=grid(S[a:b+1]); ref=grid(S)[1]; V2=S.reshape(-1,3); up=(np.cross(V2[ref[:,1]]-V2[ref[:,0]],V2[ref[:,2]]-V2[ref[:,0]])[:,1]).sum()>0; put(mt,V,F if up else F[:,::-1],None,None,32)
    V,F=grid(np.array([S[-1],S[0]])); put('spoke',V,F if up else F[:,::-1],None,None,32)
    V,F,N=mesh(lambda q:rbox(loc(q,(0,-13,-94)),(30,12,21),4),(-16,-20,-106),(16,-6,-82),1.8,.12); put('wheel_back',V,F,N,None)
    # ============ back of the wheel: a smooth shell between the cover and the column
    EU=sym([(0,55),(21,54),(31,52),(40,48),(50,38),(60,28.5),(67,12),(70,-8),(74,-30),(80,-42),(95,-47),(98.5,-58),(92,-79),(77,-90.5),(50,-93),(0,-94)])[:-1]; EP=[(56,26.5),(118,22.5),(130,13),(133,-8),(121,-26),(109,-29.3),(97,-32.7),(79,-35.6),(56,-42)]
    def shell(q):
        x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]; t=np.clip(-36-y,0,60); f=smax(poly2(q[...,0],z,EU)+4.2+t*.09,np.abs(y+54.5)-33.5+3*np.clip((-z-30)/20,0,1),7.); g=smax(poly2(x,z,EP)+1.,np.abs(pod_w(q)+25)-11.5,6.); return smax(smin(f,g,9.),-(L((q-np.array([0,-40,-128.]))/np.array([1.4,1.,1.]))-44),6.)
    V,F,N=mesh(shell,(-137,-93,-97),(137,24,62),3.,.2); put('wheel_back',V,F,N,None)
    V,F=tubeV([(x*1.0,-37,z) for x,z in [(-94.4,-56),(-93,-63),(-88,-76.4),(-75,-86.4),(-48,-88.8),(0,-89.8),(48,-88.8),(75,-86.4),(88,-76.4),(93,-63),(94.4,-56)]],.5,4); put('gap',V,F,None,None)
    # ============ N badge, 51.5 mm wide, on the cover
    import trimesh
    g=trimesh.load('../../site/assets/seat.glb',process=False); B=[]
    for n in g.graph.nodes_geometry:
        T,k=g.graph[n]; m=g.geometry[k]; nm=m.visual.material.name
        if nm in ('logo_white','logo_red','badge'): v=np.asarray(m.vertices,float)/65535; v=v@T[:3,:3].T+T[:3,3]; B.append((nm,np.stack([v[:,0],-v[:,2],v[:,1]],1)*1000,np.asarray(m.faces)))
    A=np.concatenate([v for n,v,f in B if n!='badge']); mid=(A[:,1].min()+A[:,1].max())/2; B=[(n,v,f[(v[f][:,:,1].max(1)<mid)]) for n,v,f in B]; A=np.concatenate([v[np.unique(f)] for n,v,f in B if n!='badge' and len(f)]); u,sv,vh=np.linalg.svd(A-A.mean(0),full_matrices=False)
    n=vh[2]*np.sign(-vh[2][1]); ex=np.array([1.,0,0]); ex-=n*(ex@n); ex/=np.linalg.norm(ex); up=np.cross(n,ex); up*=np.sign(up[2]); ctr=(A.max(0)+A.min(0))/2; k=51.5/np.ptp(A@ex)
    for nm,v,f in B:
        d=v-ctr; fr=A@n; q=np.stack([-(d@ex),(d@n-(fr.max()-ctr@n))*k*.5+29.5,(d@up)],1)*[k,1,k]+[.3,0,-1.6]
        if len(f): put({'badge':'gloss'}.get(nm,nm),q,f,None,'box')
    d=[(26.2-u,29.72,-11.75+h) for u,h in ((35.7,.75),(42.5,.75),(50.6,17.5),(44.3,17.5))]; put('badge_bar',np.array(d),np.array([(0,1,2),(0,2,3)]),None,None)
    # ============ column shroud (fixed): flares toward the wheel, split line, ball sockets, reach lever in a scoop
    hw=pchip([(-270,66),(-210,72),(-165,79),(-140,84),(-112,91),(-90,93)]); zt=pchip([(-270,40),(-220,44),(-190,50),(-150,54.5),(-120,57),(-90,56)]); zb=pchip([(-270,-106),(-200,-105),(-170,-100),(-130,-87),(-104,-72),(-90,-60)])
    def shroud(q):
        x,y,z=q[...,0],q[...,1],q[...,2]; W=hw(y); T=zt(y); Bt=zb(y); f=smax(np.abs(x)-W+.0010*(z+5)**2,z-(T-.0035*x*x),20.); f=smax(f,Bt+.0035*x*x-z,22.); f=smax(f,y+94,11.); f=smax(f,-(y+268),4.)
        for s in (-1,1): f=smax(f,-(L(loc(q,(s*86,-144.5,3.5)))-18.2),2.5)
        sc=loc(q,(84,-176,-80)); f=smax(f,-(L(sc/np.array([22.,62,24]))-1)*20,5.); return f
    V,F,N=mesh(shroud,(-97,-272,-110),(97,-92,60),3.,.2); fix('hard_soft',V,F,N)
    def on(P,f,lift):
        P=np.array(P,float)
        for _ in range(25): P-=grad(f,P,.5)*f(P)[:,None]
        return P+grad(f,P,.5)*lift
    for s in (-1,1):
        fix('hard',*mesh(lambda q:smax(L(loc(q,(s*78,-143,6)))-15.6,-(np.abs(q[...,0])-70),1.),(min(s*60,s*96),-160,-11),(max(s*60,s*96),-126,23),2.2,.14)[:3],None)
        for P in ([(s*90,-125,2),(s*92,-112,1),(s*93,-101,0)],[(s*82,-164,-1),(s*79,-174,-8),(s*76,-183,-17),(s*74,-194,-21),(s*70,-225,-22),(s*66,-262,-22)]): V,F=tubeV(on(curve(P,14),shroud,-.25),.55,5); fix('gap',V,F,None,None)
    V,F,N=mesh(lambda q:smin(capsule(q*[1,1,1],(66,-150,-84),(82,-214,-78),6.5,5.5),capsule(q,(82,-214,-78),(80,-226,-74),5.5,4.5),3),(54,-234,-94),(92,-140,-66),1.9,.11); fix('hard',V,F,N,None)
    # ============ stalks: ball socket, arm, barrel with a satin end.  The left one is lights, the right one wipers
    for s in (-1,1):
        m=np.array([s,1,1.]); A,M,E_,G=[np.array(p,float)*m for p in ((180.1,-76.8,48.7),(163.8,-89.3,48.2),(116.5,-122.,50.7),(82.,-143.,5.))]; w=unit(E_-A); n=unit(np.array([-s*.0,.83,0])+0*w); n=unit(np.array([-s*.56,.83,.0])-w*(np.array([-s*.56,.83,0.])@w)); z=np.cross(w,n)*(1 if np.cross(w,n)[2]>0 else -1); cut=15.
        ax_=lambda q:(q-A)@w; body=lambda q:smin(smin(capsule(q,A,M,14.6,16.4),capsule(q,M,E_,16.4,13.2),3.),smin(capsule(q,E_,G,12.4,8.6),capsule(q,E_,(E_+M)/2,12,14.8),6.),5.); B0=np.minimum.reduce([A,E_,G,M])-19; B1=np.maximum.reduce([A,E_,G,M])+19
        sl=lambda q,dz:smax(rbox(np.stack([ax_(q)-1.6,(q-A)@n-17.4,(q-A)@z-dz],-1),(14.,9.6,6.6),2.6),-9.+0*q[...,0],.1)
        V,F,N=mesh(lambda q:np.maximum(smax(smax(body(q),-sl(q,4.8),.9),-sl(q,-10.2),.9),ax_(q)-cut),B0,B1,1.6,.10); fix('knob',V,F,N,None)
        V,F,N=mesh(lambda q:np.maximum(body(q)+.45,np.abs(ax_(q)-cut-.4)-.7),B0,B1,2.2,.12); fix('gap',V,F,N,None)
        nt=lambda q:rbox(np.stack([ax_(q)-(cut+17.5),(q-A)@n-16.5,(q-A)@z-2.],-1),(8.5,8,13),1.8)
        V,F,N=mesh(lambda q:smax(np.maximum(body(q),cut+.9-ax_(q)),-nt(q),.8),B0,B1,1.8,.15); fix('stalk',V,F,N,None)
        # printing round the barrel
        s0,s1,a0,a1=cut+2.,cut+36.,-1.25,1.15; S_,A_=np.meshgrid(np.linspace(0,1,11),np.linspace(0,1,19),indexing='ij'); sr=np.radians(1); P=[]
        for u,v in zip(S_.ravel(),A_.ravel()):
            t=s0+(s1-s0)*u; a=a1+(a0-a1)*v; P.append((A+w*t,np.cos(a)*n+np.sin(a)*z))
        c=np.array([p[0] for p in P]); d=np.array([p[1] for p in P]); r=np.full(len(c),15.)
        for _ in range(30): r-=body(c+d*r[:,None])
        V=c+d*(r+.12)[:,None]; _,F=grid(V.reshape(11,19,3)); m_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (m_*d[F[:,0]]).sum()>0 else F[:,::-1]; U=np.stack([S_.ravel() if s>0 else 1-S_.ravel(),A_.ravel()],-1)
        fix('dec_stalk'+'RL'[s>0],V,F,None,U,80)
        o=A+w*8.4+z*3.+n*(15.9); ex=(w if s<0 else w)*7*(1 if w[0]<0 else -1); ex=ex if ex[0]<0 else -ex; V,F,N,U=quad(A+w*5.+n*15.95-ex*.36+z*.1,ex*.72,-z*5.); fix('dec_stkend'+'RL'[s>0],V,F,None,U)
    # ============ gear selector: a turned satin barrel with ribbed grips and a P button in its end
    C=np.array([-193.,-72.4,-44.2]); u=unit((-.827,.551,.109)); n=unit(np.array([.56,.83,0])-u*(np.array([.56,.83,0])@u)); z=np.cross(u,n); z=z if z[2]>0 else -z
    rp=pchip([(-1,11),(0,13.4),(2,15.6),(6,17.5),(11,18.6),(20,19.5),(33.7,19.8),(48,19.6)])
    def knob(q):
        d=q-C; s_=-(d@u); r=np.sqrt(np.maximum((d*d).sum(-1)-s_*s_,1e-9)); f=smax(r-rp(s_),-s_-.0,2.4); f=smax(f,s_-45.2,.8); f=smax(f,-smax(r-10.9,s_-1.2,.4),.4)
        for sg in (1,-1):
            a=np.arctan2(d@z,sg*(d@n)); e=np.hypot((s_-16.8)/10.2,a/.9); f=smax(f,-smax((e-1)*9.,-(r-rp(s_)+2.2),.5),.6)
        return f
    lo_=C-40; hi_=C+40; V,F,N=mesh(knob,np.minimum(C+np.array([-24,-50,-30]),C-24),np.maximum(C+np.array([54,24,24]),C+24),1.15,.08); fix('knob',V,F,N,None)
    for sg in (1,-1):                                               # ribs in both grips, along the barrel's edge
        for i in range(9):
            a=(i-4)*.19; e=np.sqrt(max(1-(a/.88)**2,0)); q=[]
            for t in np.linspace(-1,1,7): s_=16.8+t*(9.8*e-.2); r=float(rp(s_))-1.25-.75*t**6; q.append(C-u*s_+r*(np.cos(a)*sg*n+np.sin(a)*z))
            V,F=tubeV(np.array(q),.55,5,False,z); fix('knob',V,F,None,None)
        g_=[C-u*(16.8+10.4*np.cos(t)*k_)+(float(rp(16.8+10.4*np.cos(t)*k_))-1.75)*(np.cos(.92*np.sin(t)*k_)*sg*n+np.sin(.92*np.sin(t)*k_)*z) for k_ in (0.01,.4,.75,1.) for t in np.linspace(0,2*np.pi,28,endpoint=False)]; V,F=grid(np.array(g_).reshape(4,28,3),True); m_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (m_@n*sg).sum()>0 else F[:,::-1]; fix('gap',V,F,None,None)
    fix('knob',*lathe([(-1.,0),(-1.05,6),(-.5,8.6),(.3,9.6),(.2,10.1),(-1,10.3)],C,u,36),None,None); fix('satin',*lathe([(-1.,10.6),(.75,10.9),(.75,11.7),(-1.2,12.9)],C,u,40),None,None)
    fix('satin',*lathe([(-45.,19.),(-45.1,20.4),(-46.4,20.4),(-46.6,19.)],C,u,48),None,None); fix('gloss',*lathe([(-46.4,19.),(-46.5,19.9),(-53.,19.9),(-53.4,18.5)],C,u,48),None,None,35)
    w=8.; ex=np.cross(u,[0,0,1.]); ex=unit(ex); ex=ex if ex@np.array([-1,-.3,0])<0 else -ex; ex=unit(np.cross(u,z)); ex=ex*(1 if ex@n<0 else -1); V,F,N,U=quad(C+u*.55-ex*w/2+z*w/2,ex*w,-z*w,3,3); fix('dec_gearp',V,F,None,U)
    H=np.stack([u,n,z],1); hc=C-u*88; bx=lambda q:(lambda k:smax(rbox(k-[0,-1.,-1.],(75,30,38),7),k[...,1]-13.4-.01*(k[...,0]-30),1.6))(loc(q,hc,H)); V,F,N=mesh(bx,(-168,-150,-84),(-80,-55,-20),2.,.11); fix('gear_box',V,F,N,None)
    ex=-u; o=hc+u*(39.5)+n*13.75+z*15; ex=-u*46; 
    V,F,N,U=quad(C-u*99.9+n*13.75+z*12.6,u*46,-z*30); fix('dec_gear',V,F,None,U)
    a=np.linspace(0,1,13); S_=[[C-u*(47.+5.4*t)+20.05*(np.cos(b)*n+np.sin(b)*z) for b in np.linspace(1.0,-1.0,17)] for t in (1,0)]; V,F=grid(np.array(S_)); m_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F if (m_@n).sum()>0 else F[:,::-1]; fix('dec_gearring',V,F,None,np.array([[t,b] for t in (0,1) for b in np.linspace(0,1,17)]),80)
    return O
