"""What stands along the roads, on the car park and round the kart track, for free roam.  Run inside props.py, after pit_props (setup(globals())).
Kart track: outline from the survey; tyre walls outside the far bends, red and white blocks, rail and timber fence towards the paddock, floodlights: from the air (2022-24) and from people's own laps.  Car park: how full it is and where the trailers stand is made up."""
import roads
from pit_props import solid,foot,raw,flat,car,vanm,tent,lampost,frame_
def setup(g): globals().update({k:v for k,v in g.items() if k not in globals() or k in('SP',)})
K=roads.KARTR
def kp(u,off,sd):
    """point off metres outside the kart track's edge; sd 1: outer edge of the big loop"""
    u=np.atleast_1d(np.asarray(u,float))%K.len; i=np.arange(len(K.C)+1); q=u/K.len*len(K.C); f=lambda a:np.stack([np.interp(q,i,np.r_[a[:,j],a[0,j]]) for j in(0,1)],1); C_=f(K.C); N_=f(K.N); w=np.interp(q,i,np.r_[K.hw,K.hw[0]]); return C_+N_*((w+off)*sd)[:,None]
def runs(P,st):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; m=max(1,int(round(d[-1]/st))); q=np.linspace(0,d[-1],m+1); return np.stack([np.interp(q,d,P[:,j]) for j in(0,1)],1)
def blocks(P,name,h=.62,w=.42,st=1.55,cells=('c_red','c_white')):
    P=runs(P,st)
    for i,(p,q) in enumerate(zip(P[:-1],P[1:])): m=(p+q)/2; e=q-p; SP.box([m[0],min(base(*p),base(*q))-.06,m[1]],(np.hypot(*e)-.03,w,h+.06),np.arctan2(e[1],e[0]),cells[i%2])
    solid(name,h,P)
def tyres(P,name,h=.78,w=.62):
    P=runs(P,1.9)
    for i,(p,q) in enumerate(zip(P[:-1],P[1:])): m=(p+q)/2; e=q-p; SP.box([m[0],min(base(*p),base(*q))-.08,m[1]],(np.hypot(*e)+.12,w,h+.08),np.arctan2(e[1],e[0]),'tyres',top='c_black')
    solid(name,h,P)
def kart():
    for a,b,sd in((112,172,1),(284,322,1),(203,254,-1),(436,466,1)): tyres(kp(np.arange(a,b+.1,1.5),1.5,sd),'kart tyre wall')
    for a,b,sd in((20,60,1),(172,202,1)): blocks(kp(np.arange(a,b+.1,1.5),1.3,sd),'kart blocks')
    # towards the paddock: yellow and grey rail low down, close-boarded fence behind it
    q=np.arange(322,427,1.); R_=runs(kp(q,1.7,1),2.4); W_=runs(kp(q,2.7,1),2.4)
    for i,(p,r) in enumerate(zip(R_[:-1],R_[1:])): m=(p+r)/2; e=r-p; yw=np.arctan2(e[1],e[0]); y=base(*m); SP.box([m[0],y+.22,m[1]],(np.hypot(*e),.10,.30),yw,'yellowp' if i%2 else 'greyp'); SP.box([p[0],y-.1,p[1]],(.09,.09,.55),yw,'c_charcoal',skip=('top',))
    for p,r in zip(W_[:-1],W_[1:]): sign(p,r,0,1.15,'timber',ya=base(*p)-.05,yb=base(*r)-.05,back='timber')
    solid('kart rail',.52,R_)
    # small tyre stacks on the grass inside, where a kart would cut the corner
    for u,sd in((148,-1),(226,1),(302,-1),(4,-1)): p=kp([u],1.1,sd)[0]; y=base(*p); [SP.box([p[0]+a,y-.05,p[1]+b],(.55,.55,.62),.3,'tyres',top='c_black') for a,b in((-.35,0),(.3,.15))]; foot('tyre stack',.6,p[0],p[1],0,1.3,.8)
    for u,sd,o in((70,1,3.2),(128,1,4.6),(300,1,4.4),(236,-1,5.),(380,1,4.2),(400,-1,9.)): p=kp([u],o,sd)[0]; e=K.C.mean(0)-p; lampost(p[0],p[1],np.arctan2(e[1],e[0]),9.); foot('floodlight',9.,p[0],p[1],0,.22,.22)
    # start line across the first straight, on the ground like the rest of the paint
    for k in range(10):
        a=kp([29+.0],0,1)[0]*(1-k/10)+kp([29.],0,-1)[0]*k/10; b=kp([29.],0,1)[0]*(1-(k+1)/10)+kp([29.],0,-1)[0]*(k+1)/10; e=b-a; f=np.array([-e[1],e[0]])/np.hypot(*e)*.36
        for r in(0,1):
            P=[a+f*r,b+f*r,b+f*(r+1),a+f*(r+1)]; y=[float(roadh(*p))+.018 for p in P]; Q_=[[p[0],h,p[1]] for p,h in zip(P,y)]; n_=np.cross(np.subtract(Q_[1],Q_[0]),np.subtract(Q_[2],Q_[0])); SP.quad(Q_ if n_[1]>0 else Q_[::-1],'c_white' if (k+r)%2 else 'c_black',n=(0,1,0),ao=(1,1))
    # name over the door of the green building beside the track
    a,b=np.array([97.2,-79.4]),np.array([79.5,-78.3]); b_=[b_ for b_ in BLD if np.hypot(b_['g'].centroid.x-89,b_['g'].centroid.y+89)<2]
    if b_: board(b_[0]['g'],np.array([90.,-60.]),'kartcentre',7.6,.98,2.75)
