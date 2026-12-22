"""windscreen, A-pillar inner strip, roof ditch strips, antenna, side glass with its black trims, belt strip -> p_glass.pkl"""
from panels import *; from loops import rnd; from shapely.geometry import Polygon as Po,LineString as Ls,MultiPolygon; from shapely.ops import unary_union
import scr1,ba; from tri import C
S=pickle.load(open('skin.pkl','rb')); B,RF=S['body'],S['roof']; id_=lambda s,n:s['V'][np.array(s['ids'][n])]
# ---- side glass plane x = G(y,z)
E=[id_(B,n) for n in('dl1','dl2','belt')]; Q=np.vstack(E)
def TT(y,z): y,z=(np.asarray(y,float)-1700)/1000,(np.asarray(z,float)-900)/200; return np.stack([1+0*y,z,z*z,z**3,y,y*y,y*z,y*y*z],-1)
cG=np.linalg.lstsq(TT(Q[:,1],Q[:,2]),Q[:,0],rcond=None)[0]; G=lambda y,z:TT(y,z)@cG
def Gn(y,z): e=2.; n=np.stack([np.ones_like(y),-(G(y+e,z)-G(y-e,z))/2/e,-(G(y,z+e)-G(y,z-e))/2/e],-1); return unit(n)
def Gp(q,off=0.): q=np.asarray(q,float); return np.stack([G(q[:,0],q[:,1]),q[:,0],q[:,1]],1)+Gn(q[:,0],q[:,1])*np.broadcast_to(np.asarray(off,float),(len(q),))[:,None]
def onG(ph,q,sg=1,off=0.):
    o,d=ba.rays(C[ph],np.array(q,float)); d=d/np.linalg.norm(d,axis=1)[:,None]; o=o*[sg,1,1]; d=d*[sg,1,1]; t=(800-o[0])/d[:,0]
    for _ in range(30): p=o+d*t[:,None]; f=lambda p:p[:,0]-G(p[:,1],p[:,2])-off; g=f(p); t=t-g*2/(f(p+2*d)-g)
    return (o+d*t[:,None])[:,1:]
def gslab(poly,off,t,r=1.5,h=45.,k=2,back=False):
    """plate that follows the glass plane; polygon in (y,z), with holes"""
    out=[]
    for g in (poly.geoms if hasattr(poly,'geoms') else [poly]):
        if g.area<30: continue
        L=[ccw(np.array(g.exterior.coords)[:-1])]+[ccw(np.array(i.coords)[:-1])[::-1] for i in g.interiors]
        L=[resamp(np.vstack([l,l[:1]]),h=min(h,22))[:-1] for l in L]; v,f=tri2([offset(l,r) for l in L],h); out.append((Gp(v,off),f))
        for l in L:
            R=[Gp(offset(l,r*(1-np.sin(a))),off-r*(1-np.cos(a))) for a in np.linspace(0,np.pi/2,k+1)]+[Gp(l,off-t)]; V,F=grid(np.stack(R),cu=True); out.append((V,F[:,::-1]))
    return cat(out)
