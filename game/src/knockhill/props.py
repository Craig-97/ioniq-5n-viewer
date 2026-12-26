"""Everything that stands up: barriers, boards, buildings, footbridge, start lights, huts, vehicles; and the see-through fences."""
from mesh import *
import mesh
class Soup:
    def __init__(s): s.P=[];s.U=[];s.N=[];s.AO=[];s.Q=0;s.SM=set();s.CAR=set()
    def quad(s,p,cell,u=(0,1),v=(0,1),ao=(1,1),n=None):
        """p: bottom-left, bottom-right, top-right, top-left as seen from the front; v 0 bottom .. 1 top of the cell"""
        p=np.asarray(p,float); x0,y0,x1,y1=UVA[cell]; e=.75; X=lambda t:(x0+e+(x1-x0-2*e)*t)/1024; Y=lambda t:(y1-e-(y1-y0-2*e)*t)/UVA['_h'][3]; n_=np.cross(p[1]-p[0],p[3]-p[0]) if n is None else np.asarray(n,float); n_=n_/(np.linalg.norm(n_)+1e-9)
        s.P.append(p); s.U.append([[X(u[0]),Y(v[0])],[X(u[1]),Y(v[0])],[X(u[1]),Y(v[1])],[X(u[0]),Y(v[1])]]); s.N.append(np.broadcast_to(n_,(4,3)) if n_.ndim==1 else n_); s.AO.append([ao[0],ao[0],ao[1],ao[1]]); s.Q+=1
    def box(s,c,size,yaw,cell,top=None,ao=.6,skip=(),v=(0,1),ur=None):
        """c: centre of the base; size along yaw axis (l), across (w), height"""
        l,w,h=size; a=np.array([np.cos(yaw),0,np.sin(yaw)]); b=np.array([-np.sin(yaw),0,np.cos(yaw)]); up=np.array([0,1.,0]); c=np.asarray(c,float); K=lambda i,j:c+a*l/2*i+b*w/2*j; co=[K(-1,1),K(1,1),K(1,-1),K(-1,-1)]          # front (+b), right (+a), back, left; counter-clockwise from above with z towards the viewer
        cells=cell if isinstance(cell,(list,tuple)) else [cell]*4
        for i in range(4):
            if i in skip: continue
            p,q=co[i],co[(i+1)%4]; s.quad([p,q,q+up*h,p+up*h],cells[i],ao=(ao,1),v=v,u=ur[i] if ur else (0,1))
        if 'top' not in skip: s.quad([co[0]+up*h,co[1]+up*h,co[2]+up*h,co[3]+up*h],top or cells[0],v=(.4,.6),u=(.4,.6),ao=(1,1))
    def done(s):
        P=np.array(s.P); return P,np.array(s.U),np.array(s.N),np.array(s.AO)
DRAPE=[]          # (number of a quad, height over the ground of each of its corners): paint and low kerbs away from the lap are laid on the finished ground here
SP=Soup(); UPV=np.array([0,1.,0])
def d3(v): return np.array([v[0],0,v[1]])
def gy(x,z):
    x=np.asarray(x,float); z=np.asarray(z,float); return np.where(np.maximum(np.abs(x-45),np.abs(z-150))<490,ground_y(x,z),yy(x,z))
def base(x,z): return float(gy(x,z))
# ------------------------------------------------------------------ barriers
def barrier(b,pattern):
    P=np.array(b['P']); 
    if b['side']<0: P=P[::-1]
    d=np.diff(P,axis=0); ln=np.hypot(*d.T); t=np.vstack([d[:1]/ln[0],(d[1:]/ln[1:,None]+d[:-1]/ln[:-1,None])/2,d[-1:]/ln[-1]]); t/=np.hypot(*t.T)[:,None]; nn=np.stack([-t[:,1],t[:,0]],1)            # right of travel along the path = towards the viewer on the track
    q=np.concatenate([P+(np.roll(P,-1,0)-P)*f for f in(.25,.5,.75)]).reshape(3,-1,2)[:,:-1]; fm=np.stack([ground_y(*(v+nn[:-1]*.3).T) for v in q]).min(0); y=front_y(P,1); y=np.minimum(y,np.minimum(np.r_[fm,99],np.r_[99,fm])+.06)-.04;          # down to the lowest ground under each panel
    m=len(P); k=b['kind']; h=b['h']
    J=lambda i,o,hh: np.array([P[i,0]+nn[i,0]*o,y[i]+hh,P[i,1]+nn[i,1]*o])
    for i in range(m-1):
        u=((i%2)*.5,(i%2)*.5+.5)
        if k in('tyre','low'):
            cell,uu=pattern(i,m-1) or (('belt' if k=='tyre' else 'tyres'),u); uu=uu or u; tc='tyres' if cell in('belt','beltw','tyres') else 'c_black' if cell in('tarp','sheet') else cell; tv=(.36,.62) if tc=='tyres' else (.86,.98) if tc not in('c_black','c_orange') else (.3,.7); w=.62; sag=.05*np.sin(i*2.1)+.03*np.sin(i*5.3); h0=h*(1+(.05*np.sin(i*1.7)+.04*np.sin(i*4.1) if k=='low' else 0)); 
            SP.quad([J(i,.03,-.1),J(i+1,.03,-.1),J(i+1,-.03,h0),J(i,-.03,h0)],cell,u=uu,ao=(.55,1)); SP.quad([J(i,-.03,h0),J(i+1,-.03,h0),J(i+1,-w,h0-.03),J(i,-w,h0-.03)],tc,u=u,v=tv); SP.quad([J(i+1,-w,-.1),J(i,-w,-.1),J(i,-w,h0-.03),J(i+1,-w,h0-.03)],'tyres',u=u,ao=(.5,.9))
        elif k=='armco':
            prof=[(.0,.08),(.075,.13),(.075,.20),(.0,.255),(.075,.31),(.075,.38),(.0,.43)]
            for y0 in(.08,.50):
                for (o0,h0),(o1,h1) in zip(prof[:-1],prof[1:]): SP.quad([J(i,o0,y0+h0),J(i+1,o0,y0+h0),J(i+1,o1,y0+h1),J(i,o1,y0+h1)],'steel',v=(.3,.7),ao=(.8,.8))
            SP.quad([J(i+1,-.02,.16),J(i,-.02,.16),J(i,-.02,.93),J(i+1,-.02,.93)],'steel',v=(.3,.7),ao=(.6,.8)); SP.box(J(i,-.10,-.2),(.11,.14,1.2),np.arctan2(t[i,1],t[i,0]),'c_silver',ao=.6)
        elif k=='pitwall':
            c=pattern(i,m-1) or ('concrete',u); w=.32; cc=c[0]; SP.quad([J(i,.05,-.15),J(i+1,.05,-.15),J(i+1,0,h),J(i,0,h)],c[0],u=c[1] or u,ao=(.6,1)); SP.quad([J(i,0,h),J(i+1,0,h),J(i+1,-w,h),J(i,-w,h)],cc,v=(.8,.9)); SP.quad([J(i+1,-w-.05,-.15),J(i,-w-.05,-.15),J(i,-w,h),J(i+1,-w,h)],cc,u=u,ao=(.6,1))
    if k!='armco':
        for i,s_ in((0,1),(m-1,-1)): q=[J(i,-.62,-.1),J(i,.03,-.1),J(i,.0,h),J(i,-.62,h)]; q=q if s_>0 else [q[1],q[0],q[3],q[2]]; SP.quad(q,'c_black' if k!='pitwall' else 'concrete')
