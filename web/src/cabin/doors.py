"""Doors: trims, window frames and glass, speakers, switches, handles, the quarter trim with the tweeter, outside mirrors.
Everything is built for the left side (x > 0) from lines measured in the photographs (y = along the car), then mirrored; only the switches differ."""
from sdf import *; from dash import boxm; from scipy.interpolate import CubicSpline
cs=lambda y,v:(lambda f,a,b:(lambda t:f(np.clip(t,a,b))+f(np.clip(t,a,b),1)*(np.asarray(t,float)-np.clip(t,a,b))))(CubicSpline(y,v,bc_type='natural'),y[0],y[-1])
pw=lambda y,v:(lambda f,a,b:(lambda t:f(np.clip(t,a,b))))(PchipInterpolator(y,v),min(y),max(y))
li=lambda y,v:(lambda t:np.interp(t,y,v))
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
nz=lambda v:v/np.linalg.norm(v)
xg=lambda z:811-.27*(z-780)-.0002*(z-780)**2          # the side glass leans in toward the roof
# ---- measured lines: belt edge at the glass, stitch and lower edge of the soft roll, armrest stitch, top and bottom of the plastic strip
YF=[-985,-900,-800,-700,-600,-500,-400,-300,-200,-100]; YR=[60,200,300,400,500,600,700,800]
FRONT=dict(rear=0,ya=pw([230,296,362,429,495,561,628,694,760],[-740,-766,-798,-826,-839,-857,-879,-898,-916]),yb=pw([40,300,430,480,506,590,625,711,784],[-150,-140,-130,-124,-118,-104,-96,-84,-70]),roll=(-1000,-70),
    bx=cs(YF,[784,789,795,801,806.5,809.5,809.5,808,806,806]),bz=cs(YF,[783.5,780.6,777.7,776.2,776.4,778.1,780,781.5,783.3,785.3]),sx=cs(YF,[691,700.8,711.6,720.4,726.6,730.4,732.6,733.2,731.2,727.1]),sz=cs(YF,[751.5,749,746.2,743.7,741.9,740.7,739.7,738.3,736.9,735.4]),
    ux=cs(YF,[688.8,697.9,708.9,719,727,732,734,733.4,730,724.6]),uz=cs(YF,[737.7,735.3,732.7,730.4,728.4,726.7,725.2,724.1,723.2,722.5]),ax=cs(YF,[671.9,670.5,669.2,669.5,671.7,675,676.6,677.3,683,693.8]),az=cs(YF,[506.7,506.9,506.6,504.2,501.3,499.3,498.2,497.3,496,494.2]),
    tx=cs(YF,[666,667,668.5,670.6,673.1,674.8,675.5,676.8,682,690.5]),tz=cs(YF,[496.1,494.2,491.5,488.1,485.3,484.2,483.5,482.2,480.5,478.5]),lx=cs(YF,[675,674.5,673.9,673.7,673.2,672.6,673.5,677.4,683.9,691.4]),lz=cs(YF,[447.4,447.4,447,445.5,443.9,442.7,441,438.7,437.1,436.3]),
    cx=pw([-880,-841,-803,-726,-649,-572,-495,-418,-341,-264,-187,-110],[690,706,729.5,751,751.1,749.5,749,749,748.5,747,743,736]),cz=cs([-880,-803,-726,-649,-572,-495,-418,-341,-264,-187,-110],[512,524.5,527.3,528.1,529.2,528.8,526.6,524.8,522.4,517.5,510.7]),
    mx=pw([-880,-800,-707,-640,-540,-400,-250,-100],[742,744,747.1,751,753,753,751,742]),groove=-126.8,hand=(-707.6,614.8,-.026,1),chk=(-490.1,-223.5,461.9,457.8),
    sw=(np.array([704.5,-651.3,526.6]),np.array([-.042,.9987,.028])),sw1=(np.array([704.,-676.,523.3]),np.array([-.06,.998,-.02])),
    spk=(np.array([697.5,-891,270.7]),nz(np.array([-1.,-.065,-.205]))),spr=86.,
    bin=[(-778,403),(-650,409),(-553,407),(-459,402),(-400,394),(-377,340),(-386,290),(-412,235),(-432,172),(-600,172),(-640,232),(-708,324)],lip=249.,
    xs=pw([45,100,150,185,270,357,430,500,561,628,694,760],[728,722,716.5,711.5,697.5,682,674,672,674,681,690,697]))
rl=lambda a,b:cs(YR,np.interp(YR,[60,800],[a,b]))
REAR=dict(rear=1,ya=pw([40,129,185,247,339,424,515,638,717,790],[150,140,118,114,122,136,140,150,158,160]),yb=lambda z:0*np.asarray(z,float)+1010,roll=(152,1010),
    bx=rl(806,808),bz=cs(YR,[786.8,786.9,786.8,785.9,785.4,785.7,786.7,788]),sx=cs(YR,[726,726,726.4,727,728,729.3,731,733]),sz=cs(YR,[725.8,722.7,720.9,719.9,719.1,718,716.7,715.2]),ux=cs(YR,[721,721,721.4,722,723,724.3,726,728]),uz=cs(YR,[713.7,711,709.4,708.1,706.8,705,702.7,700.4]),
    ax=rl(689.2,690.2),az=cs(YR,[482.3,480,478.7,478,477.6,477.3,477.1,476.9]),tx=rl(688.3,690.2),tz=cs(YR,[470,466.6,464.9,464.3,464.2,463.9,463.4,462.9]),lx=rl(688.6,688),lz=cs(YR,[428.6,423.8,421.2,420.1,419.8,419.7,419.6,419.4]),
    cx=pw([100,300,600,900],[757,757,757,757]),cz=cs([60,200,400,600,900],[507,506.5,505.5,504,502]),mx=pw([140,330,600,900],[749,750,752,753]),groove=None,hand=(333.,636.5,-.012,1),chk=(444.4,712.,438.7,436.7),
    sw=(np.array([711.,365.,502.6]),np.array([0.,1.,-.004])),spk=(np.array([692.,226.,228.]),nz(np.array([-1.,-.02,-.10]))),spr=76.,
    bin=[(318,405),(450,404),(600,399),(676,390),(705,350),(694,285),(676,224),(662,165),(420,165),(385,230),(350,318)],lip=224.,
    xs=pw([45,129,185,239,339,425],[724,707,698,691.5,683,680]))
