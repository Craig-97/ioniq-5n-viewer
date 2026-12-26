"""The buildings of the paddock, one by one: footprints and heights from the public laser survey, looks from photographs of 2022 to 2026 (the circuit's own, and a walk round the paddock).  Nothing behind the windows is modelled.
A frame F lays u along the paddock (eastwards) and v towards the track; sides are N, E, S, W of the block as seen in that frame, t runs from the left end of a side as somebody in front of it sees it."""
import numpy as np
from layout import height,Y0
def setup(g): globals().update({k:g[k] for k in('SP','bar','base','fix')}); globals()['solid']=g['pit_props'].solid; globals()['cyl']=g['pit_props'].cyl
class F:
    def __init__(s,x,z,deg): a=np.radians(deg); s.o=np.array([x,z]); s.u=np.array([np.cos(a),np.sin(a)]); s.v=np.array([-np.sin(a),np.cos(a)]); s.a=a
    def __call__(s,u,v): return s.o+s.u*u+s.v*v
    def P(s,u,v,y): p=s(u,v); return [p[0],y,p[1]]
    def roof(s,u0,v0,u1,v1,q=50): u,v=np.meshgrid(np.arange(u0,u1,.4),np.arange(v0,v1,.4)); x,z=(s.o[:,None,None]+s.u[:,None,None]*u+s.v[:,None,None]*v); return float(np.percentile(height(x,z,'dsm'),q))-Y0
SIZE=dict(gclad=(4,2),gsheet=(4,2),brick=(2.7,1.35),harl=(4,2),roofg=(4,8),roofl=(4,8),gryclad=(4,2),breeze=(1.2,1.2),fasg=(4,2),slate=(4,2),greenchk=(4,1.9),timber=(4.8,1.9),bluewall=(4.8,1.2),cream=(4,1.5))
def face(a,b,ya,yb,cell,ao=.62,top=1.):
    """upright surface from a to b (x,z), a on the left of whoever looks at it, in pieces of the cell's true size"""
    a,b=np.asarray(a,float),np.asarray(b,float); l=np.hypot(*(b-a)); mx,my=SIZE.get(cell,(4,4)); 
    if l<.02 or yb-ya<.02: return
    n=int(np.ceil(l/mx-1e-6)); k=int(np.ceil((yb-ya)/my-1e-6))
    for j in range(k):
        y0=ya+j*my; y1=min(yb,y0+my); f_=(y1-y0)/my; v0,v1=(0.,f_) if j==0 else (1.,1-.86*f_) if j%2 else (.14,.14+.86*f_)      # every second row upside down: the edges that meet are the same, so no line runs across the wall
        for i in range(n): f0,f1=i*mx/l,min(1.,(i+1)*mx/l); p,q=a+(b-a)*f0,a+(b-a)*f1; SP.quad([[p[0],y0,p[1]],[q[0],y0,q[1]],[q[0],y1,q[1]],[p[0],y1,p[1]]],cell,u=(0,(f1-f0)*l/mx),v=(v0,v1),ao=(ao if j==0 else 1,top))
def slope(A,B,C,D,cell='roofg'):
    """roof sheet: A B the eaves, C D the ridge above B and A; cut into 4 m widths"""
    A,B,C,D=[np.asarray(p,float) for p in(A,B,C,D)]; l=np.linalg.norm(B-A); n=max(1,int(np.ceil(l/4))); w=np.linalg.norm(D-A); m=max(1,int(round(w/6)))
    for i in range(n):
        for j in range(m): g=lambda f,h:(A+(B-A)*f)*(1-h)+(D+(C-D)*f)*h; f0,f1,h0,h1=i/n,(i+1)/n,j/m,(j+1)/m; SP.quad([g(f0,h0),g(f1,h0),g(f1,h1),g(f0,h1)],cell,u=(0,min(1,l/n/4)),v=(0,min(1,w/m/8)),ao=(.95,1))
def board(a,b,y0,y1,cell,out=.05,u=(0,1),v=(0,1),edge='c_charcoal'):
    """a sign with a thickness, standing `out` proud of the line a b"""
    a,b=np.asarray(a,float),np.asarray(b,float); e=(b-a)/np.hypot(*(b-a)); o=np.array([-e[1],e[0]]); p,q=a+o*out,b+o*out; Y=lambda p,y:[p[0],y,p[1]]
    SP.quad([Y(p,y0),Y(q,y0),Y(q,y1),Y(p,y1)],cell,u=u,v=v); SP.quad([Y(p,y1),Y(q,y1),Y(b,y1),Y(a,y1)],edge); SP.quad([Y(a,y0),Y(b,y0),Y(q,y0),Y(p,y0)],edge,ao=(.5,.5)); SP.quad([Y(a,y0),Y(p,y0),Y(p,y1),Y(a,y1)],edge); SP.quad([Y(q,y0),Y(b,y0),Y(b,y1),Y(q,y1)],edge)
class Block:
    """a flat-roofed box with a deep ribbed fascia standing out all round, as nearly every building here has"""
    def __init__(s,f,u0,v0,u1,v1,top,clad='gclad',fas='fasg',fh=.95,over=.28,skip='',fl=None,nofas='',roof='roofg',drop=.30,foot=.25,name=None,lo=None):
        s.f=f; s.r=(u0,v0,u1,v1); s.top=top; s.fh=fh; s.over=over; c=dict(S=((u0,v1),(u1,v1)),N=((u1,v0),(u0,v0)),E=((u1,v1),(u1,v0)),W=((u0,v0),(u0,v1))); s.S={k:(f(*a),f(*b)) for k,(a,b) in c.items()}
        g=[base(*(a+(b-a)*t)) for a,b in s.S.values() for t in(0,.33,.67)]; s.lo=min(g)-foot if lo is None else lo; s.fl=float(np.median(g)) if fl is None else fl
        for k,(a,b) in s.S.items():
            if k in skip: continue
            face(a,b,s.lo,top-fh+.05,clad)
            if k not in nofas: s.fascia(k,fas)
        full=s.S; s.S={k:v for k,v in full.items() if k not in skip}; trim(s,clad); s.S=full; n=max(1,int(np.ceil((u1-u0)/4))); y=top-drop
        slope(f.P(u0,v1,y),f.P(u1,v1,y),f.P(u1,v0,y+.12),f.P(u0,v0,y+.12),roof)
        for (a,b) in s.S.values(): face(b,a,y-.05,top,'c_charcoal',ao=.7)                    # inside of the parapet
        if name: solid(name,top-s.fl,[f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)],True)
    def fascia(s,k,cell):
        a,b=s.S[k]; e=(b-a)/np.hypot(*(b-a)); o=np.array([-e[1],e[0]]); r=4; p=s.fh/r; pr=[(0.,s.over-.045)]; y0=s.top-s.fh
        for i in range(r): pr+=[(p*(i+.18),s.over),(p*(i+.80),s.over),(p*(i+.98),s.over-.045)]
        n=max(1,int(round(np.hypot(*(b-a))/5))); Q=lambda t,w,y:(lambda q:[q[0],y,q[1]])(a+(b-a)*t+e*w*(2*t-1)+o*w)
        for i in range(n):
            for (h0,w0),(h1,w1) in zip(pr[:-1],pr[1:]): SP.quad([Q(i/n,w0,y0+h0),Q((i+1)/n,w0,y0+h0),Q((i+1)/n,w1,y0+h1),Q(i/n,w1,y0+h1)],cell,v=(.2,.8),ao=(.80 if w1>w0 else .95,.95))
            SP.quad([Q(i/n,-.02,y0+.01),Q((i+1)/n,-.02,y0+.01),Q((i+1)/n,s.over-.04,y0),Q(i/n,s.over-.04,y0)],'c_charcoal',ao=(.45,.6)); SP.quad([Q(i/n,s.over-.04,s.top),Q((i+1)/n,s.over-.04,s.top),Q((i+1)/n,-.02,s.top),Q(i/n,-.02,s.top)],cell)
    def at(s,k,t): a,b=s.S[k]; l=np.hypot(*(b-a)); return a+(b-a)*(t/l),(b-a)/l,l
    def put(s,k,t,w,sill,h,kind='winw',hue='#e9eaea'): p,e,_=s.at(k,t); fix(kind,p,e,w,s.fl+sill,h,hue)
    def wins(s,k,ts,w=1.2,sill=1.0,h=1.05,kind='winw'): [s.put(k,t,w,sill,h,kind) for t in ts]
    def sign(s,k,t,w,h,cell,y=None,wall=False,u=(0,1)):
        p,e,_=s.at(k,t); o=np.array([-e[1],e[0]])*(0 if wall else s.over); y=(s.top-s.fh/2-h/2 if not wall else s.fl+y); board(p-e*w/2+o,p+e*w/2+o,y,y+h,cell,u=u)
    def pipe(s,k,t): p,e,_=s.at(k,t); o=np.array([-e[1],e[0]]); q=p+o*.07; bar([q[0],s.lo,q[1]],[q[0],s.top-s.fh+.05,q[1]],.09,'c_white')