BB=BAR
# seen in the user's stills of 2026 (metres along the wall from its first point, read off with the fitted cameras); everything else is plain belt, as in every still of that year
ZONES={'L3':[(690,742.5,'tarp'),(742.5,999,'blue')],'L4':[(-9,11.5,'blue'),(11.5,15.2,'c_orange')],'R4':[(118,133.8,'tarp'),(132.8,137.,'wood'),(141.4,144.9,'wood'),(133.8,153.5,'tarp'),(153.5,173.,'belt'),(173.,999,'sheet')],'R3':[(330,413,'belt')]}
def covers(b,fill=None):
    P=np.array(b['P']); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; mid_=(d[1:]+d[:-1])/2; z=ZONES.get(b['nm'],[]); 
    def f(i,m):
        j=m-1-i if b['side']<0 else i; k=mid_[j]
        for a,e,c in z:
            if a<=k<e and (c!='wood' or j==int(np.argmin(np.abs(mid_-(a+e)/2)))): return c,((0,1) if c=='wood' else (i%2*.5,i%2*.5+.5))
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
    if back:
        e=(b-a)/np.hypot(*(b-a)); o=np.array([e[1],-e[0]])*.05; a,b=a+o,b+o; SP.quad([[b[0],yb,b[1]],[a[0],ya,a[1]],[a[0],ya+h,a[1]],[b[0],yb+h,b[1]]],back)
        # the frame it is bolted to: a rail along top and foot, uprights a metre or so apart
        n_=np.hypot(*(b-a))
        if n_>.8 and h>.45:
            a,b=a+o*.6,b+o*.6; U=lambda f,t:[*(lambda c:(c[0],ya+(yb-ya)*f+t,c[1]))(a+(b-a)*f)]
            for t in(.12*h,.88*h): bar(U(.02,t),U(.98,t),.045,'c_galv')
            for f in np.linspace(.06,.94,max(2,int(round(n_/1.3))+1)): bar(U(f,.02),U(f,h-.02),.05,'c_galv')
def bar(a,b,w,cell):
    """square bar between two points in space"""
    a,b=np.asarray(a,float),np.asarray(b,float); d=(b-a)/np.linalg.norm(b-a); r=np.cross(d,[0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]); r/=np.linalg.norm(r); q=np.cross(r,d); w=w/2; c=[r*w+q*w,-r*w+q*w,-r*w-q*w,r*w-q*w]
    for i in range(4): u,v=c[i],c[(i+1)%4]; SP.quad([a+u,b+u,b+v,a+v],cell,v=(.35,.65),u=(.35,.65),ao=(.9,.9))
# ------------------------------------------------------------------ buildings
def rect(g):
    r=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; r=r if np.hypot(*(r[1]-r[0]))>=np.hypot(*(r[2]-r[1])) else np.roll(r,-1,0); a=np.cross(r[1]-r[0],r[2]-r[1]); return r if a>0 else r[::-1][[1,2,3,0]] if False else (r if a>0 else r[[1,0,3,2]])
# windows and doors stand proud of the wall's picture: the parts are models (src/cars/stands.py), here only their places. From the wall's left end: from, to, bottom, top as shares of one cell
FIX=[]; WINS=dict(greenwin=('winw',[(.069,.254),(.296,.481),(.522,.707),(.749,.934)],.306,.703),whitewin=('wind',[(.070,.230),(.305,.465),(.539,.699),(.774,.934)],.322,.686),glass=('glaz',[(.0085+i*.1639,.1755+i*.1639) for i in range(6)],.231,.844),olive=('winw',[(.143,.401),(.625,.885)],.417,.814))
HUES=['#7d1216','#12305e','#e9eaea','#2a2e33','#16382b']
def fix(kind,m,e,w,y0,h,hue='#e9eaea'):
    o=np.array([-e[1],e[0]]); a,b=m-e*w/2+o*.03,m+e*w/2+o*.03; q=SP.Q; SP.quad([[a[0],y0,a[1]],[b[0],y0,b[1]],[b[0],y0+h,b[1]],[a[0],y0+h,a[1]]],'c_white'); SP.CAR.add(q); FIX.append([kind,hue,*np.round([m[0]+o[0]*.004,y0,m[1]+o[1]*.004,np.arctan2(o[1],o[0]),w,h],4).tolist()])
def share(l,m,px,cell):
    """how much of a cell one stretch of wall shows; never half a window"""
    U=min(1.,l/m/px); c=cell if isinstance(cell,str) else next((c for c in cell if c in WINS),''); 
    if c in WINS: L_=WINS[c][1]; U=min([(L_[i][1]+L_[i+1][0])/2 for i in range(len(L_)-1)]+[1.],key=lambda q:abs(q-U))
    return U
def fixes(p,e,l,m,y0,hh,cell,px,py,v):
    if v is not None or hh<1.9: return
    k=max(int(np.ceil(hh/py-.35)),1); w=l/m; U=share(l,m,px,cell); r=np.random.default_rng(int(abs(p[0]*31+p[1]*17))); hue=HUES[int(abs(p[0]+p[1])/9)%5]; gap=lambda f:float(base(*(p+e*f)))-y0
    for j in range(k):
        c=cell[min(j,len(cell)-1)] if isinstance(cell,list) else cell
        if c in WINS:
            kd,L_,v0,v1=WINS[c]
            for i in range(m):
                for n_,(a,b) in enumerate(L_):
                    if b>U+.01: continue
                    f=(i+(a+b)/2/U)*w; W=(b-a)/U*w; y=y0+hh*(j+v0)/k; t=y0+hh*(j+v1)/k
                    if j==0 and kd!='glaz' and l>6 and n_==1 and i%4==0 and 1.95<t-y0-gap(f)<3.3: g=gap(f); fix('door',p+e*f,e,W,y0+g,t-y0-g,hue)
                    else: fix(kd+('b' if kd!='glaz' and r.random()<.4 else ''),p+e*f,e,W,y,t-y)
        elif j==0 and c in('green','grey','white') and l>5.5 and hh>3.2 and py==4.:
            f=l/2; g=gap(f)
            if l<16 and r.random()<.7 and hh-g>2.9: fix('roller',p+e*f,e,min(3.2,l*.5),y0+g,min(3.2,hh-g-.35),hue)
            elif hh-g>2.4: fix('steeldoor',p+e*(l*.22),e,1.0,y0+gap(l*.22),2.1,hue)
