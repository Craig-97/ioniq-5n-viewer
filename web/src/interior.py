"""Rough IONIQ 5 N cabin for judging the camera's view (left-hand drive as drawn; the page mirrors it).
Car axes, mm: X car left from the centre line, Y rearward, Z up from the seat's floor plane, same Y/Z origin as the seat model.
Scale from the official interior photograph: wheel 365 mm, 12.3 in screens, 24 mm lens."""
import numpy as np,trimesh,sys; from glbw import *
R0=np.radians; Y=lambda A:np.stack([A[:,0],A[:,2],-A[:,1]],1)*.001
P={}     # material -> list of (V,F,sharpdeg)
def add(m,V,F,deg=32): P.setdefault(m,[]).append((np.asarray(V,float),np.asarray(F,int),deg))
EYE=np.array([0.,-150,760])
def face(V,F,to=EYE):
    """turn an open sheet so that its area-weighted normals look toward the point"""
    c=V[F].mean(1); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return F if ((np.asarray(to)-c)*n).sum()>0 else F[:,::-1]
def grid(S,closed=False,flip=False):
    S=np.asarray(S,float); m,n=S.shape[:2]; F=[]; N=n if closed else n-1
    for i in range(m-1):
        for j in range(N): a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; F+=[(a,b,c),(a,c,d)]
    F=np.array(F); return S.reshape(-1,3),(F[:,::-1] if flip else F)
def solid(S):
    V,F=grid(S,True); n=len(S[0]); k=len(V); V=np.r_[V,[np.mean(S[0],0)],[np.mean(S[-1],0)]]; F=np.r_[F,[(k,(j+1)%n,j) for j in range(n)],[(k+1,k-n+j,k-n+(j+1)%n) for j in range(n)]]
    m=trimesh.Trimesh(V,F,process=False); return V,(F[:,::-1] if m.volume<0 else F)
def rrect(w,h,r,n=5):
    r=min(r,w/2-.01,h/2-.01); P_=[]
    for cx,cy,a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for t in np.linspace(0,90,n): P_.append((cx+r*np.cos(R0(a+t)),cy+r*np.sin(R0(a+t))))
    return np.array(P_)
def Rm(rx=0,ry=0,rz=0): return trimesh.transformations.euler_matrix(R0(rx),R0(ry),R0(rz))[:3,:3]
def box(m,c,s,r=12,b=4,rot=(0,0,0),axis='z',deg=32,taper=1.):
    """rounded box; axis = the short direction, along which it is bevelled"""
    w,h,d={'z':(s[0],s[1],s[2]),'y':(s[0],s[2],s[1]),'x':(s[1],s[2],s[0])}[axis]; L=[]
    for z,i in [(-d/2+b*(1-np.cos(R0(t))),b*(1-np.sin(R0(t)))) for t in (0,30,60,90)]+[(d/2-b*(1-np.cos(R0(t))),b*(1-np.sin(R0(t)))) for t in (90,60,30,0)]:
        k=1+(taper-1)*(z/d+.5); q=rrect((w-2*i)*k,(h-2*i)*k,max(r-i,.5)); L.append(np.c_[q,np.full(len(q),z)])
    L=np.array(L); L={'z':L,'y':np.stack([L[...,0],-L[...,2],L[...,1]],-1),'x':np.stack([L[...,2],L[...,0],L[...,1]],-1)}[axis]; V,F=solid(L); add(m,V@Rm(*rot).T+np.array(c),F,deg)
def tube(m,path,r,n=12,closed=False,flat=1.,up=(0,0,1)):
    p=np.asarray(path,float); t=np.roll(p,-1,0)-np.roll(p,1,0)
    if not closed: t[0]=p[1]-p[0]; t[-1]=p[-1]-p[-2]
    t/=np.linalg.norm(t,axis=1)[:,None]; u=np.asarray(up,float); b=np.cross(t,u); b/=np.linalg.norm(b,axis=1)[:,None]+1e-9; w=np.cross(b,t); a=np.linspace(0,2*np.pi,n,endpoint=False); r=np.broadcast_to(r,(len(p),))
    S=p[:,None]+r[:,None,None]*(b[:,None]*np.cos(a)[None,:,None]+flat*w[:,None]*np.sin(a)[None,:,None])
    if closed: V,F=grid(np.r_[S,S[:1]],True); F=F if trimesh.Trimesh(V,F,process=False).volume>0 else F[:,::-1]
    else: V,F=solid(S)
    add(m,V,F,60)