def trim(b,clad,eave=False):
    """what holds sheet walls together: flashing over the corners, a concrete foot, and on sheds a round gutter with its downpipes"""
    if clad not in('gclad','gsheet','gryclad','green','grey','white','dark','galvrib'): return
    e_='fasg' if clad in('gclad','green') else 'c_galv'; hi=b.top-b.fh+.02; cy=globals()['cyl']; I=sorted(b.S)
    for k,(a,q) in b.S.items():
        l=np.hypot(*(q-a)); 
        if l<1.2: continue
        e=(q-a)/l; o=np.array([-e[1],e[0]]); 
        for t in(0,l-.13): p=a+e*t+o*.022; r=p+e*.13; SP.quad([[p[0],b.lo,p[1]],[r[0],b.lo,r[1]],[r[0],hi,r[1]],[p[0],hi,p[1]]],e_,u=(.35,.6),v=(.3,.7),ao=(.62,1.)); [SP.quad([[g[0],b.lo,g[1]],[h[0],b.lo,h[1]],[h[0],hi,h[1]],[g[0],hi,g[1]]],e_,u=(.4,.45),v=(.3,.7),ao=(.5,.9)) for g,h in((p-o*.022,p),(r,r-o*.022))]
        if l>3.4 and eave and k in eave:
            n=max(1,int(round(l/9))); y=b.top-.03; p=a+o*(b.over+.10); q_=q+o*(b.over+.10); cy([p[0]-e[0]*.2,y,p[1]-e[1]*.2],[e[0],0,e[1]],.062,l+.4,'c_galv','c_galv',10)
            for i in range(n+1): t=.35+(l-.7)*i/n; g=a+e*t+o*.075; y0=base(*g); cy([g[0],y0+.12,g[1]],(0,1,0),.038,y-y0-.36,'c_galv',None,10); h=a+e*t+o*(b.over+.10); bar([g[0],y-.25,g[1]],[h[0],y-.02,h[1]],.066,'c_galv'); bar([g[0],y0+.15,g[1]],[g[0]+o[0]*.13,y0+.05,g[1]+o[1]*.13],.066,'c_galv'); [SP.box([g[0],y0+hh,g[1]],(.11,.10,.03),np.arctan2(e[1],e[0]),'c_galv') for hh in(.5,(y-y0)*.55,y-y0-.5)]
def gable(f,u0,v0,u1,v1,eave,ridge,clad,roof,axis='u',lights=0,foot=.25,name=None,over=.25):
    """steel shed: ridge along u or v, sheets running over the edge, pale strips of plastic in the roof"""
    b=Block.__new__(Block); b.f=f; b.r=(u0,v0,u1,v1); b.top=eave; b.fh=.02; b.over=.02; c=dict(S=((u0,v1),(u1,v1)),N=((u1,v0),(u0,v0)),E=((u1,v1),(u1,v0)),W=((u0,v0),(u0,v1))); b.S={k:(f(*a),f(*q)) for k,(a,q) in c.items()}
    g=[base(*(a+(q-a)*t)) for a,q in b.S.values() for t in(0,.33,.67)]; b.lo=min(g)-foot; b.fl=float(np.median(g))
    for a,q in b.S.values(): face(a,q,b.lo,eave,clad)
    um,vm=(u0+u1)/2,(v0+v1)/2; o=over; d=(ridge-eave)*o/((v1-v0) if axis=='u' else (u1-u0))*2
    for k in('EW' if axis=='u' else 'NS'):
        a,q=b.S[k]; m=(a+q)/2; n=6
        for i in range(n): t0,t1=i/n,(i+1)/n; hh=lambda t:eave+(ridge-eave)*(1-abs(2*t-1)); p0,p1=a+(q-a)*t0,a+(q-a)*t1; SP.quad([[p0[0],eave,p0[1]],[p1[0],eave,p1[1]],[p1[0],hh(t1),p1[1]],[p0[0],hh(t0),p0[1]]],clad,u=(t0,t1),v=(.2,.5))
    if axis=='u': E=[((u0-o,v1+o),(u1+o,v1+o),(u1+o,vm),(u0-o,vm)),((u1+o,v0-o),(u0-o,v0-o),(u0-o,vm),(u1+o,vm))]
    else: E=[((u1+o,v1+o),(u1+o,v0-o),(um,v0-o),(um,v1+o)),((u0-o,v0-o),(u0-o,v1+o),(um,v1+o),(um,v0-o))]
    for A_,B_,C_,D_ in E:
        A,B,C,D=f.P(*A_,eave-d),f.P(*B_,eave-d),f.P(*C_,ridge),f.P(*D_,ridge); slope(A,B,C,D,roof); A,B,C,D=map(np.array,(A,B,C,D)); dn=np.array([0,.05,0]); SP.quad([B-dn,A-dn,D-dn,C-dn],'c_charcoal',ao=(.4,.4)); SP.quad([A-dn*2.4,B-dn*2.4,B,A],'c_silver')
        for i in range(lights): c=(i+.5)/lights; w=.45/np.linalg.norm(B-A); g=lambda t,h:(A+(B-A)*t)*(1-h)+(D+(C-D)*t)*h+np.array([0,.03,0]); [SP.quad([g(c-w,h0),g(c+w,h0),g(c+w,h1),g(c-w,h1)],'cream',v=(.4,.6),ao=(.75,.75)) for h0,h1 in((.12,.36),(.55,.82))]
    trim(b,clad,'NS' if axis=='u' else 'EW')
    a,q=(f.P(u0-o,vm,ridge+.02),f.P(u1+o,vm,ridge+.02)) if axis=='u' else (f.P(um,v0-o,ridge+.02),f.P(um,v1+o,ridge+.02)); bar(a,q,.16,'c_silver')
    if name: solid(name,eave-b.fl,[f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)],True)
    return b
def wallrun(P,h,cell,w=.22,cap='c_white',name=None,pier=None,ph=0):
    """low wall along points: both faces, a coping; piers of another stuff at the points"""
    for a,b in zip(P[:-1],P[1:]):
        a,b=np.asarray(a,float),np.asarray(b,float); e=(b-a)/np.hypot(*(b-a)); o=np.array([-e[1],e[0]])*w/2; y=min(base(*a),base(*b))-.15; t=max(base(*a),base(*b))+h; face(a+o,b+o,y,t,cell); face(b-o,a-o,y,t,cell); m=(a+b)/2; SP.box([m[0],t,m[1]],(np.hypot(*(b-a)),w+.07,.06),np.arctan2(e[1],e[0]),cap)
    if pier:
        for a in P: y=base(*a)-.15; SP.box([a[0],y,a[1]],(.36,.36,h+ph+.15),0. if len(P)<2 else np.arctan2(*(np.subtract(P[-1],P[0]))[::-1]),pier,top='c_kwhite')
    if name: solid(name,h,P)