def wall(p,q,y0,y1,cell,px=8.,py=4.,ao=.6,v=None,flip=False):
    """vertical wall from p to q (x,z), seen with p on the left; repeats the cell every px metres"""
    l=np.hypot(*(q-p)); m=max(1,int(round(l/px))); hh=y1-y0; e_=(q-p)/max(l,1e-6); fixes(p,e_,l,m,y0,hh,cell,px,py,v); U_=share(l,m,px,cell)
    for i in range(m):
        a=p+(q-p)*i/m; b=p+(q-p)*(i+1)/m; k=int(np.ceil(hh/py-.35)) if v is None else 1; k=max(k,1)
        for j in range(k): z0=y0+hh*j/k; z1=y0+hh*(j+1)/k; at_=lambda i_: cell[min(i_,len(cell)-1)] if isinstance(cell,list) else cell; c=at_(j); vv=v or ((0,1) if j==0 or at_(j-1)!=c else (1,.14) if j%2 else (.14,1)); SP.quad([[a[0],z0,a[1]],[b[0],z0,b[1]],[b[0],z1,b[1]],[a[0],z1,a[1]]],c,u=(0,U_),v=vv,ao=(ao if j==0 else 1,1))
def ring_ccw(g):
    """corners so that walking them keeps the wall's outside to the right of travel seen from above with z down -> left end first for a viewer outside"""
    c=np.array(g.exterior.coords)[:-1]; a=np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1]); return c if a<0 else c[::-1]
def toward_track(p,q):
    m=(p+q)/2; e=q-p; o=np.array([-e[1],e[0]])/np.hypot(*e); _,i=KT.query(m); return (C[i]-m)@o/np.hypot(*(C[i]-m))
def building(b,cells,h,roof='flat',front=None,roofcell='c_roof',fascia=None,fh=1.0):
    g=b['g'].simplify(.35); c=ring_ccw(g); y=min(float(yy(c[:,0],c[:,1]).min())-.25,min(base(*(p_+(q_-p_)*f)) for p_,q_ in zip(c,np.roll(c,-1,0)) for f in(0,.25,.5,.75))-.15); top=b['top'] if 'top' in b else float(yy(c[:,0],c[:,1]).max())+h
    if roof=='gable':
        r=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; r=ring_ccw(Polygon(r)); 
        if np.hypot(*(r[1]-r[0]))<np.hypot(*(r[2]-r[1])): r=np.roll(r,-1,0)
        c=r; w=np.hypot(*(r[2]-r[1])); top=top-w*.085 if 'top' in b else top; rd=top+w*.17; m1=(r[1]+r[2])/2; m2=(r[3]+r[0])/2; ov=(r[1]-r[0])/np.hypot(*(r[1]-r[0]))*.25; Y3=lambda p,yy_:[p[0],yy_,p[1]]
        rc='grey' if roofcell=='c_roof' else roofcell; side=(r[2]-r[1])/w
        for a_,b_,c_,d_,sg in((r[0]-ov,r[1]+ov,m1+ov,m2-ov,-1),(r[2]+ov,r[3]-ov,m2-ov,m1+ov,1)):          # ribbed sheets from eaves to ridge
            a_,b_=a_+side*sg*.12,b_+side*sg*.12; n_=max(1,int(round(np.hypot(*(b_-a_))/8)))
            for i in range(n_): f0,f1=i/n_,(i+1)/n_; SP.quad([Y3(a_+(b_-a_)*f0,top-.07),Y3(a_+(b_-a_)*f1,top-.07),Y3(d_+(c_-d_)*f1,rd),Y3(d_+(c_-d_)*f0,rd)],rc,v=(.12,.95),ao=(.95,1))
            l_=np.hypot(*(b_-a_)); mm=(a_+b_)/2+side*sg*.05; yw=np.arctan2(*(b_-a_)[::-1]); SP.box([mm[0],top-.17,mm[1]],(l_,.12,.10),yw,'c_silver')          # gutter, pipes down to the ground
            for f in(.02,.98): q_=a_+(b_-a_)*f-side*sg*.05; g_=base(*q_); SP.box([q_[0],g_-.1,q_[1]],(.08,.08,top-.1-g_),yw,'c_silver',skip=('top',))
        mr=(m1+m2)/2; SP.box([mr[0],rd-.07,mr[1]],(np.hypot(*(m1-m2))+.5,.34,.10),np.arctan2(*(m1-m2)[::-1]),rc if rc!='grey' else 'c_silver')
        ce=cells[0] if isinstance(cells,list) else cells
        for p,q,m in((r[1],r[2],m1),(r[3],r[0],m2)): SP.quad([Y3(p,top),Y3(q,top),Y3(m,rd),Y3(m,rd)],ce,v=(0,.4))
    else:
        f=earcut.triangulate_float64(c,np.array([len(c)],np.uint32)).reshape(-1,3); ph=.35
        for t in f:
            p=[[c[j][0],top,c[j][1]] for j in t]; n_=np.cross(np.subtract(p[1],p[0]),np.subtract(p[2],p[0])); p=p if n_[1]>0 else p[::-1]; SP.quad([p[0],p[1],p[2],p[2]],roofcell,n=(0,1,0),ao=(.9,.9))
        for i in range(len(c)): p,q=c[i],c[(i+1)%len(c)]; e=(q-p)/np.hypot(*(q-p)); SP.quad([[p[0],top,p[1]],[q[0],top,q[1]],[q[0],top+ph,q[1]],[p[0],top+ph,p[1]]],'c_charcoal'); SP.quad([[q[0],top,q[1]],[p[0],top,p[1]],[p[0],top+ph,p[1]],[q[0],top+ph,q[1]]],'c_charcoal')
    for p in c: SP.box([p[0],y,p[1]],(.16,.16,top-y),np.arctan2(*(c[1]-c[0])[::-1]),'c_white' if 'white' in str(cells) else 'c_charcoal' if 'grey' in str(cells) else 'c_silver',skip=('top',))          # corner trims
    for i in range(len(c)):
        p,q=c[i],c[(i+1)%len(c)]; tt=toward_track(p,q); l=np.hypot(*(q-p)); ce=front if (front and tt>.6 and l>4) else cells; wall(p,q,y,top,ce if l>3.5 or not isinstance(ce,list) else ['green' if 'green' in ce[0] else 'grey'])
        if fascia and tt>.6 and l>5: e=(q-p)/l; o=np.array([-e[1],e[0]])*.12; w_=min(l*.86,fh*10.6); m=(p+q)/2; a,bb=m-e*w_/2+o,m+e*w_/2+o; SP.quad([[a[0],top-fh+.1,a[1]],[bb[0],top-fh+.1,bb[1]],[bb[0],top+.1,bb[1]],[a[0],top+.1,a[1]]],fascia)