def roadh(x,z):
    d=np.hypot(*(K.C-[x,z]).T); i=int(np.argmin(d)); l=float((np.array([x,z])-K.C[i])@K.N[i]); return K.y(i,l)
def board(g,to,cell,w,h,up):
    """name board on the side of a building that looks towards the point `to`"""
    c=np.array(g.exterior.coords)[:-1]; best=None
    for i in range(len(c)):
        p,q=c[i],c[(i+1)%len(c)]; e=q-p; l=np.hypot(*e); 
        if l<3: continue
        e=e/l; m=(p+q)/2; o=np.array([-e[1],e[0]]); o=o if not g.contains(Point(*(m+o*.4))) else -o; v=(to-m)/np.hypot(*(to-m))@o*min(l,w)
        if best is None or v>best[0]: best=(v,m,e,o,l)
    _,m,e,o,l=best; w=min(w,l*.9); r=np.array([-o[1],o[0]]); a,b=m-r*w/2+o*.1,m+r*w/2+o*.1; e_=b-a; q=[a,b] if e_[1]*-o[0]+e_[0]*o[1]>0 else [b,a]          # seen from outside, z down: the text runs to the reader's right; y=max(base(*(m+o*1.)),base(*m)); sign(q[0],q[1],y+up,h,cell)
def trailer(x,z,yaw,kind=0):
    """kind 0: open car trailer, 1: closed box trailer"""
    Q,a,b=frame_(x,z,yaw)
    if kind: SP.box(Q(0,0,.42),(4.6,2.1,2.15),yaw,'whitep',top='greyp'); raw([Q(-2.31,-1.0,.5),Q(-2.31,1.0,.5),Q(-2.31,1.0,2.5),Q(-2.31,-1.0,2.5)],[(0,0),(1,0),(1,1),(0,1)],'trailerrear')
    else:
        for s in(-1,1): SP.box(Q(0,s*.72,.44),(4.5,.44,.07),yaw,'galvrib'); SP.box(Q(-2.7,s*.72,.24),(1.1,.40,.05),yaw,'galvrib')
        [SP.box(Q(f,0,.34),(.10,1.9,.10),yaw,'alu') for f in(-2.1,-.7,.7,2.1)]
    for s in(-1,1):
        for f in(-.42,.36): SP.box(Q(f,s*1.13,.02),(.60,.20,.60),yaw,'rubberb')
        SP.box(Q(-.03,s*1.13,.66),(1.6,.26,.05),yaw,'blackp')
    bar(Q(2.2,.6,.44),Q(3.5,0,.44),.09,'alu'); bar(Q(2.2,-.6,.44),Q(3.5,0,.44),.09,'alu'); bar(Q(3.3,.0,.0),Q(3.3,0,.6),.06,'alu'); foot('trailer',1. if not kind else 2.5,x,z,yaw,5.0 if not kind else 4.8,2.3)
def table(x,z,yaw,para=None):
    Q,a,b=frame_(x,z,yaw); SP.box(Q(0,0,.70),(1.8,.75,.06),yaw,'wood2'); [SP.box(Q(0,s*.68,.42),(1.8,.26,.05),yaw,'wood2') for s in(-1,1)]; [bar(Q(f,s*.66,-.02),Q(f,-s*.1,.70),.07,'wood2') for f in(-.62,.62) for s in(-1,1)]
    if para:
        bar(Q(0,0,.7),Q(0,0,2.35),.05,'alu'); t=Q(0,0,2.55); c=[Q(1.35*np.cos(k*np.pi/3),1.35*np.sin(k*np.pi/3),2.1) for k in range(6)]
        for k in range(6): p,q=c[k],c[(k+1)%6]; [raw(R_,[(.2,.2),(.8,.2),(.5,.8),(.5,.8)],para) for R_ in([p,q,t,t],[q,p,t,t])]
    foot('picnic table',.8,x,z,yaw,1.9,1.6)
