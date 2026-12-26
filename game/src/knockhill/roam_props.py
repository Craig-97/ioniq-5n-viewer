"""What stands along the roads, on the car park and round the kart track, for free roam.  Run inside props.py, after pit_props (setup(globals())).
Kart track: outline from the survey; tyre walls outside the far bends, red and white blocks, rail and timber fence towards the paddock, floodlights: from the air (2022-24) and from people's own laps.  Car park: how full it is and where the trailers stand is made up."""
import numpy as np, roads
from pit_props import solid,foot,raw,flat,car,vanm,tent,lampost,frame_
def setup(g): globals().update({k:v for k,v in g.items() if k not in globals() or k in('SP',)})
K=roads.KARTR
kp=roads.kp
def runs(P,st):
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; m=max(1,int(round(d[-1]/st))); q=np.linspace(0,d[-1],m+1); return np.stack([np.interp(q,d,P[:,j]) for j in(0,1)],1)
def blocks(P,name,h=.62,w=.42,st=1.55,cells=('c_red','c_white')):
    P=runs(P,st)
    for i,(p,q) in enumerate(zip(P[:-1],P[1:])): m=(p+q)/2; e=q-p; SP.box([m[0],min(base(*p),base(*q))-.06,m[1]],(np.hypot(*e)-.03,w,h+.06),np.arctan2(e[1],e[0]),cells[i%2])
    solid(name,h,P)
RR=np.random.default_rng(12); HEAPS=[]      # where every tyre lies: src/dress/place.mjs lays a scanned one over it
def heap(x,z,y,k=3,m=14,r=.30,w=.205,hid=0):
    """old tyres lying on each other, each a little out of line: bulged walls, round shoulders, grooved tread; the top one is open and hollow"""
    PR=[(.06,.88,-.9),(.12,.965,-.5),(.30,1.,-.08),(.70,1.,.08),(.88,.965,.5),(.94,.88,.9)]
    def ring(c,D,q,y0,R,cell,ao,uv):
        for (a,ra,na),(b,rb,nb),o in zip(R[:-1],R[1:],ao):
            for i in range(m):
                i2=(i+1)%m; P=[c+D[i]*q*ra+[0,y0+a*w,0],c+D[i]*q*rb+[0,y0+b*w,0],c+D[i2]*q*rb+[0,y0+b*w,0],c+D[i2]*q*ra+[0,y0+a*w,0]]; raw(P,[(u[i],uv(a)),(u[i],uv(b)),(u[i+1],uv(b)),(u[i+1],uv(a))],cell,ao=o); N_=np.array([D[i]*(1-abs(na))+[0,na,0],D[i]*(1-abs(nb))+[0,nb,0],D[i2]*(1-abs(nb))+[0,nb,0],D[i2]*(1-abs(na))+[0,na,0]]); SP.N[-1]=N_/np.linalg.norm(N_,axis=1,keepdims=True)
    an0=RR.random(); u=np.arange(m+1)/m
    for j in range(hid,k):                                                     # the lowest `hid` ones cannot be seen
        an=(np.arange(m)+an0+.37*j)*2*np.pi/m; c=np.array([x,0,z])+np.r_[RR.normal(0,.020),0,RR.normal(0,.020)]; y0=y+j*w; D=np.stack([np.cos(an),0*an,np.sin(an)],1); q=r*RR.uniform(.94,1.04); HEAPS.append([round(float(v),3) for v in(c[0],y0,c[2],q)])
        ring(c,D,q,y0,PR[1:5] if j<k-1 else PR[1:],'tread',[.62 if j else .5,.92,.8,.9],lambda t:t)
        if j==k-1: ring(c,D,q,y0,[(.94,.88,.9),(.97,.74,.98),(.90,.60,.8),(.62,.57,-.2),(.10,.60,0.)],'c_black',[.95,.9,.5,.16],lambda t:.5); P0=[c+D[i]*q*.6+[0,y0+.1*w,0] for i in range(m)]; [raw([P0[0],P0[i+1],P0[i],P0[i]],[(.5,.5)]*4,'c_black',ao=.06) or SP.N.__setitem__(-1,np.broadcast_to([0,1.,0],(4,3))) for i in range(1,m-1)]