def shelter(b,fascia,h=3.7):
    r=ring_ccw(Polygon(np.array(b['g'].minimum_rotated_rectangle.exterior.coords)[:4])); i=max(range(4),key=lambda i:toward_track(r[i],r[(i+1)%4])*(np.hypot(*(r[(i+1)%4]-r[i]))>8)); a,b_,c,d=[r[(i+j)%4] for j in range(4)]; y=float(yy(r[:,0],r[:,1]).min())-.2; g0=float(yy(r[:,0],r[:,1]).max()); f=b.get('top',g0+h)+.25; bk=f-.7; Y=lambda p,t:[p[0],t,p[1]]
    wall(c,d,y,bk,'dark'); SP.quad([Y(d,y),Y(a,y),Y(a,f),Y(d,bk)],'dark',ao=(.6,1)); SP.quad([Y(b_,y),Y(c,y),Y(c,bk),Y(b_,f)],'dark',ao=(.6,1)); SP.quad([Y(d,y),Y(c,y),Y(c,bk),Y(d,bk)][::1],'c_charcoal',ao=(.35,.3)); SP.quad([Y(a,y),Y(d,y),Y(d,bk),Y(a,f)],'c_charcoal',ao=(.4,.3)); SP.quad([Y(c,y),Y(b_,y),Y(b_,f),Y(c,bk)],'c_charcoal',ao=(.4,.3))
    e=(b_-a)/np.hypot(*(b_-a)); o=np.array([-e[1],e[0]]); a2,b2=a+o*.9,b_+o*.9; SP.quad([Y(a2,f+.1),Y(b2,f+.1),Y(c,bk+.05),Y(d,bk+.05)],'c_roof'); SP.quad([Y(b2,f),Y(a2,f),Y(d,bk-.05),Y(c,bk-.05)],'c_charcoal',ao=(.35,.3)); l=np.hypot(*(b2-a2)); m=max(1,int(round(l/10.6)))
    for j in range(m): p,q=a2+(b2-a2)*j/m,a2+(b2-a2)*(j+1)/m; SP.quad([Y(p,f-.35),Y(q,f-.35),Y(q,f+.65),Y(p,f+.65)],fascia[j%len(fascia)])
    SP.quad([Y(b2,f-.35),Y(a2,f-.35),Y(a2,f+.65),Y(b2,f+.65)],'c_charcoal')
    for j in range(m*2+1): p=a2+(b2-a2)*j/(m*2); SP.box([p[0]-o[0]*.1,y,p[1]-o[1]*.1],(.14,.14,f-y-.3),np.arctan2(e[1],e[0]),'c_charcoal',skip=('top',))
def stand(b):
    """the covered stand outside the hairpin: outline and heights from the survey, boards, posts, steps and railings from the stills"""
    A,B=np.array([-360.8,-55.0]),np.array([-313.8,-50.7]); L_=np.hypot(*(B-A)); e=(B-A)/L_; o=np.array([e[1],-e[0]]); o=o if (at(1700,0)-A)@o<0 else -o; Q=lambda t,d,y:[A[0]+e[0]*t+o[0]*d,y,A[1]+e[1]*t+o[1]*d]; F=-1.42; K=-2.05; g=-6.65; fl=-5.75; D=7.
    for i in range(3): t0,t1=L_*i/3,L_*(i+1)/3; SP.quad([Q(t0,-.12,F-.98),Q(t1,-.12,F-.98),Q(t1,-.12,F+.12),Q(t0,-.12,F+.12)],f'stand{i}'); t0,t1=[-.3+(L_+2.4)*q/3 for q in(i,i+1)]; SP.quad([Q(t0,-.30,g+.10),Q(t1,-.30,g+.10),Q(t1,-.30,g+1.20),Q(t0,-.30,g+1.20)],f'stand{i}')
    SP.quad([Q(L_,-.06,F-.98),Q(0,-.06,F-.98),Q(0,-.06,F+.12),Q(L_,-.06,F+.12)],'c_silver',ao=(.5,.5)); SP.quad([Q(L_+2.1,-.24,g),Q(-.3,-.24,g),Q(-.3,-.24,g+1.2),Q(L_+2.1,-.24,g+1.2)],'c_silver',ao=(.5,.6)); SP.quad([Q(L_+2.1,-.30,g),Q(L_+2.1,1.2,g),Q(L_+2.1,1.2,g+1.2),Q(L_+2.1,-.30,g+1.2)],'c_blue')
    SP.quad([Q(0,-.1,F+.1),Q(L_,-.1,F+.1),Q(L_,D,K+.05),Q(0,D,K+.05)],'c_roof'); [SP.quad([Q(L_*(i+1)/6,D*j/4,F+(K-F)*j/4-.05),Q(L_*i/6,D*j/4,F+(K-F)*j/4-.05),Q(L_*i/6,D*(j+1)/4,F+(K-F)*(j+1)/4-.05),Q(L_*(i+1)/6,D*(j+1)/4,F+(K-F)*(j+1)/4-.05)],'c_silver') for i in range(6) for j in range(4)]          # roof and its underside
    SP.quad([Q(L_+.05,-.12,F-.98),Q(L_+.05,D,F-.98),Q(L_+.05,D,F+.12),Q(L_+.05,-.12,F+.12)],'s_aiirend'); SP.quad([Q(L_-.02,D,F-.98),Q(L_-.02,-.12,F-.98),Q(L_-.02,-.12,F+.12),Q(L_-.02,D,F+.12)],'c_silver')      # board round the end that faces the pits (October 2026)
    n_=6
    for i in range(n_*2):                                                                              # cut small enough for the stored light to reach in
        t0,t1=L_*i/n_/2,L_*(i+1)/n_/2; lv=np.array([0,.12,.4,.7,.93,1.])
        for v0,v1 in zip(lv[:-1],lv[1:]): SP.quad([Q(t0,D,g+.6+(K-g-.6)*v0),Q(t1,D,g+.6+(K-g-.6)*v0),Q(t1,D,g+.6+(K-g-.6)*v1),Q(t0,D,g+.6+(K-g-.6)*v1)],'white',v=(v0,v1))
    for i in range(n_): t0,t1=L_*i/n_,L_*(i+1)/n_; SP.quad([Q(t1,D+.1,g-.3),Q(t0,D+.1,g-.3),Q(t0,D+.1,K),Q(t1,D+.1,K)],'dark')
    for t,sg in((0.,1),(L_,-1)):                                                                       # the ends are clad over the back half only
        q=[Q(t,D,g-.3),Q(t,3.2,g-.3),Q(t,3.2,F-.30),Q(t,D,K)]; SP.quad(q if sg>0 else [q[1],q[0],q[3],q[2]],'dark',ao=(.6,.8)); SP.quad([q[1],q[0],q[3],q[2]] if sg>0 else q,'white',ao=(.45,.5))
    for i in range(5): d0=1.1+i*1.18; y1=fl+.30*i; SP.quad([Q(0,d0,y1-.32),Q(L_,d0,y1-.32),Q(L_,d0,y1),Q(0,d0,y1)],'concrete',u=(0,1),ao=(.5,.7)); SP.quad([Q(0,d0,y1),Q(L_,d0,y1),Q(L_,d0+1.18,y1),Q(0,d0+1.18,y1)],'concrete',ao=(.7,.55))
    SP.quad([Q(0,-.3,fl),Q(L_,-.3,fl),Q(L_,1.1,fl),Q(0,1.1,fl)],'concrete',ao=(.7,.7))
    for i in range(6): t=min(max(L_*i/5,.08),L_-.08); bar(Q(t,.02,g),Q(t,.02,F-.9),.17,'c_white')
    for t in(1.6,11.2): 
        for k_ in(0,1.0): bar(Q(t+k_,5.4,K-.5),Q(t+2.7+k_,2.2,fl+.1),.13,'c_silver')
    # white-railed ramp up to its left-hand end, and the grey hut below it
    R_=[(-.3,-.2),(-6.,-.8),(-12.,-.8),(-18.5,.2)]
    for (t0,d0),(t1,d1) in zip(R_[:-1],R_[1:]):
        for hh in(.55,1.05): bar([*(lambda q:(q[0],base(q[0],q[2])+hh,q[2]))(Q(t0,d0,0))],[*(lambda q:(q[0],base(q[0],q[2])+hh,q[2]))(Q(t1,d1,0))],.07,'c_white')
        for f_ in(0,.33,.67): q=Q(t0+(t1-t0)*f_,d0+(d1-d0)*f_,0); y=base(q[0],q[2]); bar([q[0],y-.1,q[2]],[q[0],y+1.08,q[2]],.07,'c_white')
    hx,hz=-383.2,-54.3; y=base(hx,hz)-.2; SP.box([hx,y,hz],(4.1,2.4,2.6),-.49,'concrete',top='c_roof'); SP.box([hx,y+2.6,hz],(4.3,2.6,.12),-.49,'c_silver')
