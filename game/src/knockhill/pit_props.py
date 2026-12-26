"""What stands in and round the pit lane: garages with their insides, pit wall, signs, light, fences; and the vehicles of the paddock.  Run inside props.py (setup(globals()), then the functions).
Leaves $KH/pit_solid.json (outlines for collisions, read by pit_json.py) and $KH/pit_lamps.npy (lamps, read by gi.py)."""
import json,numpy as np,pit
from pit import G2,GL,GW,NBAY,POST,OPEN,PLAYER,GE,GO,bay,P2,L,KH
SOLID=[]; LAMPS=[]
def setup(g): globals().update({k:g[k] for k in('SP','UVA','bar','base','at','road_y','col','hw','sign','frenet','T','ds','n','yawt') if k in g})
def solid(name,h,p,close=False): p=[[float(a),float(b)] for a,b in p]; SOLID.append(dict(name=name,h=float(h),p=[[round(a,3),round(b,3)] for a,b in (p+p[:1] if close else p)]))
def foot(name,h,x,z,yaw,l,w): a=np.array([np.cos(yaw),np.sin(yaw)])*l/2; b=np.array([-np.sin(yaw),np.cos(yaw)])*w/2; c=np.array([x,z]); solid(name,h,[c-a-b,c+a-b,c+a+b,c-a+b],True)
def raw(P,uv,cell,ao=1.):
    """four corners with their own places in the cell"""
    P=np.asarray(P,float); x0,y0,x1,y1=UVA[cell]; e=.6; H_=UVA['_h'][3]; uv=np.asarray(uv,float); n_=np.cross(P[1]-P[0],P[2]-P[0]); n_=n_/(np.linalg.norm(n_)+1e-9)
    SP.P.append(P); SP.U.append([[(x0+e+(x1-x0-2*e)*u)/1024,(y1-e-(y1-y0-2*e)*v)/H_] for u,v in uv]); SP.N.append(np.broadcast_to(n_,(4,3))); SP.AO.append([ao]*4); SP.Q+=1
def sheet(p,q,y0,y1,cell,cw=0,step=1.3,vs=2,v=(0,1),u0=0.):
    """upright wall from p to q (x,z), p on the viewer's left; y0, y1 a height or one for each end; the cell repeats every cw metres and the wall is cut small so that stored light can change along it"""
    p,q=np.asarray(p,float),np.asarray(q,float); l=np.hypot(*(q-p)); y0=np.broadcast_to(np.asarray(y0,float),2); y1=np.broadcast_to(np.asarray(y1,float),2); cw=cw or l; t=np.unique(np.round(np.r_[np.linspace(0,l,max(1,int(np.ceil(l/step)))+1),(np.arange(np.ceil(u0/cw+1e-6),(u0+l)/cw)*cw-u0)],4)); t=t[(t>=0)&(t<=l+1e-6)]
    for a,b in zip(t[:-1],t[1:]):
        if b-a<1e-3: continue
        k=np.floor((u0+(a+b)/2)/cw); ua,ub=(u0+a)/cw-k,(u0+b)/cw-k; A,B=p+(q-p)*a/l,p+(q-p)*b/l; ya,yb=y0[0]+(y0[1]-y0[0])*a/l,y0[0]+(y0[1]-y0[0])*b/l; Ya,Yb=y1[0]+(y1[1]-y1[0])*a/l,y1[0]+(y1[1]-y1[0])*b/l
        for j in range(vs): f,g=j/vs,(j+1)/vs; raw([[A[0],ya+(Ya-ya)*f,A[1]],[B[0],yb+(Yb-yb)*f,B[1]],[B[0],yb+(Yb-yb)*g,B[1]],[A[0],ya+(Ya-ya)*g,A[1]]],[(ua,v[0]+(v[1]-v[0])*f),(ub,v[0]+(v[1]-v[0])*f),(ub,v[0]+(v[1]-v[0])*g),(ua,v[0]+(v[1]-v[0])*g)],cell)
def flat(c4,cell,nu=1,nv=1,ru=1,rv=1):
    """any four-cornered face (bottom left, bottom right, top right, top left as seen), cut into nu x nv, the cell ru x rv times over it"""
    c=np.asarray(c4,float); f=lambda s,t:(c[0]*(1-s)+c[1]*s)*(1-t)+(c[3]*(1-s)+c[2]*s)*t; nu=max(nu,ru); nv=max(nv,rv); nu=int(np.ceil(nu/ru)*ru); nv=int(np.ceil(nv/rv)*rv)
    for i in range(nu):
        for j in range(nv):
            s0,s1,t0,t1=i/nu,(i+1)/nu,j/nv,(j+1)/nv; k,m=int(i*ru/nu+1e-6),int(j*rv/nv+1e-6); raw([f(s0,t0),f(s1,t0),f(s1,t1),f(s0,t1)],[(s0*ru-k,t0*rv-m),(s1*ru-k,t0*rv-m),(s1*ru-k,t1*rv-m),(s0*ru-k,t1*rv-m)],cell)
def cyl(c,ax,r,h,side,cap=None,m=14,both=True,r2=None,ur=(0,1)):
    c=np.asarray(c,float); ax=np.asarray(ax,float); ax/=np.linalg.norm(ax); r2=r if r2 is None else r2; a=np.cross(ax,[0,1.,0]) if abs(ax[1])<.9 else np.array([1.,0,0]); a/=np.linalg.norm(a); b=np.cross(ax,a); an=np.arange(m+1)*2*np.pi/m; R=lambda q,rr,o:c+ax*o+(a*np.cos(q)+b*np.sin(q))*rr
    for i in range(m): raw([R(an[i],r,0),R(an[i+1],r,0),R(an[i+1],r2,h),R(an[i],r2,h)],[(ur[0]+(ur[1]-ur[0])*i/m,0),(ur[0]+(ur[1]-ur[0])*(i+1)/m,0),(ur[0]+(ur[1]-ur[0])*(i+1)/m,1),(ur[0]+(ur[1]-ur[0])*i/m,1)],side); N_=np.array([R(an[t],1.,0)-c for t in(i,i+1,i+1,i)]); SP.N[-1]=N_/np.linalg.norm(N_,axis=1,keepdims=True)*(1 if (SP.N[-1][0]@N_[0])>=0 else -1)
    if cap:
        uv=lambda q,s:(.5+.49*np.cos(q)*s,.5+.49*np.sin(q))
        for o,rr,s in((h,r2,1),(0,r,-1))[:2 if both else 1]:
            for i in range(1,m-1): t=[0,i,i+1] if s>0 else [0,i+1,i]; P=[R(an[j],rr,o) for j in t]; U=[uv(an[j],s) for j in t]; raw(P+P[2:],U+U[2:],cap)
def wheel_(c,ax,r,w,m=24):
    """a tyre on its wheel, lying round the axis ax from c on: crowned tread, round shoulders, bulged sidewall; shaded smooth"""
    c=np.asarray(c,float); ax=np.asarray(ax,float); ax/=np.linalg.norm(ax); a=np.cross(ax,[0,1.,0]) if abs(ax[1])<.9 else np.array([1.,0,0]); a/=np.linalg.norm(a); b=np.cross(ax,a); an=np.arange(m+1)*2*np.pi/m; D=a*np.cos(an)[:,None]+b*np.sin(an)[:,None]
    O=np.array([.02,.10,.5,.90,.98])*w; Q=np.array([.945,.993,1.,.993,.945])*r; S=np.array([-.80,-.32,0,.32,.80]); C=np.sqrt(1-S*S); u=np.arange(m+1)/m*3%1.0001
    for k in range(4):
        for i in range(m): u0=(i*3/m)%1; pq=((k,i,u0,k/4),(k,i+1,min(1,u0+3/m),k/4),(k+1,i+1,min(1,u0+3/m),(k+1)/4),(k+1,i,u0,(k+1)/4)); raw([c+ax*O[j]+D[q]*Q[j] for j,q,_,_ in pq],[(x,y) for _,_,x,y in pq],'tread'); SP.N[-1]=np.array([D[q]*C[j]+ax*S[j] for j,q,_,_ in pq])
    for s_,o0 in((1,O[-1]),(-1,O[0])):                                         # sidewall out to its bulge, then in to the rim, which sits a little deeper
        R_=np.array([.945,.80,.70])*r; z=np.array([o0,o0+s_*.010,o0-s_*.012]); nz=np.array([.85,1.,.8]); nr=np.array([.52,-.05,-.6])
        for k in range(2):
            for i in range(m): pq=[(k,i),(k,i+1),(k+1,i+1),(k+1,i)]; pq=pq if s_<0 else pq[::-1]; uv=[(.5+.5*R_[j]/r*np.cos(an[q])*s_,.5+.5*R_[j]/r*np.sin(an[q])) for j,q in pq]; raw([c+ax*z[j]+D[q]*R_[j] for j,q in pq],uv,'tyreside'); N_=np.array([D[q]*nr[j]+ax*s_*nz[j] for j,q in pq]); SP.N[-1]=N_/np.linalg.norm(N_,axis=1,keepdims=True)
        for i in range(0,m,2): t=[i,i+1,i+2] if s_>0 else [i+2,i+1,i]; P=[c+ax*z[2]]+[c+ax*z[2]+D[q%m]*R_[2] for q in t]; raw(P,[(.5,.5)]+[(.5+.35*np.cos(an[q%m])*s_,.5+.35*np.sin(an[q%m])) for q in t],'tyreside'); SP.N[-1]=np.broadcast_to(ax*s_,(4,3))