def swept(D,pts,ys,r=(0,0),band=(None,None),off=0.,shut=None):
    """rows of section points pts(y) -> (n,2) x,z from the top outside round to the bottom; the ends roll away with radius r and follow the door's own end lines"""
    y0,y1=ys[0],ys[-1]; S=[]
    for y in ys:
        P=np.asarray(pts(y),float); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; n=np.c_[t[:,1],-t[:,0]]; o=np.zeros(1); yy=np.full(len(P),float(y))
        for e,s,R,b in ((y0,1,r[0],band[0]),(y1,-1,r[1],band[1])):
            d=(y-e)*s
            if R and d<R: o=o+R-np.sqrt(max(R*R-(R-d)**2,0))
            if b is not None: yy+=(b(P[:,1])-e)*(1-ss(d,0,160))
        P=P-n*(o+off); S.append(np.c_[P[:,0],yy,P[:,1]])
    S=np.array(S)
    if shut:           # a flat face closes the rolled ends, straight outboard to x = shut
        E=lambda R:(lambda Q:(Q.__setitem__((slice(None),0),np.maximum(Q[:,0],shut)),Q)[1])(R.copy())
        S=np.concatenate(([E(S[0])[None]] if r[0] else [])+[S]+([E(S[-1])[None]] if r[1] else []))
    return S
def rows(a,b,ra,rb,step): e=lambda r:r*(1-np.cos(np.linspace(0,np.pi/2,6))); n=max(int((b-a)/step),3); m=np.linspace(a+ra,b-rb,n); return np.unique(np.round(np.r_[a+e(ra) if ra else a,m,(b-e(rb))[::-1] if rb else b],3))
bez=lambda a,b,c,n:np.array([(1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c) for t in np.linspace(0,1,n)],float)
def stad(a,b,ha,r): return np.hypot(np.maximum(np.abs(a)-(ha-r),0),b)-r                        # rounded-end slot, half length ha, half height r
def slot(ha,r,n=13): t=np.linspace(-np.pi/2,np.pi/2,n); return np.r_[np.c_[ha-r+r*np.cos(t),r*np.sin(t)],np.c_[-(ha-r)-r*np.cos(t),-r*np.sin(t)]]
def frame(ax,ref): v=nz(np.asarray(ax,float)); n=nz(ref-v*(ref@v)); return v,np.cross(n,v)*1.,n
def tri(V,want):
    """a fan or sheet turned toward 'want'"""
    V,F=V; nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]).sum(0); return V,(F if nn@np.asarray(want,float)>0 else F[:,::-1])

def sewn(P,up,pitch=5.4,ln=3.9,r=.55):
    """the exporter's thread at half the triangles: every stitch a small half-round, drawn in at both ends"""
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(d[-1]/pitch); f=lambda t:np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1); a=np.arange(n)*pitch+1; A,B=f(a),f(a+ln); t=B-A; t/=np.linalg.norm(t,axis=1)[:,None]; s=np.cross(t,nz(np.asarray(up,float))); s/=np.linalg.norm(s,axis=1)[:,None]; u=np.cross(s,t); V,N=[],[]
    for q,k,h in ((A,.5,-.25),((A+B)/2,1,.1),(B,.5,-.25)):
        for c,e in ((-1,0),(0,1),(1,0)): V.append(q+s*c*r*k+u*(e*r*k*1.15+h)); N.append(s*c*.8+u*(e+.45))
    V,N=np.stack(V,1).reshape(-1,3),np.stack(N,1).reshape(-1,3); N/=np.linalg.norm(N,axis=1)[:,None]; g=[]
    for i in range(2):
        for j in range(2): a_=i*3+j; g+=[(a_,a_+1,a_+4),(a_,a_+4,a_+3)]
    F=(np.array(g)[None]+np.arange(n)[:,None,None]*9).reshape(-1,3); nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return V,np.where(((nn*N[F[:,1]]).sum(1)>0)[:,None],F,F[:,::-1]),N
def seen(M,x=.4,keep=None):
    V,F,N=M; n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; k=n[:,0]<x
    if keep is not None: k&=keep(V[F].mean(1))
    F=F[k]; u,i=np.unique(F,return_inverse=True); return V[u],i.reshape(-1,3),N[u]

def fine(M,f,lim):
    """split long edges (always both neighbours, so nothing opens) and lay the new points on the surface: shade is stored per point and needs some"""
    V,F,N=M
    for _ in range(6):
        E=np.sort(np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1),2); u,i=np.unique(E.reshape(-1,2),axis=0,return_inverse=True); i=i.reshape(-1,3); cut=np.linalg.norm(V[u[:,0]]-V[u[:,1]],axis=1)>(lim((V[u[:,0]]+V[u[:,1]])/2) if callable(lim) else lim)
        if not cut.any(): break
        k=np.full(len(u),-1); k[cut]=len(V)+np.arange(cut.sum()); P=(V[u[cut,0]]+V[u[cut,1]])/2; g=grad(f,P,.5); P=P-g*np.clip(f(P),-3,3)[:,None]; V=np.r_[V,P]; N=np.r_[N,grad(f,P,.35)]; m=k[i]; O=[]
        for t,q in zip(F,m):
            w=q>=0; n=w.sum()
            if n==0: O.append(t); continue
            if n==3: O+=[(t[0],q[0],q[2]),(q[0],t[1],q[1]),(q[2],q[1],t[2]),(q[0],q[1],q[2])]; continue
            j=int(np.argmax(w)) if n==1 else int(np.argmin(w)); t=np.roll(t,-j); q=np.roll(q,-j)
            O+= [(t[0],q[0],t[2]),(q[0],t[1],t[2])] if n==1 else [(q[1],t[2],q[2]),(t[0],t[1],q[1]),(t[0],q[1],q[2])]
        F=np.array(O)
    return V,F,N

