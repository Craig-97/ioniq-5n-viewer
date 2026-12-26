"""Roads round the circuit that can be driven in free roam, and the kart track: measured outlines (data/roads.npz, read off the brightness of the laser survey), measured heights, painted lines.
Like the pit lane they are part of the road mesh, not a sheet on the grass."""
import os
from layout import *
_D=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/roads.npz'))
def _resample(P,st,closed):
    P=np.asarray(P,float); P=np.r_[P,P[:1]] if closed else P; u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; m=int(round(u[-1]/st)); q=np.linspace(0,u[-1],m+1); q=q[:-1] if closed else q; return np.stack([np.interp(q,u,P[:,i]) for i in(0,1)],1),q,u[-1]
class Road:
    def __init__(s,name,P,hw,st,sig,closed=False,lines=(),code=None):
        s.code=code; s.name=name; s.closed=closed; m0=len(P); C,s.u,s.len=_resample(P,st,closed); s.C=C; md='wrap' if closed else 'nearest'; w=np.broadcast_to(np.asarray(hw,float),(m0,)); s.hw=np.interp(np.linspace(0,1,len(C)),np.linspace(0,1,m0),w)
        t=np.gradient(np.r_[C[-1:],C,C[:1]],axis=0)[1:-1] if closed else np.gradient(C,axis=0); s.T=t/np.hypot(*t.T)[:,None]; s.N=np.stack([s.T[:,1],-s.T[:,0]],1)                    # N: to the left
        Y=np.stack([np.mean([terrain(*(C+s.N*(s.hw*f+o)[:,None]).T)-Y0 for o in(-.4,0,.4)],0) for f in(-.86,0,.86)],1); Y=G1(median_filter(Y,(5,1),mode=md),sig/(s.len/len(C)),axis=0,mode=md); s.Y=Y[:,1]; s.b=(Y[:,2]-Y[:,0])/(1.72*s.hw); s.c=((Y[:,2]+Y[:,0])/2-Y[:,1])/(.86*s.hw)**2; s.lines=lines
        a,b=C+s.N*s.hw[:,None],C-s.N*s.hw[:,None]; s.poly=(Polygon(a).symmetric_difference(Polygon(b)) if closed else Polygon(np.r_[a,b[::-1]])).buffer(0)
    def y(s,i,l): return s.Y[i]+s.b[i]*l+s.c[i]*l*l
    def mesh(s,snap):
        """V, F, track, map and the outer edge.  Bands across the road; every painted band has corners of its own, so that paint ends sharply"""
        m=len(s.C); i=np.arange(m); bands=[]; cut=sorted([(a,b,k,d) for a,b,k,d in s.lines],key=lambda q:q[0](s.hw)[0]); lo=-s.hw; Z=np.zeros(m)
        for a,b,k,d in cut: bands.append((lo,a(s.hw),0,None)); bands.append((a(s.hw),b(s.hw),k,d)); lo=b(s.hw)
        bands.append((lo,s.hw,0,None)); V=[];A=[];F=[];n0=0; j=np.arange(m if s.closed else m-1); j1=(j+1)%m
        for a,b,k,d in bands:
            sub=np.linspace(0,1,2 if np.max(b-a)<1 else 4 if s.code is None else 8)
            for f0,f1 in zip(sub[:-1],sub[1:]):
                p,q=a+(b-a)*f0,a+(b-a)*f1; on=np.ones(len(j),bool) if d is None else ((s.u[j]%d[0])<d[1])&(s.u[j]<(d[2] if len(d)>2 else 1e9))
                for code,kk in((k,on),(0,~on)):
                    if not kk.any(): continue
                    for l in(p,q): P=s.C+s.N*l[:,None]; V.append(np.c_[P[:,0],s.y(i,l),P[:,1]]); A.append(np.c_[l,s.u,np.full(m,float(code)) if s.code is None else s.code(s.u,l/s.hw)])
                    r=n0; g=n0+m; F.append(np.stack([np.c_[r+j[kk],g+j[kk],r+j1[kk]],np.c_[g+j[kk],g+j1[kk],r+j1[kk]]],1).reshape(-1,3)); n0+=2*m
        V=snap(np.concatenate(V)); A=np.concatenate(A); F=np.concatenate(F); p,q,r=V[F[:,0]],V[F[:,1]],V[F[:,2]]; ny=(q[:,2]-p[:,2])*(r[:,0]-p[:,0])-(q[:,0]-p[:,0])*(r[:,2]-p[:,2]); F=np.where((ny<0)[:,None],F[:,::-1],F)
        ls=A[:,0]*(.25 if s.code is None else 1.); tr=np.c_[ls,A[:,1]+(4000. if s.code is None else 0.),np.abs(ls)+6. if s.code is None else np.abs(ls)*0+3.,A[:,2]+(0. if s.code is None else 1000.)]; w=lambda v,k:np.abs((v/k)%2-1)*k                                   # tone: a clean piece of the way out of the pits, to and fro
        from pit import XC,XS,LAT0,LATW
        mp=np.c_[(2048+6+np.clip((9.6+A[:,0]*.18-LAT0)/LATW,0,1)*500)/3072,(8+np.clip((L+118+w(A[:,1],60.)-XC-XS)/XS,0,1)*2032)/2048] if False else np.c_[(2048+512+6+np.clip((9.6+A[:,0]*.18-LAT0)/LATW,0,1)*500)/3072,(8+np.clip((L+118+w(A[:,1],60.)-XC-XS)/XS,0,1)*2032)/2048]
        e=[np.c_[(s.C+s.N*l[:,None])[:,0],s.y(i,l),(s.C+s.N*l[:,None])[:,1]] for l in(-s.hw,s.hw)]
        if not s.closed:
            for k in(0,m-1): l=np.linspace(-1,1,5)[1:-1]*s.hw[k]; P=s.C[k]+s.N[k]*l[:,None]; e.append(np.c_[P[:,0],s.y(k,l),P[:,1]])
        return V,F,tr.astype(np.float32),mp.astype(np.float32),snap(np.concatenate(e))