def carpark(free):
    r=np.random.default_rng(77); n=[0,0,0]; top=lambda x:np.interp(x,[-171,24],[-171,-158]); bot=lambda x:np.interp(x,[-171,24],[-140,-131]); sl=np.arctan2(13,195)
    # the two long sides are for visitors, nose in; the middle is left to drive through
    for x in np.arange(-150,16,2.75):
        for z,yw in((top(x)+3.6,-np.pi/2+sl),(bot(x)-4.,np.pi/2+sl)):
            f=.62 if x>-90 else .30
            if r.random()<f and free(x,z,1.15): car(x+r.normal(0,.06),z+r.normal(0,.18),yw+(np.pi if r.random()<.35 else 0)+r.normal(0,.025),van=r.random()<.07); n[0]+=1
    # people who came with a car behind them: van and trailer side by side
    for x,z,yw,k in((-228,-128,.06,0),(-228,-133.5,.06,1),(-229,-139,.06,0),(-250,-126,.06,1),(-251,-132,.06,0),(-120,-128.,.09,1),(-108,-127,.09,0),(20,-112,1.62,0),(26,-112,1.62,1),(150,-15.5,.13,0),(168,-13.2,.13,1)):
        if free(x,z,2.4):
            trailer(x,z,yw,k); n[1]+=1; f=np.array([np.cos(yw),np.sin(yw)])*7.1
            if r.random()<.75 and free(*(np.array([x,z])+f),2.2): vanm(*(np.array([x,z])+f),yw)
    # outside the restaurant and the clubhouse
    for x,z,c in((21.5,-55.,'c_red'),(24.5,-56.5,None),(21.5,-59.5,'c_red'),(24.8,-61.,'c_navy'),(21.8,-64.,None),(-214.,-85.,None),(-214.5,-89.,'c_navy')):
        if free(x,z,1.0): table(x,z,.2,c); n[2]+=1
    print('car park: cars, trailers, tables',n)
def site(free):
    for nm,to,cell,w,h,up in(('Kinnairds Restaurant',np.array([40.,-60.]),'kinnairds',7.6,.98,2.6),('Champions',np.array([-190.,-94.]),'cafe',4.4,1.05,2.6)):
        for b in BLD:
            if nm in(b['name'] or ''): board(b['g'],to,cell,w,h,up); break
    # board at the mouth of the drive and one at the gate; closed roads where our survey ends
    for p,to in((np.array([41.,-311.]),np.array([70.,-300.])),(np.array([66.,-326.5]),np.array([40.,-345.]))): pass
    A_=roads.A823; D_=roads.DRIVE; i=int(np.argmin(np.hypot(*(A_.C-D_.C[0]).T)))
    for k,sd in((i+7,-1),(i-7,-1)):
        k=int(np.clip(k,2,len(A_.C)-3)); s_=1 if (D_.C[6]-A_.C[i])@A_.N[i]>0 else -1; p=A_.C[k]+A_.N[k]*s_*(A_.hw[k]+3.4); e=(A_.T[k]*.55+A_.N[k]*.83); a,b=p-e*1.35,p+e*1.35; y=max(base(*a),base(*b)); sign(a,b,y+.9,1.95,'welcome',back=None); sign(b,a,y+.9,1.95,'welcome',back=None); [bar([q[0],base(*q)-.2,q[1]],[q[0],y+2.9,q[1]],.10,'c_charcoal') for q in(a,b)]; foot('sign',2.,p[0],p[1],np.arctan2(e[1],e[0]),2.7,.15)
    for k in(5,len(A_.C)-6):
        a,b=A_.C[k]-A_.N[k]*(A_.hw[k]+2.6),A_.C[k]+A_.N[k]*(A_.hw[k]+2.6); blocks([a,b],'road closed',h=1.0,w=.5,st=1.9); f=A_.T[k]*(.27 if k<20 else -.27); m=A_.C[k]+f; e=A_.N[k]; q=[m-e*1.5,m+e*1.5]; y=float(A_.Y[k])+.30; sign(q[0],q[1],y+.8,1.4,'closed',back='c_charcoal'); sign(q[1],q[0],y+.8,1.4,'closed',back=None)
    # booths at the gate, lamps along the drive's last bend and the car park
    for x,z in((-181.5,-150.),(-181.8,-146.4)): SP.box([x,base(x,z)-.1,z],(2.0,2.2,2.4),0.,'c_red',skip=('top',)); SP.box([x,base(x,z)+1.05,z],(2.05,1.5,.85),0.,'c_darkglass',skip=('top',)); SP.box([x,base(x,z)+2.3,z],(2.7,2.9,.16),0.,'c_white',top='c_roof'); SP.box([x-1.15,base(x,z)+.95,z],(.3,1.5,.06),0.,'alu'); foot('pay booth',2.4,x,z,0,2.,2.2)
    for x,z in((-120,-154.),(-70,-151.),(-20,-147.)): lampost(x,z,1.5,8.); foot('lamp',8.,x,z,0,.2,.2)
def everything(free): kart(); carpark(free); site(free)