def door(D):
    """one door for the left side: list of (material, V, F, N, uv, deg)"""
    O=[]; add=lambda m,V,F,N=None,uv='box',deg=45,n='cabin':O.append((n,m,V,F,N,uv,deg)); rear=D['rear']; IN=(-1,0,0)
    ya,yb=D['ya'],D['yb']; bx,bz,sx,sz,ux,uz,ax,az,tx,tz,lx,lz=[D[k] for k in ('bx','bz','sx','sz','ux','uz','ax','az','tx','tz','lx','lz')]
    # ---- soft roll under the window: crown, stitched valley, lip that turns under
    def roll(y):
        B,S,U=np.array([bx(y),bz(y)]),np.array([sx(y),sz(y)]),np.array([ux(y),uz(y)]); w=B-S; g=1. if D['groove'] is None else 1-ss(y,D['groove']-6,D['groove']+8)
        if rear: g=ss(y,178,196)
        return np.r_[[(B[0]+8,B[1]-16),(B[0]+7.4,B[1]-7),(B[0]+5.4,B[1]-2.2)],bez((B[0]+1.5,B[1]),(S[0]+.40*w[0],B[1]-.5),(S[0]+1.6,S[1]+2.1),9),[(S[0]+.1+.5*g,S[1]-.1-.3*g),(S[0]-.4+2.1*g,S[1]-1.7),(S[0]-.6+2.2*g,S[1]-2.9),(S[0]-.9+.7*g,S[1]-4.4),(S[0]-1.3,S[1]-6.)],bez((min(S[0],U[0])-1.5,S[1]-8),(U[0]-1.,U[1]-.6),(U[0]+7,U[1]),6),[(U[0]+16,U[1]+.6),(U[0]+27,U[1]+2),(U[0]+29,U[1]-20)]]
    a,b=D['roll']; ys=rows(a,b,11 if rear else 0,11 if not rear else 0,60); add('door_roll',*tri(grid(swept(D,roll,ys,(11 if rear else 0,0 if rear else 11),((ya if rear else None),(None if rear else yb)),shut=803)),IN),None,'box',60)
    q=np.arange(a+(40 if rear else 0),(D['groove'] if not rear else 880),9.); add('thread_blue',*sewn(np.c_[sx(q)-.1,q,sz(q)+.45],(-1,0,.8)),None)
    # ---- weather strip and glass at the belt
    s_=lambda y:[(bx(y)+15,bz(y)+3),(bx(y)+12,bz(y)+5.5),(bx(y)+7,bz(y)+4.2),(bx(y)+4.6,bz(y)-1),(bx(y)+6,bz(y)-9)]; add('rubber',*tri(grid(swept(D,s_,rows(a,b,0,0,60))),(-1,0,1)),None,None,60)
    # ---- hard panel between the roll and the armrest, with the recess of the handle
    hy,hz,ht,_=D['hand']
    def X(y,z):
        T,M,B=ux(y)+6,D['mx'](y),D['cx'](y)+4; zt,zb=uz(y),D['cz'](y); u=np.clip((zt-z)/(zt-615),0,1); w=np.clip((615-z)/(615-zb),0,1.3); q=np.where(z>615,T+(M-T)*(u*(1.62-.62*u)),M+(B-M)*w*(1.35-.35*w)); e=y-ya(z)
        return q-(0 if rear else 1)*np.maximum(q-690,0)*np.clip(1-e/128,0,1)**2
    P0=np.array([float(X(hy,hz)),hy,hz]); gy=(X(hy+20,hz)-X(hy-20,hz))/40; gz=(X(hy,hz+20)-X(hy,hz-20))/40; Hn=nz(np.array([-1,gy,gz])); Hv,Hu,_=frame((gy,np.cos(ht),np.sin(ht)),Hn); Hu=Hu if Hu[2]>0 else -Hu
    hl=lambda X_:(lambda d:(d@Hv,d@Hu,d@Hn))(X_-P0)
    def panel(Q):
        x,y,z=Q[...,0],Q[...,1],Q[...,2]; d=X(y,z)-x; d=smax(d,z-uz(y)+1.2,3); e=smax(ya(z)+1-y,y-yb(z),1) if not rear else ya(z)-y; d=smax(d,e,16 if rear else 9); a_,b_,n_=hl(Q); return smax(smax(d,x-X(y,z)-34,1),-stad(a_,b_,74.5,47),13)
    zt=735; lo=(672,(-925 if not rear else 100),488 if not rear else 470); hi=(800,(-60 if not rear else 960),zt); add('door_panel',*seen(fine(mesh(panel,lo,hi,3.4,.22),panel,lambda P:np.clip(30+1.*np.maximum(stad((P-P0)@Hv,(P-P0)@Hu,74,47)-10,0),30,95)),.5,lambda c:c[:,0]<X(c[:,1],c[:,2])+33))
    # ---- the light that washes over the foot of the panel
    ga,gb=(-585,-125) if not rear else (330,760); yy=np.linspace(ga,gb,16); S=np.array([[(lambda z:(float(X(y,z))-.5,y,z))(float(D['cz'](y))+h) for h in (62,44,28,14,3,-6)] for y in yy]); uv=np.array([[(i/15,j/5) for j in range(6)] for i in range(16)]).reshape(-1,2); add('dec_doorglow',*tri(grid(S),IN),None,uv)
    # ---- bowl and pull
    R=[(0,49,5.5),(0,47,6.4),(0,45.9,8.6),(0,43.6,13),(0,38.5,19.5),(0,30,25.),(0,20,27.6),(0,9,28),(0,.2,28)]; S=np.array([[P0+Hv*p+Hu*q-Hn*(d+.5) for p,q in slot(27.4+r,r,13)] for _,r,d in R]); V,F=grid(S,True); add('door_bowl',*tri((V,F),IN),None,None,70)
    def pull(Q):
        a_,b_,n_=hl(Q); o=smax(stad(a_,b_,69.6,42.2),-16-a_,9); top=1.2+6.2*np.exp(-((a_+2.5)/15.)**2)-.0044*b_*b_*np.exp(-((a_+2.5)/22.)**2); c=np.clip((5-n_)/20,0,1); h=smax(smax(np.hypot(np.maximum(np.abs(a_-25.)-5,0),b_)-(39.6-13*c**1.5),11.-a_,9),-13.5-n_,14); return smax(smax(smax(o,n_-top,3.2),-19.5-n_,1),-h,3.4)
    c=P0+Hv*24; r_=np.array([30,60,50]); V,F,N=mesh(pull,c-r_,c+r_,2.,.1); add('door_pull',*seen((V,F,N),.6),None)
    # ---- armrest: padded top, welt under the stitch, woven band, plastic strip with the printed squares
    yn=-843. if not rear else float(ya(490))
    top=lambda x,y:(lambda E,W,z0,z1:z0+(z1-z0)*(1-(1-np.clip((x-E)/W,0,1))**2))(ax(y),np.maximum(D['cx'](y)-ax(y),30),az(y)+12.5,D['cz'](y)+.6)
    yy=np.linspace(-826,-100,30) if not rear else np.linspace(yn+4,940,24); ed=np.c_[yy,ax(yy)]; bk=np.c_[yy[::-1],D['cx'](yy[::-1])+15]
    if not rear: ed=np.r_[[(-828,712),(-840,696),(yn-6,687),(yn-4,679.5),(-840,672.6)],ed]; ed=ed[:-1]; ye=-117.; ed=np.r_[ed[ed[:,0]<ye-14],rnd([(ye-14,float(ax(ye-14))),(ye,float(ax(ye))),(ye,float(ax(ye))+16)],12,6,False),[(ye,770)]]; bk=bk[(bk[:,0]<ye-1)&(bk[:,0]>-812)]
    else: ed=np.r_[[(yn,772)],rnd([(yn,716),(yn,689.4),(yn+30,689.4)],24,8,False),ed[ed[:,0]>yn+30]]
    PL=np.r_[ed,bk]; pods=[]
    def swell(x,y,pod):      # the pad rises to meet the switch unit, so that its rim lies flush all round
        if pod is None: return top(x,y)
        c,(v,u,n),ha,r=pod; q=np.stack([x-c[0],y-c[1],-((x-c[0])*n[0]+(y-c[1])*n[1])/n[2]],-1); t=top(x,y); return t+(c[2]+q[...,2]-.7-t)*(1-ss(stad(q@v,q@u,ha,r),4,34))
    def pad(cut):
        def f(Q):
            x,y,z=Q[...,0],Q[...,1],Q[...,2]; d=smax(poly2(y,x,PL),z-swell(x,y,cut),13); d=smax(d,az(y)-2.2-z,1.6)
            if cut is not None: c,(v,u,n),ha,r=cut; q=Q-c; d=smax(d,-smax(stad(q@v,q@u,ha,r),np.abs(q@n)-14,1),1.5)
            return d
        return fine(mesh(f,(660,(-850 if not rear else yn-4),486 if not rear else 470),(778 if rear else 768,(-108 if not rear else 936),536 if not rear else 513),2.6,.24 if not rear else .36),f,85 if cut is None else lambda P:np.clip(16+4.5*np.maximum(stad((P-cut[0])@cut[1][0],(P-cut[0])@cut[1][1],cut[2],cut[3])-6,0),16,100))
    def lid(x,y,pod):
        a=poly2(y,x,PL); b=np.zeros_like(a)
        for _ in range(30): b=.5*b+.5*np.where(np.abs(a-b)<13,-(13-np.abs(a-b))**2/52+np.minimum(0,b-a)*0,0)
        return swell(x,y,pod)+b
    # ---- the switch units sit in a soft-edged slot of the armrest
    def unit(kind,c,v):
        t=np.radians(13.8 if not rear else 11.); v,u,n=frame(v,np.array([-np.sin(t),0,np.cos(t)])); u=u if u[0]>0 else -u; big=kind=='driver'; ha,r=(99.5,23.1) if big else (41.5,11.5); w=4.9 if big else 3.8
        L_=[(w+1.4,-3.,1),(w+.8,.3,1),(w,.9,.85),(w*.62,1.25,.45),(1.8,1.,.1),(.6,.1,0),(.25,-3,0)]; S=[]
        for o,h,b in L_:      # outside the rim lies on the pad, inside it follows the flat unit
            p=slot(ha+o,r+o,13 if big else 9); q=c+p[:,:1]*v+p[:,1:]*u; q[:,2]=(q[:,2]+h/n[2])*(1-b)+(lid(q[:,0],q[:,1],(c,(v,u,n),ha+1.2,r+1.2))+h)*b; S.append(q)
        V,F=grid(np.array(S),True); add('door_rim',*tri((V,F),n),None,None,70)
        if big: H=[(-110,0),(-21.2,0),(-19.6,-1.2),(-18.4,-5.5),(-15,-11.5),(-8,-13.5),(2,-12.8),(8.6,-9.5),(10.2,-3.2),(11.4,-1.4),(13,-1),(27,-.4),(30.4,-1.),(31.8,-3.6),(33,-9),(38,-13),(48,-13),(55,-10),(56.8,-3.4),(58,-1.4),(59.6,-1),(74,-.5),(76.8,-1.2),(77.8,-3.2),(80.4,-3.2),(81.4,-1.2),(83,0),(110,0)]
        elif kind=='passenger': H=[(-60,-.6),(-38,-1),(-24,-4),(-8,-9.5),(2,-11),(6,-9.5),(7.2,-3.),(8.6,-1.2),(11,-.6),(60,0)]
        else: H=[(-60,-.3),(-10,-.3),(-7.6,-1.4),(-6.6,-5),(-4,-10.5),(4,-11.5),(11.5,-10),(13.2,-3),(14.6,-1.2),(17,-.6),(60,-.2)]
        hf=PchipInterpolator(*np.array(H,float).T); jc=np.array([-52.,0])
        dome=lambda r_:np.where(r_<12.6,2.9*np.sqrt(np.clip(1-(r_/13.2)**4,0,1))-1.*np.exp(-(r_/6.5)**2),-9)
        # the keys are one height field over the slot: crisp edges at the measured places
        kn=np.array(H,float)[:,0]; aa=np.unique(np.round(np.r_[np.linspace(-ha,ha,30 if big else 12),kn[np.abs(kn)<ha],(kn[1:]+kn[:-1])[np.abs(kn[1:]+kn[:-1])<2*ha]/2,-ha+np.array([.1,.4,1,2,4,7]),ha-np.array([.1,.4,1,2,4,7])],2)); S=[]
        for p in aa:
            wd=np.sqrt(max(r*r-max(abs(p)-(ha-r),0)**2,1e-4)); bb=np.array([-wd]+[-wd+min(o,wd*f) for o,f in ((.25,.2),(.8,.4),(1.7,.6))]+[0.]); bb=np.r_[bb,-bb[-2::-1]]; de=np.maximum(-stad(p,bb,ha,r),0); h=hf(p)-.0012*bb*bb-(1.5-np.sqrt(np.maximum(2.25-(1.5-np.minimum(de,1.5))**2,0)))
            pts=c+v*p+u*bb[:,None]+n*h[:,None]; S.append(np.r_[pts[:1]-n*4,pts,pts[-1:]-n*4])
        add('door_key',*tri(grid(np.array(S)),n),None,None,34)
        if big:
            t_=np.linspace(0,2*np.pi,44,endpoint=False); V,F=grid(np.array([c+v*(jc[0]+r_*np.cos(t_)[:,None])+u*(r_*np.sin(t_)[:,None])+n*h for r_,h in [(13.1,-1.5),(12.9,.2)]+[(r_,float(dome(np.array(r_)))) for r_ in (12.4,11.6,10,8,6,4,2,.05)]]),True); add('door_key',*tri((V,F),n),None,None,50); V,F=grid(np.array([c+v*(jc[0]+r_*np.cos(t_)[:,None])+u*(r_*np.sin(t_)[:,None])+n*.12 for r_ in (14.9,12.8)]),True); add('gap',*tri((V,F),n),None,None)
            add('door_key',*mesh(lambda Q:capsule(Q,c-77.6*v+n*0,c-77.6*v+1.5*u+n*5.4,2.4,1.7),c-77.6*v-[7,7,6],c-77.6*v+[7,7,12],1.2,.08),None)
        # prints: small sheets that follow the keys, one picture for all three units
        X0,X1,Y0,Y1={'driver':(-25,25,-100,100),'passenger':(-12.5,12.5,-42.5,42.5),'rear':(-12.5,12.5,-42.5,42.5)}[kind]; u0,vv0,du,dv={'driver':(0,0,.5,1),'passenger':(.5,0,.25,.425),'rear':(.75,0,.25,.425)}[kind]
        for p0,p1 in ({'driver':[(-99,-21.4),(11.5,29.5),(58,76),(82,99)],'passenger':[(9,41)],'rear':[(-41,-9),(15,41)]}[kind]):
            pp=np.linspace(p0,p1,26 if p0==-99 else 5); qq=np.linspace(-r+1,r-1,13 if p0==-99 else 3); S=np.array([[c+v*p+u*q+n*(max(hf(p)-.0012*q*q,(dome(np.array(np.hypot(p-jc[0],q))) if big else -9))+.28) for q in qq] for p in pp]); uv=np.array([[(u0+du*(X1-q)/(X1-X0),vv0+dv*(p-Y0)/(Y1-Y0)) for q in qq] for p in pp]).reshape(-1,2); add('dec_doorsw',*tri(grid(S),n),None,uv)
        return (c,(v,u,n),ha+1.2,r+1.2)
    n0=len(O)
    if rear: cut=unit('rear',*D['sw']); add('door_arm',*seen(pad(cut),.7,lambda c:c[:,0]<D['cx'](c[:,1])+9))
    else:
        k=len(O); cut=unit('driver',*D['sw']); add('door_arm',*seen(pad(cut),.7,lambda c:c[:,0]<D['cx'](c[:,1])+9)); pods=O[k:]; del O[k:]; cut=unit('passenger',*D['sw1']); add('door_arm',*seen(pad(cut),.7,lambda c:c[:,0]<D['cx'](c[:,1])+9)); pods=(pods,O[k:]); del O[k:]
    y0=yn+4 if not rear else yn; y1=-118. if not rear else 938.; end=(0 if not rear else 14,10 if not rear else 0); bands=(ya,yb if not rear else None); ys=rows(y0,y1,*end,40)
    E=lambda y,z:ax(y)+(tx(y)-ax(y))*np.clip((az(y)-z)/(az(y)-tz(y)),0,1)
    welt=lambda y:[(ax(y)+9,az(y)-2.6),(ax(y)+1.8,az(y)-2.7),(ax(y)+.5,az(y)-3.3),(ax(y)+.4,az(y)-4.2),(ax(y)+1.8,az(y)-5.1),(ax(y)+9,az(y)-5.3)]; add('door_arm',*tri(grid(swept(D,welt,ys,end,bands,shut=735)),IN),None,'box',70)
    def band(y): z1,z0=az(y)-6.1,tz(y)+1.8; k=np.linspace(0,1,7); z=z1+(z0-z1)*k; return np.r_[[(E(y,z1)+9,z1+.3)],np.c_[E(y,z)+1.4-1.8*np.sin(np.pi*k)**.6,z],[(E(y,z0)+9,z0-.3)]]
    add('door_weave',*tri(grid(swept(D,band,ys,end,bands,shut=735)),IN),None,'box',70)
    def strip(y): x1,z1,x0,z0=tx(y),tz(y),lx(y),lz(y); k=np.linspace(0,1,8); return np.r_[[(x1+10,z1-.1),(x1+1.6,z1-.3),(x1+.5,z1-1)],np.c_[x1+(x0-x1)*k-1.5*np.sin(np.pi*k)**.8,z1-2.4+(z0+3.2-z1+2.4)*k],[(x0-.7,z0+1.6),(x0-1.,z0+.4),(x0-.4,z0-.9),(x0+1.4,z0-1.7),(x0+7,z0-1.6),(x0+20,z0+1)]]
    Sx=lambda y,z:(lambda k:tx(y)+(lx(y)-tx(y))*k-1.5*np.sin(np.pi*k)**.8)(np.clip((tz(y)-2.4-z)/(tz(y)-2.4-lz(y)-3.2),0,1))
    add('door_strip',*tri(grid(swept(D,strip,ys,end,bands,shut=735)),IN),None,'box',50)
    bk_=lambda y:[(ax(y)+8.5,az(y)),(ax(y)+8.5,tz(y)-4)]; add('gap',*tri(grid(swept(D,bk_,ys[(ys>ys[0]+12)&(ys<ys[-1]-12)],(0,0),bands)),IN),None,None)
    yc=np.linspace(D['chk'][0]-2.18,D['chk'][1]+2.18,14); zc=np.interp(yc,yc[[0,-1]],D['chk'][2:4])+2.45; S=np.array([[(Sx(y,z+d)-.25,y,z+d) for d in (4.63,0,-4.63)] for y,z in zip(yc,zc)]); uv=np.array([[(i/13,1-j/2) for j in (0,1,2)] for i in range(14)]).reshape(-1,2); uv[:,1]=1-uv[:,1]; add('dec_doorchk',*tri(grid(S),IN),None,uv)
    q=np.arange(yn+(12 if not rear else 18),(y1-9 if not rear else 805),7.); P=np.c_[ax(q)-2,q,az(q)]
    if not rear: P=np.r_[[(681.,yn+1,az(yn)+3),(674.5,yn+3.5,az(yn)+1)],P]
    for _ in range(14): f_=lambda Q:smax(poly2(Q[...,1],Q[...,0],PL),Q[...,2]-top(Q[...,0],Q[...,1]),13); g=grad(f_,P,.4); g[:,1]*=.3; P=P-g*(f_(P)-.35)[:,None]*np.array([1,1,0])
    add('thread_blue',*sewn(P,(-1,0,.35)),None)
    # ---- lower panel with the bin
    XL=pw([45,60,120,200,300,400,425,445],[731,724,707,697,691,690,688.5,686.5]) if not rear else pw([45,60,120,200,300,390,410,430],[731,724,712,705,702,701,700,698])
    B=rnd(D['bin'],[10,60,80,60,34,70,60,50,34,34,60,60],7) if not rear else rnd(D['bin'],[12,60,60,40,40,60,50,34,34,60,60],7); er=pw([160,232,324,403,440],[150,95,58,24,24]) if not rear else pw([165,230,297,362,405,430],[56,52,48,46,30,24])
    yd=(lambda z:263+(np.clip(419-z,0,400))*.44) if rear else ya      # where the speaker panel ends
    def low(Q):
        x,y,z=Q[...,0],Q[...,1],Q[...,2]; e=y-yd(z); xl=XL(z)+17*(1-np.clip(e/er(z),0,1))**1.4; d=smax(xl-x,x-xl-105,1); d=smax(d,z-lz(y)-6,2); d=smax(d,(ya(z)+2-y) if not rear else yd(z)-12-y,3); d=smax(d,y-yb(z),14) if not rear else d
        p=poly2(y,z,B); b_=smax(p+.20*(x-xl),x-xl-72,30); d=smax(d,-b_,15); w=smax(smax(XL(z)-5.5-x,x-XL(z)-5,1.5),z-D['lip'],3.5); w=smax(w,(ya(z)+2-y) if not rear else yd(z)-12-y,3); w=smax(w,y-yb(z),14) if not rear else w; return smin(d,w,1.5)
    add('door_low',*seen(fine(mesh(low,(676,(-870 if not rear else 230),44),(794,(-110 if not rear else 880),456 if not rear else 440),4.2,.45),low,160),.4,lambda c:(c[:,2]>46)&(c[:,0]<792)&(c[:,1]<878)))
    # ---- the edge of the door where it meets the pillar: one face behind all the rolled ends
    e_,sg=(ya,1) if rear else (yb,-1); ye=float(e_(500))
    def xe(z):
        L0,T0,U0,B0,S0=lz(ye),az(ye)+13,uz(ye),bz(ye),sz(ye)
        if z<L0: return float(D['xs'](z)+11) if rear else float(XL(z)+14)
        if z<T0: return float(ax(ye)+17)
        if z<U0-3: return float(X(e_(z),z)+11)
        t=np.sqrt(np.clip((B0-z)/(B0-S0),0,1)); w=bx(ye)-sx(ye); return float(min(sx(ye)+w*((1-t)**2+.8*t*(1-t))+14,803))
    S=np.array([[(x,e_(z)+sg*7,z) for x in np.linspace(xe(z),805,3)] for z in np.r_[np.linspace(45,lz(ye)-1,8),lz(ye)+1,az(ye)+12,az(ye)+14,np.linspace(540,uz(ye)-4,4),np.linspace(uz(ye)-2,bz(ye)-1,7)]]); add('door_panel',*tri(grid(S),(-.3,-sg,0)))
    # ---- speaker panel, woven, with the ring and the grille
    C,n=D['spk']; Rr=D['spr']; Cc=C
    if not rear:
        XS=lambda y,z:D['xs'](z)-.065*(y+891)*(1-ss(z,330,440)); sd=lambda Q:(lambda x,y,z:smax(smax(XS(y,z)-x,(y-ya(z)+1.2)*.93,17),smax(z-732,x-XS(y,z)-46,3),3))(Q[...,0],Q[...,1],Q[...,2]); lo,hi=(664,-1012,44),(750,-738,737)
    else:
        A=[(ya(z)+1,z) for z in (419,339,247,185,129,60,30)]+[(436,30),(414,75),(368,180),(315,300),(268,408),(258,419)]; A=rnd(A,[14,20,20,20,20,20,2,2,20,20,40,14,16],5); XS=lambda y,z:D['xs'](z)-.02*(y-240)
        sd=lambda Q:(lambda x,y,z:smax(smax(XS(y,z)-x,poly2(y,z,A),9),x-XS(y,z)-30,1))(Q[...,0],Q[...,1],Q[...,2]); lo,hi=(672,108,44),(752,452,424)
    C=np.array([float(XS(C[1],C[2])),C[1],C[2]]); gy=float(XS(C[1]+30,C[2])-XS(C[1]-30,C[2]))/60; gz=float(XS(C[1],C[2]+60)-XS(C[1],C[2]-60))/120; n=nz(np.array([-1,gy,gz])); C=C+n*1.2; sr=lambda Q:(lambda q,h:(np.sqrt(np.maximum((q*q).sum(-1)-h*h,0)),h))(Q-C,(Q-C)@n)
    def spk(Q): r_,h=sr(Q); d=sd(Q); d=smin(d,smax(r_-(Rr+6),np.abs(h+6)-5.4,8),14); return smax(d,-smax(r_-(Rr+1.9),-9-h,1),2)
    add('door_weave',*seen(fine(mesh(spk,lo,hi,3.2,.5),spk,130),.4,lambda c:(c[:,0]<XS(c[:,1],c[:,2])+38)&(c[:,2]>46)&(c[:,1]>lo[1]+2)&(np.hypot(c[:,1]-C[1],c[:,2]-C[2])>Rr-7)))
    e1=nz(np.cross(n,(0,0,1))); e2=np.cross(e1,n); e2=e2 if e2[2]>0 else -e2; th=np.linspace(0,2*np.pi,52,endpoint=False); rg=lambda p:np.array([C+r_*(np.cos(th)[:,None]*e1+np.sin(th)[:,None]*e2)+n*h for r_,h in p])
    add('door_ring',*tri(grid(rg([(Rr+1.,-7),(Rr+.8,-.7),(Rr+.3,.1),(Rr-.5,.2),(Rr-1.4,-.3),(Rr-3.6,-1.5),(Rr-5.2,-3.),(Rr-6.,-6)]),True),IN),None,None,38)
    fwd=np.sign(e1[1]) or 1; S=rg([(Rr-5.8,-4.8),(Rr*.6,-4.2),(Rr*.3,-3.8),(.05,-3.6)]); uv=np.array([[(.5-.5*r_/(Rr-5.8)*np.cos(t)*fwd,.5-.5*r_/(Rr-5.8)*np.sin(t)) for t in th] for r_ in (Rr-5.8,Rr*.6,Rr*.3,.05)]).reshape(-1,2); add('door_grille',*tri(grid(S,True),IN),None,uv)
    r_=Rr-16; q=np.array([[C+e1*(-fwd*0+a)+e2*(r_+b)+n*-4.1 for a in (-21,21)] for b in (5.2,-5.2)]); uv=np.array([[(.5-.5*np.sign(a)*fwd,v_) for a in (-21,21)] for v_ in (0,1)]).reshape(-1,2); add('dec_doorbose',*tri(grid(q+e1*4*fwd),IN),None,uv)
    return O,pods

