"""Carpet, sill edges, kick panels, mats, pedals and the footrest.
Pedals, footrest and the driver's mat are the same way round in left- and right-hand drive cars (photos S13, G1 against U32, O55, O56), so they sit in the node 'wheel', drawn about the wheel's centre x = 0."""
from sdf import *; from body import orient
import shapely.geometry as sg, mapbox_earcut as ec
SH=np.array([0.,0,0])                                                      # the pedals stand 21 mm nearer the console (-x) in the left-hand drive studio car; the British cars measured here are followed
Y0=[-1520,-1450,-1340,-1296,-1268,-1244,-1228,-1200,-1150,-1100,-1000,-930,-760,-640,-560,420,470,560]; Z0=[570,470,300,222,150,104,76,50,34,28,28,24,-14,-33,-36,-36,40,120]
ZP=PchipInterpolator(Y0,Z0); zc=lambda y:ZP(np.clip(y,-1520,560)); dZ=ZP.derivative(); nz=lambda y:(lambda d:np.stack([0*d,-d,1+0*d],-1)/np.sqrt(1+d*d)[...,None])(dZ(np.clip(y,-1520,560)))   # normal of the floor
on=lambda x,y,h:np.stack([x,y,zc(y)],-1)+nz(y)*h                         # h mm above the carpet, square to it
zm=lambda y:zc(y)+8.
pchip_=lambda P:(lambda f:lambda z:float(f(z)))(PchipInterpolator(*np.array(P,float).T))
def frame(t,ry,rz):
    a,b,t=np.radians([rz,ry,t]); Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); Ry=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]])
    return Ry@Rz@np.array([[1,0,0],[0,-np.sin(t),np.cos(t)],[0,np.cos(t),np.sin(t)]])   # columns: across, up the plate, out of the plate
def inset(P,d):
    P=np.asarray(P,float); a=np.roll(P,1,0); b=np.roll(P,-1,0); u=lambda v:v/np.maximum(np.linalg.norm(v,axis=1),1e-9)[:,None]; e,f=u(P-a),u(b-P); n1,n2=np.c_[-e[:,1],e[:,0]],np.c_[-f[:,1],f[:,0]]; m=n1+n2; return P+m*(d/np.maximum((m*n1).sum(1),.4))[:,None]
def ccw(P): P=np.asarray(P,float); x,y=P.T; return P if (x*np.roll(y,-1)-y*np.roll(x,-1)).sum()>0 else P[::-1]
def cut(P): P=np.asarray(P,float); return ec.triangulate_float64(P,np.array([len(P)],np.uint32)).reshape(-1,3).astype(int)
def prism(P,z0,z1,b=.4):
    """upright block over the outline P with a bevelled top edge"""
    P=ccw(P); n=len(P); r=[np.c_[P,np.full(n,z0)],np.c_[P,np.full(n,z1-b)],np.c_[inset(P,b),np.full(n,z1)]]; V=np.concatenate(r); k=np.arange(n); q=(k+1)%n; F=[]
    for i in (0,1): F+=[np.c_[k+i*n,q+i*n,q+(i+1)*n],np.c_[k+i*n,q+(i+1)*n,k+(i+1)*n]]
    T=cut(r[2][:,:2]); c=np.cross(r[2][T[:,1]]-r[2][T[:,0]],r[2][T[:,2]]-r[2][T[:,0]])[:,2]; T=np.where((c<0)[:,None],T[:,::-1],T); return V,np.concatenate(F+[T+2*n])