def g3(a,v,y): p=G2(np.array([a]),np.array([v]))[0]; return np.array([p[0],y,p[1]])
def gp(a,v): return G2(np.array([a]),np.array([v]))[0]
def fl(a,v): return float(pit.surf(*gp(a,v)))
def roofy(v): return pit.ROOF_F+(pit.ROOF_B-pit.ROOF_F)*(v/GW)
def gbox(a,v,w,d,y,h,cell,top=None,front=None,skip=()):
    """box in the garage: a, v its middle, w along the front, d deep, its front turned to the door"""
    yaw=np.arctan2(GE[1],GE[0]); c=g3(a,v,y); SP.box(c,(w,d,h),yaw,[front or cell,cell,cell,cell],top=top or cell,skip=skip)
def gbar(p,q,w,cell): bar(g3(*p),g3(*q),w,cell)
FB=2.60                                                                       # lower edge of the fascia
YAWG=float(np.arctan2(GE[1],GE[0]))
# ------------------------------------------------------------------ the building
def garages():
    fas=['fas_logo','fas_bc','fas_sw']*2; low=[.30,.12,.06,.42,.18,0]
    for i in range(NBAY):                                                      # fascia boards, their returns
        a0,a1=bay(i); a0=0 if i==0 else a0; a1=GL if i==NBAY-1 else a1; sheet(gp(a0,-.10),gp(a1,-.10),FB,pit.ROOF_F+.03,fas[i],0,1.2,3)
    flat([g3(0,GW*0+.14,FB),g3(GL,.14,FB),g3(GL,-.10,FB),g3(0,-.10,FB)],'c_charcoal',24,1); sheet(gp(GL,.14),gp(0,.14),FB,roofy(.14)+.02,'soffit',9.2,1.6,2)
    for a,s in((0,1),(GL,-1)): q=[gp(a,.14),gp(a,-.10)]; sheet(*(q if s>0 else q[::-1]),FB,pit.ROOF_F+.03,'c_charcoal',0,1,2)
    # roof: sheet, roof lights, edges, pole
    f=.16; flat([g3(-.12,-.14,roofy(-.14)+.06),g3(GL+.12,-.14,roofy(-.14)+.06),g3(GL+.12,GW+.15,roofy(GW+.15)+.06),g3(-.12,GW+.15,roofy(GW+.15)+.06)],'rooftin',24,3,8,1)
    for j in range(12): m=pit.END+pit.BAYW/4*(1+2*j); flat([g3(m-.5,2.2,roofy(2.2)+.085),g3(m+.5,2.2,roofy(2.2)+.085),g3(m+.5,6.9,roofy(6.9)+.085),g3(m-.5,6.9,roofy(6.9)+.085)],'greyp',1,2)
    for p,q in(((-.13,-.15),(GL+.13,-.15)),((GL+.13,-.15),(GL+.13,GW+.16)),((GL+.13,GW+.16),(-.13,GW+.16)),((-.13,GW+.16),(-.13,-.15))): sheet(gp(*p),gp(*q),(roofy(p[1])-.12,roofy(q[1])-.12),(roofy(p[1])+.09,roofy(q[1])+.09),'c_charcoal',0,5,1)
    gbar((0,GW+.22,roofy(GW)-.08),(GL,GW+.22,roofy(GW)-.08),.13,'greyp')
    for a in(.6,19.2,38.4,GL-.6): gbar((a,GW+.10,-.6),(a,GW+.10,roofy(GW)-.1),.08,'greyp')
    gbar((38.6,.5,roofy(.5)),(38.6,.5,roofy(.5)+3.4),.06,'c_galv'); gbar((38.6,.5,roofy(.5)+3.4),(38.6,.5,roofy(.5)+4.7),.025,'c_white')
    # outside: back and ends
    sheet(gp(GL,GW),gp(0,GW),-.8,roofy(GW)+.02,'galvrib',4.8,2.4,3)
    for a,s in((0,1),(GL,-1)): q=[(a,GW),(a,0)]; q=q if s>0 else q[::-1]; sheet(gp(*q[0]),gp(*q[1]),-.9,(roofy(q[0][1])+.02,roofy(q[1][1])+.02),'galvrib',4.8,1.5,3)
    # columns with their feet, door guides, numbers
    for i in range(NBAY+1):
        a=pit.END+pit.BAYW*i; a=min(max(a,.15),GL-.15); y=fl(a,.1); gbox(a,.15,.12,.28,y-.2,FB-y+.25,'c_galv',skip=('top',)); [gbox(a+s*.09,.15,.05,.24,y-.2,FB-y+.25,'c_galv',skip=('top',)) for s in(-1,1)]; gbox(a,.15,.30,.34,y-.05,.12,'c_galv')
        if i<NBAY: p=g3(a+.02,-.005,y+1.92); q=g3(a+.02+.24,-.005,y+1.92); up=np.array([0,.24,0]); o=np.append(-GO*.0,0); sh=np.array([-.13*GE[0],0,-.13*GE[1]]); raw([p+sh,q+sh,q+up+sh,p+up+sh],[(0,0),(1,0),(1,1),(0,1)],f'num{i+1}'); raw([q+sh,p+sh,p+up+sh,q+up+sh],[(0,0),(1,0),(1,1),(0,1)],'c_black')
    for i in range(NBAY):
        a0,a1=bay(i); a0+=POST/2; a1-=POST/2; ya,yb=fl(a0,.1),fl(a1,.1); b=(ya+.015,yb+.015) if not OPEN[i] else (FB-low[i],FB-low[i]); sheet(gp(a0,.10),gp(a1,.10),b,FB+.05,'shutter',4.62,1.2,3 if not OPEN[i] else 1,v=(0,1) if not OPEN[i] else (0,(low[i]+.05)/2.3)); sheet(gp(a1,.13),gp(a0,.13),b,FB+.05,'shutter',4.62,1.2,3 if not OPEN[i] else 1,v=(0,1) if not OPEN[i] else (0,(low[i]+.05)/2.3))
        gbar((a0,.115,b[0]+.02),(a1,.115,b[1]+.02),.055,'blackp'); inside(i)
        cyl(g3(a0,.42,FB+.24),np.r_[GE[0],0,GE[1]],.19,a1-a0,'shutter',None,10,ur=(0,.5))                     # the roll over the door
def inside(i):
    a0=pit.END+pit.BAYW*i+(.07 if i else 0); a1=pit.END+pit.BAYW*(i+1)-(.07 if i<NBAY-1 else 0); V=GW-.26; ym=fl((a0+a1)/2,4.); yl,yr=fl(a0,V),fl(a1,V); H0=ym+2.44; mine=i==PLAYER
    lo='steelin' if mine else 'osb'
    # back: boards to 2.44 m, sheet above; the sides likewise
    sheet(gp(a0,V),gp(a1,V),(yl-.06,yr-.06),H0,'osb',4.88,1.0,3); sheet(gp(a0,V),gp(a1,V),H0,roofy(V)-.05,'ribin',4.6,1.0,1)
    for s,a in((0,a0),(1,a1)):
        e=[(a,.30),(a,V)]; e=e if s==0 else e[::-1]; F=[fl(*q)-.06 for q in e]; sheet(gp(*e[0]),gp(*e[1]),F,H0,'osb' if (i+s)%2 else 'ribin',4.88 if (i+s)%2 else 4.6,1.0,3); sheet(gp(*e[0]),gp(*e[1]),H0,(roofy(e[0][1])-.05,roofy(e[1][1])-.05),'ribin',4.6,1.0,1)
        gbar((a,.3,H0),(a,V,H0),.05,'c_galv'); k=1 if s==0 else -1
        for v in(3.1,5.9): gbox(a+k*.05,v,.10,.12,fl(a,v)-.1,roofy(v)-fl(a,v)-.02,'c_galv',skip=('top',))                   # posts
        if mine: gbar((a+k*.012,.32,F[0]+.12),(a+k*.012,V,F[1]+.12),.10,'bluep')
    gbar((a0,V,H0),(a1,V,H0),.05,'c_galv')
    # ceiling: sheet, purlins, rafter, roof lights
    flat([g3(a0,V,roofy(V)-.06),g3(a1,V,roofy(V)-.06),g3(a1,.12,roofy(.12)-.06),g3(a0,.12,roofy(.12)-.06)],'soffit',8,7,2,1)
    for v in(1.4,3.1,4.6,6.1,7.6): gbar((a0,v,roofy(v)-.15),(a1,v,roofy(v)-.15),.10,'c_galv')
    for a in(a0+.09,a1-.09): gbar((a,.3,roofy(.3)-.27),(a,V,roofy(V)-.27),.14,'c_galv')
    for j in(0,1):
        m=pit.END+pit.BAYW*(i+(1+2*j)/4); flat([g3(m-.5,6.9,roofy(6.9)-.075),g3(m+.5,6.9,roofy(6.9)-.075),g3(m+.5,2.2,roofy(2.2)-.075),g3(m-.5,2.2,roofy(2.2)-.075)],'skyin',1,3); [LAMPS.append([*g3(m,v,roofy(v)-.35),.5,.5,.53,0]) for v in(3.4,5.7)]
    # lamps: twin tubes on chains, along the bay
    A=[a0+1.55,(a0+a1)/2,a1-1.55] if mine else [a0+2.2,a1-2.2]
    for a in A:
        for v in(2.3,5.5):
            y=ym+3.02; gbox(a,v,.13,1.55,y,.07,'c_white',top='c_white'); raw([g3(a-.055,v-.74,y-.004),g3(a+.055,v-.74,y-.004),g3(a+.055,v+.74,y-.004),g3(a-.055,v+.74,y-.004)][::-1],[(0,0),(1,0),(1,1),(0,1)],'tube'); [gbar((a,v+d,y+.07),(a,v+d,roofy(v+d)-.1),.012,'c_galv') for d in(-.6,.6)]; LAMPS.append([*g3(a,v,y-.06),3.3,3.38,3.33,1])
    # back door with its sign, sockets on a conduit
    ad=a1-1.15; y=fl(ad,V); v=V-.03; q=lambda x0,x1,y0,y1,c,o=0.,vv=None:raw([g3(x0,(vv or v)-o,y0),g3(x1,(vv or v)-o,y0),g3(x1,(vv or v)-o,y1),g3(x0,(vv or v)-o,y1)],[(0,0),(1,0),(1,1),(0,1)],c)
    q(ad-.52,ad+.52,y,y+2.12,'c_galv'); q(ad-.45,ad+.45,y+.01,y+2.05,'greenp2',.012); gbox(ad+.34,v-.05,.12,.05,y+1.0,.04,'chrome'); q(ad-.32,ad+.32,y+2.2,y+2.36,'exitgreen',.012); gbox(ad,GW+.03,1.0,.06,y,2.1,'greenp2')
    for s_ in(-1,1): SX=ad-1.02 if s_<0 else None
    q(ad-1.12,ad-.86,y+1.15,y+1.41,'socket',.03); q(ad-1.12,ad-.86,y+1.55,y+1.85,'breaker',.03); gbar((ad-.99,v-.02,y+1.85),(ad-.99,v-.02,roofy(V)-.1),.03,'greyp'); q(ad-1.62,ad-1.36,y+1.6,y+1.86,'extsign',.02); q(ad-1.62,ad-1.36,y+1.3,y+1.56,'nosmoke',.02)
    cyl(g3(ad-1.49,V-.15,y+.55),(0,1,0),.075,.46,'redp','c_black',12); cyl(g3(ad-1.49,V-.15,y+1.01),(0,1,0),.03,.09,'c_black','c_black',8)
    for a,h_ in((a0,1),(a1,-1)): p=g3(a+h_*.02,4.5,fl(a,4.5)+1.15); e=np.r_[GO[0],0,GO[1]]*.13*(1 if h_>0 else -1); raw([p-e,p+e,p+e+[0,.26,0],p-e+[0,.26,0]],[(0,0),(1,0),(1,1),(0,1)],'socket'); gbar((a+h_*.02,4.5,fl(a,4.5)+1.41),(a+h_*.02,4.5,H0),.03,'greyp')
    furnish(i,a0,a1,V)