import pit_props; pit_props.setup(globals())
import buildings; buildings.setup(globals()); buildings.paddock()
nb=0
def wings(b):
    """an outline with a corner in it is two buildings side by side, not the rectangle round it (that put a shed on the A823): cut where the two rectangles fit best"""
    from shapely.ops import split
    g=b['g'].simplify(.3); full=lambda q:q.minimum_rotated_rectangle.area
    if g.geom_type!='Polygon' or g.area<24 or g.area/full(g)>.80: return [b]
    c=np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]; best=(full(g)*.93,None)
    for i in range(len(c)):
        u,v=c[i]-c[i-1],c[(i+1)%len(c)]-c[i]
        if u[0]*v[1]-u[1]*v[0]>-.5: continue
        for e in(u,-v):
            e=e/np.hypot(*e); q=[p for p in split(g,LineString([c[i]-e*.02,c[i]+e*80])).geoms if p.area>1]
            if len(q)>1 and min(p.area for p in q)>10 and sum(map(full,q))<best[0]: best=(sum(map(full,q)),q)
    if best[1] is None: return [b]
    print('two wings:',b['name'],[round(v) for v in b['g'].centroid.coords[0]],[round(p.area) for p in best[1]]); return [dict(b,g=p,area=p.area) for p in best[1]]
def house(b):
    """the house beside the A823: footprint and ridge height from the survey; rough-cast walls, slate roof, windows and chimneys are an estimate (a usual Fife cottage)"""
    r=ring_ccw(Polygon(np.array(b['g'].minimum_rotated_rectangle.exterior.coords)[:4]))
    if np.hypot(*(r[1]-r[0]))<np.hypot(*(r[2]-r[1])): r=np.roll(r,-1,0)
    w=np.hypot(*(r[2]-r[1])); L_=np.hypot(*(r[1]-r[0])); gs=[base(*(r[i]+(r[(i+1)%4]-r[i])*f)) for i in range(4) for f in(0,.25,.5,.75)]; lo=min(gs)-.3; fl=float(np.median(gs))+.15; rd=max(b['top'],fl+4.9); ev=max(fl+2.55,rd-w*.36); Y3=lambda p,y:[p[0],y,p[1]]
    ov=(r[1]-r[0])/L_*.12; side=(r[2]-r[1])/w; m1=(r[1]+r[2])/2; m2=(r[3]+r[0])/2; pit_=(rd-ev)/(w/2)
    for i in range(4): buildings.face(r[i],r[(i+1)%4],lo,ev,'harl')
    for p,q,m in((r[1],r[2],m1),(r[3],r[0],m2)): SP.quad([Y3(p,ev),Y3(q,ev),Y3(m,rd),Y3(m,rd)],'harl',v=(.14,.95),ao=(1,1))
    o=.28
    for a_,b_,c_,d_,sg in((r[0]-ov,r[1]+ov,m1+ov,m2-ov,-1),(r[2]+ov,r[3]-ov,m2-ov,m1+ov,1)):
        a_,b_=a_+side*sg*o,b_+side*sg*o; e_=ev-o*pit_; buildings.slope(Y3(a_,e_+.06),Y3(b_,e_+.06),Y3(c_,rd+.06),Y3(d_,rd+.06),'slate'); l_=np.hypot(*(b_-a_)); yw=np.arctan2(*(b_-a_)[::-1]); mm=(a_+b_)/2; SP.box([mm[0],e_-.08,mm[1]],(l_,.11,.13),yw,'c_charcoal')
        for f in(.03,.97): q_=a_+(b_-a_)*f-side*sg*(o-.06); SP.box([q_[0],base(*q_)-.1,q_[1]],(.07,.07,e_-base(*q_)),yw,'c_charcoal',skip=('top',))
    yw=np.arctan2(*(m1-m2)[::-1]); mr=(m1+m2)/2; SP.box([mr[0],rd+.0,mr[1]],(L_+.24,.24,.12),yw,'c_charcoal')
    for m,sg in((m1,-1),(m2,1)):      # a chimney on each gable, two pots
        c=m+(r[1]-r[0])/L_*sg*.42; SP.box([c[0],rd-.55,c[1]],(.62,1.15,1.45),yw,'harl'); SP.box([c[0],rd+.88,c[1]],(.74,1.27,.10),yw,'c_charcoal')
        for k in(-.28,.28): q=c+side*k; SP.box([q[0],rd+.96,q[1]],(.2,.2,.34),yw,'brick')
    for i in(0,2):                    # long sides: windows either side of the door
        p,q=r[i],r[(i+1)%4]; e=(q-p)/L_
        for f in(.14,.34,.66,.86): fix('winwb' if f in(.14,.66) else 'winw',p+e*L_*f,e,1.15,fl+.9,1.2)
        g_=base(*(p+e*L_*.5)); fix('door',p+e*L_*.5,e,.98,max(fl,g_),2.05,'#1f3b2c')
    for i,m in((1,m1),(3,m2)): e=(r[(i+1)%4]-r[i])/w; fix('winw',m,e,.85,min(ev+.1,rd-1.75),1.0)
for first,b in [(w is W_[0],w) for b_ in BLD for W_ in [wings(b_) if near(b_['g'],545) and b_['cls']!='garages' and not buildings.DONE&{b_['name'] or ''} else [b_]] for w in W_]:
    if not near(b['g'],545): continue
    c=np.array(b['g'].exterior.coords); s,l,d=frenet(c); nb+=first; nm=b['name'] or ''; near_pit=np.hypot(b['g'].centroid.x+20,b['g'].centroid.y+60)<150; a=b['area']; h=height_of(b); cx=b['g'].centroid
    if b['cls']!='garages' and buildings.own(b): continue
    if b['cls']!='garages' and not (a<24 and d.min()<34): pit_props.solid(nm or 'building',h,ring_ccw(b['g'].simplify(.35)),True)
    if b['cls']=='shelter': stand(b) if b['area']>250 else shelter(b,['c_greenp'])
    elif nm=='Race Control': building(b,['green','greenwin'],h,front=['greenwin','glass'])
    elif nm=='Circuit Office': building(b,['greenwin','greenwin'],h,front=['greenwin','greenwin'])
    elif b['cls']=='garages': pit_props.garages(); pit_props.trench()
    elif nm=='Medical Centre': building(b,'olive',h,'gable',roofcell='c_olive')                                                    # olive walls, white windows, dark gable roof in the dashcam still
    elif nm in('Media Centre','Champions’ Clubhouse'): building(b,'whitewin',h)
    elif 40<cx.x<110 and -106<cx.y<-65: building(b,['green','greenwin'][a>100],h,'gable' if a>100 else 'flat')                              # kart centre and its sheds: green ribbed metal
    elif nm=='Kinnairds Restaurant': building(b,'greenwin',h,'gable')
    elif nm=='Scrutineering': pit_props.marquee(b['g'],0)
    elif nm=='Commentary Tower': building(b,['green','glass'],h)
    elif nm=='Timekeepers': building(b,'glass',h,fascia=None)
    elif np.hypot(cx.x-449,cx.y-7)<6 and a>60: house(b)
    elif a>200: building(b,'grey' if nb%2 else 'green',h,'gable')
    elif a<24 and d.min()<34:                                                                             # marshals' posts: small orange-topped huts on their mapped spots
        pit_props.marshal(cx.x,cx.y,b['g'])
    else: building(b,['white','grey','green','whitewin'][nb%4],h,'gable' if a>60 else 'flat')