W_=.10
def edge(sg,off=.14,w=W_): return (lambda h:-h+off,lambda h:-h+off+w) if sg<0 else (lambda h:h-off-w,lambda h:h-off)
def mid(w=W_): return (lambda h:0*h-w/2,lambda h:0*h+w/2)
_a=_D['a823_C'].astype(float); _k=(np.abs(_a-[45,150]).max(1)<511.2); _a=_a[_k]
_d=_D['drive_C'].astype(float); _d=_d[np.hypot(*(_d[:,None]-_a[None]).transpose(2,0,1)).min(1)>3.6]
KARTR=Road('kart',_D['kart_C'],_D['kart_hw'],1.,2.0,True,[(*edge(-1),12,None),(*edge(1),12,None)])
A823=Road('a823',_a,2.95,3.,7.,False,[(*edge(-1,.22),12,None),(*mid(),12,(9.,3.)),(*edge(1,.22),12,None)])      # broken line down the middle, a line along each edge; the bits of paint are typical of such a road, only the middle one can be seen in the survey
# the drive up from the A823: three lanes, 8.7 m between the edges of the tarmac in the survey; past the bend only the old lane is left, the new tarmac beside it is hard standing
_u=np.r_[0,np.cumsum(np.hypot(*np.diff(_d,axis=0).T))]; DRIVE_END=250.; _g=np.clip((272-_u)/16,0,1); _t=np.gradient(_d,axis=0); _t/=np.hypot(*_t.T)[:,None]; _d=_d+np.stack([_t[:,1],-_t[:,0]],1)*(.10*_g+.30*(1-_g))[:,None]
YL=[(*edge(sg,o_,.075),8,(1e5,1e5,DRIVE_END)) for sg in(-1,1) for o_ in(.22,.42)]; LANE=[((lambda h,x=x:0*h+x-.06),(lambda h,x=x:0*h+x+.06),12,(9.,5.5,DRIVE_END)) for x in(-1.45,1.45)]
DRIVE=Road('drive',_d,3.0+1.33*_g,2.,5.,False,YL+LANE)
# The rally stage on the hillside inside the lap: the middle of the road and its width followed on Knockhill's own drone photograph after laying that over the laser survey; heights from the survey.
# What the surface is where: 20 old pale tarmac with dust on it, 22 loose gravel, 24 mud, 26 standing water, and everything between.  Knockhill says "mainly tarmac with some gravel" and shows one splash;
# the splash lies where the ditch crosses the road, mud beside it and under the trees; which bends are gravel is an estimate.
_R=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/rally.npz')); SPLASH=(303.,319.)
GRAV=((138.,262.),(536.,704.)); MUD=((292.,346.),(772.,872.))
def surface(u,f):
    ramp=lambda a,b,w:np.clip((u-a)/w+.5,0,1)*np.clip((b-u)/w+.5,0,1); k=np.zeros(len(u)); g=0*k
    for a,b in GRAV: k=np.maximum(k,2*ramp(a,b,9.))
    for a,b in MUD: k=np.maximum(k,4*ramp(a,b,11.))
    k=np.maximum(k,6*ramp(*SPLASH,7.)*np.clip((1.06-np.abs(f))/.34,0,1)); e=np.clip((np.abs(f)-.70)/.30,0,1); w=.5+.5*np.sin(u*.21)*np.sin(u*.083+1.); return 20.+np.where(k<2,k+(2-k)*e*(.35+.6*w),k)          # stones lie along the edges