def tyre(a,v,y,up=True,r=.33,w=.26,yawd=0):
    ax=np.array([0,1.,0]) if up else np.array([GO[0],0,GO[1]])*-1; c=g3(a,v,y+(0 if up else r)); c=c if up else c-ax*w/2; wheel_(c,ax,r,w,24)
def stack(a,v,k): y=fl(a,v); [tyre(a+(.015 if j%2 else -.01),v,y+.262*j) for j in range(k)]; p=gp(a,v); solid('tyres',.26*k,[p+[-.32,-.32],p+[.32,-.32],p+[.32,.32],p+[-.32,.32]],True)
def rack(a,v,w=2.5,d=.46,k=3):
    """tyres standing on a steel rack, two rows"""
    y=fl(a,v); 
    for x in(-w/2,0,w/2): [gbar((a+x,v+z,y),(a+x,v+z,y+1.75),.045,'bluep') for z in(-d/2,d/2)]
    for h in(.12,1.0): 
        for z in(-.15,.15): gbar((a-w/2,v+z,y+h),(a+w/2,v+z,y+h),.04,'orangep')
        n_=int(w/.31); [wheel_(g3(a-w/2+.17+j*(w-.30)/(n_-1)-.12,v,y+h+.33),(GE[0],0,GE[1]),.325,.245,20) for j in range(n_)]
    solid('tyre rack',1.75,[gp(a-w/2,v-d/2),gp(a+w/2,v-d/2),gp(a+w/2,v+d/2),gp(a-w/2,v+d/2)],True)
def chest(a,v,cell='chest',c='redp',w=.72,h=.98): y=fl(a,v); gbox(a,v,w,.48,y+.13,h-.13,c,top='blackp',front=cell); [gbox(a+x,v+z,.05,.10,y,.13,'c_black') for x in(-w*.4,w*.4) for z in(-.17,.17)]; solid('tool chest',h,[gp(a-w/2,v-.24),gp(a+w/2,v-.24),gp(a+w/2,v+.24),gp(a-w/2,v+.24)],True)
def bench(a,v,w=2.4,d=.65):
    y=fl(a,v); gbox(a,v,w,d,y+.88,.06,'wood2',top='bench',front='wood2'); flat([g3(a-w/2,v-d/2,y+.942),g3(a+w/2,v-d/2,y+.942),g3(a+w/2,v+d/2,y+.942),g3(a-w/2,v+d/2,y+.942)],'bench',4,1,1,1); [gbox(a+x,v+z,.06,.06,y,.88,'greyp') for x in(-w/2+.05,w/2-.05) for z in(-d/2+.05,d/2-.05)]; gbox(a,v,w-.1,d-.1,y+.26,.03,'greyp',top='greyp')
    gbox(a-w/2+.28,v-.12,.13,.26,y+.94,.10,'bluep'); gbox(a-w/2+.28,v-.26,.16,.05,y+1.0,.10,'greyp'); gbar((a-w/2+.28,v-.26,y+1.0),(a-w/2+.28,v-.46,y+1.0),.025,'chrome')      # vice
    for x,c,h in((.1,'redp',.16),(.36,'yellowp',.22),(.55,'c_black',.14),(.85,'bluep',.2)): cyl(g3(a+x,v+.16,y+.943),(0,1,0),.05,h,c,c,10)
    gbox(a-.45,v+.02,.34,.24,y+.943,.13,'blackp',top='blackp'); gbox(a+.1,v+.02,.5,.34,y+.29,.24,'redp',top='redp'); gbox(a-.6,v+.02,.55,.36,y+.29,.30,'crate',top='blackp'); solid('bench',.95,[gp(a-w/2,v-d/2),gp(a+w/2,v-d/2),gp(a+w/2,v+d/2),gp(a-w/2,v+d/2)],True)