def window(rear):
    """frame, seals and glass of one side window"""
    O=[]; add=lambda m,V,F,N=None,uv=None,deg=60,n='cabin':O.append((n,m,V,F,N,uv,deg))
    if not rear: P=rnd([(-1010,785),(-1010,800),(-960,838),(-900,871),(-800,932.6),(-700,985),(-600,1032),(-500,1073),(-400,1102.5),(-300,1122),(-200,1133.6),(-100,1137),(6,1134),(-21,1000),(-50,900),(-80,784)],[0,0,40,60,200,200,200,200,200,200,200,200,42,60,60,0],5,False)
    else: P=rnd([(158,784),(176,930),(206,1132),(327,1130.5),(445,1125),(619,1111.7),(772,1096),(822,1074),(900,991),(990,897),(975,785)],[0,60,34,200,200,200,60,40,60,30,0],6,False)
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; o=np.c_[-t[:,1],t[:,0]]; c=np.array([-450 if not rear else 560,930]); o=np.where((((P-c)*o).sum(1)>0)[:,None],o,-o)      # outward, away from the opening
    sec=[(-1,11),(0,7),(1.6,4.5),(5,2.5),(9,3),(10.5,7),(12,7),(13.5,-2),(17,-7),(23,-8.5),(27,-4),(28,3),(30,3),(32,-6),(38,-14),(52,-22),(70,-26)]      # (outward, inboard<0): seal lip, channel, second seal, door frame
    def row(d,x): p=P+o*d; z=p[:,1]; return np.c_[xg(np.minimum(P[:,1],1140))+2+x-.10*d,p[:,0],z]
    for a,b,m in ((0,6,'rubber'),(5,12,'door_seal'),(11,17,'door_frame')): V,F=grid(np.array([row(*q) for q in sec[a:b]])); add(m,*tri((V,F),(-1,0,0)),None,None,50)
    m=36; y0,y1=(-1000,10) if not rear else (150,995); yy=np.linspace(y0,y1,14); lim=lambda y:np.interp(y,*np.array(sorted(P[(P[:,1]>786)].tolist())).T) if 0 else 1142.; S=np.array([[(xg(z)+9,y,z) for z in np.linspace(772,1142,9)] for y in yy]); V,F=grid(S); c=V[F].mean(1); k=poly2(c[:,1],c[:,2],np.r_[P+o*8])<16; add('glass',V,F[k],None,None,60,'outer')
    if rear:      # sun blind, rolled away: pull tab at the belt, two hooks under the frame
        add('door_key',*boxm(np.array([795.,512,789.5]),(9,30,6),2.4))
        for y,z in ((735,1097),(327,1128)): c=np.array([xg(z)-3,y,z-3.5]); add('door_key',*boxm(c,(9,19,8),2.4))
    return O