def parts():
    O=[]; add=lambda m,V,F,N=None,uv='box',deg=40,n='cabin':O.append((n,m,V,F,N,uv,deg)); fl=lambda V,F,N,R:(V,F[:,::-1] if np.linalg.det(R)<0 else F,N)
    # ---- carpet: flat under the seats, up to the heel rest, then the toe board
    fy=np.r_[np.linspace(-1520,-1340,4),np.linspace(-1310,-1190,16),np.linspace(-1175,-900,10),np.linspace(-860,-560,8),np.linspace(420,560,5)]; fx=np.r_[-742,-726,-700,-660,np.linspace(-590,590,17),660,700,726,742]; lift=np.interp(np.abs(fx),[660,700,726,742],[0,5,20,46]); S=[[(x,y,zc(y)+l*np.clip((y+1500)/300,0,1)) for x,l in zip(fx,lift)] for y in fy]; V,F=grid(S); add('floor_carpet',V,orient(V,F,(0,-600,1500)),None,'box',60)
    for s in (-1,1):       # kick panels between the toe board and the door, edge of the sill
        kx=pchip_([(-36,735),(40,733),(160,717),(240,709),(280,703),(360,688),(440,675),(520,672),(600,678),(700,692)]); V,F=grid([[(s*(kx(z)*(1-w)+726*w-6*np.sin(np.pi*w)),y,z) for y,w in zip((-1013,-1030,-1060,-1110,-1190,-1300,-1500),(0,.05,.2,.5,.85,1,1))] for z in (-36,40,100,160,220,280,340,400,460,520,600,700)]); add('hard_soft',V,F,None,'box',60)
        V,F=grid([[(s*(kx(z)+d),-1013-e,z) for d,e in ((0,0),(2,-5),(8,-7),(60,-7))] for z in (-36,40,100,160,220,280,340,400,460,520,600,700)]); add('hard_soft',V,F,None,'box',50)
        V,F=grid([[(s*(746+3*(z>700)),y,z) for y in np.linspace(-1300,-960,5)] for z in (480,600,700,792)]); add('hard_soft',V,F,None,'box',60)
        pr=rnd([(744,64),(731,57),(708,25),(694,14),(684,6),(676,-38)],[0,8,14,8,5,0],4,False); V,F=grid([[(s*x,y,z) for y in np.linspace(-1000,900,12)] for x,z in pr]); add('hard_soft',V,orient(V,F,(0,0,900)),None,'box',50)
    # ---- mats
    def mat(P,n,x0):
        """P: line of the red piping, read off the photographs; the binding lies outside it"""
        P=ccw(P); P=np.concatenate([a+(b-a)*np.linspace(0,1,max(1,int(np.ceil(np.linalg.norm(b-a)/42))),endpoint=False)[:,None] for a,b in zip(P,np.roll(P,-1,0))]); m=len(P); yy=np.linspace(-1500,0,3001); aa=np.r_[0,np.cumsum(np.hypot(np.diff(yy),np.diff(zc(yy))))]   # widths are measured on the sloping floor, not in plan
        U_=np.c_[P[:,0],np.interp(P[:,1],yy,aa)]; Q=lambda d,h:(lambda q:on(q[:,0]+x0,np.interp(q[:,1],aa,yy),7.+h))(inset(U_,-d) if d else U_)
        poly=sg.Polygon(inset(P,.8)); ys=np.r_[-1300,-1256,-1244,-1236,-1228,-1214,-1200,-1175,-1150,-1100,-1040,-985,-930,-845,-760,-700,-640,-560,-300]; VV,FF,o=[],[],0
        for a,b in zip(ys[:-1],ys[1:]):
            g=poly.intersection(sg.box(-900,a,900,b))
            for x_ in range(-300,300,60):
              for p in (lambda t:getattr(t,'geoms',[t]))(g.intersection(sg.box(x_,a,x_+60,b))):
                if p.geom_type!='Polygon' or p.area<.5: continue
                q=np.array(p.exterior.coords)[:-1]; T=cut(q); VV.append(on(q[:,0]+x0,q[:,1],7.)); FF.append(T+o); o+=len(q)
        V=np.concatenate(VV); F=np.concatenate(FF); add('mat_rib',V,orient(V,F,(x0,-900,4000)),nz(V[:,1]),'box',60,n)
        ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[U_,U_[:1]],axis=0),axis=1))]; ps=7.8; ln*=round(ln[-1]/ps)*ps/ln[-1]
        i0=0
        while i0<m:                                                        # binding with its two rows of red stitches, in lengths the texture can hold
            i1=min(m,np.searchsorted(ln,ln[i0]+1800)); k=np.arange(i0,i1+1)%m; R=[(1.2,.2),(3.2,1.3),(6,1.7),(8.8,1.3),(10.8,-.2),(11.6,-2.6)]; S=np.array([Q(d,h)[k] for d,h in R]); base=np.floor(ln[i0]/ps)*ps; v=np.array([0,.17,.42,.67,.86,1.]); U=np.stack([np.broadcast_to((ln[i0:i1+1]-base)/2048,S.shape[:2]),np.broadcast_to(v[:,None],S.shape[:2])],-1); V,F=grid(S); add('mat_edge',V,orient(V,F,(x0,-900,4000)),None,U.reshape(-1,2),70,n); i0=i1
        S=np.array([Q(11.6,-2.6),Q(11.4,-8.5)]); V,F=grid(S,True); add('mat_rib',V,orient(V,F,(x0,-800,60),True),None,'box',60,n)
        c=Q(0,.7); V,F=grid(sweep(np.r_[c,c[:1]],1.7,6,1,(0,0,1)),True); add('mat_pipe',V,F,None,None,80,n)
    front=[(-273,-872),(-271,-913),(-267,-949),(-263,-983),(-257,-1013),(-248,-1044),(-240,-1080),(-234,-1112),(-229,-1140),(-213,-1157),(-190,-1168),(-153,-1181),(-118,-1203),(-88,-1221),(-61,-1230),(-30,-1233),(20,-1232.5),(70,-1232),(110,-1231),(130,-1229),(144,-1221),(153,-1206),(154.5,-1175),(154.5,-1143),(160,-1116),(174,-1101),(199,-1092),(235,-1089),(260,-1086),(275,-1075),(279,-1056),(278,-1030)]
    c=curve(front,104); lft=rnd([(278,-1030),(260,-900),(246,-470),(-256,-470),(-273,-872)],[0,60,34,34,0],5,False); D=np.r_[c,lft[1:-1]]; D=D[np.r_[True,np.linalg.norm(np.diff(D,axis=0),axis=1)>1.5]]; mat(D+[SH[0]-3,0],'wheel',0.)
    q=rnd([(-232,-470),(232,-470),(240,-1030),(206,-1178),(150,-1236),(-190,-1236),(-236,-1190)],[34,34,90,70,50,36,40],7); mat(q,'cabin',-371.)
    # N badge woven on the driver's mat, always beside the door and read from there (mirrored with the car)
    o=np.array([604.7,-958.]); a,b=np.array([0,29.9]),np.array([-12.95,0]); V=np.array([o-a+b,o+a+b,o+a-b,o-a-b]); V=on(V[:,0],V[:,1],7.6); add('dec_floorn',V,orient(V,np.array([[0,1,2],[0,2,3]]),(604,-958,900)),None,np.array([[0,0],[1,0],[1,1],[0,1]],float))
    # ---- pedals: rubber pad in a satin tray, square satin studs standing in wells, the pad bowed toward the foot
    def pedal(c,R,P,rad,studs,sag,half):
        c=np.asarray(c,float)+SH; P=rnd(P,rad,5); w=np.abs(P).max(0)+3; bend=lambda q:np.stack([q[...,0],q[...,1],q[...,2]+q[...,1]**2/(2*sag)+2],-1); lo,hi=np.r_[-w,-15-w[1]**2/(2*sag)],np.r_[w,4]
        def pad(X): q=bend(X); d=smax(poly2(q[...,0],q[...,1],P)+3.3,np.abs(q[...,2]+4.4)-4.4,.9); d=smax(d,-smax(poly2(q[...,0],q[...,1],P)+7.2,-(q[...,2]+1.5),.6),.5); return np.maximum(d,-np.min([np.maximum(np.maximum(np.abs(q[...,0]-x),np.abs(q[...,1]-y))-7.6,-(q[...,2]+4.6)) for x,y in studs],0))
        def tray(X): q=bend(X); e=poly2(q[...,0],q[...,1],P); return smin(smax(np.abs(e+1.9)-1.9,np.abs(q[...,2]+3.2)-4.6,1.3),smax(e+1,np.abs(q[...,2]+9.2)-1.4,.8),.4)
        put=lambda m,V,F,N:add(m,V@R.T+c,F[:,::-1] if np.linalg.det(R)<0 else F,N@R.T,None,40,'wheel')
        put('pedal_rubber',*mesh(pad,lo,hi,1.5,.07)); put('pedal_satin',*mesh(tray,lo,hi,1.4,.07))
        for x,y in studs:
            h=5.4; V,F=prism([(-h,-h),(h,-h),(h,h),(-h,h)],-6,0,.7); V=V+[x,y,0]; V[:,2]-=2+y*y/(2*sag)-2.6+(V[:,1]-y)*y/sag; add('pedal_satin',V@R.T+c,F[:,::-1] if np.linalg.det(R)<0 else F,None,None,25,'wheel')
        return lambda x,y,z:np.array([x,y,z])@R.T+c
    p,q=29.1,17.; st=[((i-1)*p+3.2-p/4,q/2) for i in range(3)]+[((i-1)*p+3.2+p/4,-q/2) for i in range(3)]
    B=pedal((-19.1,-1133.3,239.8),frame(41.8,.4,-1.),[(-51.1,30.7),(40.9,31.7),(51.3,-29.4),(-41.1,-32.1)],[8,8,8,8],st,150.,0)
    st=[((6.85 if k%2==0 else -6.85)-2.2,(3-k)*14.7) for k in range(7)]; A=pedal((-166.1,-1183.6,233.2),frame(40,1.1,-.9),[(-21.7,-56.9),(21.4,-55),(21.8,59),(6,60.5),(-23.7,35)],[8,8,7,9,14],st,420.,0)
    def arm(p,w):    # pressed steel arm up behind the dash
        p=curve(np.array(p),14); V,F=grid(sweep(p,1.,8,1.,(1,0,0)),True); k=np.repeat(np.arange(14),8)[:len(V)]; d=V[:len(k)]-p[k]; V=V.copy(); V[:len(k)]=p[k]+d*np.where(np.abs(d[:,:1])>-1,np.array([w,11.,11.]),1); add('pedal_arm',V,F,None,None,50,'wheel')
    a=B(31,14,-23); arm([a,a+[9,-38,36],a+[40,-88,112],a+[92,-126,232]],5.); a=A(5,34,-25); arm([a,a+[4,-36,36],a+[14,-82,100],a+[28,-104,194]],10.)   # both lean toward the console, as in the British cars
    # ---- footrest: ribs across the lower half, slanting ribs above, two plain round pads, raised ledge along the outer side
    R=frame(41.2,-5.5,7.4); c=np.array([215.1,-1189.9,127.6])+SH; fx=lambda V:V@R.T+c; bx=lambda m,V,F,N=None,deg=30:add(m,fx(V),F[:,::-1],None if N is None else N@R.T,None,deg,'wheel')
    pl=np.array([(-43,-122),(51.5,-122),(32,134),(-43,134)]); bx('rest_rubber',*mesh(lambda q:smax(poly2(q[...,0],q[...,1],rnd(pl,[6,6,6,6],4)),np.abs(q[...,2]+17)-17,2.),(-47,-126,-37),(56,138,3),3.,.08))
    top=sg.Polygon(pl).buffer(-1.6); vl=lambda y:-43+(y+31)*.745; low=sg.Polygon([(-60,-54),(120,vl(0)*0+190),(120,-140),(-60,-140)]).intersection(top); hi=top.difference(low.buffer(2.2)); C=[sg.Point(-1.5,67.3).buffer(19.4,12),sg.Point(4,-101.8).buffer(19.4,12)]; low=low.difference(C[1]).difference(C[0]).buffer(-1.1); hi=hi.difference(C[0]).buffer(-.5)
    def bars(z,ang,pitch,w,off):
        ca,sa=np.cos(ang),np.sin(ang); d=np.array([ca,sa]); e=np.array([-sa,ca])
        for k in range(-40,41):
            m=e*(k*pitch+off); g=sg.Polygon([m-300*d-e*w/2,m+300*d-e*w/2,m+300*d+e*w/2,m-300*d+e*w/2]).intersection(z)
            for p in getattr(g,'geoms',[g]):
                if p.geom_type=='Polygon' and p.area>26: bx('rest_rubber',*prism(np.array(p.simplify(.25).exterior.coords)[:-1],-.6,1.5,.55))
    bars(low,0.,7.,4.7,1.2); bars(hi,np.radians(48.5),6.7,4.5,0.)
    for x,y in ((-1.5,67.3),(4,-101.8)):
        t=np.linspace(0,TAU,29)[:-1]; e=np.c_[np.cos(t),np.sin(t)]; bx('rest_rubber',*prism(e*16.6+[x,y],-.6,1.9,.6))
    s=np.array([(55.,-124,1.),(45.,6,1.),(35.5,136,1.)]); bx('rest_ledge',*mesh(lambda q:(lambda u:rbox(np.stack([u,q[...,1]-5,q[...,2]+13],-1),(9.5,262,38),3.6))(q[...,0]-(54.6-(q[...,1]+124)*.0752)),(26,-130,-36),(66,142,9),2.6,.07))
    return O
TAU=2*np.pi