def tyres(P,name,h=.62,rows=1,back=1):
    """a wall of loose tyres, three high; rows: how many deep, back: on which side of the line the others stand"""
    P=runs(P,.605); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); nn=np.stack([-t[:,1],t[:,0]],1)*back
    for r_ in range(rows):
        Q=P+nn*.57*r_+t*(.3 if r_%2 else 0)
        for i,p in enumerate(Q): heap(p[0],p[1],float(base(*p))-.02,3 if r_==0 or i%5 else 2,hid=0 if r_==0 else 1)
    solid(name,h,P-nn*.0); import json,os; json.dump(HEAPS,open(os.environ.get('HEAPS','data/heaps.json'),'w'))
def kart():
    """walls, kerbs, lamps and paint of the kart track: places read off Knockhill's own aerial photograph, laid over the surveyed outline"""
    def off(T,st=1.5):
        """a line beside the track: [(u, metres from the edge)...]"""
        T=np.array(T,float); q=np.arange(T[0,0],T[-1,0]+.1,st); return q,np.interp(q,T[:,0],T[:,1])
    def line(T,sd): q,o=off(T); return np.array([kp([a],b,sd)[0] for a,b in zip(q,o)])
    T1,T3=roads.T1,roads.T3; T2=[(219,2.3),(227,2.),(233,1.2),(246,.9)]
    for T,sd in((([(43,5.8),(50,3.2),(59,2.1),(75,1.4),(86,.9)]+T1),1),(T3,1),(T2,-1),([(226,1.2),(234,1.),(248,.9)],1),([(287,1.5),(296,1.5)],-1),([(143,1.5),(153,1.5)],-1),([(-2,1.5),(2.5,1.5)],-1)): L_=line(T,sd); m_=len(L_)//2; o_=kp([off(T)[0][m_]],off(T)[1][m_]+1.,sd)[0]-L_[m_]; t_=L_[m_+1]-L_[m_] if m_+1<len(L_) else L_[m_]-L_[m_-1]; tyres(L_,'kart tyre wall',rows=2 if T is T3 or T is T2 or len(T)>8 else 1,back=1 if -t_[1]*o_[0]+t_[0]*o_[1]>0 else -1)
    # the pits: an island of grass behind a tyre wall, two rows of plastic barriers with the karts between them
    PIT=[[73.8,-78.7],[70.2,-80.4],[66.6,-81.],[63.2,-80.],[59.7,-76.2],[57.2,-70.6],[56.,-68.5],[54.1,-70.4],[53.1,-74.2]]; tyres(PIT,'kart tyre wall'); tyres([[57.6,-60.6],[54.6,-63.2],[51.2,-67.],[49.4,-72.],[49.4,-78.6]],'kart tyre wall')
    blocks([[72.6,-80.9],[68.6,-82.9],[64.5,-83.9],[60.7,-83.4],[56.3,-80.3],[53.6,-76.9]],'kart blocks',h=.42,w=.36); blocks([[70.4,-85.1],[66.7,-86.3],[62.2,-86.8],[58.1,-85.9],[55.4,-83.6]],'kart blocks',h=.42,w=.36)
    # paint. strip: bands across lines a and b, both in metres left of the middle at the places u
    def quad(P,cell,up=.02,h=base):
        Q_=[[p[0],float(h(*p))+up,p[1]] for p in P]; n_=np.cross(np.subtract(Q_[1],Q_[0]),np.subtract(Q_[2],Q_[0])); SP.quad(Q_ if n_[1]>0 else Q_[::-1],cell,n=(0,1,0),ao=(1,1)); DRAPE.append((len(SP.P)-1,[up]*4))
    for T,sd in((T1[2:],1),(T3[:6],1)):                                                                                                      # red paint on the tarmac outside the hairpins, from the edge to the tyres
        q,o=off(T,.5); W=np.clip(o-.36,.0,3.6)
        for i in range(len(q)-1):
            n_=max(2,int(np.ceil(W[i:i+2].max()/.45)))
            for f0,f1 in[(k_/n_,(k_+1)/n_) for k_ in range(n_)]: quad([kp([q[i+k]],.02+W[i+k]*f,sd)[0] for k,f in((0,f0),(1,f0),(1,f1),(0,f1))],'c_kred',.03)
    for a,b,sd in roads.KERBS:                                                                                                                 # raised red and white kerbs inside the corners: a slope up from the tarmac, a flat back, a step down to the grass
        f=roads.kwid(a,b); m_=2*int(round((b-a)/.9)); U_=np.linspace(a,b,m_+1); PR=[(0,.008),(.22,.034),(.80,.055),(1.,.055),(1.03,-.03)]
        for i in range(m_):
            for (o0,h0),(o1,h1) in zip(PR[:-1],PR[1:]):
                C_=[(U_[i],o0,h0),(U_[i+1],o0,h0),(U_[i+1],o1,h1),(U_[i],o1,h1)]; P=[]
                for u_,o_,h_ in C_: p=kp([u_],o_*float(f(u_)),sd)[0]; e_=kp([u_],0,sd)[0]; P.append([p[0],float(base(*p))*min(1,o_*4)+float(base(*e_))*(1-min(1,o_*4))+h_,p[1]])
                n_=np.cross(np.subtract(P[1],P[0]),np.subtract(P[2],P[0])); H_=[h_+.012 for _,_,h_ in C_]; SP.quad(P if n_[1]>0 else P[::-1],'c_kwhite' if i//2%2 else 'c_kred',ao=(1,1)); DRAPE.append((len(SP.P)-1,H_ if n_[1]>0 else H_[::-1]))
    X=lambda u,l:kp([u],0,1)[0]*(.5+l/2)+kp([u],0,-1)[0]*(.5-l/2); hw=lambda u:float(np.hypot(*(kp([u],0,1)[0]-kp([u],0,-1)[0]))/2)                # l from -1 at the right edge to 1 at the left
    for k in range(12): a,b=-1+k/6,-1+(k+1)/6; s_=.32*(1 if k%2 else -1); quad([X(34+s_,a),X(34-s_,b),X(34.16-s_,b),X(34.16+s_,a)],'c_white',.018,roadh)     # the finish line is a white zigzag
    for r in range(6):
        for sd in(-1,1): u=127-4*r; w=hw(u); quad([X(u,(sd*1.75-.8)/w),X(u,(sd*1.75+.8)/w),X(u+.1,(sd*1.75+.8)/w),X(u+.1,(sd*1.75-.8)/w)],'c_white',.018,roadh)     # twelve places, two by two, just before turn 1
    # post and rail fence towards the paddock
    R_=runs(np.r_[[[189.8,-24.3]],kp(np.arange(322,427,2.),2.5,1)],2.2)
    for i,(p,r) in enumerate(zip(R_[:-1],R_[1:])):
        yp,yr=base(*p),base(*r); SP.box([p[0],yp-.1,p[1]],(.11,.11,1.35),0,'timber')
        for h_ in(.42,.78,1.12): bar([p[0],yp+h_,p[1]],[r[0],yr+h_,r[1]],.07,'timber')
    solid('kart fence',1.2,R_)
    for x,z in((170.,-42.5),(125.3,-71.9),(117.1,-47.9),(82.9,-62.6),(177.9,-72.2),(61.7,-78.2)): e=K.C.mean(0)-[x,z]; lampost(x,z,np.arctan2(e[1],e[0]),9.); foot('floodlight',9.,x,z,0,.22,.22)
    for x,z in((180.9,-71.),(110.1,-56.3),(89.8,-62.9)): hut(x,z); foot('marshal hut',2.2,x,z,.35,1.35,1.35)
    # name over the door of the green building beside the track
    a,b=np.array([97.2,-79.4]),np.array([79.5,-78.3]); b_=[b_ for b_ in BLD if np.hypot(b_['g'].centroid.x-89,b_['g'].centroid.y+89)<2]
    if b_: board(b_[0]['g'],np.array([90.,-60.]),'kartcentre',7.6,.98,2.75)
def hut(x,z):
    """marshal's shelter by the kart track: place, size and green from the pictures; frame, roof edge, window and door are an estimate"""
    from __main__ import fix
    y=min(base(x+i,z+j) for i in(-.7,.7) for j in(-.7,.7)); to=K.C[int(np.argmin(np.hypot(*(K.C-[x,z]).T)))]-[x,z]; w=1.35; h=2.12
    yaw=max((.35+k*np.pi/2 for k in range(4)),key=lambda q:np.cos(q)*to[0]+np.sin(q)*to[1]); A=np.array([np.cos(yaw),np.sin(yaw)]); B=np.array([-A[1],A[0]]); P=lambda u,v:np.array([x,z])+A*u+B*v; C=lambda u,v,t:[P(u,v)[0],y+t,P(u,v)[1]]
    SP.box([x,y-.25,z],(w+.35,w+.35,.33),yaw,'greyp',top='greyp'); SP.box([x,y+.08,z],(w,w,h),yaw,'green',skip=('top',))
    SP.box([x+A[0]*.08,y+.08+h,z+A[1]*.08],(w+.46,w+.26,.07),yaw,'c_charcoal',top='greyp'); SP.box([x+A[0]*.08,y+h-.02,z+A[1]*.08],(w+.36,w+.16,.10),yaw,'c_white')
    for i in(-1,1):
        for j in(-1,1): bar(C(i*w/2,j*w/2,.08),C(i*w/2,j*w/2,h+.05),.075,'c_charcoal')
        bar(C(-w/2,i*(w/2+.01),.13),C(w/2,i*(w/2+.01),.13),.06,'c_charcoal'); bar(C(i*(w/2+.01),-w/2,.13),C(i*(w/2+.01),w/2,.13),.06,'c_charcoal')
    out=lambda v:np.array([v[1],-v[0]])
    fix('wind',P(w/2+.01,0),out(A),1.0,y+1.12,.78); fix('steeldoor',P(-w/2-.01,.05),out(-A),.78,y+.10,1.92,'#2f4a3a')
    for i in(-1,1): fix('wind',P(.18,i*(w/2+.01)),out(B*i),.62,y+1.12,.78)
    q=P(w/2+.20,0); SP.box([q[0],y+1.02,q[1]],(.36,1.12,.04),yaw,'timber',top='timber')      # shelf under the window for the flags
    for j in(-1,1): bar(C(w/2,j*.45,.80),C(w/2+.32,j*.45,1.02),.04,'c_galv')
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
    q0=SP.Q; pit_props.parked('boxtrailer' if kind else 'cartrailer',['#1d5fa8','#a3121a','#1c1e21'][int(abs(x))%3],x,z,yaw,3.,2.); Q,a,b=frame_(x,z,yaw)
    if kind: SP.box(Q(0,0,.42),(4.6,2.1,2.15),yaw,'whitep',top='greyp'); raw([Q(-2.31,-1.0,.5),Q(-2.31,1.0,.5),Q(-2.31,1.0,2.5),Q(-2.31,-1.0,2.5)],[(0,0),(1,0),(1,1),(0,1)],'trailerrear')
    else:
        for s in(-1,1): SP.box(Q(0,s*.72,.44),(4.5,.44,.07),yaw,'galvrib'); SP.box(Q(-2.7,s*.72,.24),(1.1,.40,.05),yaw,'galvrib')
        [SP.box(Q(f,0,.34),(.10,1.9,.10),yaw,'alu') for f in(-2.1,-.7,.7,2.1)]
    for s in(-1,1):
        for f in(-.42,.36): SP.box(Q(f,s*1.13,.02),(.60,.20,.60),yaw,'rubberb')
        SP.box(Q(-.03,s*1.13,.66),(1.6,.26,.05),yaw,'blackp')
    bar(Q(2.2,.6,.44),Q(3.5,0,.44),.09,'alu'); bar(Q(2.2,-.6,.44),Q(3.5,0,.44),.09,'alu'); bar(Q(3.3,.0,.0),Q(3.3,0,.6),.06,'alu'); foot('trailer',1. if not kind else 2.5,x,z,yaw,5.0 if not kind else 4.8,2.3); SP.CAR.update(range(q0,SP.Q))
def table(x,z,yaw,para=None):
    q0=SP.Q; pit_props.parked('picnic','#ffffff',x,z,yaw,1.6,1.2); Q,a,b=frame_(x,z,yaw); SP.box(Q(0,0,.70),(1.8,.75,.06),yaw,'wood2'); [SP.box(Q(0,s*.68,.42),(1.8,.26,.05),yaw,'wood2') for s in(-1,1)]; [bar(Q(f,s*.66,-.02),Q(f,-s*.1,.70),.07,'wood2') for f in(-.62,.62) for s in(-1,1)]; SP.CAR.update(range(q0,SP.Q))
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
    for x,z,c in((21.5,-55.,'c_red'),(24.5,-56.5,None),(21.5,-59.5,'c_red'),(24.8,-61.,'c_navy'),(21.8,-64.,None),(-190.2,-92.,None),(-189.8,-95.2,None),(-191.0,-87.5,None),(6.3,-70.9,None),(9.8,-70.3,None),(18.3,-68.9,None)):
        if free(x,z,1.0): table(x,z,.2,c); n[2]+=1
    print('car park: cars, trailers, tables',n)
def rails(P,name,h=1.15):
    """timber fence: posts every 1.8 m, two rails nailed on"""
    P=runs(P,1.8); r=np.random.default_rng(int(abs(P[0].sum())*7)); y=[base(*p) for p in P]; tp=[h+r.normal(0,.025) for _ in P]
    for i,p in enumerate(P):
        e=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; SP.box([p[0],y[i]-.15,p[1]],(.10,.10,tp[i]+.15),np.arctan2(e[1],e[0]),'oldwood',v=(0,.35))
        if i+1<len(P):
            q=P[i+1]; e=q-p; ln=np.hypot(*e); a=np.arctan2(e[1],e[0]); n_=np.array([-e[1],e[0]])/ln*.07
            for hh in(.92,.50): j0,j1=y[i]+hh+r.normal(0,.012),y[i+1]+hh+r.normal(0,.012); bar([p[0]+n_[0],j0,p[1]+n_[1]],[q[0]+n_[0],j1,q[1]+n_[1]],.075,'oldwood')
    solid(name,h,P)
def boulder(x,z,r=.8):
    q=np.random.default_rng(4); m,k=11,6; ph=q.uniform(0,6.28,6); R=lambda a,t:r*(1+.13*np.sin(2*a+ph[0])+.08*np.sin(3*a+ph[1]+2*t)+.06*np.sin(5*a+ph[2]-3*t)); c=np.array([x,base(x,z)-.25,z]); f=lambda i,j:(lambda a,t:c+np.array([np.cos(a)*np.sin(t)*R(a,t)*1.35,np.cos(t)*R(a,t)*1.05,np.sin(a)*np.sin(t)*R(a,t)]))(i*2*np.pi/m,j*np.pi*.62/k)
    for j in range(k):
        for i in range(m): P=[f(i,j+1),f(i+1,j+1),f(i+1,j),f(i,j)]; P=P[::-1] if np.cross(P[1]-P[0],P[2]-P[0])@(P[0]-c)<0 else P; raw(P,[(.4,.4),(.6,.4),(.6,.6),(.4,.6)],'c_white',ao=.65+.35*(1-j/k))
    foot('boulder',.8,x,z,0,2.*r,1.6*r)
def flag(p,cell,yaw,h=6.6):
    """flag flying from its pole, with the wind"""
    x,z=p; y=base(x,z); bar([x,y-.2,z],[x,y+h,z],.07,'c_white'); foot('flagpole',h,x,z,0,.15,.15); e,n_=np.array([np.cos(yaw),0,np.sin(yaw)]),np.array([-np.sin(yaw),0,np.cos(yaw)]); W=lambda t,v:np.array([x,y+h-.1-1.0*(1-v)-.16*t*t,z])+e*(.04+1.62*t)+n_*.17*np.sin(5.2*t+.5*v)*min(1,t*2.5)
    for i in range(7):
        a,b=i/7,(i+1)/7; Q=[W(a,0),W(b,0),W(b,1),W(a,1)]; raw(Q,[(a,0),(b,0),(b,1),(a,1)],cell); raw([Q[1],Q[0],Q[3],Q[2]],[(b,0),(a,0),(a,1),(b,1)],cell)
def onposts(a,b,h,legs,cell,post='c_white',w=.09,back='c_charcoal',ex=0.):
    """board on two posts; a is its left end as you read it"""
    a,b=np.asarray(a,float),np.asarray(b,float); y=max(base(*a),base(*b)); sign(a,b,y+legs,h,cell,back=back); e=(b-a)/np.hypot(*(b-a)); o=np.array([e[1],-e[0]])*(.05+w/2)
    for q in(a+e*.12*np.hypot(*(b-a)),b-e*.12*np.hypot(*(b-a))): q=q+o; bar([q[0],base(*q)-.2,q[1]],[q[0],y+legs+h+ex,q[1]],w,post)
    solid('sign',legs+h,[a,b])
def entrance():
    """Mackenzie Drive, the way in from the A823.  Name board, boulder, fence and yellow lines stand in pictures of April 2024; welcome board, flags, the sign at the bend and the gate as visitors photographed them in 2022"""
    dp=roads.dp; hw_=lambda u:float(np.interp(u,roads.DRIVE.u,roads.DRIVE.hw)); g0,g1=roads.GAP; R=lambda u,o=1.35:dp(u,-hw_(u)-o); L=lambda u,o=7.4:dp(u,hw_(u)+o)
    rails([dp(5,-15.5),dp(6.5,-11.5),dp(9,-8.2),R(15,2.)]+[R(u) for u in np.arange(20,g0+.1,8.)],'timber fence'); rails([dp(g1-1,-9.),R(g1)]+[R(u) for u in np.arange(g1+8,243.,8.)],'timber fence')
    rails([L(9,6.)]+[L(u) for u in np.arange(18,47,6.)],'timber fence'); rails([L(u) for u in np.arange(54,232,8.)],'timber fence')
    a,b=roads.BOARD; onposts(a,b,1.65,1.05,'s_welc','c_charcoal',.14); boulder(*dp(7.2,-14.2)); m=dp(17.5,hw_(17)+2.3); d=roads.DRIVE.N[5]; onposts(m+d*.95,m-d*.95,.60,.42,'s_mack','c_white',.10)
    w=.6; flag(dp(19,-8.2),'f_uk',w); flag(dp(16.5,-15.2),'f_lion',w-.9); flag(dp(9,hw_(9)+6.2),'f_sal',w)
    m=dp(226,hw_(226)+2.0); k=int(np.argmin(np.abs(roads.DRIVE.u-226))); d=roads.DRIVE.N[k]; onposts(m+d*.65,m-d*.65,1.55,.75,'s_main','c_greenp',.10)
    # side way in, closed: steel field gate standing open, red and white poles
    p,q=dp(g1-1.2,-hw_(g1)-1.8),dp(g1+1.,-hw_(g1)-5.6); [bar([p[0],base(*p)+hh,p[1]],[q[0],base(*q)+hh,q[1]],.045,'c_galv') for hh in(.25,.45,.66,.88,1.12)]; [bar([s_[0],base(*s_)+.1,s_[1]],[s_[0],base(*s_)+1.2,s_[1]],.06,'c_galv') for s_ in(p,(p+q)/2,q)]; solid('field gate',1.2,[p,q])
    for u in(g0+3.6,g0+8.2):
        p=dp(u,-hw_(u)-2.6); y=base(*p); [bar([p[0],y+.24*i-(.1 if not i else 0),p[1]],[p[0],y+.24*(i+1),p[1]],.10,'c_red' if i%2==0 else 'c_white') for i in range(5)]; foot('pole',1.2,p[0],p[1],0,.12,.12)
    # give way: two broken lines across the mouth, on the half that comes out
    for row,l0,l1 in((.9,-3.9,3.9),(1.45,-3.9,-1.2)):
        for l in np.arange(l0,l1-.1,.9): P=[dp(row,l),dp(row,l+.6),dp(row+.2,l+.6),dp(row+.2,l)]; Q_=[[p[0],base(*p)+.012,p[1]] for p in P]; n_=np.cross(np.subtract(Q_[1],Q_[0]),np.subtract(Q_[2],Q_[0])); SP.quad(Q_ if n_[1]>0 else Q_[::-1],'c_white',n=(0,1,0),ao=(1,1)); DRAPE.append((len(SP.P)-1,[.012]*4))
    # main gate: slim black portal over the lanes, chequered boards on the islands and at the ends
    y=max(base(x,-150.4) for x in(-183,-174,-165)); 
    for x in(-183.,-173.8,-164.8): bar([x,base(x,-150.4)-.2,-150.4],[x,y+3.5,-150.4],.13,'c_charcoal'); foot('gate post',3.5,x,-150.4,0,.2,.2)
    bar([-183.,y+3.45,-150.4],[-164.8,y+3.45,-150.4],.13,'c_charcoal')
    for x,l in((-177.2,1.9),(-170.4,1.9),(-165.6,1.5)): a,b=(x+l/2,-150.4),(x-l/2,-150.4); yy=base(x,-150.4)+.12; sign(b,a,yy,1.0,'greenchk',back=None); sign(a,b,yy,1.0,'greenchk',back=None); solid('chequered board',1.1,[a,b])
def site(free):
    # board at the mouth of the drive and one at the gate; closed roads where our survey ends
    A_=roads.A823; entrance()
    for k in(5,len(A_.C)-6):
        a,b=A_.C[k]-A_.N[k]*(A_.hw[k]+2.6),A_.C[k]+A_.N[k]*(A_.hw[k]+2.6); blocks([a,b],'road closed',h=1.0,w=.5,st=1.9); f=A_.T[k]*(.27 if k<20 else -.27); m=A_.C[k]+f; e=A_.N[k]; q=[m-e*1.5,m+e*1.5]; y=float(A_.Y[k])+.30; sign(q[0],q[1],y+.8,1.4,'closed',back='c_charcoal'); sign(q[1],q[0],y+.8,1.4,'closed',back=None)
    # booths at the gate, lamps along the drive's last bend and the car park
    for x,z in((-177.2,-148.6),(-170.4,-148.6)): q0=SP.Q; pit_props.parked('booth','#ffffff',x,z,np.pi,1.8,1.8); SP.box([x,base(x,z)-.1,z],(2.0,2.2,2.4),0.,'c_charcoal',skip=('top',)); SP.box([x,base(x,z)+1.05,z],(2.05,1.5,.85),0.,'c_darkglass',skip=('top',)); SP.box([x,base(x,z)+2.3,z],(2.7,2.9,.16),0.,'c_white',top='c_roof'); SP.box([x-1.15,base(x,z)+.95,z],(.3,1.5,.06),0.,'alu'); foot('pay booth',2.4,x,z,0,2.,2.2); SP.CAR.update(range(q0,SP.Q))
    for x,z in((-120,-154.),(-70,-151.),(-20,-147.)): lampost(x,z,1.5,8.); foot('lamp',8.,x,z,0,.2,.2)
def bale(x,z,yaw,r=.62,l=1.22,m=12):
    """silage bale in black wrap, lying on its side"""
    y=base(x,z)+r-.05; a=np.arange(m)*2*np.pi/m; e=np.array([np.cos(yaw),0,np.sin(yaw)]); s=np.array([-e[2],0,e[0]]); D=[s*np.cos(t)+np.array([0,np.sin(t),0]) for t in a]; c=np.array([x,y,z])
    for i in range(m):
        i2=(i+1)%m; P=[c-e*l/2+D[i]*r,c-e*l/2+D[i2]*r,c+e*l/2+D[i2]*r,c+e*l/2+D[i]*r]; n=np.cross(P[1]-P[0],P[3]-P[0]); P=P if n@D[i]>0 else P[::-1]; raw(P,[(.2,.2),(.8,.2),(.8,.8),(.2,.8)],'c_black',ao=.8); SP.N[-1]=np.array([D[i],D[i2],D[i2],D[i]] if n@D[i]>0 else [D[i],D[i2],D[i2],D[i]][::-1])
    for sd in(-1,1):
        for i in range(0,m,2): q=[c+e*sd*l/2,c+e*sd*l/2+D[i]*r,c+e*sd*l/2+D[(i+1)%m]*r,c+e*sd*l/2+D[(i+2)%m]*r]; n=np.cross(q[1]-q[0],q[2]-q[0]); q=q if (n@e)*sd>0 else q[::-1]; raw(q,[(.5,.5)]*4,'c_black',ao=.7); SP.N[-1]=np.broadcast_to(e*sd,(4,3))
    foot('silage bale',2*r,x,z,yaw,l,1.6*r)
def rally():
    """the long stack of tyres above the first straight (survey, drone photograph); wrapped bales near the ditch, as in the pictures (their number and places are estimates)"""
    tyres([(-302.5,105.),(-289,109.5),(-275.,115.)],'rally tyre wall',h=.62,rows=2,back=-1); r=np.random.default_rng(5)
    for i in range(7): bale(-236-1.35*(i%4)-.7*(i//4),241.+1.4*(i//4)+r.normal(0,.06),np.pi/2+r.normal(0,.08))
def everything(free): rally(); kart(); carpark(free); site(free)
# the house by the A823 near the east end: a thin boundary, 2.1 m high all along, stands between it and the road in the laser survey; that it is a boarded fence is a guess
import buildings as _b; from shapely.geometry import LineString
for _w in([(395,-29.6),(409.2,-23.75),(420,-18.3),(430,-12.1),(437.5,-9.2)],[(461,4.6),(472.5,10)]):
    _l=LineString(_w); _n=int(_l.length/2.4)+1; _p=[np.array(_l.interpolate(i/_n,True).coords[0]) for i in range(_n+1)]; _b.solid('garden fence',2.,_p)
    for _a,_c in zip(_p[:-1],_p[1:]):
        for _i,_j in((_a,_c),(_c,_a)): _b.SP.quad([[_i[0],_b.base(*_i)-.15,_i[1]],[_j[0],_b.base(*_j)-.15,_j[1]],[_j[0],_b.base(*_j)+2.,_j[1]],[_i[0],_b.base(*_i)+2.,_i[1]]],'timber',u=(0,.5))
        _b.bar((_a[0],_b.base(*_a)-.2,_a[1]),(_a[0],_b.base(*_a)+2.08,_a[1]),.10,'c_brown')