def quarter():
    """trim ahead of the front window with the tweeter"""
    O=[]; add=lambda m,V,F,N=None,uv='box',deg=60,n='cabin':O.append((n,m,V,F,N,uv,deg)); C=np.array([729.3,-930.4,799.7]); n=nz(np.array([-.924,.362,-.122]))
    ay=pw([760,785,800,815,830,845,860,875,890,905],[-990,-975,-965,-951.8,-937.2,-920.7,-902.1,-886,-876,-872]); px=lambda y,z:C[0]+(n[1]*(y-C[1])+n[2]*(z-C[2]))/-n[0]; rx=lambda z:781-.257*(z-785); ry=lambda z:-896.6+.155*(z-785)
    S=[]
    for z in np.r_[np.linspace(762,870,11),878,885,891,896,900]:
        A=np.array([px(ay(z),z),ay(z)]); R=np.array([rx(z),ry(z)]); c0=np.array([px(-908,z),-908.]); 
        fr=np.array([(A[0]+13,A[1]-9),(A[0]+6,A[1]-6.5),(A[0]+1.6,A[1]-2.6)]); g_=1-ss(z,872,900)**1.0; R=A+(R-A)*max(g_,.04); c0=A+(c0-A)*max(g_,.04); q=bez(A,c0,R,11); bk=np.array([(R[0]+5,R[1]+1.2),(R[0]+10,R[1]+.6),(R[0]+14,R[1]-2),(R[0]+16,R[1]-6),(R[0]+17,R[1]-14)]); S.append(np.c_[np.r_[fr,q,bk],np.full(19,z)])
    V,F=grid(np.array(S)); add('door_hard',*tri((V,F),(-1,1,0)))
    zz=np.linspace(764,894,14); g=lambda d,h:np.c_[rx(zz)+d,ry(zz)+h,zz]; V,F=grid(np.array([g(16,-9),g(18,-1.5),g(22,.5),g(26,-1.5),g(27,-6),g(29,-6),g(30,1),g(34,2.5),g(38,0),g(39,-14)])); add('rubber',*tri((V,F),(-1,1,0)),None,None)
    zz=np.linspace(766,905,16); q=np.c_[px(ay(zz),zz)+3,ay(zz)-8,zz]; V,F=grid(sweep(q,6.5,8,1,(1,0,0)),True); add('rubber',V,F,None,None)
    # tweeter: a dish with three fields of ribs
    e1=nz(np.cross(n,(0,0,1))); e2=np.cross(e1,n); e2=e2 if e2[2]>0 else -e2; e1=e1 if e1[1]>0 else -e1; c=C+n*.5; t=np.linspace(0,2*np.pi,28,endpoint=False); rg=lambda p:np.array([c+r*(np.cos(t)[:,None]*e1+np.sin(t)[:,None]*e2)+n*h for r,h in p]); V,F=grid(rg([(17.6,-1.4),(17.4,.5),(16.8,.9),(16.2,.7),(15.8,-.6),(15.7,-1.6),(8,-1.6),(.3,-1.6)]),True); add('gap' if 0 else 'door_hard',*tri((V,F),n),None,None,40)
    V,F=grid(rg([(15.7,.32),(8,.32),(.3,.32)]),True); uv=np.array([[(.5-.5*r/15.7*np.cos(a),.5-.5*r/15.7*np.sin(a)) for a in t] for r in (15.7,8,.3)]).reshape(-1,2); add('dec_doortw',*tri((V,F),n),None,uv)
    return O

