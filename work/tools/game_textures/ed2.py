p='/home/user/ioniq5n-seat/web/src/knockhill/'; s=open(p+'props.py').read()
def cut(a,b,new):
    global s; i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
# barriers: what covers each wall, by metres along it
s=s.replace("if k in('tyre','low'):\n            cell,uu=pattern(i,m-1) or (('belt' if k=='tyre' else 'tyres'),u); uu=uu or u;","if k in('tyre','low'):\n            cell,uu=pattern(i,m-1) or (('belt' if k=='tyre' else 'tyres'),u); uu=uu or u; tc='tyres' if cell in('belt','beltw','tyres') else 'c_black' if cell in('tarp','sheet') else cell; tv=(.36,.62) if tc=='tyres' else (.86,.98) if tc not in('c_black','c_orange') else (.3,.7);")
s=s.replace("'tyres',u=u,v=(.36,.62))","tc,u=u,v=tv)")
s=s.replace("c=pattern(i,m-1) or ('concrete',u); w=.32;","c=pattern(i,m-1) or ('concrete',u); w=.32; cc=c[0];")
s=s.replace("'concrete',v=(.8,.9)); SP.quad([J(i+1,-w-.05,-.15),J(i,-w-.05,-.15),J(i,-w,h),J(i+1,-w,h)],'concrete'","cc,v=(.8,.9)); SP.quad([J(i+1,-w-.05,-.15),J(i,-w-.05,-.15),J(i,-w,h),J(i+1,-w,h)],cc")
cut("def boards(seq,every=2","# ------------------------------------------------------------------ buildings",'''BB=BAR
# seen in the user's stills of 2026 (metres along the wall from its first point, read off with the fitted cameras); everything else is plain belt, as in every still of that year
ZONES={'L3':[(690,742.5,'tarp'),(742.5,999,'blue')],'L4':[(-9,11.5,'blue'),(11.5,15.2,'c_orange')],'R4':[(118,133.8,'tarp'),(133.8,136.,'wood'),(136.,141.4,'tarp'),(141.4,144.9,'wood'),(144.9,153.5,'tarp'),(153.5,173.,'belt'),(173.,999,'sheet')],'R3':[(330,413,'belt')]}
def covers(b,fill=None):
    P=np.array(b['P']); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; mid_=(d[1:]+d[:-1])/2; z=ZONES.get(b['nm'],[]); 
    def f(i,m):
        j=m-1-i if b['side']<0 else i; k=mid_[j]
        for a,e,c in z:
            if a<=k<e: return c,((0,1) if c=='wood' else (i%2*.5,i%2*.5+.5))
        return (fill,None) if fill else None
    return f
for b in BB:
    if b['kind']=='pitwall': barrier(b,lambda i,m:('turq',(i%2*.5,i%2*.5+.5)))
    else: barrier(b,covers(b,'beltw' if b['nm']=='R2' else None))
def along(nm,off,d0=None,s0=None):
    """points on a line that keeps `off` metres behind the face of a wall, by metres along it"""
    b=[b for b in BB if b['nm']==nm][0]; P=np.array(b['P']); t=np.gradient(P,axis=0); t/=np.hypot(*t.T)[:,None]; nn=np.stack([-t[:,1],t[:,0]],1); o=P-nn*b['side']*off; o=LineString(o).simplify(.05); return lambda d:np.array(o.interpolate(d).coords[0])
def sign(a,b,y0,h,cell,u=(0,1),back='c_charcoal',ya=None,yb=None):
    """upright board from a to b (x,z) as the reader sees it, its foot at y0 (or ya, yb at its ends)"""
    a,b=np.asarray(a,float),np.asarray(b,float); ya=y0 if ya is None else ya; yb=y0 if yb is None else yb; SP.quad([[a[0],ya,a[1]],[b[0],yb,b[1]],[b[0],yb+h,b[1]],[a[0],ya+h,a[1]]],cell,u=u)
    if back: e=(b-a)/np.hypot(*(b-a)); o=np.array([e[1],-e[0]])*.05; a,b=a+o,b+o; SP.quad([[b[0],yb,b[1]],[a[0],ya,a[1]],[a[0],ya+h,a[1]],[b[0],yb+h,b[1]]],back)
def bar(a,b,w,cell):
    """square bar between two points in space"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=(b-a)/np.linalg.norm(b-a); r=np.cross(d,[0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]); r/=np.linalg.norm(r); q=np.cross(r,d); w=w/2; c=[r*w+q*w,-r*w+q*w,-r*w-q*w,r*w-q*w]
    for i in range(4): u,v=c[i],c[(i+1)%4]; SP.quad([a+v,b+v,b+u,a+u],cell,v=(.35,.65),u=(.35,.65),ao=(.9,.9))
''')
# no invented lettering on the buildings
s=s.replace("if b['cls']=='shelter': shelter(b,['fascia0','fascia1'] if nb%2 else ['fascia1','fascia0'])","if b['cls']=='shelter': stand(b) if b['area']>250 else shelter(b,['c_greenp'])")
s=s.replace(",fascia='fascia2',fh=.8)",")").replace(",fascia='fascia0')",")").replace(",fascia='fascia3',fh=.9)",")").replace(",fascia='fascia1',fh=.6)",")")
s=s.replace("elif nm in('Media Centre','Medical Centre','Champions’ Clubhouse'): building(b,'whitewin',h)","elif nm=='Medical Centre': building(b,'olive',h,'gable',roofcell='c_olive')                                                    # olive walls, white windows, dark gable roof in the dashcam still\n    elif nm in('Media Centre','Champions’ Clubhouse'): building(b,'whitewin',h)")
s=s.replace("nb=0\nfor b in BLD:",'''def stand(b):
    """the covered stand outside the hairpin: outline and heights from the survey, boards, posts, steps and railings from the stills"""
    A,B=np.array([-360.8,-55.0]),np.array([-313.8,-50.7]); L_=np.hypot(*(B-A)); e=(B-A)/L_; o=np.array([e[1],-e[0]]); o=o if (at(1700,0)-A)@o<0 else -o; Q=lambda t,d,y:[A[0]+e[0]*t+o[0]*d,y,A[1]+e[1]*t+o[1]*d]; F=-1.42; K=-2.05; g=-6.65; fl=-5.75; D=7.
    for i in range(3): t0,t1=L_*i/3,L_*(i+1)/3; SP.quad([Q(t0,-.12,F-.98),Q(t1,-.12,F-.98),Q(t1,-.12,F+.12),Q(t0,-.12,F+.12)],f'stand{i}'); t0,t1=[-.3+(L_+2.4)*q/3 for q in(i,i+1)]; SP.quad([Q(t0,-.30,g+.10),Q(t1,-.30,g+.10),Q(t1,-.30,g+1.20),Q(t0,-.30,g+1.20)],f'stand{i}')
    SP.quad([Q(L_,-.06,F-.98),Q(0,-.06,F-.98),Q(0,-.06,F+.12),Q(L_,-.06,F+.12)],'c_silver',ao=(.5,.5)); SP.quad([Q(L_+2.1,-.24,g),Q(-.3,-.24,g),Q(-.3,-.24,g+1.2),Q(L_+2.1,-.24,g+1.2)],'c_silver',ao=(.5,.6)); SP.quad([Q(L_+2.1,-.30,g),Q(L_+2.1,1.2,g),Q(L_+2.1,1.2,g+1.2),Q(L_+2.1,-.30,g+1.2)],'c_blue')
    SP.quad([Q(0,-.1,F+.1),Q(L_,-.1,F+.1),Q(L_,D,K+.05),Q(0,D,K+.05)],'c_roof'); SP.quad([Q(L_,-.1,F),Q(0,-.1,F),Q(0,D,K-.05),Q(L_,D,K-.05)],'c_charcoal',ao=(.55,.35))          # roof and its underside
    n_=6
    for i in range(n_): t0,t1=L_*i/n_,L_*(i+1)/n_; SP.quad([Q(t0,D,g+.6),Q(t1,D,g+.6),Q(t1,D,K),Q(t0,D,K)],'dark',ao=(.45,.6)); SP.quad([Q(t1,D+.1,g-.3),Q(t0,D+.1,g-.3),Q(t0,D+.1,K),Q(t1,D+.1,K)],'dark')
    for t,sg in((0.,1),(L_,-1)):                                                                       # the ends are clad over the back half only
        q=[Q(t,D,g-.3),Q(t,3.2,g-.3),Q(t,3.2,F-.30),Q(t,D,K)]; SP.quad(q if sg>0 else [q[1],q[0],q[3],q[2]],'dark',ao=(.6,.8)); SP.quad([q[1],q[0],q[3],q[2]] if sg>0 else q,'dark',ao=(.45,.5))
    for i in range(5): d0=1.1+i*1.18; y1=fl+.30*i; SP.quad([Q(0,d0,y1-.32),Q(L_,d0,y1-.32),Q(L_,d0,y1),Q(0,d0,y1)],'concrete',u=(0,1),ao=(.5,.7)); SP.quad([Q(0,d0,y1),Q(L_,d0,y1),Q(L_,d0+1.18,y1),Q(0,d0+1.18,y1)],'concrete',ao=(.7,.55))
    SP.quad([Q(0,-.3,fl),Q(L_,-.3,fl),Q(L_,1.1,fl),Q(0,1.1,fl)],'concrete',ao=(.7,.7))
    for i in range(6): t=min(max(L_*i/5,.08),L_-.08); bar(Q(t,.02,g),Q(t,.02,F-.9),.17,'c_white')
    for t in(1.6,11.2): 
        for k_ in(0,1.0): bar(Q(t+k_,5.4,K-.5),Q(t+2.7+k_,2.2,fl+.1),.13,'c_silver')
    # white-railed ramp up to its left-hand end, and the grey hut below it
    R_=[(0.,-.2),(-6.,-.6),(-12.,-.4),(-19.,.6),(-24.,1.6)]
    for (t0,d0),(t1,d1) in zip(R_[:-1],R_[1:]):
        for hh in(.55,1.05): bar([*(lambda q:(q[0],base(q[0],q[2])+hh,q[2]))(Q(t0,d0,0))],[*(lambda q:(q[0],base(q[0],q[2])+hh,q[2]))(Q(t1,d1,0))],.07,'c_white')
        for f_ in(0,.33,.67): q=Q(t0+(t1-t0)*f_,d0+(d1-d0)*f_,0); y=base(q[0],q[2]); bar([q[0],y-.1,q[2]],[q[0],y+1.08,q[2]],.07,'c_white')
    hx,hz=-389.3,-50.2; y=base(hx,hz)-.2; SP.box([hx,y,hz],(2.6,2.4,2.5),1.35,'concrete',top='c_roof'); SP.box([hx,y+2.5,hz],(2.8,2.6,.12),1.35,'c_silver')
nb=0
for b in BLD:''')
# bridge, pit side, boards
cut("# ------------------------------------------------------------------ footbridge","# ------------------------------------------------------------------ paddock",'''# ------------------------------------------------------------------ footbridge over the straight: parapets from the survey (7.4 m over the road on the left, 6.3 m on the right), banner, stair ends and boards from the dashcam still
sb=BRIDGE_S; yr=float(road_y(sb,0)); TOP=lambda l:yr+6.85+.040*l; hb=3.10
def BP(lat,ofs,yv): p=at(sb+ofs-lat*.045,lat); return [p[0],yv,p[1]]                       # it crosses the road slightly askew
def both(P2,ofs,cell,u=(0,1),v=(0,1)):
    """flat piece across the road, (lat, height over the road) counter-clockwise as the oncoming driver sees it: his left is lat +"""
    q=[BP(l,ofs,yr+y) for l,y in P2]; SP.quad(q,cell,u=u,v=v)
LB,RB=14.6,-15.6
for of,(a,b) in((-1.15,(LB,RB)),(1.15,(RB,LB))): SP.quad([BP(a,of,TOP(a)-hb),BP(b,of,TOP(b)-hb),BP(b,of,TOP(b)),BP(a,of,TOP(a))],'banner')
SP.quad([BP(LB,1.15,TOP(LB)-hb),BP(RB,1.15,TOP(RB)-hb),BP(RB,-1.15,TOP(RB)-hb),BP(LB,-1.15,TOP(LB)-hb)],'c_charcoal',ao=(.6,.6)); SP.quad([BP(LB,-1.05,TOP(LB)-1.6),BP(RB,-1.05,TOP(RB)-1.6),BP(RB,1.05,TOP(RB)-1.6),BP(LB,1.05,TOP(LB)-1.6)],'c_roof')
for of in(-1.1,1.1):                                                                                      # guard rail along the top
    bar(BP(LB,of,TOP(LB)+.30),BP(RB,of,TOP(RB)+.30),.05,'c_charcoal'); [bar(BP(l,of,TOP(l)-.02),BP(l,of,TOP(l)+.32),.05,'c_charcoal') for l in np.linspace(LB,RB,23)]
def slab(poly,cell='cream',thick=(-1.2,1.2),ur=None):
    """clad side of a stair: quads as (lat, height) seen by the oncoming driver, on both faces"""
    for q in poly:
        w=abs(q[1][0]-q[0][0])/2.4; w=min(1.,w); both(q,thick[0],cell,u=(0,w)); both([q[1],q[0],q[3],q[2]],thick[1],cell,u=(0,w)); both([q[3],q[2],q[2],q[3]],thick[0],cell) if False else None
        SP.quad([BP(q[3][0],thick[0],yr+q[3][1]),BP(q[2][0],thick[0],yr+q[2][1]),BP(q[2][0],thick[1],yr+q[2][1]),BP(q[3][0],thick[1],yr+q[3][1])],'c_cream')
slab([((16.4,4.6),(14.6,4.3),(14.6,7.5),(16.4,7.6)),((17.6,4.7),(16.4,4.6),(16.4,7.6),(17.6,6.0)),((20.9,4.7),(17.6,4.7),(17.6,6.0),(20.9,5.1)),
      ((-15.6,2.8),(-17.6,2.8),(-17.6,4.9),(-15.6,6.25)),((-17.6,2.8),(-19.6,2.8),(-19.6,3.6),(-17.6,4.9)),((-19.6,2.75),(-22.5,2.7),(-22.5,2.85),(-19.6,3.6)),((-22.6,-.6),(-24.6,-.6),(-24.6,1.4),(-22.6,2.6))])
for q,c in((((20.8,2.0),(16.0,2.0),(16.0,4.7),(20.8,4.7)),'jclark'),(((-16.5,.0),(-22.5,.0),(-22.5,2.8),(-16.5,2.8)),'jclark')): both(q,-1.22,c); both([q[1],q[0],q[3],q[2]],1.22,'c_black')
for l0,l1,y0_,y1_,c in((14.6,13.1,-.2,4.35,'c_cream'),(-14.7,-16.4,-.6,3.1,'c_white'),(-13.6,-14.6,-.6,3.2,'c_charcoal')):          # piers
    for of,(a,b) in((-1.1,(l0,l1)),(1.1,(l1,l0))): SP.quad([BP(a,of,yr+y0_),BP(b,of,yr+y0_),BP(b,of,yr+y1_),BP(a,of,yr+y1_)],c,ao=(.7,.9))
    for l_,sg in((l0,-1),(l1,1)): q=[BP(l_,-1.1,yr+y0_),BP(l_,1.1,yr+y0_),BP(l_,1.1,yr+y1_),BP(l_,-1.1,yr+y1_)]; SP.quad(q if sg>0 else [q[1],q[0],q[3],q[2]],c,ao=(.7,.9)); SP.quad([q[1],q[0],q[3],q[2]] if sg>0 else q,c,ao=(.7,.9))
def post(s,l,h,w=.12,cell='c_silver'): p=at(s%L,l); y=base(*p); SP.box([p[0],y-.1,p[1]],(w,w,h+.1),0.,cell,skip=()); return p,y
def col_dir(s): i=int(s/ds)%n; return T[i]
yawt=lambda s:np.arctan2(*col_dir(s)[::-1])
# ------------------------------------------------------------------ on the pit wall: mesh up to a tube at 2.45 m over the road, posts whose tops lean over the track, three wires
q=np.arange(PITW[0]+1.,PITW[1]+L-1.,3.3); PF=[]
for s_ in q:
    l=float(col(hw,s_%L))+.55+.16; p=at(s_%L,l); r=float(road_y(s_%L,l-.7)); t_=at(s_%L,l-.42); PF.append((p,r,t_)); bar([p[0],r+1.2,p[1]],[p[0],r+2.42,p[1]],.075,'c_galv'); bar([p[0],r+2.40,p[1]],[t_[0],r+2.86,t_[1]],.06,'c_galv')
for (p,r,t_),(p2,r2,t2) in zip(PF[:-1],PF[1:]):
    bar([p[0],r+2.44,p[1]],[p2[0],r2+2.44,p2[1]],.055,'c_galv')
    for f_ in(.35,.68,1.): a=p+(t_-p)*f_; b=p2+(t2-p2)*f_; bar([a[0],r+2.42+.44*f_,a[1]],[b[0],r2+2.42+.44*f_,b[1]],.012,'c_galv')
# timber fence behind the pit lane, vans over it, the lamp with its T top
q=np.arange(2044.,2136.,4.)
for a,b in zip(q[:-1],q[1:]):
    pa,pb=at(a%L,19.2),at(b%L,19.2); ya,yb=base(*pa)-.05,base(*pb)-.05; sign(pa,pb,0,2.35,'timber',ya=ya,yb=yb,back='timber')
p,y=post(2067.,11.6,5.3,.11,'c_galv'); a,b=at(2067.%L,12.1),at(2067.%L,11.1); bar([a[0],y+5.32,a[1]],[b[0],y+5.22,b[1]],.12,'c_galv')
# low white boards on the grass by the left edge before the hairpin
for s_,l in((1488.5,4.8),(1512.5,4.35)):
    l=max(l,float(col(hw,s_))+.45); f=T[int(s_/ds)%n]; p=at(s_,l); r_=np.array([-f[1],f[0]]); y=base(*p); sign(p-r_*.5,p+r_*.5,y+.12,.5,'marker',back='c_white'); [SP.box([*(lambda c:(c[0],y-.1,c[1]))(p+r_*k_+f*.03)],(.05,.05,.4),0.,'c_silver',skip=('top',)) for k_ in(-.35,.35)]
# boards on the front of the fence before the hairpin, on the bank behind the wall; two bigger ones on posts further round
G=along('L3',1.75); d0=LineString(np.array([b for b in BB if b['nm']=='L3'][0]['P'])).project(Point(*at(1628.,17.5)))
def run_(cell,a,b,h=1.02,legs=.10):
    m=max(1,int(round((b-a)/3.4)))
    for i in range(m): p,q=G(d0+a+(b-a)*i/m),G(d0+a+(b-a)*(i+1)/m); sign(p,q,0,h,cell,u=(i/m,(i+1)/m),ya=base(*p)+legs,yb=base(*q)+legs)
for cell,a,b in(('strath',0.,7.1),('red0',7.2,10.5),('john',10.6,15.4),('red0',15.5,18.6),('red1',18.8,23.4),('red1',23.5,28.)): run_(cell,a,b)
for cell,a,b,h,legs in(('cata',(-384.0,11.2),(-389.9,5.9),2.15,2.4),('purple',(-390.8,4.7),(-393.3,.2),2.25,2.2)):
    a,b=np.array(a),np.array(b); y=max(base(*a),base(*b)); sign(a,b,y+legs,h,cell); e=(b-a)/np.hypot(*(b-a)); o=np.array([e[1],-e[0]])*.12
    for f_ in(.06,.36,.66,.94): p=a+(b-a)*f_+o; SP.box([p[0],base(*p)-.2,p[1]],(.11,.11,y+legs+h-base(*p)),0.,'c_silver',skip=('top',))
# posts of the high fence there: concrete, their tops leaning over the track
G2=along('L3',2.25)
for d in np.arange(d0-58.,d0+30.,3.9): p,q=G2(d),G2(d+.1); t_=(q-p)/np.hypot(*(q-p)); o=np.array([-t_[1],t_[0]])*1.; o=o if (at(1600,0)-p)@o>0 else -o; y=base(*p); bar([p[0],y-.2,p[1]],[p[0],y+2.35,p[1]],.14,'concrete'); bar([p[0],y+2.3,p[1]],[p[0]+o[0]*.42,y+2.8,p[1]+o[1]*.42],.09,'concrete')
# white-railed fence on the bank along the run to the hairpin
b=[b for b in BB if b['nm']=='L3'][0]; q=np.arange(1237.,1560.,4.1); la=np.interp(q,b['s'],b['lat'])+np.interp(q,[1235,1334,1360,1380,1560],[7.9,8.2,6.0,4.0,2.9]); PR=[(at(a,l),base(*at(a,l))) for a,l in zip(q,la)]
for (p,y),(p2,y2) in zip(PR[:-1],PR[1:]):
    SP.box([p[0],y-.2,p[1]],(.10,.10,1.32),0.,'c_silver',skip=('top',)); [bar([p[0],y+hh,p[1]],[p2[0],y2+hh,p2[1]],w_,'c_white') for hh,w_ in((1.10,.11),(.78,.05),(.46,.05))]
# red board on the bank at the exit of Clark's
a,b=np.array([31.75,299.4]),np.array([34.55,308.4]); a,b=[p+np.array([.95,-.30])*1.1 for p in(a,b)]; sign(a,b,0,1.0,'ents',ya=max(base(*a)+.05,base(32.2,303.2)+.5),yb=max(base(*b)+.05,base(33.6,307.7)+.5))
''')
# motorhomes behind the timber fence
s=s.replace("print('buildings',nb,'vehicles',nv","for s_,l_,k_ in((2052.,23.5,6.8),(2061.,24.2,7.4),(2070.5,23.6,6.2)):\n    x,z=at(s_%L,l_); y=base(x,z); yw=yawt(s_%L)+.05; SP.box([x,y+.35,z],(k_,2.3,2.55),yw,'c_white'); SP.box([x,y+1.55,z],(k_*.8,2.34,.55),yw,'c_darkglass',skip=('top',)); SP.box([x,y+.02,z],(k_*.7,1.9,.5),yw,'c_black',skip=('top',))\nprint('buildings',nb,'vehicles',nv",1)
s=s.replace("front = left","front = left"); open(p+'props.py','w').write(s)
# swatches and an olive wall with white windows
t=open(p+'tex_misc.py').read()
t=t.replace("'charcoal':(54,56,60)}","'charcoal':(54,56,60),'cream':(214,196,158),'galv':(128,122,112)}")
t=t.replace("x,y=576+(i%8)*56,928+(i//8)*48;","x,y=(576+(i%8)*56,928+(i//8)*48) if i<14 else (0+(i-14)*56,362);").replace("UV['c_'+k]=(x+14,y+12,x+42,y+36)","UV['c_'+k]=(x+14,y+12,x+42,y+36) if i<14 else (x+14,y+4,x+42,y+18)").replace("d.rectangle((x,y,x+55,y+47),fill=c);","d.rectangle((x,y,x+55,y+(47 if i<14 else 21)),fill=c);")
t=t.replace("    clad(0,640,(112,134,112),'greenwin')","    clad(0,640,(112,134,112),'greenwin')",1)
open(p+'tex_misc.py','w').write(t)