def rail(P,h=1.05,cell='c_galv',st=1.5):
    for a,b in zip(P[:-1],P[1:]):
        a,b=np.asarray(a,float),np.asarray(b,float); n=max(1,int(round(np.linalg.norm(b-a)/st)))
        for hh in(h*.5,h): bar(a+[0,hh,0],b+[0,hh,0],.045,cell)
        for i in range(n+1): p=a+(b-a)*i/n; bar(p,p+[0,h,0],.05,cell)
def pillar(f,u,v,r,y0,y1,cell='harl'): c=[f(u-r,v+r),f(u+r,v+r),f(u+r,v-r),f(u-r,v-r)]; [face(c[i],c[(i+1)%4],y0,y1,cell) for i in range(4)]
# ------------------------------------------------------------------ one by one
def cafe():
    """Paddock Cafe and Bar: green walls under a slate-grey band; screen of pierced blocks and a lean-to along the end towards the track, gabled porch on the paddock side"""
    f=F(-207.6,-106.5,12.9); W=11.15; D=23.8; top=f.roof(2,3,9,20)+.35; b=Block(f,0,0,W,D,top,fas='slate',fh=.95,over=.12); g=f.roof(-2.6,17,-.8,23,40); fl=b.fl
    n=5; [slope(f.P(W*i/2+.3,D-5.8,top-.29+.0),f.P(W*(i+1)/2-.3,D-5.8,top-.29),f.P(W*(i+1)/2-.3,D-5.6,top-.1),f.P(W*i/2+.3,D-5.6,top-.1),'c_silver') for i in(0,1)]; bar(f.P(W/2,.3,top-.1),f.P(W/2,D-5.7,top-.1),.30,'c_silver')          # white valley down the roof, step to the front part
    b.sign('S',W/2,3.8,.76,'s_paddock'); b.sign('S',1.35,1.9,.56,'s_cafebar'); b.sign('S',W-1.35,1.9,.56,'s_cafebar'); b.sign('E',4.0,2.6,.52,'s_paddock'); b.sign('E',6.6,1.9,.5,'s_cafebar'); b.sign('E',D-2.5,1.9,.5,'s_cafebar')
    b.wins('E',(3.0,5.4,7.8,17.5,19.6,21.7),1.5,.95,1.1); b.put('E',12.9,1.8,.02,2.1,'door','#2a2e33'); b.wins('S',(1.6,3.9,7.2,9.5),1.6,.95,1.1); b.put('S',W/2,1.0,.02,2.05,'door'); b.wins('W',(3.,6.),1.2,1.1,.95); b.put('W',9.,.95,.02,2.05,'steeldoor','#16382b'); b.wins('N',(3.,8.),1.2,1.1,.95)
    # lean-to round the end: high edge under the band, eaves over the screen wall
    hi=top-.98; lo=fl+2.55; uw,ue,vs=-3.3,W+3.0,D+3.4; vw,ve=D-9.4,D-5.6; P=f.P
    slope(P(uw,vs,lo),P(ue,vs,lo),P(W+.1,D+.1,hi),P(-.1,D+.1,hi)); slope(P(ue,vs,lo),P(ue,ve,lo),P(W+.1,ve,hi),P(W+.1,D+.1,hi)); slope(P(uw,vw,lo),P(uw,vs,lo),P(-.1,D+.1,hi),P(-.1,vw,hi))
    for q in([P(uw,vs,lo-.06),P(-.1,D+.1,hi-.06),P(W+.1,D+.1,hi-.06),P(ue,vs,lo-.06)],[P(ue,vs,lo-.06),P(W+.1,D+.1,hi-.06),P(W+.1,ve,hi-.06),P(ue,ve,lo-.06)],[P(uw,vw,lo-.06),P(-.1,vw,hi-.06),P(-.1,D+.1,hi-.06),P(uw,vs,lo-.06)]): SP.quad(q,'c_charcoal',ao=(.4,.4))
    SP.quad([P(ue,ve,lo),P(W,ve,lo),P(W,ve,hi),P(W,ve,hi)],'gclad',v=(.3,.6)); SP.quad([P(0,vw,lo),P(uw,vw,lo),P(0,vw,hi),P(0,vw,hi)],'gclad',v=(.3,.6))
    for a,c in((P(uw,vs,lo-.05),P(ue,vs,lo-.05)),(P(ue,vs,lo-.05),P(ue,ve,lo-.05)),(P(uw,vw,lo-.05),P(uw,vs,lo-.05))): bar(a,c,.11,'c_white')          # gutters
    us=np.linspace(uw+.25,ue-.25,7); V=vs-.3; wallrun([f(u,V) for u in us],1.95,'breeze',.12,'c_kwhite','cafe screen','brick',.10); wallrun([f(ue-.25,v) for v in(V,D+.6)],1.95,'breeze',.12,'c_kwhite',None,'brick',.1); wallrun([f(uw+.25,v) for v in np.linspace(vw+.2,V,5)],1.95,'breeze',.12,'c_kwhite','cafe screen','brick',.10)
    for u in(uw+.25,ue-.25): bar(P(u,V,fl+1.9),P(u,V,lo-.05),.10,'c_white')
    bar(P(ue-.25,ve+.1,fl-.1),P(ue-.25,ve+.1,lo-.05),.14,'c_white')
    for i,c in((0,'s_hot'),(1,'s_break'),(3,'s_lic'),(4,'s_cafebar')): p,q=f(us[i],V),f(us[i+1],V); e=(q-p)/np.hypot(*(q-p)); board(p+e*.32,q-e*.32,base(*p)+.16,base(*p)+.98,c,.11)
    # porch on the paddock side: slate gable on two rough-cast pillars, low walls with a pierced top
    pv0,pv1,pu=8.3,13.3,W+3.5; pe=fl+2.6; pr=pe+1.05; pm=(pv0+pv1)/2; slope(P(pu,pv1,pe),P(pu,pm,pr),P(W,pm,pr),P(W,pv1,pe)); slope(P(pu,pm,pr),P(pu,pv0,pe),P(W,pv0,pe),P(W,pm,pr))
    SP.quad([P(pu,pv1,pe-.28),P(pu,pv0,pe-.28),P(pu,pv0,pe),P(pu,pv1,pe)],'slate'); SP.quad([P(pu,pv1,pe),P(pu,pv0,pe),P(pu,pm,pr),P(pu,pm,pr)],'slate'); [SP.quad([P(W,v,pe-.28),P(pu,v,pe-.28),P(pu,v,pe),P(W,v,pe)] if v==pv1 else [P(pu,v,pe-.28),P(W,v,pe-.28),P(W,v,pe),P(pu,v,pe)],'slate') for v in(pv0,pv1)]; SP.quad([P(W,pv0,pe-.02),P(pu,pv0,pe-.02),P(pu,pv1,pe-.02),P(W,pv1,pe-.02)],'c_white',ao=(.5,.5))
    a,c=f(pu+.02,pm+.42),f(pu+.02,pm-.42); board(a,c,pe+.05,pe+.78,'s_cafebar',.03)
    for v in(pv0+.3,pm-1.0,pm+1.0,pv1-.3): p=f(pu-.3,v); y=base(*p)-.1; pillar(f,pu-.3,v,.21,y,pe-.2); solid('cafe pillar',2.5,[f(pu-.3+i*.2,v+j*.2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],True)
    wallrun([f(pu-.3,pv0+.3),f(pu-.3,pm-1.0)],.95,'harl',.2,'c_kwhite','cafe wall'); wallrun([f(pu-.3,pm+1.0),f(pu-.3,pv1-.3),f(pu-.3,ve+.1)],.95,'harl',.2,'c_kwhite','cafe wall')
    solid('Paddock Cafe',4.,[f(0,0),f(W,0),f(W,D),f(0,D)],True)
def yard():
    """timber fences behind the cafe, where the survey has them"""
    for P in([(-209.8,-100.2),(-218.6,-102.2),(-215.4,-114.6),(-204.6,-112.2)],[(-204.6,-112.2),(-194.2,-109.6)],[(-204.6,-112.2),(-206.0,-106.8)]):
        for a,b in zip(P[:-1],P[1:]):
            a,b=np.array(a),np.array(b); n=max(1,int(round(np.hypot(*(b-a))/2.4)))
            for i in range(n): p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n; y=min(base(*p),base(*q))-.05; t=max(base(*p),base(*q))+1.75; SP.quad([[p[0],y,p[1]],[q[0],y,q[1]],[q[0],t,q[1]],[p[0],t,p[1]]],'timber',u=(i%2*.5,i%2*.5+.5),ao=(.6,1)); SP.quad([[q[0],y,q[1]],[p[0],y,p[1]],[p[0],t,p[1]],[q[0],t,q[1]]],'timber',u=(i%2*.5,i%2*.5+.5),ao=(.6,1))
        solid('cafe yard',1.8,P)
def office():
    f=F(-160.3,-60.3,7.06); g=max(base(*f(12,-1)),base(*f(20,-1))); t=f.roof(1.5,1.5,10,14)+.35; W=Block(f,0,0,11.9,15.7,t,fl=g+.05,fh=1.0); M=Block(f,11.9,0,22.7,11.0,t-.18,fl=g+.05,fh=.95,skip='W'); f2=F(-138.4,-52.0,7.06); E=Block(f2,0,0,14.5,10.0,t+.02,fl=g+.05,fh=1.05)
    tp=f.roof(11,-2.4,17,-.8)+.35; X=Block(f,10.4,-3.2,18.4,0,tp,fl=g+.02,fh=.95,skip='S'); 
    # towards the drive: brick entrance, shop window
    X.sign('N',5.2,3.0,.60,'s_office'); X.put('N',5.0,1.1,.02,2.05,'door','#2a2e33'); [face(*[X.at('N',q)[0]+(-X.at('N',0)[1][::-1]*[1,-1])*.05 for q in(a,b)],X.lo,X.top-X.fh,'brick') for a,b in((3.2,4.4),(5.6,7.9))]; X.wins('N',(1.6,),1.6,.9,1.15)
    W.sign('N',4.4,4.6,.92,'s_merch'); W.wins('N',(3.0,6.0),2.0,.55,1.6,'wind'); W.wins('N',(9.2,),1.3,.95,1.05); W.sign('W',.95,1.6,.42,'s_office'); W.wins('W',(1.9,5.0,8.2),1.5,1.0,.85); W.put('W',12.4,2.0,.65,1.35,'wind'); W.sign('W',11.6,6.6,.92,'s_social')
    W.wins('S',(2.2,5.4,8.6),2.4,.12,1.95,'wind'); W.wins('E',(2.4,),1.8,.12,1.95,'wind'); M.wins('S',(2.6,5.6,8.4),1.8,.12,1.95,'wind'); E.wins('S',(2.,5.,8.,11.),1.5,.95,1.05); E.wins('E',(1.3,2.9,4.5,6.1,7.7),1.2,1.05,1.0); E.wins('N',(3.2,6.4),1.4,1.0,1.0); E.sign('N',4.0,3.4,.75,'s_way',u=(.05,.95)); E.wins('W',(1.6,),1.0,.95,1.05); M.wins('N',(1.6,),1.4,.95,1.05)
    # rough-cast lean-to with the assembly area board
    p=f2.P; q=Block(f2,10.4,-2.6,14.2,0,g+2.75,clad='harl',fas='c_white',fh=.22,over=.18,fl=g,skip='S',name='assembly store'); q.sign('N',1.9,3.0,.42,'s_asm',y=2.05,wall=True); q.put('N',1.9,1.0,.02,1.98,'steeldoor','#2a2e33')
    # terrace towards the track: deck on brick, rails, steps up at the corner
    y=g-.02; T=[(0,15.7,11.9,17.2),(11.9,11.0,22.4,16.8)]
    for u0,v0,u1,v1 in T:
        slope(f.P(u0,v1,y),f.P(u1,v1,y),f.P(u1,v0,y),f.P(u0,v0,y),'concrete'); lo=min(base(*f(u,v)) for u in(u0,u1) for v in(v0,v1))-.3; face(f(u0,v1),f(u1,v1),lo,y,'brick')
    lo=base(*f(0,17))-.4; face(f(0,15.7),f(0,17.2),lo,y,'brick'); face(f(22.4,16.8),f(22.4,11.),base(*f(22.4,16))-.4,y,'brick'); a,b=f(4.8,17.2),f(4.8,17.2); fix('steeldoor',f(2.0,17.2),f.u,.95,max(base(*f(2.0,17.4)),y-2.2),2.0,'#2a2e33')
    rail([np.array(f.P(0,15.7,y)),np.array(f.P(0,17.15,y)),np.array(f.P(11.9,17.15,y)),np.array(f.P(12.,16.75,y)),np.array(f.P(22.35,16.75,y))]); solid('office terrace',1.6,[f(0,15.7),f(0,17.2),f(11.9,17.2),f(12,16.8),f(22.4,16.8)])
    for nm,fr,u0,v0,u1,v1 in(('Circuit Office',f,0,0,22.7,11),('Circuit Office',f,0,11,11.9,15.7),('Circuit Office',f2,0,0,14.5,10),('Circuit Office',f,10.4,-3.2,18.4,0)): solid(nm,4.,[fr(u0,v0),fr(u1,v0),fr(u1,v1),fr(u0,v1)],True)
    for u,h in((2.,2.6),(9.,1.9)): bar(f.P(u,1.,t-.2),f.P(u,1.,t+h),.05,'c_galv')
def kinnairds():
    """Kinnairds Bistro: slate band with the name three times over the front, brick porch under a small gable, bench tables outside"""
    f=F(2.4,-68.5,10.2); W=18.6; D=14.0; t=f.roof(2,2,16,12)+.35; g=float(np.median([base(*f(u,-1.)) for u in(2,8,16)])); b=Block(f,0,0,W,D,t,fl=g,fh=1.0,nofas='N',name='Kinnairds Bistro'); b.fascia('N','slate')
    b.sign('N',2.35,3.9,.92,'s_kinn'); b.sign('N',8.0,3.9,.92,'s_kinn'); b.sign('N',W-1.9,3.6,.88,'s_kinn'); b.put('N',2.2,1.15,.02,2.1,'steeldoor','#7fa79c'); b.put('N',7.85,2.2,.95,1.1); b.put('N',14.4,1.45,.95,1.1); b.put('N',W-1.4,1.95,.95,1.1); b.pipe('N',6.4)
    b.sign('E',D-2.2,3.6,.88,'s_kinn'); b.wins('W',(2.2,4.8,7.4,10.2),1.8,.95,1.1); b.sign('W',2.6,3.6,.88,'s_kinn'); b.wins('S',(3.,6.,13.),1.3,1.0,1.0); b.put('S',9.5,1.0,.02,2.05,'steeldoor','#16382b'); b.wins('E',(4.5,8.),1.2,1.1,.95)
    P=f.P; u0,u1=W-13.5,W-10.7; um=(u0+u1)/2; vo=-1.15; e=t-.95; r=t+.25          # porch: t runs from the east end, u from the west
    for u in(u0,u1-.0): 
        a=[f(u-.22,vo),f(u+.22,vo),f(u+.22,0),f(u-.22,0)]; face(a[1],a[0],g-.3,e,'brick'); face(a[0],a[3],g-.3,e,'brick'); face(a[2],a[1],g-.3,e,'brick'); solid('Kinnairds porch',2.4,a,True)
    q=.35; slope(P(u1+q,vo-.25,e-.05),P(um,vo-.25,r),P(um,.0,r),P(u1+q,.0,e-.05)); slope(P(um,vo-.25,r),P(u0-q,vo-.25,e-.05),P(u0-q,0,e-.05),P(um,0,r)); SP.quad([P(u1+q,vo-.2,e-.05),P(u0-q,vo-.2,e-.05),P(um,vo-.2,r-.02),P(um,vo-.2,r-.02)],'slate'); board(f(um+.40,vo-.2),f(um-.40,vo-.2),e+.08,e+.85,'s_k',.03); SP.quad([P(u0-q,vo-.2,e-.06),P(u1+q,vo-.2,e-.06),P(u1+q,0,e-.06),P(u0-q,0,e-.06)],'c_charcoal',ao=(.4,.4))
    fix('door',f(um,0),-f.u,1.15,g+.02,2.1,'#e9eaea')
    for x in(3.,): bar(f.P(x,3.,t-.2),f.P(x,3.,t+2.2),.05,'c_galv')
def control():
    """race control over its low front, media centre and the admin block behind"""
    f=F(-3.6,-30.9,8.6); P=f.P; g=float(np.median([base(*f(u,9.)) for u in(2,8,15)])); t=f.roof(3,1.5,15,6)+.55
    U=Block(f,1.8,0.2,17.2,7.0,t,fl=g+2.9,fh=1.25,over=.45,nofas='S'); a,b=U.S['S']; o=f.v*.46; n=4
    for i in range(n): p,q=a+(b-a)*i/n+o*.75,a+(b-a)*(i+1)/n+o*.75; SP.quad([[p[0],t-1.28,p[1]],[q[0],t-1.28,q[1]],[q[0]+f.v[0]*.16,t+.02,q[1]+f.v[1]*.16],[p[0]+f.v[0]*.16,t+.02,p[1]+f.v[1]*.16]],'racectl',u=(i/n,(i+1)/n))
    for p in(a,b): SP.box([p[0]+o[0]*.4,t-1.28,p[1]+o[1]*.4],(.06,.5,1.3),f.a,'c_charcoal')
    SP.quad([P(1.5,7.0,t-1.27),P(17.5,7.0,t-1.27),P(17.5,7.4,t-1.27),P(1.5,7.4,t-1.27)],'c_charcoal',ao=(.5,.5)); SP.quad([P(1.5,7.48,t+.02),P(17.5,7.48,t+.02),P(17.5,6.9,t+.02),P(1.5,6.9,t+.02)],'c_charcoal')
    wy=t-1.28-1.15-g-2.9; m=10
    for i in range(m): U.put('S',.55+1.45*i+.25,1.36,wy,1.10,'glaz','#0f7675')
    for i in range(m+1): p=U.at('S',.08+1.45*i)[0]+f.v*.05; SP.box([p[0],g+2.9+wy-.05,p[1]],(.13,.10,1.2),f.a,'teal')
    U.wins('W',(5.4,),1.6,wy,1.0); U.wins('E',(1.6,),1.6,wy,1.0); U.wins('N',(3.,9.),1.4,wy,.95)
    for u in(2.8,8.,14.): q=P(u,6.8,t); SP.box([q[0],t,q[2]],(.35,.2,.28),f.a,'blackp')
    bar(P(4.4,3.,t-.3),P(4.4,3.,t+3.2),.05,'c_galv')
    L_=Block(f,0,-.1,17.4,10.4,g+2.85,fl=g,fh=.26,over=.35,fas='c_charcoal',name='Race Control',foot=.3)
    L_.put('S',12.0,1.05,.06,2.1,'door','#5a2320'); board(f(11.65,10.42),f(12.35,10.42),g+1.35,g+1.6,'s_helmet',.07); L_.put('S',5.0,1.3,1.0,1.0,'wind'); L_.put('S',7.8,1.5,1.0,1.0,'wind'); L_.put('S',15.2,1.3,1.0,1.0,'wind'); L_.wins('E',(3.,7.),1.2,1.0,1.0); [bar(P(u,10.4,g+2.65),P(u,12.0,g+2.6),.09,'c_brown') for u in(.2,2.4)]; SP.quad([P(0,12.1,g+2.68),P(2.8,12.1,g+2.68),P(2.8,10.4,g+2.86),P(0,10.4,g+2.86)],'c_roof'); [bar(P(u,12.0,g-.1),P(u,12.0,g+2.64),.10,'c_brown') for u in(.2,2.5)]
    # media centre
    h=F(0.,-44.4,8.6); tm=h.roof(3,2,14,8)+.4; gm=float(np.median([base(*h(u,-1.)) for u in(1,8,16)])); M=Block(h,0,0,17.4,10.6,tm,fl=gm,fh=1.0,name='Media Centre'); M.sign('N',13.2,4.2,.62,'s_media'); M.wins('N',(16.2,14.7,13.2),1.05,1.0,1.1); M.put('N',9.6,1.0,.25,2.05,'steeldoor','#7a3b33'); M.wins('N',(6.5,4.),1.2,1.0,1.0); M.put('W',1.9,1.5,.95,1.15); M.sign('W',4.0,.75,.95,'s_noentry',y=1.0,wall=True); M.sign('W',5.2,4.2,.66,'s_way',u=(.03,.97)); 
    q=[np.array(h.P(17.4-u,v,gm+.12)) for u,v in((8.2,-.1),(8.2,-1.5),(11.2,-1.5),(12.8,-1.5))]; rail(q,1.0,'c_red'); a=h(17.4-10.4,-.8); SP.box([a[0],gm-.2,a[1]],(3.6,1.5,.34),h.a,'brick',top='c_kred')
    for u,v,z in((1.2,1.2,3.6),(3.0,1.6,3.0)): bar(h.P(u,v,tm-.3),h.P(u,v,tm+z),.06,'c_galv')
    # admin block: shallow gable, plain green, ramp with rough-cast walls at the corner
    k=F(15.2,-42.3,8.7); s=gable(k,0,0,9.8,15.8,k.roof(.5,.6,9,2.5)+.0,k.roof(1,6.5,9,9)+.12,'gclad','roofg','u',0,.3,'Admin block',.2); s.put('E',7.6,1.9,.02,2.15,'steeldoor','#1c1f22'); s.sign('E',9.6,1.6,.5,'s_medic',y=2.25,wall=True,u=(.0,1)); s.wins('E',(2.4,12.6),1.2,1.0,1.0); s.put('N',3.,1.3,1.0,1.0); s.wins('S',(3.,6.8),1.4,1.0,1.0)
    for z,c in((4.4,'redp'),(3.4,'redp'),(11.2,'c_greenp'),(12.2,'c_greenp')): p=k(10.45,15.8-z); SP.box([p[0],base(*p)-.02,p[1]],(.6,.7,1.05),k.a,c,top='blackp')
def toilets():
    # behind Kinnairds: cream rough-cast with a dark green band
    f=F(6.2,-54.2,9.4); g=float(np.median([base(*f(u,3.)) for u in(-1,9)])); t=f.roof(1,1,7,5,60)+.3; b=Block(f,0,0,7.9,6.4,max(t,g+2.9),clad='harl',fl=g,fh=.85,name='toilets'); b.sign('W',2.3,2.2,.5,'s_toilets'); b.sign('W',5.0,1.6,.45,'s_gents'); b.put('W',4.9,.95,.02,2.0,'steeldoor','#2a2e33'); b.put('W',1.2,.95,.02,2.0,'steeldoor','#2a2e33'); b.sign('S',2.4,1.6,.45,'s_ladies'); b.put('S',2.4,.95,.02,2.0,'steeldoor','#2a2e33')
    # new block at the end of the garage row, grey steel (drone pictures; the rough-cast one of the survey is gone)
    f=F(-181.4,-117.0,2.6); g=float(np.median([base(*f(u,v)) for u,v in((0,9),(11,9),(5,9.5))])); b=gable(f,0,0,11.6,8.8,g+2.75,g+3.45,'gryclad','roofg','u',4,.3,'toilets')
    for k,(p,q) in b.S.items(): e=(q-p)/np.hypot(*(q-p)); o=np.array([-e[1],e[0]]); board(p-e*.2+o*.2,q+e*.2+o*.2,g+2.55,g+3.35,'c_charcoal',.05)
    p,e,_=b.at('S',8.2); o=f.v*.27; board(p-e*1.0+o,p+e*1.0+o,g+2.65,g+3.25,'s_wc',.03); p,e,_=b.at('W',7.3); board(p-e*.8-f.u*.27,p+e*.8-f.u*.27,g+2.65,g+3.25,'s_wc',.03); b.put('S',8.6,1.0,.02,2.05,'steeldoor','#8f9498'); b.put('S',10.1,1.0,.02,2.05,'steeldoor','#8f9498'); b.put('W',7.3,1.0,.02,2.05,'steeldoor','#8f9498'); b.put('E',3.,1.0,.02,2.05,'steeldoor','#8f9498')
    for u,c in((4.6,'c_navy'),(5.6,'c_navy')): p=f(u,9.5); SP.box([p[0],base(*p)-.02,p[1]],(.6,.7,1.05),f.a,c,top='blackp')
def garages():
    """the long row between the paddocks: rough-cast piers, roller doors, dark green band; it bends near its end"""
    A=[(-171.2,-118.2),(-60.6,-107.0),(-42.6,-101.8)]; B=[(-169.9,-125.6),(-58.0,-112.9),(-40.0,-108.2)]
    for j in(0,1):
        a,b=np.array(A[j]),np.array(A[j+1]); l=np.hypot(*(b-a)); f=F(*a,np.degrees(np.arctan2(*(b-a)[::-1]))); n=max(1,int(round(l/21))); w=l/n
        for i in range(n):
            u0,u1=i*w,(i+1)*w; g=float(np.median([base(*f(u,1.)) for u in(u0+2,u1-2)])); t=g+3.15; k=Block(f,u0,-7.4,u1,0,t,clad='harl',fl=g,fh=.72,over=.22,skip=('W' if i or j else '')+('E' if i<n-1 or j==0 else ''),foot=.3); m=int(w//4.1); s=w/m
            for q in range(m): k.put('S',s*(q+.5),3.0,.02,2.32,'roller',['#c9ccd0','#e9eaea','#8f9498'][(q*3+i)%3]); k.put('N',s*(q+.5),2.8,.02,2.25,'roller',['#8f9498','#16382b'][(q+i)%2])
            if j==0 and i==0: k.sign('S',9.,13.5,.70,'s_gsg')
            if j==0 and i==2: k.sign('S',5.,4.4,.66,'s_wheels')
            if j==0 and i==3:
                q=f((u0+u1)/2,1.0); c=Block(f,(u0+u1)/2-2.6,-1.,(u0+u1)/2+2.6,1.3,t+1.3,clad='gclad',fl=g,fh=.8,name='toilets'); c.sign('S',2.6,2.6,.62,'s_toilets'); c.put('S',1.3,.95,.02,2.,'steeldoor','#2a2e33'); c.put('S',3.9,.95,.02,2.,'steeldoor','#2a2e33')
        solid('garage row',3.,[f(0,-7.4),f(l,-7.4),f(l,0),f(0,0)],True)
def sheds():
    f=F(-112.,-62.2,5.8); b=gable(f,0,0,24.8,9.7,f.roof(1,.5,23,2)+.0,f.roof(2,4.2,22,5.6)+.15,'gsheet','roofl','u',9,.3,'Scrutineering bay')          # scrutineering: green sheets laid flat, two big openings at either end
    y=2.42; b.put('W',2.3,2.7,.02,2.35,'roller','#1a1d20'); b.put('W',4.85,.95,.02,2.05,'steeldoor','#2a2e33'); b.put('W',7.3,2.7,.02,2.35,'roller','#e9eaea'); b.sign('W',4.85,1.3,.62,'s_scrut',y=y-.1,wall=True); b.put('E',2.6,2.7,.02,2.35,'roller','#e9eaea'); b.put('E',6.9,2.7,.02,2.35,'roller','#1a1d20'); b.sign('E',4.75,1.3,.62,'s_scrut',y=y,wall=True)
    P=[f(-1.6,10.6),f(12,11.0),f(25.5,11.2)]
    for a,c in zip(P[:-1],P[1:]): n=int(np.hypot(*(c-a))/2.4); [(lambda p,q:(SP.quad([[p[0],base(*p)-.1,p[1]],[q[0],base(*q)-.1,q[1]],[q[0],base(*q)+1.1,q[1]],[p[0],base(*p)+1.1,p[1]]],'timber',u=(0,.5)),SP.quad([[q[0],base(*q)-.1,q[1]],[p[0],base(*p)-.1,p[1]],[p[0],base(*p)+1.1,p[1]],[q[0],base(*q)+1.1,q[1]]],'timber',u=(0,.5))))(a+(c-a)*i/n,a+(c-a)*(i+1)/n) for i in range(n)]
    f=F(-63.1,-52.5,7.5); b=gable(f,0,0,28.5,11.8,f.roof(1,.5,27,2),f.roof(2,5,26,7)+.15,'gryclad','rooftin','u',0,.3,'workshop shed'); b.put('W',7.6,3.2,.02,2.7,'roller','#8f9498'); b.put('W',3.3,1.0,.02,2.05,'steeldoor','#8f9498'); b.wins('W',(1.5,),.9,1.1,.8); b.put('E',5.9,3.4,.02,2.7,'roller','#c9ccd0'); b.put('N',8.,1.,.02,2.05,'steeldoor','#8f9498')
    # long green shed up by the bend of the row, two cream stores beside it
    f=F(-30.1,-100.6,21.4); b=gable(f,0,0,34.8,10.3,f.roof(1,.5,33,2),f.roof(2,4.4,32,6)+.15,'gclad','roofl','u',0,.3,'Rally school shed'); [b.put('S',u,3.2,.02,2.6,'roller',c) for u,c in((4.,'#16382b'),(12.5,'#16382b'),(21.,'#e9eaea'),(29.5,'#16382b'))]; b.put('S',16.8,1.,.02,2.05,'steeldoor','#2a2e33'); b.wins('S',(25.2,),1.6,1.,1.); b.put('E',5.,3.4,.02,2.7,'roller','#e9eaea'); b.wins('N',(6.,14.,22.),1.4,1.2,.9); b.put('W',5.,1.,.02,2.05,'steeldoor','#16382b')
    f=F(-38.4,-99.0,18.); b=gable(f,0,0,5.9,6.2,f.roof(.4,.4,5.4,1.4),f.roof(.5,2.6,5.4,3.6)+.1,'cream','roofg','u',0,.3,'store',.15); b.put('S',1.55,2.3,.02,2.,'roller','#b9ae93'); b.put('S',4.3,2.3,.02,2.,'roller','#b9ae93')
def kart():
    """karting centre: long low green block, canopy along the kart side, chequered board at the end, the name in red on the band"""
    f=F(46.6,-89.8,12.6); t=f.roof(1.5,2,5.4,20)+.3; b=Block(f,0,0,6.85,22.2,t,fh=1.0,name='Karting Centre'); g=b.fl; P=f.P
    b.sign('N',3.4,3.6,.92,'s_kart'); board(f(6.2,0),f(.6,0),g+.25,min(g+2.15,t-1.02),'s_checker',.05); b.sign('E',3.2,4.6,.78,'s_kartred'); b.sign('W',19.0,4.6,.78,'s_kartred'); b.sign('S',3.4,3.4,.88,'s_kart'); b.sign('E',6.,3.4,.9,'s_kartred',y=1.05,wall=True)
    b.put('E',9.6,1.7,.02,2.05,'door','#e9eaea'); b.wins('E',(12.6,15.4,18.2,20.8),1.7,.9,1.15); b.wins('W',(2.,4.6,7.2,13.,15.6),1.7,.9,1.15); b.put('W',10.2,1.1,.02,2.05,'door','#e9eaea'); b.wins('S',(1.8,),1.3,.95,1.05); b.put('S',4.8,1.0,.02,2.05,'steeldoor','#16382b')
    e=t-1.0; slope(P(9.2,22.,e-.45),P(9.2,3.5,e-.45),P(6.8,3.5,e-.02),P(6.8,22.,e-.02)); SP.quad([P(6.8,22.,e-.08),P(6.8,3.5,e-.08),P(9.2,3.5,e-.51),P(9.2,22.,e-.51)],'c_charcoal',ao=(.45,.45)); bar(P(9.2,3.5,e-.5),P(9.2,22.,e-.5),.10,'c_charcoal'); [bar(P(9.1,v,g-.2),P(9.1,v,e-.5),.10,'c_brown') for v in np.linspace(3.7,21.8,7)]
def medical():
    """medical centre: green, ribbed band, six pale lights across the roof, doors and white windows along the side by the yard"""
    f=F(56.9,-42.5,4.7); W=12.05; D=20.8; t=f.roof(1,2,11,19)+.35; b=Block(f,0,0,W,D,t,fh=.95,name='Medical Centre'); b.put('W',1.3,1.05,.12,2.1,'door','#e9eaea'); b.sign('W',1.7,1.3,.28,'s_recep'); b.wins('W',(3.0,4.6,6.2),1.15,1.05,1.0); b.wins('W',(7.6,),.7,1.25,.7); b.put('W',9.3,1.6,.12,2.1,'door','#e9eaea'); b.wins('W',(11.6,13.4,15.2,17.),1.15,1.05,1.0); b.sign('W',13.8,3.2,.62,'s_medic'); b.wins('N',(3.4,7.6),1.1,1.05,1.0); b.wins('E',(3.,6.,9.,12.,15.,18.),1.15,1.05,1.0); b.wins('S',(2.6,5.2,9.2),1.15,1.05,1.0)
    for i in range(6): v=1.8+i*3.45; q=f.P(W/2,v,t-.26); SP.box(q,(W-1.2,.55,.30),f.a,'c_silver',top='cream')
    q=[np.array(f.P(-1.5,v,b.fl)) for v in(-.6,1.9,7.4)]; rail(q,1.05,'c_galv'); rail([np.array(f.P(1.9,-1.7,b.fl)),np.array(f.P(-1.5,-1.7,b.fl))],1.05,'c_galv'); a=f(-.7,1.3); SP.box([a[0],b.fl-.25,a[1]],(1.4,3.4,.34),f.a,'concrete')
def tower():
    """commentary tower: stair and lower room in the southern half, the northern half stands on posts; glazed all round above, boards flaring out over it, rail and masts on the roof"""
    f=F(-56.35,91.8,-7.6); W=4.7; D=7.7; P=f.P; g=min(base(*f(u,v)) for u in(0,W) for v in(0,D)); gm=float(np.median([base(*f(u,v)) for u in(0,W) for v in(0,D)])); t=f.roof(1.2,2,3.6,6)-.15; h=t-gm; mid=3.6; fy=gm+h*.42; wy=fy+1.55
    B=Block(f,.0,mid,W,D,wy+.2,fh=.01,over=.01,fl=gm,nofas='NESW',drop=.0); 
    for a,b in(((0,0),(0,mid)),((W,mid),(W,0)),((W,0),(0,0))): face(f(*a),f(*b),fy,wy,'gclad',1)
    SP.quad([P(0,0,fy),P(W,0,fy),P(W,mid,fy),P(0,mid,fy)],'c_charcoal',ao=(.45,.45)); [bar(P(u,v,g-.3),P(u,v,fy),.13,'c_navy') for u,v in((.08,.08),(W-.08,.08),(.08,mid-.1),(W-.08,mid-.1))]
    U=Block(f,0,0,W,D,t-.55,fh=.01,over=.01,fl=wy,nofas='NESW',lo=wy,drop=.0); 
    # the glazed band: white frames edge to edge
    for k,n in(('N',2),('S',2),('E',4),('W',4)):
        l=W if k in 'NS' else D; [U.put(k,l*(i+.5)/n,l/n-.10,.06,1.02,'winw') for i in range(n)]
    face(f(0,D),f(W,D),wy,t-.55,'gclad',1); R=[(0,0),(W,0),(W,D),(0,D)]; y0,y1=t-1.0+.42,t+.45
    out=lambda q,w:(q[0]+w*(1 if q[0]>0 else -1),q[1]+w*(1 if q[1]>0 else -1)); pr=[(y0,.42)]
    for i in range(6): z=y0+(y1-y0)*i/6; s=(y1-y0)/6; pr+=[(z+.02,.50+.02*i),(z+s*.88,.50+.02*i+.01),(z+s,.44+.02*i)]
    for a,b in((R[3],R[2]),(R[1],R[0]),(R[2],R[1]),(R[0],R[3])):
        for (ya,wa),(yb,wb) in zip(pr[:-1],pr[1:]): SP.quad([P(*out(a,wa),ya),P(*out(b,wa),ya),P(*out(b,wb),yb),P(*out(a,wb),yb)],'olive2',ao=(.8 if wb>wa+.03 else 1,1))
        p,q=f(*out(a,.56)),f(*out(b,.56)); e=(q-p)/np.hypot(*(q-p)); l=np.hypot(*(q-p)); w=min(l*.88,5.6); m=(p+q)/2; board(m-e*w/2,m+e*w/2,y0+.10,y1-.08,'s_garry',.10); SP.quad([P(*a,y0),P(*b,y0),P(*out(b,.45),y0),P(*out(a,.45),y0)],'c_charcoal',ao=(.5,.5))
    slope(P(-.4,D+.4,y1-.12),P(W+.4,D+.4,y1-.12),P(W+.4,-.4,y1-.12),P(-.4,-.4,y1-.12),'c_roof'); q=[np.array(P(u,v,y1-.1)) for u,v in((-.3,-.3),(W+.3,-.3),(W+.3,D+.3),(-.3,D+.3),(-.3,-.3))]; rail(q,.95,'c_navy',1.2)
    for u,v,z,w in((.2,.2,2.6,.05),(W-.2,.3,4.6,.05),(W/2,D-.3,5.6,.06),(.3,D-.4,2.2,.05),(W-.3,D-.2,3.4,.05)): bar(P(u,v,y1-.1),P(u,v,y1+z),w,'c_galv')
    B.put('S',1.2,.95,.02,2.0,'steeldoor','#3a2a22'); B.put('N',2.4,.9,.02,2.0,'steeldoor','#16382b'); solid('Commentary Tower',7.,[f(0,mid),f(W,mid),f(W,D),f(0,D)],True); [solid('tower post',5.,[f(u-.1,v-.1),f(u+.1,v-.1),f(u+.1,v+.1),f(u-.1,v+.1)],True) for u,v in((.08,.08),(W-.08,.08))]
def small(b,kind):
    """the little ones: a block on its own outline"""
    r=np.array(b['g'].minimum_rotated_rectangle.exterior.coords)[:4]; l=[np.hypot(*(r[(i+1)%4]-r[i])) for i in range(4)]; i=int(np.argmax(l)); e=r[(i+1)%4]-r[i]; e=e if e[0]>0 else -e; d=np.degrees(np.arctan2(e[1],e[0])); f=F(0,0,d); q=np.array([[p@f.u,p@f.v] for p in r]); u0,v0=q.min(0); u1,v1=q.max(0); W,D=u1-u0,v1-v0; f=F(*f(u0,v0),d)
    gs=[base(*f(u,v)) for u in(0,W) for v in(0,D)]; g=float(np.median(gs)); t=max(g+2.75,b.get('top',g+2.9)+.2); K=dict(name=b['name'] or kind,fl=g)
    if kind=='time': k=Block(f,0,0,W,D,t,fh=.85,over=.35,**K); k.sign('N',W/2,1.3,.5,'s_time'); k.put('N',W/2,.95,.02,2.05,'steeldoor','#16382b'); k.wins('N',(W-1.2,),1.2,1.0,1.0,'wind'); k.wins('S',(1.4,3.5,5.7),1.9,.95,1.15,'wind'); k.wins('E',(D/2,),1.8,.95,1.1,'wind'); k.wins('W',(D/2,),1.8,.95,1.1,'wind'); [bar(f.P(u,1.,t-.2),f.P(u,1.,t+1.3),.05,'c_galv') for u in(1.,W-1.)]
    elif kind=='entry': k=Block(f,0,0,W,D,t,fh=.95,**K); k.wins('S',(2.,5.,8.5),1.4,.95,1.05); k.put('E' if W<D else 'S',min(W,D)/2 if W<D else 6.6,1.,.02,2.05,'door','#5a2320'); k.wins('N',(2.5,6.),1.3,1.,1.); k.wins('W',(D/2,),1.6,.95,1.05); k.wins('E',(1.4,),1.2,.95,1.05)
    elif kind=='cabin': k=Block(f,0,0,W,D,t,clad='white',fh=.55,over=.06,**K); k.wins('N',(1.6,W-1.6),1.3,.95,1.05); k.put('S',W/2,.95,.05,2.05,'door','#e9eaea'); k.wins('S',(1.6,W-1.6),1.3,.95,1.05)
    elif kind=='box': k=Block(f,0,0,W,D,g+2.62,clad='gwall',fh=.12,over=.03,fas='greenp2',drop=.06,**K); k.put('S',W*.25,.95,.05,2.05,'steeldoor','#16382b'); k.put('S',W*.72,2.0,.05,2.1,'steeldoor','#1c1f22')
    elif kind=='bridge': k=Block(f,0,0,W,D,g+2.8,clad='white',fh=.35,over=.05,fas='c_white',**K); k.sign('N',W*.30,2.0,.32,'s_toilets'); k.sign('N',W*.75,1.4,.32,'s_ladies'); k.put('N',W*.30,.95,.1,2.,'steeldoor','#8f9498'); k.put('N',W*.75,.95,.1,2.,'steeldoor','#8f9498'); [k.put('S',u,.5,1.75,.5,'winw') for u in np.linspace(1.5,W-1.5,5)]
def paddock():
    cafe(); yard(); office(); kinnairds(); control(); toilets(); garages(); sheds(); kart(); medical(); tower()
DONE={'Race Control','Media Centre','Medical Centre','Kinnairds Restaurant','Circuit Office','Champions’ Clubhouse','Scrutineering','Commentary Tower'}
def own(b):
    """what this file does with an outline of the map: True when it has been built here"""
    n=b['name'] or ''; c=b['g'].centroid; at=lambda x,z:abs(c.x-x)<3 and abs(c.y-z)<3
    if n in DONE: return True
    if at(7,-82): return True          # containers in the survey of 2020, gone from the pictures of 2022 and 2024
    if n=='Timekeepers': small(b,'time'); return True
    if any(at(*p) for p in((47,-78),(10,-50),(19,-34),(-100,-56),(-108,-115),(-175,-112),(-37,-95),(-16,-89))): return True
    for k,ps in(('entry',((-193,-140),)),('cabin',((32,-54),)),('box',((89,-89),(86,-99),(64,-100),(54,-101))),('bridge',((103,-8),(96,51)))):
        if any(at(*p) for p in ps): small(b,k); return True
    return False

def bank(clear):
    """rows of plank benches on the grass bank beside the main straight, and the guard rail along the edge of the paddock (drone picture of 2024). clear(x,z): neither a building nor hard ground"""
    L=np.array([(-202,-37),(-193,-36),(-185,-35),(-172,-35),(-160,-34),(-143,-34),(-134,-33),(-126,-32),(-118,-30),(-110,-28.4)],float); r=np.random.default_rng(9); n=0; l=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]
    for k in range(5):
        for t in np.arange(1.5+.4*k,l[-1]-1,3.35):
            p=np.array([np.interp(t,l,L[:,i]) for i in(0,1)]); q=np.array([np.interp(t+1,l,L[:,i]) for i in(0,1)]); e=(q-p)/np.hypot(*(q-p)); o=np.array([e[1],-e[0]]); p=p+o*(2.0+1.75*k); a,b=p-e*1.2,p+e*1.2
            if r.random()<.03 or not all(clear(*c) for c in(a,b,p+o*.4,p-o*.4)): continue
            ya,yb=base(*a),base(*b); y=max(ya,yb)+.36; w=np.arctan2(e[1],e[0])+r.normal(0,.012); SP.box([p[0],y,p[1]],(2.4,.27,.085),w,'oldwood',skip=('top',)); d_=o*.135; SP.quad([[a[0]-d_[0],y+.085,a[1]-d_[1]],[b[0]-d_[0],y+.085,b[1]-d_[1]],[b[0]+d_[0],y+.085,b[1]+d_[1]],[a[0]+d_[0],y+.085,a[1]+d_[1]]],'oldwood')
            for s_ in(-.85,.85): c=p+e*s_; g=base(*c)-.15; SP.box([c[0],g,c[1]],(.16,.24,y-g),w,'oldwood',skip=('top',))
            solid('bench',.45,[a,b],False); n+=1
    R=[np.array(v,float) for v in((-163.2,-58.4),(-170,-59.0),(-178,-59.9),(-186,-61.0))]
    for a,b in zip(R[:-1],R[1:]):
        d=b-a; m=np.hypot(*d); e=d/m; o=np.array([-e[1],e[0]])
        for j in range(int(m//2)+1): c=a+e*min(m,j*2.); g=base(*c); SP.box([c[0],g-.2,c[1]],(.10,.14,.92),np.arctan2(e[1],e[0]),'c_galv')
        A,B=a+o*.10,b+o*.10; ya,yb=base(*a)+.42,base(*b)+.42; pr=((0,.0),(.09,.045),(.155,.0),(.22,.045),(.31,.0)); Q=lambda P,y,h,z:[P[0]+o[0]*z,y+h,P[1]+o[1]*z]
        for (h0,z0),(h1,z1) in zip(pr[:-1],pr[1:]): SP.quad([Q(A,ya,h0,z0),Q(B,yb,h0,z0),Q(B,yb,h1,z1),Q(A,ya,h1,z1)],'c_galv'); SP.quad([Q(B,yb,h0,z0),Q(A,ya,h0,z0),Q(A,ya,h1,z1),Q(B,yb,h1,z1)],'c_galv',ao=(.7,.7))
    solid('guard rail',.75,R,False); print('benches on the bank',n)