# ------------------------------------------------------------------ footbridge over the straight: parapets from the survey (7.4 m over the road on the left, 6.3 m on the right), banner, stair ends and boards from the dashcam still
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
        SP.quad([BP(q[3][0],thick[0],yr+q[3][1]),BP(q[2][0],thick[0],yr+q[2][1]),BP(q[2][0],thick[1],yr+q[2][1]),BP(q[3][0],thick[1],yr+q[3][1])],'c_silver')
slab([((16.4,4.6),(14.6,4.3),(14.6,7.5),(16.4,7.6)),((17.6,4.7),(16.4,4.6),(16.4,7.6),(17.6,6.0)),((20.9,4.7),(17.6,4.7),(17.6,6.0),(20.9,5.1)),
      ((-15.6,2.8),(-17.6,2.8),(-17.6,4.9),(-15.6,6.25)),((-17.6,2.8),(-19.6,2.8),(-19.6,3.6),(-17.6,4.9)),((-19.6,2.75),(-22.5,2.7),(-22.5,2.85),(-19.6,3.6)),((-22.6,-.6),(-24.6,-.6),(-24.6,1.4),(-22.6,2.6))])
for q,c in((((20.8,2.0),(16.0,2.0),(16.0,4.7),(20.8,4.7)),'jclark'),(((-16.5,.0),(-22.5,.0),(-22.5,2.8),(-16.5,2.8)),'jclark')): both(q,-1.22,c); both([q[1],q[0],q[3],q[2]],1.22,'c_black')
for l0,l1,y0_,y1_,c in((14.6,13.1,-.2,4.35,'c_white'),(-14.7,-16.4,-.6,3.1,'c_white'),(-13.6,-14.6,-.6,3.2,'c_charcoal')):          # piers
    for of,(a,b) in((-1.1,(l0,l1)),(1.1,(l1,l0))): SP.quad([BP(a,of,yr+y0_),BP(b,of,yr+y0_),BP(b,of,yr+y1_),BP(a,of,yr+y1_)],c,ao=(.7,.9))
    for l_,sg in((l0,-1),(l1,1)): q=[BP(l_,-1.1,yr+y0_),BP(l_,1.1,yr+y0_),BP(l_,1.1,yr+y1_),BP(l_,-1.1,yr+y1_)]; SP.quad(q if sg>0 else [q[1],q[0],q[3],q[2]],c,ao=(.7,.9)); SP.quad([q[1],q[0],q[3],q[2]] if sg>0 else q,c,ao=(.7,.9))
def post(s,l,h,w=.12,cell='c_silver'): p=at(s%L,l); y=base(*p); SP.box([p[0],y-.1,p[1]],(w,w,h+.1),0.,cell,skip=()); return p,y
post(POST[1],POST[0]*float(col(hw,POST[1])+col(ED[POST[0]][0],POST[1])+POST[2]),1.05,.09,'c_orange')      # the lone post at the end of the hairpin's red strip (owner's still, race pictures of 2026)
def tube(c,y0,y1,r0,r1,cell,m=10):
    for i in range(m): u,v=[np.array([np.cos(g),0,np.sin(g)]) for g in(2*np.pi*i/m,2*np.pi*(i+1)/m)]; b,t=np.array([c[0],y0,c[1]]),np.array([c[0],y1,c[1]]); SP.quad([b+v*r0,b+u*r0,t+u*r1,t+v*r1],cell,u=(.35,.65),v=(.35,.65))
def marker(s,l):
    p=at(s%L,l); y=base(*p)
    for y0,y1,r0,r1,c in((-.05,.04,.11,.10,'c_black'),(.04,.58,.042,.042,'c_orange'),(.58,.68,.044,.044,'c_white'),(.68,.74,.042,.042,'c_orange'),(.74,.84,.044,.044,'c_white'),(.84,.93,.042,.040,'c_orange'),(.93,.95,.040,.012,'c_orange')): tube(p,y+y0,y+y1,r0,r1,c)
for s_ in(394.,397.,400.): marker(s_,float(col(hw,s_)+col(ED[1][0],s_)+col(ED[1][1],s_))+.18)      # bendy markers behind the raised kerb at Leslie's (2022)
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
pit_props.setup(globals()); pit_props.laneside(); pit_props.paddock()
p,y=post(2068.3,24.35,6.0,.11,'c_galv'); a,b=at(2068.3%L,24.85),at(2068.3%L,23.85); bar([a[0],y+6.02,a[1]],[b[0],y+5.92,b[1]],.12,'c_galv')      # by the fence: the only thin tall thing the survey shows here (it once stood in the lane, placed by eye from a still)
# low white boards on the grass by the left edge before the hairpin
for s_,l,c_,w_ in((1488.5,4.8,'marker',.5),(1512.5,4.35,'s_brk50',.27)):
    l=max(l,float(col(hw,s_))+.45); f=T[int(s_/ds)%n]; p=at(s_,l); r_=np.array([-f[1],f[0]]); y=base(*p); sign(p-r_*w_,p+r_*w_,y+.12,.5 if w_>.4 else .54,c_,back='c_white'); [SP.box([*(lambda c:(c[0],y-.1,c[1]))(p+r_*k_+f*.03)],(.05,.05,.4),0.,'c_silver',skip=('top',)) for k_ in(-.7*w_,.7*w_)]
# boards on the front of the fence before the hairpin, on the bank behind the wall; two bigger ones on posts further round
G=along('L3',1.75); d0=LineString(np.array([b for b in BB if b['nm']=='L3'][0]['P'])).project(Point(*at(1628.,17.5)))
def run_(cell,a,b,h=1.02,legs=.34):
    m=max(1,int(round((b-a)/3.4)))
    for i in range(m): p,q=G(d0+a+(b-a)*i/m),G(d0+a+(b-a)*(i+1)/m); sign(p,q,0,h,cell,u=(i/m,(i+1)/m),ya=base(*p)+legs,yb=base(*q)+legs)