def sweepx(m,sec,xs,mod=None,flip=False,deg=32,up=(0,-150,1500)):
    S=[[ (x,*(mod(x,i,q) if mod else q)) for i,q in enumerate(sec)] for x in xs]; V,F=grid(S,flip=flip); add(m,V,face(V,F,up),deg)
HW=733
# ---------------- dash
xs=np.r_[-HW,np.linspace(-700,700,29),HW]
top=[(-1330,722),(-1240,742),(-1120,752),(-1010,753),(-950,750),(-925,742),(-912,728)]
sweepx('soft',top,xs,lambda x,i,q:(q[0]+60*(abs(x)/HW)**3,q[1]-14*(abs(x)/HW)**4),True)
mid=[(-912,728),(-912,700),(-920,694),(-921,655),(-912,648)]; sweepx('gloss',mid,xs,up=(0,1500,700),mod=lambda x,i,q:(q[0]+60*(abs(x)/HW)**3,q[1]-14*(abs(x)/HW)**4))
for z in (689,680,671,662): sweepx('hard',[(-918,z+3),(-908,z+2),(-908,z-2),(-918,z-3)],np.linspace(-680,-160,14),up=(0,1500,700),mod=lambda x,i,q:(q[0]+60*(abs(x)/HW)**3,q[1]-14*(abs(x)/HW)**4))
low=[(-912,648),(-880,640),(-866,622),(-864,590),(-876,566),(-905,540),(-930,500),(-960,440),(-1010,380),(-1090,330)]; sweepx('soft',low,xs,up=(0,1500,500),mod=lambda x,i,q:(q[0]+60*(abs(x)/HW)**3,q[1]-14*(abs(x)/HW)**4))
sweepx('carpet',[(-1090,335),(-1240,200),(-1300,60),(-1290,0),(-1000,0)],[-HW,0,HW],up=(0,500,900))
box('hard',(-420,-902,528),(330,6,3),3,1,axis='y')
# twin 12.3 in screens in one panel
box('gloss',(185,-905,722),(672,24,136),20,5,axis='y'); 
for x,mat in ((336,'screen_gauge'),(26,'screen_nav')):
    V=np.array([[x-146,-917+0,667],[x+146,-917,667],[x+146,-917,777],[x-146,-917,777]],float); V[:,1]=-892.4; F=face(V,np.array([[0,1,2],[0,2,3]])); add(mat,V,F)
box('satin',(185,-899,651),(690,10,5),2,1.5,axis='y')
# centre vents, hazard, climate bar
for z in (640,630,620): box('hard',(0,-862,z),(300,10,3),1.4,1,axis='y')
box('press_red',(0,-856,630),(24,5,20),4,1.5,axis='y'); box('soft',(10,-868,600),(372,40,26),12,8,axis='y')
box('gloss',(10,-866,560),(372,34,46),10,4,axis='y',rot=(-12,0,0)); V=np.array([[-166,0,-19],[186,0,-19],[186,0,19],[-166,0,19]],float)@Rm(-12).T+[0,-866+17.6,560+3.7]; add('screen_climate',V,face(V,np.array([[0,1,2],[0,2,3]])))
# ---------------- wheel
WC=np.array([371.,-709,690]); WR=Rm(22)      # rim plane leans 22 deg, top away from the driver
a=np.linspace(0,2*np.pi,72,endpoint=False); loc=np.stack([182*np.cos(a),0*a,np.where(np.sin(a)<-.86,-.86*182-6*(1-np.cos((np.sin(a)+.86)*6)),182*np.sin(a))],1)
def wheel(m,f):
    k=len(P.get(m,[])); f(); 
    for i in range(k,len(P[m])): V,F,d=P[m][i]; P[m][i]=(V@WR.T+WC,F,d)
wheel('wheel',lambda:tube('wheel',loc,16.5,14,True,1.1,(0,1,0)))
wheel('wheel',lambda:box('wheel',(0,14,4),(142,44,112),42,16,axis='y',taper=.86))
for s in (-1,1):
    wheel('gloss',lambda:box('gloss',(s*98,8,14),(84,16,40),10,5,axis='y')); wheel('satin',lambda:box('satin',(s*100,17,14),(56,3,24),5,1.2,axis='y'))
    wheel('satin',lambda:tube('satin',[(s*30,10,-46),(s*34,6,-100),(s*30,0,-160)],[13,12,11],10,flat=.6,up=(0,1,0)))
    wheel('hard',lambda:box('hard',(s*62,12,-58),(40,20,40),19.9,4,axis='y')); wheel('pblue',lambda:box('pblue',(s*62,22.5,-58),(33,2,33),16.4,.8,axis='y')); wheel('hard',lambda:box('hard',(s*62,24,-58),(27,2,27),13.4,.8,axis='y'))
    wheel('pblue' if s>0 else 'press_red',lambda:box('pblue' if s>0 else 'press_red',(s*86,-12,54),(56,5,26),9,2,axis='y'))