s34=lambda q:onG('S34',q)
FG=s34([(596,538),(620,527.5),(640,517),(660,507.5),(680,500),(700,494),(720,490),(740,487.5),(760,486.2),(812,485.5),(792.5,571),(597,578)])
RG=s34([(842.5,485),(900,486),(981,490),(1038,539.5),(1040.2,545),(1040.5,565.5),(838,570.5)])
GAP=s34([(826,476),(815,574)]); 
sailT,sailB=onG('S01',[(930.5,503.5),(936.3,531.5)])
def build(M):
    dlo=np.vstack([E[0][:,1:],E[1][1:,1:],E[2][1:,1:]]); D=Po(dlo).buffer(0); outer=D.buffer(-3.2)
    # sail line extended to the belt
    s0=sailT+(sailT-sailB)*.5; s1=sailB+(sailB-sailT)*3; front=Po([s0,s1,s1-[600,0],s0-[600,0]]); sail=outer.intersection(front).buffer(-1.)
    fg=Po(rnd(FG,[2,1,1,1,1,1,1,1,1,12,8,8])).buffer(0).difference(Po([s0+[5.5,0],s1+[5.5,0],s1-[600,0],s0-[600,0]])); rg=Po(rnd(RG,[8,1,12,20,6,8,8])).buffer(0)
    g0,g1=GAP; dg=(g1-g0)/np.linalg.norm(g1-g0); gap=Ls([g0-dg*60,g1+dg*60]).buffer(2.,cap_style=2)
    # belt strip: lower part of the frame, crowned
    bl=E[2][:,1:]; bl=bl[np.argsort(bl[:,0])]; up=bl.copy(); up[:,1]+=np.interp(bl[:,0],[560,1700,2900],[19,17,15]); belt=Po(np.vstack([bl-[0,40],up[::-1]]))
    # panes: a little larger than the daylight, tinted
    M.add('glass_out','x_glass_s',*gslab(fg.buffer(9),-5.,.1,.1,60),mir=True); M.add('glass_out','x_glass_r',*gslab(rg.buffer(9),-5.,.1,.1,60),mir=True)
    fr=outer.difference(fg.buffer(1.)).difference(rg.buffer(1.)).difference(front.buffer(1.)).difference(belt)
    # outer moulding and inner run channel round the panes, black panels on the B-pillar and in the rear corner
    top=outer.difference(outer.buffer(-13)); c0=RG[1][1]
    bp=Po([FG[9]+[2,-1],RG[0]-[2,1],RG[6]-[2,0],FG[10]+[2,0]]).buffer(0); rc=Po([RG[2]+[4,2],RG[3]+[3,1],RG[4]+[2.5,0],RG[5]+[2.5,-30],RG[5]+[900,-30],RG[2]+[900,2]]).buffer(0).intersection(outer.buffer(-11)).difference(belt.buffer(1))
    chan=fr.difference(top.buffer(.8)).difference(bp.buffer(1.2)).difference(rc.buffer(1.2)); 
    M.add('shell','x_gloss',*gslab(top.difference(belt.buffer(.6)).difference(front.buffer(1.)).difference(gap),0.,9,2.2,40),mir=True,deg=50)
    M.add('shell','x_black',*gslab(chan.difference(gap),-3.2,8,1.,40),mir=True)
    M.add('shell','x_gloss',*gslab(bp.difference(gap).difference(belt.buffer(.6)),-2.,8,1.,60),mir=True)
    M.add('shell','x_gloss',*gslab(rc,-1.6,8,1.2,60),mir=True)
    M.add('shell','x_black',*gslab(sail.difference(belt.buffer(.6)),-1.5,9,2.2,40),mir=True,deg=50)
    # dark layer behind the gaps
    M.add('shell','x_dark',*gslab(D.buffer(6).difference(fg.buffer(3)).difference(rg.buffer(3)),-9.5,.1,.1,70),mir=True)
    # belt strip
    y0,y1=GAP[1][0]-2.2,GAP[1][0]+2.2; a0=np.interp(sailB[0]-40,bl[:,0],bl[:,1])
    for lo,hi in ((bl[0,0]+5,y0),(y1,bl[-1,0]-7)):
        y=np.linspace(lo,hi,int((hi-lo)/28)+2); z=np.interp(y,bl[:,0],bl[:,1])+3.3; w=np.interp(y,[560,1700,2900],[15.5,13.5,11.5]); prof=[(0,-9),(0,-1.4),(.05,.4),(.2,1.7),(.5,2.4),(.8,1.8),(.94,.4),(1,-1.4),(1,-9)]
        R=np.array([Gp(np.stack([y,z+w*a],1),o) for a,o in prof]); v,f=grid(R); M.add('shell','x_gloss',v,f,mir=True,deg=70,flip=(np.cross(R[4][1]-R[4][0],R[5][0]-R[4][0])[0]<0))
        for i,fl in ((0,False),(-1,True)): q=R[:,i]; M.add('shell','x_gloss',np.vstack([q.mean(0)[None],q]),np.stack([np.zeros(len(q)-1,int),np.arange(1,len(q)),np.arange(2,len(q)+1)],1),mir=True,flip=fl)
    screen(M); ditch(M); antenna(M)