for cell,a,b in(('strath',0.,7.1),('red0',7.1,10.4),('s_john',10.6,18.6),('s_caber',18.8,28.)): run_(cell,a,b)
for cell,a,b,h,legs in(('cata',(-384.0,11.2),(-389.9,5.9),2.15,2.4),('s_aiir',(-390.8,4.7),(-393.45,-.1),2.15,2.3)):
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
a,b=np.array([31.75,299.4]),np.array([34.55,308.4]); a,b=[p+np.array([.95,-.30])*1.1 for p in(a,b)]; sign(a,b,0,1.0,'s_jys',ya=max(base(*a)+.05,base(32.2,303.2)+.5),yb=max(base(*b)+.05,base(33.6,307.7)+.5))
# ------------------------------------------------------------------ paddock: transporters, awnings, vans, cars
rv=np.random.default_rng(12)
pit_props.setup(globals()); from pit_props import truck,tent,car
BU=unary_union([b['g'].buffer(1.5) for b in BLD if near(b['g'],545)]); used=[]
# kept clear, as painted (view/marks.js): the aisles round the block in the middle, the yellow boxes, the learners' roads, the kart road
def buf_(p,w): return LineString(p).buffer(w,cap_style=2)
KEEP=unary_union([Polygon(p) for p in([(-187.1,-98.1),(-181.7,-101.5),(-150,-98.7),(-85,-89.2),(-61.7,-86),(-34.2,-82.3),(-1.7,-78.5),(-1.7,-76.9),(-50.8,-79.2),(-85,-83.75),(-119.6,-89),(-150,-93.6)],[(-191.7,-80.7),(-150,-74.8),(-119.6,-70.6),(-85,-64.6),(-40,-57.9),(-7.9,-53.9),(-7.5,-47),(-40,-51),(-85,-57.5),(-119.6,-64),(-150,-70.4),(-192,-75)],
    [(-119,-89),(-112.2,-88),(-114.2,-69.8),(-121.2,-70.8)],[(-77.3,-82.7),(-70.4,-81.8),(-72.5,-62.9),(-78.9,-63.8)],[(4.6,-71.7),(10.4,-87.1),(14.2,-92.5),(19.6,-86.7),(17.1,-70)],[(37.3,-56.9),(41.5,-65.8),(45.8,-63.1),(41.9,-55.4)],[(-7.9,-53.9),(-5.8,-72.1),(-1.7,-77),(3,-77),(0,-53)])]
    +[buf_([(-355,-135.2),(-266.1,-130.9),(-220.6,-127.8),(-226.1,-98.3),(-231.7,-91.1),(-291.1,-97.8)],3.6),buf_([(-296.4,-128.3),(-298,-111.7)],3.4),buf_([(-366.7,-123.9),(-368.6,-97.2),(-345.6,-90.2),(-336.1,-97.2),(-307.8,-99.7)],3.6),Point(-298.4,-103).buffer(8.7),Point(-361.3,-130.2).buffer(7.5),buf_([(46,-59.2),(73.5,-47.3),(95,-33.8),(125,-23.5),(167.5,-14.8)],4.2),buf_([(-205,-66),(-208.6,-35)],3.2)]).buffer(0)
def row_(x,z,kind):
    """the lorries of the middle block stand in two rows along its long sides, clear of the paint"""
    if kind!='t' or not -184<x<-10 or not -105<z<-48: return x,z
    top=np.interp(x,[-187,-150,-119.6,-85,-50.8,-1.7],[-98.1,-93.6,-89,-83.75,-79.2,-76.9]); bot=np.interp(x,[-191.7,-150,-119.6,-85,-70,-40,-7.9],[-80.7,-74.8,-70.6,-64.6,-62.5,-57.9,-53.9]); return x,(top+5.2 if z<(top+bot)/2 else bot-3.4)
def clear_(x,z,yaw,l,w): d=np.array([np.cos(yaw),np.sin(yaw)])*(l/2-w/2); return not LineString([(x-d[0],z-d[1]),(x+d[0],z+d[1])]).buffer(w/2).intersects(KEEP)
def flat_(x,z): h=[base(x+a,z+b) for a in(-1.5,1.5) for b in(-1.5,1.5)]; return max(h)-min(h)<.42
def free(x,z,r):
    return flat_(x,z) and free_(x,z,r)
def free_(x,z,r): 
    if BU.distance(Point(x,z))<r*.6 or any(np.hypot(x-a,z-b)<r+c for a,b,c in used): return False
    if np.hypot(x+345,z+75)<48 or np.hypot(x+187.5,z+111)<8.5: return False
    used.append((x,z,r)); return True
ax=np.arctan2(T[int(1950/ds)][1],T[int(1950/ds)][0]); nv=0
for s in np.arange(1722,2041,8.5):
    for l_,kind in((52,'c'),(66,'t'),(80,'t'),(92,'c'),(112,'v'),(122,'c')):
        x,z=(lambda a,b:at(a,b))(*old((s+rv.normal(0,1))%2041.8,l_+rv.normal(0,.6))); 
        x,z=row_(x,z,kind)
        if rv.random()<(.30 if kind!='t' else .12) or not clear_(x,z,ax if kind=='t' else ax+np.pi/2,*((15.,2.6) if kind=='t' else (4.8,1.9))) or not PADD[0].contains(Point(x,z)): continue
        if kind=='t' and any(b['g'].distance(Point(x,z))<(24 if 'Office' not in b['name'] else 17) for b in BLD if (b['name'] or '')[:5] in('Champ','Kinna','Circu')): continue          # room in front of the cafe, the bistro and the office
        if kind=='t' and free(x,z,8.4): (truck(x,z,ax+rv.choice([0,np.pi])+rv.normal(0,.03),rv.random()<.6) if rv.random()<.75 else tent(x,z,ax+rv.normal(0,.04))); nv+=1
        elif kind!='t' and free(x,z,2.6): car(x,z,ax+np.pi/2+rv.normal(0,.06),van=kind=='v' or rv.random()<.25); nv+=1
for s0,s1,l0,l1 in((1165,1330,42,58),(1350,1480,44,54),(130,205,37,47)):
    for l_ in np.arange(l0,l1+1,6.):
        for s in np.arange(s0,s1,3.1):
            if rv.random()<.52: continue
            x,z=at(*old(s,l_+rv.normal(0,.25)))
            if clear_(x,z,yawt(s)+np.pi/2,4.8,1.9) and free(x,z,1.2): car(x,z,yawt(s)+np.pi/2+(np.pi if rv.random()<.5 else 0)+rv.normal(0,.05),van=rv.random()<.1); nv+=1
for s_,l_,k_ in((2075.,27.6,0),(2082.,27.8,0),(2118.,27.5,0)):
    x,z=at(s_%L,l_); y=base(x,z); yw=yawt(s_%L)+.05; pit_props.vanm(x,z,yw); continue; SP.box([x,y+.35,z],(k_,2.3,2.55),yw,'c_white'); SP.box([x,y+1.55,z],(k_*.8,2.34,.55),yw,'c_darkglass',skip=('top',)); SP.box([x,y+.02,z],(k_*.7,1.9,.5),yw,'c_black',skip=('top',))