def crate(a,v,w=.9,d=.55,h=.62): y=fl(a,v); gbox(a,v,w,d,y,h,'crate',top='blackp'); solid('flight case',h,[gp(a-w/2,v-d/2),gp(a+w/2,v-d/2),gp(a+w/2,v+d/2),gp(a-w/2,v+d/2)],True)
def furnish(i,a0,a1,V):
    m=(a0+a1)/2; y=fl(m,V)
    if i==PLAYER:
        bench(a0+2.0,V-.38,2.7); chest(a0+3.95,V-.30); chest(a0+4.72,V-.30); gbox(a0+3.95,V-.30,.66,.36,fl(m,V)+.98,.34,'redp',front='chest',top='redp')
        p=lambda x0,x1,y0,y1,c,o=.03:raw([g3(x0,V-o,y+y0),g3(x1,V-o,y+y0),g3(x1,V-o,y+y1),g3(x0,V-o,y+y1)],[(0,0),(1,0),(1,1),(0,1)],c)
        p(a0+.75,a0+2.55,1.10,2.30,'pegs'); p(a0+3.0,a0+3.32,2.0,2.32,'clock'); p(a0+3.55,a0+4.35,1.62,2.02,'poster'); p(a0+4.55,a0+5.5,2.02,2.3,'pitlim')
        # rack for tyres along the left wall, seen from the side of the car
        for h in(.12,1.0):
            for z in(-.16,.16): gbar((a0+.42+z,2.6,fl(a0,3.5)+h),(a0+.42+z,5.2,fl(a0,4)+h),.04,'orangep')
            [wheel_(g3(a0+.42,2.78+.62*0+j*.315-.12,fl(a0,3.5)+h+.33),(GO[0],0,GO[1]),.325,.245,32) for j in range(8)]
        for v in(2.6,3.9,5.2): [gbar((a0+.42+z,v,fl(a0,v)-.02),(a0+.42+z,v,fl(a0,v)+1.8),.045,'bluep') for z in(-.24,.24)]
        solid('tyre rack',1.8,[gp(a0+.16,2.55),gp(a0+.68,2.55),gp(a0+.68,5.25),gp(a0+.16,5.25)],True)
        # against the right wall: compressor, hose reel, trolley jack, stands, bin, chairs
        y2=fl(a1,5.6); cyl(g3(a1-.45,5.1,y2+.36),(GO[0],0,GO[1]),.22,1.15,'redp','redp',16); gbox(a1-.45,5.5,.30,.36,y2+.58,.26,'blackp'); cyl(g3(a1-.45,5.95,y2+.62),(0,1,0),.10,.22,'greyp','greyp',12); [cyl(g3(a1-.45+s*.25-.03,6.0,y2+.12),(GE[0],0,GE[1]),.12,.06,'c_black','c_black',12) for s in(-1,1)]; gbox(a1-.45,5.2,.25,.05,y2,.18,'c_black'); solid('compressor',.9,[gp(a1-.75,5.05),gp(a1-.15,5.05),gp(a1-.15,6.3),gp(a1-.75,6.3)],True)
        cyl(g3(a1-.10,3.3,y2+1.75),(-GE[0],0,-GE[1]),.21,.10,'orangep','c_black',18); cyl(g3(a1-.22,3.3,y2+1.75),(-GE[0],0,-GE[1]),.24,.02,'greyp','greyp',18)
        y3=fl(a1,2.); gbox(a1-.50,1.75,.30,.72,y3+.05,.09,'redp'); gbar((a1-.5,1.45,y3+.14),(a1-.5,1.0,y3+.95),.03,'greyp'); gbox(a1-.5,2.0,.12,.12,y3+.14,.05,'c_black'); [cyl(g3(a1-.5+s*.17-.03,1.75+d,y3+.05),(GE[0],0,GE[1]),.05,.06,'c_black','c_black',10) for s in(-1,1) for d in(-.3,.3)]
        for k_ in range(4): x=a1-.40-(k_%2)*.32; v=6.85+(k_//2)*.34; yy_=fl(x,v); cyl(g3(x,v,yy_),(0,1,0),.12,.30,'yellowp','c_black',4,r2=.03); gbar((x,v,yy_+.26),(x,v,yy_+.42),.03,'chrome')
        cyl(g3(a0+.42,6.15,fl(a0,6.)),(0,1,0),.22,.62,'greyp','c_black',16,r2=.25); cyl(g3(a0+.42,1.5,fl(a0,1.5)),(0,1,0),.17,.34,'redp','c_black',12)
        for x in(m+.95,m+1.6): chair(x,V-.55)
        stack(a0+.5,.0+1.0+0*V,0) if False else None
    elif OPEN[i]:
        r=np.random.default_rng(40+i); [None,None]; rack(a0+1.75,V-.32,2.6); chest(a0+3.6,V-.3); bench(a0+5.3,V-.38,1.9) if i%2==0 else crate(a0+5.0,V-.36,1.1,.6,.72); crate(a1-.6,5.4,.6,1.0,.62); crate(a1-.55,4.2,.55,.9,.5); [stack(a0+.45,1.3+k*.75+r.uniform(-.04,.04),int(r.integers(2,5))) for k in range(3 if i!=1 else 2)]
        for x in(a1-3.1,a1-2.5): chair(x,V-.6)
        if i in(0,3): tyre(a1-.45,2.6,fl(a1,2.6)); cyl(g3(a1-.5,1.6,fl(a1,1.6)),(0,1,0),.29,.88,'bluep','blackp',18); solid('drum',.9,[gp(a1-.8,1.3),gp(a1-.2,1.3),gp(a1-.2,1.9),gp(a1-.8,1.9)],True)
def chair(a,v):
    y=fl(a,v); gbox(a,v,.44,.42,y+.44,.03,'blackp'); gbox(a,v+.21,.44,.03,y+.58,.30,'blackp'); [gbar((a+x,v+z,y),(a+x,v+z,y+(.44 if z<0 else .86)),.022,'c_galv') for x in(-.2,.2) for z in(-.19,.21)]
def trench():
    gaps=[]
    for i in range(4):                                                         # steps in the trench, from the back doors up along the wall to the paddock
        a=bay(i)[1]-1.2; y=fl(a,GW-.3); yt=base(*gp(a-2.4,10.6)); k=max(2,int(np.ceil((yt-y)/.19)))
        gbox(a,9.24,1.3,.86,y-.3,.31,'steps',top='steps')
        for j in range(k): h=(yt-y)*(j+1)/k; gbox(a-.79-.28*j,9.24,.285,.88,y-.2,h+.2,'steps',top='steps')
        e=a-.65-.28*k; gbox(e-.55,9.24,1.1,.88,y-.2,yt-y+.2,'steps',top='steps'); gaps.append(e-.55)
        gbar((a-.5,8.93,y+.95),(e,8.93,yt+.95),.05,'c_white'); [gbar((p,8.93,q),(p,8.93,q+.95),.045,'c_white') for p,q in((a-.5,y),(e,yt))]
    q=[(a,10.12) for a in np.arange(-.5,38.5,1.5)]
    railing([gp(*p) for p in q],1.1,gaps,[p[0] for p in q]); solid('rail behind the garages',1.1,[gp(-.5,10.12),gp(38.5,10.12)])
def railing(P,h,gaps=(),key=(),cell='c_white'):
    Y=[base(*p) for p in P]
    for k in range(len(P)): bar([P[k][0],Y[k]-.15,P[k][1]],[P[k][0],Y[k]+h,P[k][1]],.07,cell)
    for k in range(len(P)-1):
        if any(key[k]<g+.75 and key[k+1]>g-.75 for g in gaps): continue
        for f in(.42,.98): bar([P[k][0],Y[k]+h*f,P[k][1]],[P[k+1][0],Y[k+1]+h*f,P[k+1][1]],.055 if f<.9 else .08,cell)
# ------------------------------------------------------------------ pit wall, signs, light
def lapq(s,l0,l1,y0,y1,cell,back=None,rel=True):
    """upright board across the lane, read by the driver coming along it: l0 to his left"""
    a,b=at(s%L,l0),at(s%L,l1); y=float(road_y(s%L,min(l0,float(col(hw,s%L))))) if rel else 0; q=[[a[0],y+y0,a[1]],[b[0],y+y0,b[1]],[b[0],y+y1,b[1]],[a[0],y+y1,a[1]]]; raw(q,[(0,0),(1,0),(1,1),(0,1)],cell)
    if back: f=T[int((s%L)/ds)%n]*.04; q=[[p[0]+f[0],p[1],p[2]+f[1]] for p in q]; raw([q[1],q[0],q[3],q[2]],[(0,0),(1,0),(1,1),(0,1)],back)
def laneside():
    w0,w1=pit.WALL
    # boards on the lane side of the wall and the galvanised frame of the mesh
    u=np.arange(w0+.2,w1-.2,2.4); 
    for a,b in zip(u[:-1],u[1:]):
        o=lambda s,d:at(s%L,float(col(hw,s%L))+.55+d); ya,yb=[float(road_y(s%L,float(col(hw,s%L)))) for s in(a,b)]; k=int(round((a-w0)/2.4))%2; p,q=o(b,.405),o(a,.405); raw([[p[0],yb-.05,p[1]],[q[0],ya-.05,q[1]],[q[0],ya+1.12,q[1]],[p[0],yb+1.12,p[1]]],[(k*.5,0),(k*.5+.5,0),(k*.5+.5,1),(k*.5,1)],'bluewall')
        p,q=o(b,.20),o(a,.20); bar([p[0],yb+1.27,p[1]],[q[0],ya+1.27,q[1]],.09,'c_white')
        p,q=o(b,.16),o(a,.16); bar([p[0],yb+1.62,p[1]],[q[0],ya+1.62,q[1]],.04,'c_galv')
    # signalling places: white-topped rail on posts, 1.3 m behind the wall
    for a,b in pit.RAIL:
        q=np.r_[np.arange(a,b,2.),b]; P=P2(q,np.full(len(q),pit.RLAT)); Y=pit.surf(P[:,0],P[:,1])
        for k in range(len(q)):
            bar([P[k][0],Y[k]-.05,P[k][1]],[P[k][0],Y[k]+1.0,P[k][1]],.06,'c_galv')
            if k: [bar([P[k-1][0],Y[k-1]+h,P[k-1][1]],[P[k][0],Y[k]+h,P[k][1]],w,c) for h,w,c in((1.03,.10,'c_white'),(.55,.045,'c_galv'))]
    # white box at the start of the wall; the starter's box
    def cabin(s0,s1,l0,l1,h0,h1,name,win):
        m=(s0+s1)/2; c=at(m%L,(l0+l1)/2); y=float(road_y(m%L,float(col(hw,m%L)))); yaw=yawt(m%L); l=abs(s1-s0); w=abs(l1-l0); SP.box([c[0],y-.1,c[1]],(l,w,h0+.1),yaw,'bluep',top='greyp'); SP.box([c[0],y+h0,c[1]],(l,w,h1-h0),yaw,'whitep',top='whitep'); foot(name,h1,c[0],c[1],yaw,l,w)
        if win: SP.box([c[0],y+h0+.35,c[1]],(l+.03,w+.03,h1-h0-.65),yaw,'glassd',skip=('top',)); [SP.box([*(lambda q:(q[0],y+h0+.3,q[1]))(at((m+x*l/2)%L,(l0+l1)/2+z*w/2))],(.1,.1,h1-h0-.4),yaw,'whitep',skip=('top',)) for x in(-1,-.33,.33,1) for z in(-1,1)]
        SP.box([c[0],y+h1,c[1]],(l+.35,w+.30,.09),yaw,'whitep',top='greyp')
    cabin(1950.,1954.,6.35,7.75,.9,2.05,'wall box',False); cabin(L-2.5,L+3.,6.25,7.75,1.05,2.75,'starter\'s box',True)
    # limit signs: on a post to the left where the limit begins, and on the mesh to the right
    def post(s,l,h,cells,w=.62):
        p=at(s%L,l); y=base(*p) if not np.isnan(base(*p)) else float(pit.surf(*p)); y=max(y,float(pit.surf(*p)) if abs(l)<14 else y); bar([p[0],y-.2,p[1]],[p[0],y+h,p[1]],.07,'c_galv'); z=h
        for c,ww,hh in cells: f=T[int((s%L)/ds)%n]*-.05; a,b=at(s%L,l+ww/2)+f,at(s%L,l-ww/2)+f; Q=[[a[0],y+z-hh,a[1]],[b[0],y+z-hh,b[1]],[b[0],y+z,b[1]],[a[0],y+z,a[1]]]; raw(Q,[(0,0),(1,0),(1,1),(0,1)],c); g=-f*.3; raw([[p_[0]+g[0],p_[1],p_[2]+g[1]] for p_ in(Q[1],Q[0],Q[3],Q[2])],[(0,0),(1,0),(1,1),(0,1)],'greyp'); z-=hh+.04
    post(1949.6,12.15,2.55,[('sixty',.62,.62),('pitlim',.90,.45)]); post(1838.,8.1,1.9,[('pitlim',.90,.45)]); lapq(1956.5,6.65,6.03,1.75,2.37,'sixty','greyp'); post(L+5.,21.9,2.4,[('sixty',.5,.5)]) 
    # pit exit: charcoal foot on the bridge pier, box with the lights on the side the driver sees
    s=90.6; l0,l1=14.6,13.1; e=lambda l:L+s-1.1-l*.045-.03
    def onpier(la,lb,y0,y1,cell,o=0.): a,b=at((e(la)-o)%L,la),at((e(lb)-o)%L,lb); y=float(road_y(s,0)); raw([[a[0],y+y0,a[1]],[b[0],y+y0,b[1]],[b[0],y+y1,b[1]],[a[0],y+y1,a[1]]],[(0,0),(1,0),(1,1),(0,1)],cell); return a,b,y
    onpier(l0-.05,l1+.05,2.55,3.3,'pitexit',.02); a,b,y=onpier(14.32,13.38,1.55,2.45,'blackp',.14)
    for q0,q1 in((a,at((e(14.32))%L,14.32)),(at((e(13.38))%L,13.38),b)): raw([[q1[0],y+1.55,q1[1]],[q0[0],y+1.55,q0[1]],[q0[0],y+2.45,q0[1]],[q1[0],y+2.45,q1[1]]],[(0,0),(1,0),(1,1),(0,1)],'blackp')
    pa,pb=at((e(14.32)-.14)%L,14.32),at((e(13.38)-.14)%L,13.38); raw([[a[0],y+2.45,a[1]],[b[0],y+2.45,b[1]],[*(lambda q:(q[0],y+2.45,q[1]))(at(e(13.38)%L,13.38))],[*(lambda q:(q[0],y+2.45,q[1]))(at(e(14.32)%L,14.32))]],[(0,0),(1,0),(1,1),(0,1)],'blackp')
    onpier(14.24,13.88,1.82,2.18,'lamp_off',.15); onpier(13.82,13.46,1.82,2.18,'lamp_g',.15)
    # foot of the bridge as photographed in 2021 and 2022: tyre stacks wrapped in black in front of the pier, loose tyres and white drums beside it, board "keep to the left"; at the end of the pit wall a block wrapped in blue
    for u,l_,w_,d_,h_ in((87.6,14.35,2.0,1.1,1.05),(88.9,13.75,1.5,.9,1.05),(94.3,14.0,2.4,1.0,1.05)): p=at(u,l_); f=T[int(u/ds)%n]; yw=np.arctan2(f[1],f[0]); y=base(*p); SP.box([p[0],y-.05,p[1]],(w_,d_,h_+.05),yw,'tarp',top='blackp'); foot('tyre stack',h_,p[0],p[1],yw,w_,d_)
    for u,l_ in((85.9,14.6),(95.9,14.2),(96.6,14.5)): p=at(u,l_); y=base(*p); [wheel_(np.array([p[0]+.02*(j%2),y+.13+.24*j,p[1]]),np.array([0,1.,0]),.33,.24,16) for j in range(3 if u<90 else 2)]; foot('tyres',.6,p[0],p[1],0.,.6,.6)
    p=at(91.6,13.0); y=base(*p); cyl([p[0],y,p[1]],(0,1,0),.29,.88,'c_white','c_white',14); foot('drum',.88,p[0],p[1],0.,.55,.55)
    e_=pit.WALL[1]+.9; p=at(e_%L,float(col(hw,e_%L))+.75); f=T[int((e_%L)/ds)%n]; yw=np.arctan2(f[1],f[0]); y=float(road_y(e_%L,float(col(hw,e_%L)))); SP.box([p[0],y-.1,p[1]],(1.9,1.0,1.15),yw,'c_blue',top='c_blue'); foot('end of the pit wall',1.05,p[0],p[1],yw,1.9,1.0)
# ------------------------------------------------------------------ marshals' posts: small cream huts under a dark roof that stands out all round, light panel beside them (photographs of 2022)
def marshal(x,z,g):
    s,l,_=frenet(np.array([[x,z]])); s,l=float(s[0]),float(l[0]); f=T[int((s%L)/ds)%n]; yaw=np.arctan2(f[1],f[0]); sd=1 if l>0 else -1; y=min(base(x+a,z+b) for a in(-1.4,1.4) for b in(-1.2,1.2)); a=np.array([f[0],0,f[1]]); o=np.asarray(at(s,l-sd))-np.array([x,z]); o=np.array([o[0],0,o[1]])/np.hypot(*o)     # a: the way the lap goes; o: towards the track
    pit_=1840<s<1890; r=.85 if pit_ else .25; w,d,h=2.7,2.3,2.25; C=np.array([x,y+r,z]); K=lambda u,v,t:C+a*u+o*v+np.array([0,t,0])
    SP.box([x,y+r-.12,z],(w+.5,d+.5,.14),yaw,'c_brown',top='greyp')
    for u in(-1,0,1):
        for v in(-1,1): q=K(u*1.3,v*1.15,0); bar([q[0],y-.3,q[2]],[q[0],y+r-.1,q[2]],.10,'c_brown')
    SP.box([x,y+r,z],(w,d,h),yaw,'c_canvas',skip=('top',)); SP.box([x,y+r+h,z],(w+.9,d+.9,.24),yaw,'c_charcoal',top='c_roof'); e_=[K(u*(w/2+.45),v*(d/2+.45),h) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; raw(e_ if np.cross(e_[1]-e_[0],e_[3]-e_[0])[1]<0 else e_[::-1],[(0,0),(1,0),(1,1),(0,1)],'c_charcoal',.7)
    face=lambda P,cell:raw(P if np.dot(np.cross(P[1]-P[0],P[3]-P[0]),P[0]-C-np.array([0,1.,0]))>0 else [P[1],P[0],P[3],P[2]],[(0,0),(1,0),(1,1),(0,1)],cell)
    face([K(-1.15,d/2+.02,1.0),K(.1,d/2+.02,1.0),K(.1,d/2+.02,1.85),K(-1.15,d/2+.02,1.85)],'c_darkglass'); face([K(.35,d/2+.02,.02),K(1.15,d/2+.02,.02),K(1.15,d/2+.02,2.0),K(.35,d/2+.02,2.0)],'c_charcoal')
    for sg in(-1,1): face([K(sg*(w/2+.02),-.5,1.05),K(sg*(w/2+.02),.55,1.05),K(sg*(w/2+.02),.55,1.8),K(sg*(w/2+.02),-.5,1.8)],'c_darkglass')
    from __main__ import fix; out=lambda v:np.array([v[2],-v[0]]); two=lambda q:np.array([q[0],q[2]])
    fix('wind',two(K(-.525,d/2+.02,0)),out(o),1.25,y+r+1.0,.85); fix('steeldoor',two(K(.75,d/2+.02,0)),out(o),.8,y+r+.02,1.98,'#5b2d16')
    for sg in(-1,1): fix('wind',two(K(sg*(w/2+.02),.025,0)),out(a*sg),1.05,y+r+1.05,.75)
    k=int(np.ceil(r/.2))
    for j in range(k if pit_ else 0): q=K(1.95+.27*j,.75,-(j+1)*r/k); SP.box([q[0],q[1],q[2]],(.30,.95,.05),yaw,'c_brown',top='greyp')            # steps down towards the garages, with a handrail
    if pit_: [bar(K(1.7,v,.95),K(1.7+.27*k,v,.95-r),.05,'c_brown') for v in(.28,1.22)]; [bar(K(1.7+.27*j,v,-r*j/k-.05),K(1.7+.27*j,v,.95-r*j/k),.05,'c_brown') for v in(.28,1.22) for j in(0,k)]
    q=K(-w/2-.5,d/2+.5,0); bar([q[0],y-.2,q[2]],[q[0],y+r+2.9,q[2]],.09,'c_galv'); t=K(-w/2-.5,d/2+.5,0); SP.box([t[0],y+r+2.0,t[2]],(.16,.95,.80),yaw,'blackp')                                       # light panel, facing the cars that come
    foot('marshals',2.4+r,x,z,yaw,w+.5,d+.5)
# ------------------------------------------------------------------ vehicles
def frame_(x,z,yaw): a=np.array([np.cos(yaw),0,np.sin(yaw)]); b=np.array([-np.sin(yaw),0,np.cos(yaw)]); o=np.array([x,base(x,z),z]); return lambda f,s,y:o+a*f+b*s+np.array([0,y,0]),a,b          # f forwards, s to the right, y up
def wheels(Q,b,xs,hw_,r,cell='wheel',w=.22,m=12):
    for f in xs:
        for s in(-1,1): cyl(Q(f,s*(hw_-w),r),b*s,r,w+.015,'rubberb',cell,m,both=False)
def skin(P,c,s=1):
    """piece of bodywork: one colour, corners shared with its neighbours so that it shades round"""
    SP.SM.add(SP.Q); raw(P if s>0 else [P[1],P[0],P[3],P[2]],[(.5,.5)]*4,c)
def loft(Q,S,body,glass='glassd',sill='blackp',far=False):
    """S: stations from the nose: f, bottom, waist height, half width there, roof height, half width of the roof, side glass from here on, top glass from here on"""
    R=[(1.-.030,.0),(1.,.16),(1.018,.40),(1.010,.68),(.985,.90),(.945,1.)]; R=[R[0],R[1],R[3],R[5]] if far else R; J=len(R)-1                       # section of the flank: share of the half width, share of the height
    for (f0,b0,h0,w0,r0,t0,sg,tg),(f1,b1,h1,w1,r1,t1,_,_) in zip(S[:-1],S[1:]):
        p=lambda f,b_,h,w,k:(f,w*R[k][0],b_+(h-b_)*R[k][1])
        for s in(1,-1):
            q=lambda a,b,c,d,cell:skin([Q(a[0],s*a[1],a[2]),Q(b[0],s*b[1],b[2]),Q(c[0],s*c[1],c[2]),Q(d[0],s*d[1],d[2])],cell,s)
            for k in range(J): q(p(f1,b1,h1,w1,k),p(f0,b0,h0,w0,k),p(f0,b0,h0,w0,k+1),p(f1,b1,h1,w1,k+1),sill if k==0 else body)
            A,B=p(f0,b0,h0,w0,J),p(f1,b1,h1,w1,J); up=r0-h0>.02 or r1-h1>.02
            if up: q(B,A,(f0,t0,r0-.05*(r0-h0>.02)),(f1,t1,r1-.05*(r1-h1>.02)),glass if sg else body)
            e=lambda f,h,r,t,w:[(f,t,r-.05),(f,t*.90,r),(f,0,r+.025)] if r-h>.02 else [(f,t,r),(f,t*.62,r+.022),(f,0,r+.035)]
            E0,E1=e(f0,h0,r0,t0,w0),e(f1,h1,r1,t1,w1)
            if not up: E0[0],E1[0]=A,B
            for k in(0,1): q(E1[k],E0[k],E0[k+1],E1[k+1],glass if tg and k==1 else body)
RC=np.random.default_rng(77); RK=np.random.default_rng(2024); PARK=[]
# what stands there is drawn from finished models (src/cars/parked.py); the shapes here only throw the shadows and catch the light, see pack_light.py
DAILY=['citroen-c3','kia-sportage','peugeot-3008','renault-duster','hyundai-tucson','volvo-v40','vw-amarok','vw-polo','vw-up','ford-focus','renault-captur','vw-polo','ford-focus','volvo-v40','fiestazetecs','minicooper']
FAST=['bmwe36m3','bmwe46m3','bmwm2','bmwm3e30','civicek9','cliors182','fiestast8','golfgti75','gryaris','gt3','meganers250','peugeot205gti','ford-escort','minicooper']
SHADE=['#0b0c0e']*5+['#4d5257']*5+['#e9eaea']*5+['#8f9498']*3+['#2a2e33']*3+['#12305e']*3+['#7d1216']*2+['#b0141a','#1d5fa8','#16382b','#5b4a3c','#c9ccd0']
def parked(kind,colour,x,z,yaw,wb,tr,lat=None):
    """one thing that stands there: place on the ground under it and the way it leans. lat: how far it reaches to the left and right (m, right is plus)"""
    a,b=np.array([np.cos(yaw),np.sin(yaw)]),np.array([-np.sin(yaw),np.cos(yaw)]); lo,hi=lat or (-tr/2,tr/2); h=[base(*(np.array([x,z])+a*f*wb/2+b*s)) for f in(1,-1) for s in(hi,lo)]; R_,L_=h[0]+h[2],h[1]+h[3]; PARK.append([kind,str(colour),*np.round([x,(L_+(R_-L_)*-lo/(hi-lo))/2,z,yaw,np.arctan2(h[0]+h[1]-h[2]-h[3],2*wb),np.arctan2(R_-L_,2*(hi-lo))],4).tolist()])
def small(kind,x,z,yaw,l,w,h,colour='#ffffff',solid_=True):
    """a small thing: its stand-in is a box"""
    q=SP.Q; SP.box([x,base(x,z)-.03,z],(l,w,h),yaw,'greyp'); SP.CAR.update(range(q,SP.Q)); parked(kind,colour,x,z,yaw,l*.8,w*.8)
    if solid_: foot(kind,h,x,z,yaw,l,w)
def off_stage(x,z,gap=2.9):
    """nobody parks on the rally road"""
    import roads; R_=roads.RALLY; d=np.hypot(R_.C[:,0]-x,R_.C[:,1]-z); k=d.argmin(); return d[k]>R_.hw[k]+gap
def car(x,z,yaw,van=False):
    if not off_stage(x,z): return
    if van: return vanm(x,z,yaw)
    q0=SP.Q; parked(str(RK.choice(FAST if RK.random()<.34 else DAILY)),str(RK.choice(SHADE)),x,z,yaw,2.6,1.5)
    Q,a,b=frame_(x,z,yaw); c=RC.choice(['c_silver','c_white','c_black','c_red','c_navy','greyp','whitep','c_charcoal','greyp','c_silver','bluep']); k=RC.random(); l=4.25+.35*k; hs=1.0 if k<.75 else 1.12; H=lambda f:l/2-f*l/4.3
    t=lambda f,b_,h,w,r,tw,sg=0,tg=0:(H(f),b_,h,w,h if r is None else r*hs,w*.945 if r is None else tw,sg,tg); hatch=k>.35; e=3.98 if hatch else 3.72
    S=[t(0,.30,.58,.58,None,0),t(.06,.24,.65,.72,None,0),t(.22,.21,.735,.82,None,0),t(.55,.20,.82,.875,None,0),t(.95,.19,.895,.895,None,0),t(1.18,.19,.945,.90,None,0,1,1),t(1.62,.19,.965,.90,1.27,.68,1,1),t(1.95,.19,.975,.90,1.415,.63,1,0),t(2.3,.19,.985,.90,1.465,.615,1,0),t(2.8,.19,.995,.90,1.465,.61,1,0),t(3.3,.20,1.01,.895,1.41,.595,1,1),t((e+3.3)/2,.21,1.02,.89,1.26 if hatch else 1.2,.62,1,1),t(e,.23,1.02,.875,None,0),t(4.12,.26,.985,.845,None,0),t(4.24,.30,.93,.79,None,0),t(4.3,.36,.86,.70,None,0)]; far=np.hypot(x+60,z+45)>95; S=[S[i] for i in(0,2,3,5,7,8,10,12,15)] if far else S; loft(Q,S,c,far=far)
    f0,f1=H(0),H(4.3); B=lambda f,w0,w1,y0,y1,cell,s:skin([Q(f,w0*s,y0),Q(f,-w0*s,y0),Q(f,-w1*s,y1),Q(f,w1*s,y1)],cell)
    B(f0,.56,.55,.30,.58,'blackp',1); B(f0+.006,.40,.44,.44,.57,'c_black',1); B(f1,.68,.66,.36,.86,c,-1); B(f1-.01,.60,.62,.36,.48,'blackp',-1); B(f1-.02,.26,.26,.60,.71,'yellowp',-1); B(f0+.014,.26,.26,.36,.47,'whitep',1)
    for s in(-1,1):
        p=[Q(H(.02),s*.42,.575),Q(H(.17),s*.80,.60),Q(H(.33),s*.835,.73),Q(H(.13),s*.47,.695)]; skin([v+a*.03+[0,.010,0] for v in p],'chrome',-s)
        p=[Q(H(4.17),s*.845,.72),Q(H(4.31),s*.44,.70),Q(H(4.28),s*.44,.86),Q(H(4.13),s*.845,.93)]; skin([v-a*.02+b*s*.01 for v in p],'redp',-s)
        bar(Q(H(2.68),s*.885,.985),Q(H(2.72),s*.63,1.44*hs),.07,'blackp'); SP.box(Q(H(1.46),s*.98,.96),(.12,.20,.13),yaw,c)
        for f in(.80,3.42): cyl(Q(H(f),s*.60,.34),b*s,.385,.325,'blackp','blackp',7 if far else 14,both=False)
        if far: continue
        bar(Q(H(1.42),s*.917,.22),Q(H(2.98),s*.917,.22),.05,'blackp'); [bar(Q(H(f),s*.915,.30),Q(H(f),s*.905,.93),.012,'blackp') for f in(1.36,2.60)]; [SP.box(Q(H(f),s*.915,.79),(.17,.03,.03),yaw,c) for f in(2.42,3.25)]
    wheels(Q,b,(H(.80),H(3.42)),.925,.32,m=8 if far else 14); foot('parked car',1.4,x,z,yaw,l,1.8); SP.CAR.update(range(q0,SP.Q))
def vanm(x,z,yaw):
    q0=SP.Q; parked('mercedes-sprinter',str(RK.choice(['#e9eaea']*7+['#8f9498','#2a2e33','#12305e'])),x,z,yaw,3.66,1.7)
    Q,a,b=frame_(x,z,yaw); H=lambda f:2.95-f; top=[(0,.98),(.35,1.12),(.95,1.36),(1.55,2.16),(2.0,2.36),(4.,2.38),(5.9,2.36)]; W=lambda y:1.0 if y<=1.36 else 1.0-.12*(y-1.36)
    for (f0,y0),(f1,y1) in zip(top[:-1],top[1:]):
        n0=lambda f:.86 if f<.01 else .97 if f<.4 else 1.
        for s in(1,-1):
            lv=[.28,.62,1.36]
            for k,(c0,c1) in enumerate(((.28,.62),(.62,1.36),(1.36,9.))):
                ya0,ya1,yb0,yb1=min(c0,y0),min(c0,y1),min(c1,y0),min(c1,y1)
                if yb0-ya0<.001 and yb1-ya1<.001: continue
                P=[Q(H(f1),s*n0(f1)*W(ya1),ya1),Q(H(f0),s*n0(f0)*W(ya0),ya0),Q(H(f0),s*n0(f0)*W(yb0),yb0),Q(H(f1),s*n0(f1)*W(yb1),yb1)]; U=[(f1/5.9,ya1/2.4),(f0/5.9,ya0/2.4),(f0/5.9,yb0/2.4),(f1/5.9,yb1/2.4)]; raw(P if s>0 else [P[1],P[0],P[3],P[2]],U if s>0 else [U[1],U[0],U[3],U[2]],'van')
        g='glassd' if abs(f0-.95)<.01 else 'whitep'; raw([Q(H(f0),n0(f0)*W(y0),y0),Q(H(f1),n0(f1)*W(y1),y1),Q(H(f1),-n0(f1)*W(y1),y1),Q(H(f0),-n0(f0)*W(y0),y0)][::-1],[(.3,.3),(.7,.3),(.7,.7),(.3,.7)],g)
    raw([Q(H(0),.86,.28),Q(H(0),-.86,.28),Q(H(0),-.86,.98),Q(H(0),.86,.98)],[(.07,.12),(.93,.12),(.93,.41),(.07,.41)],'vanfront'); raw([Q(H(5.9),-1.,.28),Q(H(5.9),1.,.28),Q(H(5.9),.88,2.36),Q(H(5.9),-.88,2.36)],[(0,.12),(1,.12),(1,1),(0,1)],'vanrear')
    for s in(-1,1): SP.box(Q(H(1.25),s*1.13,1.32),(.14,.22,.32),yaw,'blackp')
    wheels(Q,b,(H(.98),H(4.55)),1.0,.35); foot('van',2.3,x,z,yaw,5.9,2.0); SP.CAR.update(range(q0,SP.Q))
def truck(x,z,yaw,tent_=None):
    """tractor unit with a race trailer of 13.6 m, some with an awning along the right-hand side"""
    Q,a,b=frame_(x,z,yaw); c=RC.choice(['c_navy','c_red','c_white','bluep','c_charcoal']); sc=RC.choice(['trailer','trailer','whitep','c_silver','blackp','c_navy','whitep']); q0=SP.Q; hue=str(RK.choice(['#12305e','#a3121a','#1d5fa8','#1c1e21','#16382b','#c8501a','#5a1f6b','#0d6b72'])); parked('lorry-'+str(RK.choice(list('abc'))),hue,x,z,yaw,10.,2.); f1,f0=5.1,-8.5; h0,h1=.42,4.0; w=1.27
    raw([Q(f0,w,h0),Q(f1,w,h0),Q(f1,w,h1),Q(f0,w,h1)],[(0,0),(1,0),(1,1),(0,1)],sc); raw([Q(f1,-w,h0),Q(f0,-w,h0),Q(f0,-w,h1),Q(f1,-w,h1)],[(1,0),(0,0),(0,1),(1,1)],sc); raw([Q(f0,-w,h0),Q(f0,w,h0),Q(f0,w,h1),Q(f0,-w,h1)],[(0,0),(1,0),(1,1),(0,1)],'trailerrear'); raw([Q(f1,w,h0),Q(f1,-w,h0),Q(f1,-w,h1),Q(f1,w,h1)],[(.2,.4),(.6,.4),(.6,.7),(.2,.7)],'whitep'); flat([Q(f0,w,h1),Q(f1,w,h1),Q(f1,-w,h1),Q(f0,-w,h1)],'whitep',4,1)
    if sc!='trailer': [SP.box(Q(f_,0,h0-.0),(l_,2*w+.02,.55),yaw,'greyp',skip=('top',)) for f_,l_ in((-7.6,1.6),(1.,5.))]; [bar(Q(f0+j*2.27,s*(w+.012),h0+.56),Q(f0+j*2.27,s*(w+.012),h1),.03,'greyp') for j in range(7) for s in(-1,1)]
    for s in(1,-1): cyl(Q(-4.2,s*(w-.32),.5),b*s,.5,.33,'rubberb','wheel',14,both=False); cyl(Q(-5.45,s*(w-.32),.5),b*s,.5,.33,'rubberb','wheel',14,both=False); cyl(Q(-2.95,s*(w-.32),.5),b*s,.5,.33,'rubberb','wheel',14,both=False)
    g0,g1=5.75,8.0; W=1.22; prof=[(g0,3.55),(7.2,3.6),(7.75,3.15),(7.95,2.35),(g1+.08,1.55),(g1+.10,.42)]
    for s in(1,-1):
        for (fa,ya),(fb,yb),cc in zip(prof[:-1],prof[1:],(c,c,'glassd',c,'blackp')):
            P=[Q(fa,s*W,ya),Q(fb,s*W,yb),Q(fb,0,yb),Q(fa,0,ya)]; raw(P if s>0 else [P[1],P[0],P[3],P[2]],[(.3,.3),(.7,.3),(.7,.7),(.3,.7)],cc)
        P=[Q(g0,s*W,.7),Q(g1+.09,s*W,.7),Q(g1+.02,s*W,2.35),Q(g0,s*W,2.35)]; P=P if s>0 else [P[1],P[0],P[3],P[2]]; raw(P,[(.3,.3),(.7,.3),(.7,.7),(.3,.7)],c); P=[Q(g0,s*W,2.35),Q(7.95,s*W,2.35),Q(7.35,s*W,3.5),Q(g0,s*W,3.55)]; P=P if s>0 else [P[1],P[0],P[3],P[2]]; raw(P,[(.3,.3),(.7,.3),(.7,.7),(.3,.7)],c)
        P=[Q(6.75,s*(W+.01),1.85),Q(7.72,s*(W+.01),1.75),Q(7.62,s*(W+.01),2.75),Q(6.85,s*(W+.01),2.75)]; P=P if s>0 else [P[1],P[0],P[3],P[2]]; raw(P,[(.3,.3),(.7,.3),(.7,.7),(.3,.7)],'glassd')
        cyl(Q(7.25,s*(W-.3),.5),b*s,.5,.31,'rubberb','wheel',14,both=False); cyl(Q(4.4,s*(W-.4),.5),b*s,.5,.40,'rubberb','wheel',14,both=False); SP.box(Q(7.75,s*(W+.17),2.0),(.12,.24,.62),yaw,'blackp'); SP.box(Q(g1+.09,s*.92,.75),(.05,.42,.2),yaw,'chrome')
    raw([Q(g0,-W,.7),Q(g0,W,.7),Q(g0,W,3.55),Q(g0,-W,3.55)],[(.3,.3),(.7,.3),(.7,.7),(.3,.7)],c); SP.box(Q(5.6,0,.55),(3.2,.9,.4),yaw,'blackp'); foot('transporter',4.,*(Q(-.2,0,0)[[0,2]]),yaw,16.6,2.55); SP.CAR.update(range(q0,SP.Q))
    if tent_:
        m_=Q(-1.5,1.275,0); parked('awning',hue,m_[0],m_[2],yaw+np.pi,8.,0,(-5.6,0.)); q0=SP.Q
        for k_,f_,s_,t_,l_,w_,h_ in(('generator',-8.2,2.3,.3,.58,.80,.58),('chair',.2,4.6,2.6,.62,.64,.85),('chair',1.1,4.9,2.2,.62,.64,.85),('chest',2.9,5.9,3.2,.41,.69,.64)):
            if RK.random()<.7: q_=Q(f_,s_,0); small(k_,q_[0],q_[2],yaw+t_,l_,w_,h_)
        d=5.6; f=(-6.5,3.5); fl_=lambda f_,s_:base(*(Q(f_,s_,0)[[0,2]]))-Q(0,0,0)[1]
        flat([Q(f[0],w+d,2.55),Q(f[1],w+d,2.55),Q(f[1],w,3.5),Q(f[0],w,3.5)],'awning',6,3,2,1); flat([Q(f[1],w+d,2.50),Q(f[0],w+d,2.50),Q(f[0],w,3.45),Q(f[1],w,3.45)],'awning',6,3,2,1)
        for e,s in((f[0],1),(f[1],-1)):
            for o in(0,1): P=[Q(e,w,.05),Q(e,w+d,fl_(e,w+d)),Q(e,w+d,2.55),Q(e,w,3.5)]; P=P if (s>0)^bool(o) else [P[1],P[0],P[3],P[2]]; flat(P,'awning',2,2)
        P=[Q(f[0],w+d,fl_(f[0],w+d)),Q(f[0]+3.3,w+d,fl_(f[0],w+d)),Q(f[0]+3.3,w+d,2.55),Q(f[0],w+d,2.55)]; flat(P,'awning',2,2); flat([P[1],P[0],P[3],P[2]],'awning',2,2)
        for f_ in(f[0],f[0]+3.33,f[0]+6.66,f[1]): bar(Q(f_,w+d,fl_(f_,w+d)),Q(f_,w+d,2.55),.08,'alu')
        bar(Q(f[0],w+d,2.52),Q(f[1],w+d,2.52),.08,'alu'); p=Q(f[0],w+d/2,0); foot('awning',2.5,*(Q((f[0]+f[1])/2,w+d/2,0)[[0,2]]),yaw,10.,d); SP.CAR.update(range(q0,SP.Q))
def tent(x,z,yaw,l=6.,w=4.5,h=2.3):
    """pop-up shelter: four legs, valance, one side wall"""
    q0=SP.Q; parked('shelter',RK.choice(['#e9eaea','#12305e','#a3121a','#1c1e21','#1d5fa8']),x,z,yaw+np.pi/2,4.,5.5)
    Q,a,b=frame_(x,z,yaw); c=RC.choice(['c_canvas','c_canvas','bluep','c_red','blackp']); K=[(-l/2,w/2),(l/2,w/2),(l/2,-w/2),(-l/2,-w/2)]; tp=Q(0,0,h+1.0); fy=lambda f,s:base(*(Q(f,s,0)[[0,2]]))-Q(0,0,0)[1]
    for i in range(4):
        p,q=K[i],K[(i+1)%4]; P,q3=Q(*p,h),Q(*q,h); raw([P,q3,tp,tp],[(.2,.2),(.8,.2),(.5,.8),(.5,.8)],c); raw([q3,P,tp,tp],[(.2,.2),(.8,.2),(.5,.8),(.5,.8)],c); raw([Q(*p,h-.28),Q(*q,h-.28),q3,P],[(.2,.2),(.8,.2),(.8,.4),(.2,.4)],c); raw([Q(*q,h-.28),Q(*p,h-.28),P,q3],[(.2,.2),(.8,.2),(.8,.4),(.2,.4)],c); bar(Q(*p,fy(*p)-.05),P,.05,'alu')
    p,q=K[2],K[3]; flat([Q(*p,fy(*p)),Q(*q,fy(*q)),Q(*q,h),Q(*p,h)],'awning',2,2); flat([Q(*q,fy(*q)),Q(*p,fy(*p)),Q(*p,h),Q(*q,h)],'awning',2,2); SP.box(Q(-1.3,-.9,.0),(1.8,.7,.75),yaw,'bench'); SP.box(Q(1.2,-1.3,0),(.9,.55,.62),yaw,'crate',top='blackp'); foot('shelter',2.3,x,z,yaw,l,w); SP.CAR.update(range(q0,SP.Q))
# ------------------------------------------------------------------ paddock
def lampost(x,z,yaw,h=7.5): y=base(x,z); cyl([x,y-.1,z],(0,1,0),.085,1.25,'c_galv',None,12); cyl([x,y+1.15,z],(0,1,0),.066,h-1.25,'c_galv',None,12,r2=.042); SP.box([x,y-.12,z],(.34,.34,.15),0.,'c_galv'); e=np.array([np.cos(yaw),0,np.sin(yaw)]); bar([x,y+h-.1,z],np.array([x,y+h+.15,z])+e*.9,.05,'c_galv'); SP.box(np.array([x,y+h+.08,z])+e*1.1,(.55,.22,.10),yaw,'greyp')
def container(x,z,yaw,cell='rust',l=6.06,w=2.44,h=2.59): y=base(x,z)-.05; Q,a,b=frame_(x,z,yaw); SP.box([x,y,z],(l,w,h),yaw,cell,top='greyp'); [SP.box(Q(sx*(l/2-.06),sy*(w/2-.06),-.05),(.16,.16,h+.03),yaw,cell) for sx in(-1,1) for sy in(-1,1)]; foot('container',h,x,z,yaw,l,w)
def marquee(g,y0):
    """white framed tent on a blue foot: the scrutineering bay"""
    r=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; r=r if np.hypot(*(r[1]-r[0]))>=np.hypot(*(r[2]-r[1])) else np.roll(r,-1,0); d0,d1=r[1]-r[0],r[2]-r[1]; ar=d0[0]*d1[1]-d0[1]*d1[0]; r=r if ar>0 else r[[1,0,3,2]]; yb=min(base(*p) for p in r)-.2; g0=max(base(*p) for p in r); e=g0+2.7; rd=g0+4.6
    m1=(r[1]+r[2])/2; m2=(r[3]+r[0])/2; Y=lambda p,y:[p[0],y,p[1]]
    for i in range(4): p,q=r[(i+1)%4],r[i]; sheet(p,q,yb,g0+.55,'bluep',0,4,1); sheet(p,q,g0+.55,e,'marquee',10.,2.5,2)
    k=max(4,int(np.hypot(*(r[1]-r[0]))/3)); flat([Y(r[1],e),Y(r[0],e),Y(m2,rd),Y(m1,rd)],'awning',k,2,max(2,k//2),1); flat([Y(r[3],e),Y(r[2],e),Y(m1,rd),Y(m2,rd)],'awning',k,2,max(2,k//2),1)
    for p,q,m in((r[2],r[1],m1),(r[0],r[3],m2)): raw([Y(p,e),Y(q,e),Y(m,rd),Y(m,rd)],[(.1,.1),(.9,.1),(.5,.9),(.5,.9)],'awning')
    solid('scrutineering',3.,r,True)
def paddock():
    # timber fence behind the lane beyond Race Control, where the survey has it; vans behind it as in the dashcam still
    q=np.arange(L+28.,L+89.,3.); 
    for a,b in zip(q[:-1],q[1:]): pa,pb=at(a%L,25.),at(b%L,25.); sign(pa,pb,0,2.1,'timber',ya=base(*pa)-.05,yb=base(*pb)-.05,back='timber')
    solid('timber fence',2.1,[at(a%L,25.) for a in q])
    # yard before the garages: blue boards along two sides, timber along the third
    def boards(P,h,cell,cw,name):
        for p,q_ in zip(P[:-1],P[1:]):
            m=max(1,int(np.hypot(*(np.subtract(q_,p)))/2.4)); 
            for j in range(m): a,b=np.array(p)+(np.subtract(q_,p))*j/m,np.array(p)+(np.subtract(q_,p))*(j+1)/m; ya,yb=base(*a)-.06,base(*b)-.06; u=(j%2*.5,j%2*.5+.5); [raw(R_,[(u[0],0),(u[1],0),(u[1],1),(u[0],1)],cell) for R_ in([[a[0],ya,a[1]],[b[0],yb,b[1]],[b[0],yb+h,b[1]],[a[0],ya+h,a[1]]],[[b[0],yb,b[1]],[a[0],ya,a[1]],[a[0],ya+h,a[1]],[b[0],yb+h,b[1]]])]; bar([a[0],ya+h,a[1]],[b[0],yb+h,b[1]],.08,'c_white' if cell=='bluewall' else 'wood2')
        solid(name,h,P)
    # white rails either side of the closed way down to the track
    for P in([(-199.,-62.4),(-200.8,-52),(-203.4,-39.2)],[(-212.6,-41.5),(-213.2,-36.2)]):
        for p,q_ in zip(P[:-1],P[1:]):
            m=max(1,int(round(np.hypot(*np.subtract(q_,p))/2.4)))
            for j in range(m):
                a,b=[np.array(p)+np.subtract(q_,p)*(j+k)/m for k in(0,1)]; ya,yb=base(*a),base(*b)
                for x_,z_,y_ in((*a,ya),)+(((*b,yb),) if j==m-1 else ()): bar([x_,y_-.1,z_],[x_,y_+1.12,z_],.10,'c_white')
                for h in(.5,1.0): bar([a[0],ya+h,a[1]],[b[0],yb+h,b[1]],.07,'c_white')
        solid('white rail',1.1,P)
    lp=lambda s,l:tuple(at(s%L,l)); boards([lp(1912,40.),lp(1912,24.),lp(1936,23.),lp(1957,23.)],1.15,'bluewall',4.8,'yard wall'); boards([lp(1957,29.),lp(1957,39.6),lp(1950,39.6)],1.8,'timber',4.8,'yard fence')
    for s,l,k in((1917,31.,0),(1920.2,31.,1),(1923.4,31.3,0),(1929.8,31.,1),(1946.,34.5,0),(1949.3,34.4,0)): p=at(s,l); car(p[0],p[1],yawt(s)+np.pi/2+(np.pi if k else 0),van=bool(k and s<1925))
    container(-61.6,-38.95,.131,'bluep'); container(-55.0,-38.1,.131)
    for s,l in((1908.,43.),(1962.,28.),(1995.,31.4),(2036.,45.),(1960.,62.),(2010.,62.),(1890.,62.),(1935.,86.),(1985.,86.)): p=at(s,l); lampost(p[0],p[1],yawt(s)-np.pi/2)
    for s in(1964.,): p=at(s,20.2); y=base(*p); a,b=at(s,20.8),at(s,19.6); bar([p[0],y-.1,p[1]],[p[0],y+1.5,p[1]],.07,'c_galv'); sign(a,b,y+1.0,.5,'paddockA'); 
def finish_():
    json.dump(SOLID,open(KH+'pit_solid.json','w')); np.save(KH+'pit_lamps.npy',np.array(LAMPS)); print('pit: lamps',len(LAMPS),'solids',len(SOLID))