def mirror():
    O=[]; add=lambda m,V,F,N=None,uv=None,deg=40:O.append(('outer',m,V,F,N,uv,deg)); n=nz(np.array([-.6,.8,.02])); e=nz(np.array([.8,.6,0])); w=np.cross(e,n); w=w if w[2]>0 else -w; C=n*-1188.; C=C+(np.array([930,-785,836])-C)-n*(n@(np.array([930,-785,836])-C)); eye=np.array([371.,-150,850])
    def on(p): p=np.array(p,float); d=p-eye; q=p+d*(((C-p)@n)/(d@n)); return ((q-C)@e,(q-C)@w)
    G=[on(p) for p in ((886,-813,899.5),(872,-822,801),(915,-810,770),(982,-745,777),(990,-742,823),(978,-757,883.5))]; G=np.array(G); g=rnd(G,[14,16,12,34,60,34],8); m=G.mean(0)
    q=np.r_[[m],g]; V=C+q[:,:1]*e+q[:,1:]*w; k=len(g); add('mirror',*tri((V,np.array([(0,1+i,1+(i+1)%k) for i in range(k)])),n),None,None,60)
    H=np.array([on(p) for p in ((884,-826,912),(860,-834,800),(912,-812,757),(992,-752,762),(1003,-716,800),(995,-722,850),(968,-738,893))]); H=rnd(H,[10,14,12,30,30,60,40],8)
    # frame and cap as rings round the glass: r(angle) of both outlines
    M=42; th=np.linspace(0,2*np.pi,M,endpoint=False)+.01; mid=g.mean(0)
    def ray_(P): A=P-mid; a=np.unwrap(np.arctan2(A[:,1],A[:,0])); a=a if a[-1]>a[0] else a[::-1]; A=A if np.arctan2(A[1,1],A[1,0])>np.arctan2(A[0,1],A[0,0]) or 0 else A; o=np.argsort(np.arctan2(A[:,1],A[:,0])); t=np.arctan2(A[:,1],A[:,0])[o]; rr=np.hypot(*A.T)[o]; Pp=A[o]; t3=np.r_[t-2*np.pi,t,t+2*np.pi]; x3,y3=np.tile(Pp[:,0],3),np.tile(Pp[:,1],3); q=(th+np.pi)%(2*np.pi)-np.pi; i=np.searchsorted(t3,q); p,w_=np.c_[x3[i-1],y3[i-1]],np.c_[x3[i],y3[i]]; e_=w_-p; d_=np.c_[np.cos(q),np.sin(q)]; k=(p[:,0]*e_[:,1]-p[:,1]*e_[:,0])/(d_[:,0]*e_[:,1]-d_[:,1]*e_[:,0]); return k
    rg_,rh=ray_(g),ray_(H); D_=np.c_[np.cos(th),np.sin(th)]; P3=lambda q,d:C+q[:,:1]*e+q[:,1:]*w-n*np.reshape(d,(-1,1))
    S=[P3(mid+D_*(rg_+o)[:,None],np.full(M,d)) for o,d in ((-1,1.2),(1.2,.6),(2,-2),(3.4,-5.5))]+[P3(mid+D_*(rh+o)[:,None],np.full(M,d)) for o,d in ((-2.6,-7.4),(-1.,-6.6),(0,-4.6),(.6,0),(.4,6))]; V,F=grid(np.array(S),True); add('mirror_shell',*tri((V,F),n),None,None,42)
    h0=mid+D_*rh[:,None]; ai,ao=h0[:,0].min(),h0[:,0].max(); zc=803-C[2]; ua=(h0[:,0]-ai)/(ao-ai); S=[]
    for t in (0,.03,.08,.15,.25,.37,.5,.63,.75,.85,.92,.97,1):
        W_=(ao-ai)*(1-t**1.7)**.7+16*t; f=(1-t**2.4)**.62; dz=h0[:,1]-zc; b=np.where(dz>0,zc+dz*f+8*t,zc+dz*max(1-t*7,.06)); a=ai-94*t+ua*W_-1.2*(ss(t,0,.05)); S.append(P3(np.c_[a,b],8+(64*np.sin(t*np.pi/2)+58*np.sin(np.pi*t**.8)*ua*(1-ua)*2+20*ua*np.sin(np.pi*min(t*1.2,1)))))
    S=np.array(S); S=np.r_[S,S[-1:].mean(1,keepdims=True)+(S[-1:]-S[-1:].mean(1,keepdims=True))*.02]; V,F=grid(S,True); up=(h0[:,1]-h0[:,1].min())/np.ptp(h0[:,1]); j=np.arange(len(F))%M; nn=(up[j]>.80)
    V,F=tri((V,F),(0,-1,0)); j=np.r_[np.arange(M*(len(S)-1)),np.arange(M*(len(S)-1))]%M; nn=(up[j]>.80); add('mirror_cap',V,F[nn],None,None,42); add('mirror_shell',V,F[~nn],None,None,42)
    a,b,c_=np.array([800.,-921,786.5]),np.array([876.,-845,788]),np.array([908.,-835,773]); seg=lambda Q,a,b,h,t:(lambda v:rbox(loc(Q,(a+b)/2,np.stack([v,nz(np.cross(v,(0,0,1))),np.cross(nz(np.cross(v,(0,0,1))),v)],1)),(np.linalg.norm(a-b)+14,t,h),7))(nz(b-a))
    add('mirror_cap',*mesh(lambda Q:smin(seg(Q,a,b,27,38),seg(Q,b,c_,24,30),10),(785,-945,745),(935,-810,812),4,.45))
    return O