buildings.bank(lambda x,z: not(BU.distance(Point(x,z))<1.2 or PADD[0].distance(Point(x,z))<.5)); import roam_props; roam_props.setup(globals()); roam_props.everything(free)
pit_props.finish_(); print('windows and doors',len(FIX),'buildings',nb,'vehicles',nv,'quads',SP.Q)
# bodywork (SP.SM) is smooth: its corners are shared whatever light falls on them
def finish():
    k_=[i for i,_ in DRAPE]; Q_=np.array([SP.P[i] for i in k_]).reshape(-1,3); g_=on_ground(Q_[:,[0,2]]); y_=g_+np.array([u for _,u in DRAPE]).ravel(); d_=np.nan_to_num(y_-Q_[:,1]); print('laid on the ground',len(k_),'quads; moved, m: 5/50/95 %',np.percentile(d_,[5,50,95]).round(3),'no ground below',int(np.isnan(g_).sum())); Q_[:,1]+=d_
    for j,i in enumerate(k_): SP.P[i]=Q_[j*4:j*4+4]
    P,U,N,AO=SP.done(); m=len(P); q=P.reshape(-1,3); nn=N.reshape(-1,3); ao=AO.reshape(-1); vis=np.concatenate([sunvis(q[i:i+100000]+nn[i:i+100000]*.35,self_=.05,trees=True) for i in range(0,len(q),100000)]); lit=vlight(q,nn,ao=ao*.92,vis=vis); lc=np.sqrt(np.clip(lit/LG,0,1)); q=snap(q)
    deg=(np.abs(q.reshape(m,4,3)[:,2]-q.reshape(m,4,3)[:,3]).max(1)<1e-6); i=np.arange(m)*4; F=np.concatenate([np.stack([i,i+1,i+2],1),np.stack([i,i+2,i+3],1)[~deg]]); pc=P.mean(1)[:,[0,2]]; c=chunk_p(pc); r_=pc-pit.GA; a_,v_=r_@pit.GE,r_@pit.GO; c=np.where((a_>-1)&(a_<pit.GL+1)&(v_>-1)&(v_<11.5),10,np.where((np.abs(a_-20)<100)&(v_>11.5)&(v_<120),11,c)); c=np.where(np.isin(np.arange(m),list(SP.CAR)),9,c); cf=np.r_[c,c[~deg]]
    # weld equal corners
    sm_=np.repeat(np.isin(np.arange(m),list(SP.SM)),4); key=np.round(np.c_[q*400,U.reshape(-1,2)*8192,np.where(sm_[:,None],-1,lc*255)]).astype(np.int64); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); F=inv[F]; q,u_,lc=q[first],U.reshape(-1,2)[first],lc[first]
    for k_ in(0,1,2,3,9,10,11): emit('props',k_,q,F[cf==k_],uv=u_.astype(np.float32),light=lc)
# ------------------------------------------------------------------ fences: flat strips, the wire and posts are drawn in the shader
def fence_mesh():
    V=[];A=[];F=[];b=0
    def strip(P,h,off=0.):
        nonlocal b; P=np.asarray(P); y=gy(P[:,0],P[:,1]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; m=len(P); V.append(np.c_[P[:,0],y-.35,P[:,1]]); A.append(np.c_[d,np.full(m,-.3),np.full(m,h)]); V.append(np.c_[P[:,0],y+h,P[:,1]]); A.append(np.c_[d,np.full(m,h),np.full(m,h)]); i=np.arange(m-1); F.append(np.concatenate([np.stack([i,i+1,m+i+1],1),np.stack([i,m+i+1,m+i],1)])+b); b+=2*m
    for P,h in fences(): strip(P,h)
    V=snap(np.concatenate(V)); emit('fence',8,V,np.concatenate(F),fence=np.concatenate(A).astype(np.float32))
# ------------------------------------------------------------------ write
def write(path):
    T_=np.load(KH+'trees.npz')['T']; g_=mesh.GROUND_Y(T_[:,:2]); g_=np.where(shapely.contains_xy(pit.region(),T_[:,0],T_[:,1]),np.nan,g_); T_[:,6]=np.where(np.isnan(g_)|(np.abs(T_[:,:2]-[45,150]).max(1)>511),T_[:,6],g_); r=np.hypot(T_[:,0]-45,T_[:,1]-150); ch=np.where(r>640,4,chunk_p(T_[:,:2])); blob=bytearray(); H=dict(q=dict(lo=QLO.tolist(),ext=QX.tolist()),meshes=[],trees=[],parked=pit_props.PARK,fixed=FIX,sun=SUN.round(5).tolist(),lg=LG,sunc=SUNC.tolist(),skyc=SKYC.tolist(),length=L,near=[NX0,NZ0,NW],land=[LX0,LZ0,LW*LR],names=NAMES)
    def put(a): 
        while len(blob)%4: blob.append(0)
        o=len(blob); blob.extend(a.tobytes()); return [o,int(a.size)]
    tri=0
    for m in OUTM:
        P=m['P']; e=dict(mat=m['mat'],chunk=m['chunk'],n=len(P)); raw=m.get('raw'); lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; e['sphere']=[*np.round(c,2).tolist(),round(float(np.linalg.norm(P-c,axis=1).max())+.5,2)]
        e['pos']=put(P.astype('<f4')) if raw else put(np.round((P-QLO)/QX*65535).astype('<u2')); e['raw']=bool(raw)
        for k_,a in m['A'].items():
            if k_ in('light','tint'): e[k_]=put(np.round(np.c_[a,np.full(len(a),1.)][:,:4]*255).astype('u1'))
            elif k_=='uv' or k_=='map': e[k_]=put(np.round(np.clip(a,0,1)*65535).astype('<u2'))
            else: e[k_]=put(a.astype('<f4')); e[k_+'N']=a.shape[1]
        # order triangles along the vertex numbering for the vertex cache
        F=m['F']; F=F[np.argsort(F.min(1),kind='stable')]; e['i32']=len(P)>65535; e['idx']=put(F.astype('<u4' if e['i32'] else '<u2')); H['meshes'].append(e); tri+=len(F)
    for k_ in range(5):
        t=T_[ch==k_]; t=t[np.argsort(-t[:,2])]; a=np.zeros((len(t),8),'<f4'); a[:,0]=t[:,0];a[:,1]=t[:,6]-np.minimum(.12,.008+.12*t[:,2]);a[:,2]=t[:,1];a[:,3]=t[:,2];a[:,4]=t[:,3];a[:,5]=t[:,4];a[:,6]=t[:,5]; a[:,7]=np.random.default_rng(k_).random(len(t)); c=(a[:,:3].min(0)+a[:,:3].max(0))/2; H['trees'].append(dict(chunk=k_,n=len(t),data=put(a),sphere=[*c.tolist(),float(np.linalg.norm(a[:,:3]-c,axis=1).max()+16)])); tri+=2*len(t)
    H['track']=dict(n=n,ds=ds,data=put(np.c_[C[:,0],HT,C[:,1],camber,rl,D['v'],D['kR'],hw].astype('<f4')),tyres=put(np.c_[D['tyres'],D['boost']].astype('<f4'))); H['tri']=tri
    j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*(-(len(j)+12)%4); open(path,'wb').write(b'KHC1'+struct.pack('<II',len(j),len(blob))+j+bytes(blob)); print('triangles',tri,'bytes',12+len(j)+len(blob))
    import collections; q=collections.Counter(); [q.update({m['mat']:len(m['F'])}) for m in OUTM]; print(dict(q),'trees',2*len(T_),'meshes',len(OUTM)+5)
if __name__=='__main__':
    road(); pit_mesh(); road_meshes(); bd=ground_mesh(); tongue(); land(bd); finish(); fence_mesh(); write(sys.argv[1])