tube('hard',[(371,-730,682),(371,-900,618)],[52,64],20)
# N badge on the hub as two plates (as on the seat)
for dx in (-13,13): wheel('logo_white',lambda:box('logo_white',(dx,37.4,6),(9,1.6,20),1,.5,axis='y',rot=(0,14,0)))
wheel('logo_red',lambda:box('logo_red',(0,37.4,6),(8,1.6,24),1,.5,axis='y',rot=(0,-38,0)))
# ---------------- windscreen, pillars, roof
BL=np.array([HW,-1310.,728]); TL=np.array([606.,-610,1128]); 
def wind(u,v): # u -1..1 across, v 0 bottom..1 top
    b=BL*[u,1,1]+[0,-110*(1-u*u),10*(1-u*u)]; t=TL*[u,1,1]+[0,-55*(1-u*u),18*(1-u*u)]; q=b+(t-b)*v; q[2]+=22*np.sin(np.pi*v); return q
V,F=grid([[wind(u,v) for u in np.linspace(-1,1,17)] for v in np.linspace(0,1,7)]); add('glass',V,F,60)
sec=lambda s,u,v,q:q
for s in (-1,1):
    pl=[wind(s,v)+[s*8,14,-6] for v in np.linspace(-.03,1.02,9)]; tube('pillar',pl,[62,54,50,48,46,46,48,52,60],14,flat=.62,up=(s*.75,.45,.5))
    rail=[(s*606,-610,1118),(s*596,-420,1150),(s*588,-200,1166),(s*584,40,1172),(s*584,300,1168),(s*590,620,1146),(s*610,1000,1090)]; tube('headliner',rail,[56,50,46,46,48,50,56],14,flat=.8,up=(0,0,1))
    tube('hard_roof',[(s*592,-60,1132),(s*578,-30,1112),(s*578,110,1112),(s*592,140,1132)],[9,10,10,9],10,flat=.7)
    tube('pillar',[(s*590,300,1170),(s*640,285,1000),(s*690,265,820),(s*712,255,640),(s*716,250,0)],[52,54,62,74,80],14,flat=.45,up=(1,0,0))
    # belt with inflated trim
    tube('belt',[(s*600,262,1040),(s*640,238,900),(s*676,215,760)],[24,24,24],8,flat=.12,up=(1,0,0))
    # door: belt line, armrest, map pocket
    dsec=[(HW+22,776),(HW-2,782),(HW-22,770),(HW-30,735),(HW-34,680),(HW-30,640),(HW-62,612),(HW-92,600),(HW-96,580),(HW-78,560),(HW-40,540),(HW-34,430),(HW-60,330),(HW-66,200),(HW-20,120),(HW-10,0)]
    ys=np.linspace(-1010,230,15); S=[[(s*q[0],y,q[1]+(14 if i<5 else 0)*((y-230)/1240)*-1*.0) for i,q in enumerate(dsec)] for y in ys]
    for i0,i1,m in ((0,4,'soft'),(3,7,'doorinsert'),(6,11,'soft'),(10,16,'hard')): V,F=grid([r[i0:i1] for r in S]); add(m,V,face(V,F,(0,-400,900)),40)
    box('satin',(s*(HW-36),-560,700),(8,104,46),21,3,axis='x'); box('hard',(s*(HW-41),-548,700),(8,66,30),14,3,axis='x')
    box('gloss',(s*(HW-84),-470,604),(52,190,6),14,2)
    # door mirror and its triangle
    box('gloss',(s*905,-905,842),(210,90,140),50,26,axis='y',rot=(0,0,-s*8)); V=np.array([[-88,0,-55],[88,0,-55],[88,0,55],[-88,0,55]],float)*[1,1,1]@Rm(0,0,-s*8).T+[s*899,-855,842]; add('mirror',V,face(V,np.array([[0,1,2],[0,2,3]]))); tube('gloss',[(s*745,-930,790),(s*830,-915,800)],[30,26],10,flat=.6)
    V,F=solid([[(s*(HW-8),-1000,778),(s*(HW-8),-1190,778),(s*(HW-60),-1010,900)],[(s*(HW+6),-1000,778),(s*(HW+6),-1190,778),(s*(HW-46),-1010,900)]]); add('hard',V,F)
    # sun visors
    box('headliner2',(s*330,-505,1156),(430,170,16),34,7,rot=(-13,s*4,0)); box('hard_roof',(s*330,-440,1161),(110,18,8),5,2,rot=(-10,s*4,0))