def screen(M):
    c=scr1.c; Z=lambda x,y:scr1.T(np.stack([x,y,0*x],1))@c; pin=scr1.pin; pin=pin[np.argsort(pin[:,1])]; rf=scr1.rfE; rf=rf[np.argsort(rf[:,0])]; bn=scr1.bn; bn=bn[np.argsort(bn[:,0])]
    lim=lambda y:np.interp(y,pin[:,1],pin[:,0]); 
    def W(q,off=0.): x,y=q.T; e=2.; n=unit(np.stack([-(Z(x+e,y)-Z(x-e,y))/2/e,-(Z(x,y+e)-Z(x,y-e))/2/e,1+0*x],1)); return np.stack([x,y,Z(x,y)],1)+n*np.broadcast_to(off,(len(q),))[:,None]
    ys=np.linspace(478,1094,26); side=np.stack([lim(ys)-5.5,ys],1); xs=np.linspace(lim(1094.)-6,0,18); topl=np.stack([xs,np.interp(xs,rf[:,0],rf[:,1])-4.5],1); xb=np.linspace(0,lim(478.)-6,22); bot=np.stack([xb,np.interp(xb,bn[:,0],bn[:,1])+np.interp(xb,[0,600,760],[24,24,30])],1); 
    H=np.vstack([bot[:-1],side,topl[1:]]); full=Po(np.vstack([H,(H*[-1,1])[::-1]])).buffer(0)
    D=pickle.load(open('scr1.pkl','rb')); f1=np.abs(D['f1'])[:,:2]
    db=np.array([(0,273),(120,277.5),(234,290.5),(345,319.5),(451,351),(561,388),(640,425)]); u_=np.linspace(0,640,15); db=np.vstack([np.stack([u_,np.polyval(np.polyfit(np.r_[-db[::-1,0],db[:,0]],np.r_[db[::-1,1],db[:,1]],4),u_)],1),[(690,462),(714,498),(724,540)]]); ds=np.stack([lim(np.linspace(580,985,14))-np.linspace(24,21,14),np.linspace(580,985,14)],1); dt=[(xs_,np.interp(xs_,rf[:,0],rf[:,1])-58) for xs_ in np.linspace(585,0,14)]; h=np.vstack([db,ds,[(630,1016),(616,1030)],dt]); day=Po(np.vstack([h,(h*[-1,1])[::-1]])).buffer(0)
    hs=scr1.onz('S40',[(753,316.5),(781.7,343),(787.5,332.5),(804,338),(818,333),(796,303)],-1); print('screen housing',hs.round().tolist())
    hous=Po([(-160,1010),(-160,980),(-100,868),(100,868),(160,980),(160,1010)]); day=day.difference(hous)
    def lay(poly,off,h):
        L=[ccw(np.array(poly.exterior.coords)[:-1])]+[ccw(np.array(i.coords)[:-1])[::-1] for i in poly.interiors]; L=[resamp(np.vstack([l,l[:1]]),h=30)[:-1] for l in L]; v,f=tri2(L,h); return W(v,off),f
    M.add('glass_out','x_glass_f',*lay(full,0.,60)); M.add('shell','x_frit',*lay(full.buffer(-2).difference(day),-1.2,60)); M.add('shell','x_frit',*[a if i==0 else a[:,::-1] for i,a in enumerate(lay(full.buffer(-2).difference(day),-5.,60))])
    # rubber round the glass
    p=np.vstack([bot[::-1][:0],side]); r=W(p,0); t=unit(np.gradient(r,axis=0)); u=np.array([1.,0,0]); v,f=grid(np.array([r+[-1,0,-2],r+[.5,0,-1.5],r+[7,0,-2.5],r+[7,0,-14]])); M.add('shell','x_rubber',v,f,mir=True,deg=60,flip=False)
    q=np.vstack([topl,(topl*[-1,1])[::-1][1:]]); r=W(q,0); v,f=grid(np.array([r+[0,-1,-2],r+[0,1,-2.5],r+[0,9,-3.],r+[0,9,-14]])); M.add('shell','x_rubber',v,f,deg=60,flip=True)
    # cowl strip between glass and bonnet
    b=np.vstack([bot,[[pin[0,0]-4,pin[0,1]+6]]]); b=np.vstack([(b*[-1,1])[::-1][:-1],b]); g=W(b,0); bb=np.stack([b[:,0],np.interp(np.abs(b[:,0]),bn[:,0],bn[:,1]),np.interp(np.abs(b[:,0]),bn[:,0],bn[:,2])],1); 
    v,f=grid(np.array([g+[0,14,0],g+[0,6,3.4],g+[0,-1,3.8],g+[0,-4,2.4],g*.5+bb*.5+[0,0,-7],bb+[0,-6,-17],bb+[0,-22,-17]])); M.add('shell','x_black',v,f,deg=45,flip=np.cross(v[1]-v[0],v[len(b)]-v[0])[2]<0)
    # A-pillar inner strip in body colour
    pil=id_(B,'pil'); pil=pil[np.argsort(pil[:,1])]; n=40; a=resamp(pil,n=n); i_=resamp(np.vstack([pin[pin[:,1]<pil[-1,1]-14],[scr1.pin[scr1.pin[:,1].argmax()]]]),n=n); w=i_-a; L=np.linalg.norm(w,axis=1)[:,None]; w=w/np.maximum(L,1); tn=unit(np.gradient(a,axis=0)); nn=unit(np.cross(tn,w)); nn*=np.sign(nn[:,2:]); g=np.minimum(3.2,L*.3); A=a+w*g
    R=[A-nn*10,A-nn*1.4,A+w*.5-nn*.4,A+w*1.6,A+w*np.maximum(L-g-1.6,1.7)-nn*.3,i_-w*.5-nn*.8,i_-nn*2,i_-nn*13]; v,f=grid(np.array(R)); M.add('shell','x_paint',v,f,mir=True,deg=50,flip=np.cross(R[4][1]-R[4][0],R[4][0]-R[3][0])[2]>0)
    for i in (0,-1): q=np.array([r[i] for r in R]); f=np.array([(0,k,k+1) for k in range(1,len(q)-1)]); M.add('shell','x_paint',q,np.vstack([f,f[:,::-1]]),mir=True)
    v,f=grid(np.array([a-nn*11-w*6,a-nn*11+w*10])); M.add('shell','x_dark',v,np.vstack([f,f[:,::-1]]),mir=True,deg=1)