_u=np.arange(len(_R['C'])); _wide=lambda a,b,w,r:w*np.clip((_u-a)/r,0,1)*np.clip((b-_u)/r,0,1)          # at the splash the road opens out (pictures)
RALLY=Road('rally',_R['C'],np.clip(_R['hw'],2.5,3.3)+_wide(292,334,1.6,14.),1.5,2.,True,(),surface)
_px=lambda *p:LineString(np.array(p,float)/4+[-460,90])
# the other ways across the hillside, off the same photograph: dark, loose, not part of the stage
LINKS=[_px((655,112),(600,85),(545,60),(500,40)).buffer(2.6),_px((612,232),(575,320),(545,385)).buffer(3.),_px((1018,240),(1035,300),(1055,360),(1068,398),(1078,470),(1090,560),(1102,640),(1100,720),(1088,800)).buffer(2.4),
    _px((605,240),(760,282),(960,330)).buffer(1.5),_px((560,380),(700,395),(890,415)).buffer(1.5),_px((520,480),(700,492),(890,484)).buffer(1.6),_px((510,232),(430,212),(340,240),(250,290),(235,330)).buffer(2.),_px((235,330),(238,540)).buffer(1.9),_px((240,540),(330,522),(400,516),(478,530)).buffer(2.4),_px((1082,480),(1220,440)).buffer(1.8),_px((300,915),(420,918),(700,912),(1070,892)).buffer(1.5),_px((460,920),(492,960),(505,1030)).buffer(1.6)]
YARD=[_px((830,95),(900,150),(980,205),(1050,290),(1150,380),(1230,440)).buffer(5.5),_px((1010,225),(1050,290)).buffer(5.)]
STAGE=Polygon([(-404,95),(-262,95),(-215,130),(-150,190),(-150,392),(-404,392)])
ALL=[KARTR,A823,DRIVE,RALLY]
_r=None
def region():
    global _r
    if _r is None: _r=unary_union([r.poly for r in ALL])
    return _r
def paved(): return unary_union([r.poly for r in ALL if r is not RALLY])
def kp(u,off,sd):
    """point off metres outside the kart track's edge; sd 1: outer edge of the big loop"""
    K=KARTR; u=np.atleast_1d(np.asarray(u,float))%K.len; i=np.arange(len(K.C)+1); q=u/K.len*len(K.C); f=lambda a:np.stack([np.interp(q,i,np.r_[a[:,j],a[0,j]]) for j in(0,1)],1); C_=f(K.C); N_=f(K.N); w=np.interp(q,i,np.r_[K.hw,K.hw[0]]); return C_+N_*((w+off)*sd)[:,None]