def parts():
    O=[]; F,pods=door(FRONT); R,_=door(REAR); W=F+R+window(0)+window(1)+quarter()+mirror()
    # dark backing between and behind the doors, so that no seam shows daylight
    V,T=grid(np.array([[(xg(max(z,784))+14,a+(b-a)*k,z) for z,a,b in ((40,-150,170),(770,-150,170),(784,-60,154),(900,-22,166),(1000,8,176),(1080,30,186),(1175,52,196))] for k in (0,1)])); W.append(('cabin','gap',*tri((V,T),(-1,0,0)),None,None,60))
    V,T=grid(np.array([[(x,y,z) for x,z in ((729,50),(806,50),(806,250),(814,450),(814,768))] for y in (-1010,-700,-400,-145,170,500,800,1010)])); W.append(('cabin','gap',*tri((V,T),(-1,0,1)),None,None,60))
    def put(s,L):
        for n,m,V,T,N,uv,deg in L:
            V=np.asarray(V,float)*[s,1,1]
            u=uv
            if s<0 and m in('dec_doorsw','dec_doorbose'): u=np.array(uv,float); u[:,0]=_flip(m,u)
            O.append((n,m,V,np.asarray(T)[:,::-1] if s<0 else T,None if N is None else np.asarray(N)*[s,1,1],u,deg))
    for s in (1,-1): put(s,W); put(s,pods[0] if s>0 else pods[1])
    return O
def _flip(m,u):       # writing must not end up mirrored on the other side: turn it inside its own field of the picture
    if m!='dec_doorsw': return 1-u[:,0]
    k=np.floor(np.clip(u[:,0],.5001,.9999)*4)/4; return np.where(u[:,0].max()<=.5,.5-u[:,0],2*np.where(u[:,0].min()>=.7499,.75,.5)+.25-u[:,0])