def ditch(M):
    a,b=id_(RF,'dit1'),id_(B,'dit2'); a=a[np.argsort(a[:,1])]; b=b[np.argsort(b[:,1])]; n=64; y=np.linspace(max(a[0,1],b[0,1])+3,min(a[-1,1],b[-1,1])-2,n); a,b=[np.stack([np.interp(y,q[:,1],q[:,0]),y,np.interp(y,q[:,1],q[:,2])],1) for q in(a,b)]
    w=b-a; L=np.linalg.norm(w,axis=1)[:,None]; w/=L; tn=unit(np.gradient(a,axis=0)); nn=unit(np.cross(w,tn)); nn*=np.sign(nn[:,2:]); P=[a+w*3-nn*12,a+w*3-nn*4.5,a+w*4.2-nn*3.4,a+w*8-nn*2.6,a+w*L*.5-nn*2.2,b-w*8-nn*2.6,b-w*4.2-nn*3.4,b-w*3-nn*4.5,b-w*3-nn*12]
    v,f=grid(np.array(P)); fl=np.cross(P[4][1]-P[4][0],P[5][0]-P[4][0])[2]<0; M.add('shell','x_black',v,f,mir=True,deg=50,flip=fl); v,f=grid(np.array([a-w*4-nn*12.5,b+w*4-nn*12.5])); M.add('shell','x_dark',v,np.vstack([f,f[:,::-1]]),mir=True,deg=1)
    for i,s in((0,1),(-1,-1)): q=np.array([p[i] for p in P]); f=np.array([(0,k,k+1) for k in range(1,len(q)-1)]); M.add('shell','x_black',q,np.vstack([f,f[:,::-1]]),mir=True)
def antenna(M):
    """shark fin: foot 2533-2678, tip (2669,1272); sections by height"""
    zr=lambda y:np.interp(y,[2525,2690],[1225.5,1213]); n=26; R=[]
    for h,y0,y1,w,pw in ((-3,2531,2680,33,.62),(1.5,2531,2680,33,.62),(5,2535,2678.5,30,.6),(12,2552,2677,23,.58),(24,2580,2675.5,15.5,.56),(38,2610,2674.5,10.5,.55),(48,2634,2674,7.5,.55),(54,2650,2673,5,.55),(57.5,2660,2671.5,2.6,.6)):
        t=np.linspace(0,1,n); s=t**1.6; yy=y0+(y1-y0)*s; hw=w*(np.sin(np.pi*np.clip(s,0,1)**.55)**pw)*np.where(s>.8,1,1); hw[-1]=w*.0; hw[0]=0; z=zr(yy)+h; R.append(np.vstack([np.stack([hw,yy,z],1),np.stack([-hw[1:-1],yy[1:-1],z[1:-1]],1)[::-1]]))
    V,F=grid(np.array(R),cu=True); e=len(V)-len(R[-1]); V=np.vstack([V,[R[-1].mean(0)+[0,0,1.2]]]); m=len(R[-1]); F=np.vstack([F,np.stack([e+np.arange(m),e+(np.arange(m)+1)%m,np.full(m,len(V)-1)],1)]); a,b,c=V[F[len(F)//3]]; 
    vol=np.einsum('ij,ij->i',V[F[:,0]]-V.mean(0),np.cross(V[F[:,1]]-V.mean(0),V[F[:,2]]-V.mean(0))).sum(); M.add('shell','x_gloss',V,F if vol>0 else F[:,::-1],deg=50)
if __name__=='__main__':
    M=Model(); build(M); pickle.dump(M.P,open('p_glass.pkl','wb')); print(sum(len(p[3]) for p in M.P),'tris',sorted({p[1] for p in M.P}))