# kart track, read off the aerial photograph: where the tyre walls outside the two eastern hairpins stand (place along the lap, metres from the edge), and the red and white kerbs inside the corners (from, to, side)
T1=[(121,1.),(135,1.1),(140,2.2),(144,3.6),(149,3.8),(157,2.4),(167,2.3),(171,1.6)]; T3=[(280,1.),(286,1.7),(296,2.7),(303,2.),(318,1.7),(330,1.1),(418,1.1),(425,3.6)]
KERBS=[(140,151,-1),(285,298,-1),(-4,4,-1),(219,232,1)]
def kwid(a,b): return lambda u:1.25*np.sin(np.pi*np.clip((u-a)/(b-a),.04,.96))**.6
def band(us,lo,hi,sd): return Polygon(np.r_[np.array([kp([u],lo,sd)[0] for u in us]),np.array([kp([u],hi(u),sd)[0] for u in us])[::-1]]).buffer(0)
def runoff(more=0.): return [band(np.arange(T[0][0],T[-1][0]+.1,1.),-more,lambda u,T=T:np.interp(u,*np.array(T,float).T)-.36+more,1) for T in(T1[2:],T3[:6])]
def kerbs(more=0.): return [band(np.arange(a,b+.1,.5),-more,lambda u,f=kwid(a,b):float(f(u))+more,sd) for a,b,sd in KERBS]
# hard standing seen in the survey: paddock 5, the skid pan, the mouths of the junctions, the loop of the kart pits
HARD=[Polygon([(-171,-171),(24.5,-158),(24.5,-131),(-171,-140)]),Polygon([(75.5,-123.5),(168,-134.5),(170.5,-107),(76,-107.5)]),Point(46,-326).buffer(9.5),Polygon([(-186,-196),(-170,-199),(-171.5,-186),(-171.5,-172),(-166,-150),(-165,-138),(-186,-138)]),Point(226,-174).buffer(6),
      Polygon([(80.4,-76.9),(80.5,-79),(76.5,-86.7),(74,-90),(62,-92),(50,-88),(49.5,-74),(50.5,-68),(52.5,-65),(56.5,-61.4),(62,-66),(66,-74),(74,-74)],[[(73.4,-79.4),(70,-81.),(66.6,-81.6),(62.8,-80.6),(59.3,-76.6),(57,-71),(56,-69),(54.3,-70.6),(53.6,-74.5),(54.2,-76.6),(56.8,-79.6),(61,-82.7),(64.7,-83.2),(69,-82.2)]]),
      Polygon([(74,-92),(98,-90),(97,-79),(74,-78)]),
      Polygon([(-208.6,-66),(-201.6,-66),(-202.2,-60),(-206.2,-35.2),(-211.4,-35.8),(-207.8,-60)]),      # the old way down to the track beside the clubhouse: tarmac up to the tyre stacks that close it (aerial view)
      Polygon([(68,-47),(76,-43),(100,-33),(126,-24),(170,-17),(170,-12),(126,-14.5),(100,-17.5),(68,-19)])]+runoff(.75)+kerbs(.45)

def dp(u,lat):
    """point beside the drive: metres from the A823, metres to the left of its middle as you drive in"""
    D=DRIVE; f=lambda a:np.array([np.interp(u,D.u,a[:,j]) for j in(0,1)]); return f(D.C)+f(D.N)*lat
BOARD=(dp(12,-7.),dp(15,-13.4)); GAP=(166.,178.)
CLEAR=[Polygon([dp(0,-5),dp(20,-5),dp(17.5,-16),dp(0,-16)]),Polygon([dp(2,5),dp(22,5),dp(22,8.6),dp(2,11)]),Polygon([dp(GAP[0]-1,-3),dp(GAP[1]+1,-3),dp(GAP[1]+3,-14),dp(GAP[0]-3,-14)]),LineString([dp(224,6.5),dp(200,6.5)]).buffer(1.6)]