# headliner, single sided toward the cabin
ux=np.linspace(-1,1,17); ys=[-612,-560,-470,-330,-150,60,300,560,800,1000]; hz=[1146,1160,1180,1202,1218,1226,1226,1212,1184,1140]
V,F=grid([[(u*596,y,z-34*abs(u)**3) for u in ux] for y,z in zip(ys,hz)]); add('headliner',V,face(V,F,(0,0,300)),60)
sweepx('hard_roof',up=(0,0,300),sec=[(-655,1140),(-640,1126),(-606,1124),(-596,1138)],xs=np.linspace(-596,596,15),mod=lambda x,i,q:(q[0]-50*(1-(x/596)**2)*1.+0,q[1]+17*(1-(x/596)**2)))
box('hard_roof',(0,-520,1170),(170,210,34),40,14,rot=(-12,0,0)); box('gloss_roof',(0,-470,1158),(92,60,16),12,5,rot=(-10,0,0))
box('gloss_roof',(0,-714,1026),(252,34,66),22,9,axis='y',rot=(8,0,0)); V=np.array([[-116,0,-25],[116,0,-25],[116,0,25],[-116,0,25]],float)@Rm(8).T+[0,-696.4,1028.5]; add('mirror',V,face(V,np.array([[0,1,2],[0,2,3]]))); tube('hard_roof',[(0,-722,1040),(0,-760,1092),(0,-745,1130)],[14,20,46],12)
# ---------------- console, floor
box('hard',(0,-600,262),(190,430,520),30,14,taper=1.); box('soft',(0,-600,512),(214,440,44),56,18); box('gloss',(0,-650,533),(150,250,6),40,2); box('satin',(0,-388,430),(150,8,40),18,3,axis='y'); 
for x in (-40,40): box('gloss',(x,-383,430),(34,6,34),16.8,2,axis='y')
box('hard',(0,20,300),(176,400,520),26,12); box('soft',(0,20,580),(196,440,60),70,24)
V,F=grid([[(x,y,0) for x in (-HW,-250,250,HW)] for y in (-1000,-400,300,1100)]); add('carpet',V,face(V,F))
for x in (300,395): box('satin',(x,-1130,170),(60,14,90 if x>350 else 130),8,3,axis='y',rot=(-35,0,0))
# rear bench, simple
box('soft',(0,900,250),(1300,420,300),70,40); box('soft',(0,1090,560),(1300,150,560),70,50,axis='y',rot=(-18,0,0))
# hood seen through the screen
S=[[(x*(HW+90-60*((y+1420)/-900)**2),y,690+46*(1-abs(x)**2.4)-95*((y+1420)/-900)**1.8+(9 if .30<abs(x)<.42 else 0)) for x in np.linspace(-1,1,25)] for y in np.linspace(-1420,-2320,10)]; V,F=grid(S); add('hood',V,face(V,F,(0,-1500,5000)),24)
sweepx('hard',[(-1420,722),(-1400,700),(-1330,716)],np.linspace(-HW,HW,9),lambda x,i,q:(q[0]+(-95*(1-(x/HW)**2)),q[1]),True)
# ---------------- mannequin driver: smooth union of capsules, with a plain helmet
def sm(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def cap(X,a,b,ra,rb): a,b=map(lambda q:np.array(q,float),(a,b)); d=b-a; t=np.clip(((X-a)@d)/(d@d),0,1); return np.linalg.norm(X-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def ell(X,c,r): q=(X-np.array(c,float))/np.array(r,float); l=np.linalg.norm(q,axis=-1); return (l-1)*min(r)
def march(f,lo,hi,h):
    from skimage.measure import marching_cubes as mc
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype('f'); d=f(G); V,F,_,_=mc(d,0.); return V*h+np.array(lo),F
cx=371.; sh=(-205,770); 
def body(X):
    d=cap(X,(cx,-95,360),(cx,-170,560),150,140); d=sm(d,cap(X,(cx-105,-190,690),(cx+105,-190,690),112,112),70); d=sm(d,cap(X,(cx,-200,760),(cx,-228,880),64,56),40)
    for s in (-1,1):
        S_=(cx+s*188,sh[0],sh[1]); El=(cx+s*262,-430,610); H=(cx+s*158,-668,WC[2]+58); d=sm(d,ell(X,S_,(76,80,74)),50); d=sm(d,cap(X,S_,El,56,46),30); d=sm(d,cap(X,El,H,45,31),26)
        Hp=(cx+s*90,-130,330); K=(cx+s*150,-560,430); An=(cx+s*110,-960,120); d=sm(d,cap(X,Hp,K,92,66),40); d=sm(d,cap(X,K,An,62,46),30); d=sm(d,cap(X,An,(cx+s*110,-1100,110),42,38),20)
    return d
V,F=march(body,(-20,-1160,40),(760,110,960),11.); add('suit',V,F,180)
for s in (-1,1):
    H=np.array((cx+s*168,-690,WC[2]+66)); V,F=march(lambda X:sm(ell(X,H+[-s*4,14,-6],(30,40,46)),cap(X,H+[s*2,-14,26],H+[-s*34,-6,38],14,11),12),H-80,H+80,6.); add('glove',V,F,180)
hc=np.array((cx,-262,965.))
def helm(X): d=ell(X,hc,(127,158,138)); d=sm(d,cap(X,hc+[-40,-104,-86],hc+[40,-104,-86],44,44),60); return np.maximum(d,-(X[...,2]-(hc[2]-132)))
V,F=march(helm,hc-[150,190,160],hc+[150,180,160],7.); c=V[F].mean(1)-hc; add('helmet',V,F,180)
# visor: a thin shell over the helmet with a rounded edge
def visor(X): q=X-hc; a=np.maximum(np.abs(q[...,2]-2)-46,0) ; b=np.maximum(q[...,1]+46,0); d=helm(X)-2.6; e=np.where((np.abs(q[...,2]-2)<46)&(q[...,1]<-46),np.maximum(np.abs(q[...,2]-2)-46,q[...,1]+46),np.sqrt(a*a+b*b))-26; return np.maximum(d,e+0*a)
V,F=march(visor,hc-[150,190,90],hc+[150,40,90],4.); add('visor',V,F,180)
# ---------------- write
import meshoptimizer as mo
occV,occF,o=[],[],0; O={}
for m,L in P.items():
    for V,F,deg in L:
        if deg==180 and len(F)>1500: d=np.zeros(F.size,np.uint32); k=mo.simplify(d,F.ravel().astype(np.uint32),V.astype('f').copy(),target_index_count=0,target_error=.9,options=mo.SIMPLIFY_ERROR_ABSOLUTE); F=d[:int(k)].reshape(-1,3); u,i=np.unique(F,return_inverse=True); V,F=V[u],i.reshape(-1,3)
        N=normals(V,F) if deg==180 else None; uv=None
        if m.startswith('screen') or m=='mirror': uv=np.array([[1,1],[0,1],[0,0],[1,0]],float)*2048 if m!='mirror' else np.zeros((4,2)); N=normals(V,F)
        elif deg!=180: V,N,F,_=split_sharp(V,F,deg)
        O.setdefault(m,[]).append((V,N,F,uv)); 
        if m not in ('glass','mirror'): occV.append(V); occF.append(F+o); o+=len(V)
if __name__=='__main__':
    occ=trimesh.Trimesh(Y(np.concatenate(occV)),np.concatenate(occF),process=False); g=GLB(); n=0; pr=[]
    for m,L in O.items():
        o=0; V,N,F,U=[],[],[],[]
        for v,nn,f,u in L: V.append(v); N.append(nn); F.append(f+o); U.append(u); o+=len(v)
        V,N,F=map(np.concatenate,(V,N,F)); Vm=Y(V); Nm=Y(N)*1000; Nm/=np.linalg.norm(Nm,axis=1)[:,None]+1e-12
        A=np.ones(len(V)) if m in ('glass','hood','mirror') or m.startswith('screen') else ao(Vm,Nm,occ,48,.5,eps=.003); pr.append((m,Vm,Nm,F,np.concatenate(U) if U[0] is not None else None,A)); n+=len(F)
    g.mesh('interior',pr); g.save('../assets/interior.glb'); import os; print(len(pr),'materials',n,'triangles',os.path.getsize('../assets/interior.glb')//1024,'kB')
