"""21 inch wheel, tyre 275/35R21, discs, calipers. Local frame: a = outwards from the wheel centre plane, y rearward, z up (mm, true size)"""
import numpy as np,pickle; from kit import *; import badges as bd
from shapely.geometry import Polygon,Point,LineString,box; from shapely.ops import unary_union; from shapely import affinity as af
from scipy.interpolate import PchipInterpolator
A0=99.; FA=PchipInterpolator([0,40,95,140,168,186,215,300],[-1.5,0,11.2,20.8,26.6,28,28.2,28]); A=lambda r:A0+FA(np.clip(r,0,300)); XC=820.; CAMB=np.radians(1.3)     # centre plane at hub height; top leans in
R36=np.radians(36)
def mir(P): c,s=np.cos(2*R36),np.sin(2*R36); P=np.asarray(P,float); return np.stack([c*P[:,0]+s*P[:,1],s*P[:,0]-c*P[:,1]],1)       # over the 36 degree line, (v,h) order
def rot(P,t): c,s=np.cos(t),np.sin(t); P=np.asarray(P,float); return np.stack([c*P[:,0]-s*P[:,1],s*P[:,0]+c*P[:,1]],1)
sw=lambda L:np.array(L,float)[:,::-1]
rnd=lambda p,r:p.buffer(-r,quad_segs=5).buffer(2*r,quad_segs=5).buffer(-r,quad_segs=5).simplify(.06)
def ringpts(g,h=10.):
    P=np.array(g.coords)[:-1]; out=[]
    for a,b in zip(P,np.roll(P,-1,0)): n=max(1,int(np.ceil(np.linalg.norm(b-a)/h))); out+=[a+(b-a)*i/n for i in range(n)]
    return np.array(out)
# ---- machined faces of one 72 degree unit, traced from the averaged picture (h across, v outwards)
arm=sw([(22.6,31.1),(20.2,33.),(18.6,35.6),(18.6,41),(24.4,150),(27.9,228.7),(28.8,279.5),(30,281.5),(32.3,282.2),(46.2,280.2),(48.6,278),(47.7,275.4),(42.4,272.9),(40.6,269.5),(37.3,240),(34.5,192),(34.9,187.3),(38.2,177.7),(35.6,168.3),(28.4,54),(28.8,50.5),(30.6,47)]); arm=np.vstack([arm,(48.5*np.cos(R36),48.5*np.sin(R36))])
MAIN=Polygon(np.vstack([arm,mir(arm)[::-1]])).buffer(0); MAIN=rnd(MAIN,1.)
side=sw([(39.6,184),(38.7,188),(38.5,193),(42.3,258),(43.4,262),(44.9,263.6),(48,263.9),(49.4,262.4),(49.6,260),(45.8,194.7),(46.2,191.2),(47.5,190.2),(49.3,190.6),(119.7,238.9),(123.7,239.8),(127.6,238),(127.9,236.2),(126.3,234.5),(48,180.8),(45.7,179.7),(42.5,180)]); SIDE=rnd(Polygon(side).buffer(0),1.)
a0,a1=np.radians(28.55),np.radians(43.45); t=np.linspace(a0,a1,14); ARC=rnd(Polygon(np.vstack([np.stack([284.2*np.cos(t),284.2*np.sin(t)],1),np.stack([278.6*np.cos(t[::-1]),278.6*np.sin(t[::-1])],1)])),1.2)
SID2=Polygon(mir(np.array(SIDE.exterior.coords)[:-1]))
sec=lambda r0,r1,b0,b1,n=20:Polygon([(r1*np.cos(q),r1*np.sin(q)) for q in np.linspace(b0,b1,n)]+[(r0*np.cos(q),r0*np.sin(q)) for q in np.linspace(b1,b0,n)])
W3=lambda P,a,T:np.c_[np.broadcast_to(a,len(P)),rot(P,T)]
def relief(poly,zt,depth,bev=1.,draft=.06,h=15.,hf=None,back=False,holes=True):
    """solid under a face at height zt(r): returns face (V,F) and sides (V,F), in (v,h,a)"""
    f=[];s=[]
    for p in (poly.geoms if hasattr(poly,'geoms') else [poly]):
        L=[ccw(ringpts(p.exterior,h))]+([ccw(ringpts(q,h))[::-1] for q in p.interiors] if holes else []); rr=lambda P:np.hypot(*P.T); v,g=tri2(L,hf); f.append((np.c_[v,zt(rr(v))],g))
        for l in L:
            z=zt(rr(l)); d=depth(rr(l)) if callable(depth) else np.full(len(l),depth); R=[np.c_[l,z],np.c_[offset(l,-bev*.6),z-bev*.35],np.c_[offset(l,-bev),z-bev],np.c_[offset(l,-bev-draft*d),z-d]]; V,F=grid(np.stack(R),cu=True); s.append((V,F[:,::-1]))
            if back and l is L[0]: q=offset(l,-bev-draft*d); v,g=tri2([q]); 
            if back and l is L[0]: s.append((np.c_[v,zt(rr(v))-(depth(rr(v)) if callable(depth) else depth)],g[:,::-1]))
    return cat(f),(cat(s) if s else None)
def put(M,node,mat,VF,T=0.,deg=35):
    V,F=VF; M.add(node,mat,np.c_[V[:,2],rot(V[:,:2],T)],F,deg=deg)
PANEL=9.; NUTR=57.; FL=A0+28.4
def wheel(M,node='wheel'):
    z0=lambda r:A(r); lo=lambda r:A(r)-PANEL
    gap=box(84,-60,262,60)        # opening between the two parallel arms
    for k in range(5):
        T=k*2*R36
        f,s=relief(MAIN,z0,lambda r:np.interp(r,[30,70,200,285],[24,38,34,24]),1.1,.05,back=True); put(M,node,'x_cut',f,T,12); put(M,node,'x_rim',s,T)
        for S in (SIDE,SID2): f,s=relief(S,z0,PANEL+2,1.,.05); put(M,node,'x_cut',f,T,12); put(M,node,'x_rim',s,T)
        f,s=relief(ARC,lambda r:np.full(len(r),FL+.7),4,.6,.0,6.); put(M,node,'x_cut',f,T,12); put(M,node,'x_rim',s,T)
        # satin panel: outer band between the arms and the filled triangles of the side branches
        tri=Polygon([side[2],side[4],side[13],side[18]]).buffer(1.); tr2=Polygon(mir(np.array(tri.exterior.coords)[:-1])); band=sec(230.5,277.5,0,2*R36,48); arms=unary_union([Polygon(np.vstack([[(20,0)],arm[:7],[(290,28)],[(290,0)]])),]); full=unary_union([band,tri,tr2])
        cut=unary_union([MAIN.buffer(-1),box(0,-60,300,24.),Polygon(mir([(0,-60),(300,-60),(300,24),(0,24)]))]); P=full.difference(cut); P=max(P.geoms,key=lambda g:g.area) if hasattr(P,'geoms') else P; P=rnd(P,1.); f,s=relief(P,lo,16,1.2,.06,back=True); put(M,node,'x_rimg',f,T,20); put(M,node,'x_rim',s,T)
        # hub web with the nut seat between the parallel arms
        web=unary_union([sec(30.5,84,-np.radians(37),np.radians(37),40)]); U=Polygon([(90,30)]+[(84+11*(1-np.cos(q))-6,24*np.sin(q)) for q in np.linspace(np.pi/2,-np.pi/2,14)]+[(90,-30)]); win=Polygon([(48.5*np.cos(R36),48.5*np.sin(R36)),(54,28.4),(90,31),(90,100)]); web=web.difference(unary_union([U,win,Polygon(np.array(win.exterior.coords)*[1,-1]),Point(NUTR,0).buffer(13.2,16)]))
        web=max(web.geoms,key=lambda g:g.area) if hasattr(web,'geoms') else web; zw=lambda r:A0+np.interp(r,[30,44,60,95],[-3.5,-4.5,-9,-8]); f,s=relief(web,zw,26,1.5,.05,6.); put(M,node,'x_rim',f,T,35); put(M,node,'x_rim',s,T)
        c=np.array([0,*rot([(NUTR,0)],T)[0]]); zb=A0-26
        M.add(node,'x_rim#.5',*lathe([(13.4,A0-10),(12.6,A0-20),(12.2,zb),(0.01,zb)],c,(1,0,0),20)[:2],deg=30)
        hx=np.array([(np.cos(q),np.sin(q)) for q in np.arange(6)*np.pi/3])*10.1; f,s=relief(Polygon(hx).buffer(-1).buffer(1,quad_segs=2),lambda r:np.full(len(r),A0-12.5),13,.8,0,20); 
        for q,m in ((s,'x_nut'),): put(M,node,m,(q[0]+[NUTR,0,0],q[1]),T)
        M.add(node,'x_nut',*lathe([(9.4,A0-12.6),(8.6,A0-10.6),(6.5,A0-8.6),(3.5,A0-7.4),(.01,A0-7.)],c,(1,0,0),18)[:2],deg=40)
        # ledge in the rim behind the open gap
        f,s=relief(sec(262,279,-np.radians(8),np.radians(8),8),lo,7,1.,.05); put(M,node,'x_rim',f,T,20); put(M,node,'x_rim',s,T)
    M.add(node,'x_rim',*lathe([(32.4,A0-3.),(32.1,A0-7),(31.2,A0-7)],(0,0,0),(1,0,0),48),deg=30)
    cap=[(31.4,A0-7.),(31.4,A0-1.6),(30.6,A0-.7),(28,A0+.1),(18,A0+1.2),(.01,A0+1.6)]; M.add(node,'x_cap',*lathe(cap,(0,0,0),(1,0,0),48),deg=40)
    # rim: flange, inner slope, barrel
    rim=[(286.8,FL-9),(286.6,FL-4),(285.6,FL-1.2),(283.8,FL),(281.6,FL-.4),(279.6,FL-2.4),(277.4,FL-8.6),(274,FL-14),(266.5,FL-22),(262.5,FL-36),(258,FL-60),(246,20),(243,-30),(250,-80),(256,-104),(266,-108)]; M.add(node,'x_rim',*lathe(rim,(0,0,0),(1,0,0),96),deg=35)
def tyre(M,node='wheel',R0=361.,Rl=344.,mat='x_tyre',n=132):
    prof=np.array([(284.4,FL-9),(287.4,FL-3),(290,FL+1),(293,129.4),(296,131),(298.6,131.8),(301.2,131.5),(303.6,130.2),(307,131),(314,133.6),(322,135),(330,134.6),(338,131.6),(345,126.4),(350.5,120),(354.5,112.8),(357.,105)]); q=np.array([[1,-1]])
    crown=lambda a:R0-4.*(np.abs(a)/105)**2.4
    def load(V):
        """standing on the road: flat below, sides bulged"""
        a,y,z=V.T; r=np.hypot(y,z); ph=np.arctan2(y,-z); H=(Rl+a*np.sin(CAMB))/np.cos(CAMB); lim=np.where(np.abs(ph)<1.2,H/np.maximum(np.cos(ph),.3),1e9); k0=lim-R0; d=np.log1p(np.exp(np.clip(-k0/1.4,-40,40)))*1.4   # soft limit
        t=np.clip((r-292)/(R0-292),0,1.02); r2=r-d*t; w=np.clip(d/(R0-Rl),0,1)*4*t*(1-np.clip(t,0,1)); a2=a+np.sign(a)*7*w; k=r2/np.maximum(r,1e-6); return np.stack([a2,y*k,z*k],1)
    th=np.arange(n)*2*np.pi/n
    for s in (1,-1):
        m=n if s>0 else n//2; tt=np.arange(m)*2*np.pi/m; pr=prof if s>0 else prof[[0,2,4,6,8,10,12,14,16]]; Rr=np.stack([np.stack([np.full(m,s*a),r*np.cos(tt),r*np.sin(tt)],1) for r,a in pr]); V,F=grid(Rr,cu=True); M.add(node,mat,load(V),F if s<0 else F[:,::-1],deg=50)
    # carcass at the bottom of the grooves
    gd=7.; aa=np.array([-105,-95,-60,-20,20,60,95,105.]); Rr=np.stack([np.stack([np.full(n,a),(crown(a)-gd)*np.cos(th),(crown(a)-gd)*np.sin(th)],1) for a in aa]); V,F=grid(Rr,cu=True); M.add(node,mat+'#.35',load(V),F,deg=50)
    # tread blocks, one pitch in the (a, s) plane
    N=58; pt=2*np.pi/N; sl=pt*R0; w=1.7; E=np.array([-112,-74,-63,-27.5,-16.5,16.5,27.5,63,74,112.]); tops=[];walls=[]
    cutl=lambda P,wd:LineString(P).buffer(wd/2,cap_style=2,join_style=2)
    def cell(a0,a1,slots):
        g=box(a0,0,a1,sl) if not slots else box(a0,-sl*.5,a1,sl*1.5); 
        for c in slots: g=g.difference(unary_union([af.translate(c,0,j*sl) for j in (-2,-1,0,1,2)]))
        L=list(g.geoms) if hasattr(g,'geoms') else [g]; return [p for p in L if 0<=p.representative_point().y<sl] if slots else L
    cells=[]
    for s in (1,-1):
        cells+=cell(*sorted((s*70,s*105)),[cutl([(s*66,3),(s*86,8),(s*110,9)],2.6)])+cell(*sorted((s*26.5,s*59)),[cutl([(s*23,-6),(s*62,16)],2.2)])
    cells+=cell(-16.5,16.5,[cutl([(-20,0),(-5,8)],2.),cutl([(5,16),(20,24)],2.)])
    for p in cells:
        l=ccw(ringpts(p.exterior,26)); v,g=tri2([l],None)
        for j in range(N):
            f=lambda P,d:np.stack([P[:,0],(crown(P[:,0])-d)*np.cos(P[:,1]/R0+j*pt),(crown(P[:,0])-d)*np.sin(P[:,1]/R0+j*pt)],1)
            tops.append((f(v,0),g)); V,F=grid(np.stack([f(l,0),f(l,gd)]),cu=True); walls.append((V,F[:,::-1]))
    V,F=cat(tops); r=np.hypot(V[:,1],V[:,2]); sg=-4.*2.4/105*(np.abs(V[:,0])/105)**1.4*np.sign(V[:,0]); L=load(V); nn=unit(np.stack([-sg,V[:,1]/r,V[:,2]/r],1)); fl=np.clip((np.hypot(L[:,1],L[:,2])-r)/-4,0,1)[:,None]; nn=unit(nn*(1-fl)+np.array([0,0,-1.])*fl); M.add(node,mat,L,F,N=nn)
    V,F=cat(walls); M.add(node,mat+'#.6',load(V),F,deg=30)
def hubs(M,node,front):
    k='x_disc'
    if front:
        ro,ri,ao,ai=200,127,6,-28; M.add(node,k,*lathe([(ri,ao),(ro-1,ao),(ro,ao-1),(ro,ao-11)],(0,0,0),(1,0,0),96),flip=True,deg=30); M.add(node,k,*lathe([(ro,ai+11),(ro,ai+1),(ro-1,ai),(ri,ai)],(0,0,0),(1,0,0),64),flip=True,deg=30); M.add(node,'x_rim#.3',*lathe([(ro-4,ao-10),(ro-4,ai+10)],(0,0,0),(1,0,0),64),flip=True)
        M.add(node,k,*lathe([(ri,ao),(ri-1,ao+3),(ri-3,ao+24),(ri-6,ao+29)],(0,0,0),(1,0,0),64),deg=35)
        H=[Point(104*np.cos(q),104*np.sin(q)).buffer(13.5,8) for q in np.arange(10)*np.pi/5+.2]; f,s=relief(Point(0,0).buffer(121,24).difference(unary_union(H+[Point(0,0).buffer(60,16)])),lambda r:np.full(len(r),35.),6,1.,0,30); put(M,node,k,f); put(M,node,k+'#.6',s); M.add(node,'x_rim#.3',*lathe([(122,22),(60,22)],(0,0,0),(1,0,0),40))
        M.add(node,'x_rim#.8',*lathe([(80,35),(78,42),(74,45),(.01,45)],(0,0,0),(1,0,0),40),deg=30)
    else:
        ro,ri,ao,ai=180,128,8,-12; M.add(node,k,*lathe([(ri,ao),(ro-1,ao),(ro,ao-1),(ro,ai+1),(ro-1,ai),(ri,ai)],(0,0,0),(1,0,0),80),flip=True,deg=30); M.add(node,'x_rim',*lathe([(ri+.5,ao),(ri-1,ao+3),(ri-4,ao+28),(ri-9,ao+33),(82,ao+34),(79,44),(.01,45)],(0,0,0),(1,0,0),64),deg=35)
    # splash shield, knuckle, drive shaft, lower arm: dark shapes that close the view through the spokes
    rs=218 if front else 200; M.add(node,'x_rim#.5',*lathe([(rs,ai+2),(rs-1,ai-7),(rs-9,ai-10),(rs-40,ai-10),(rs-52,ai-16),(70,ai-20),(62,ai-40),(48,ai-74),(20,ai-78),(18,ai-240)],(0,0,0),(1,0,0),44),deg=35)
    for q in ((-104,1.),(118,.7)):
        L=np.array([[-46.,-30*q[1],q[0]-13],[-46,30*q[1],q[0]-13],[-46,26*q[1],q[0]+13],[-46,-26*q[1],q[0]+13]]); E=L*[0,2.6,1]+[-255,0,-8]; V=np.r_[L,E]; F=np.array([t for i in range(4) for t in ((i,(i+1)%4,(i+1)%4+4),(i,(i+1)%4+4,i+4))]); M.add(node,'x_rim#.4',V,F,deg=20)
CAL=lambda q,r:(r*np.cos(np.radians(q)),r*np.sin(np.radians(q)))   # q from +y (rear) towards +z
def slabs(M,node,mat,L,a,off,deg=35):
    """stack of insets: heights a, insets off (first = outline)"""
    L=ccw(L); R=[np.c_[np.full(len(L),h),offset(L,o)] for h,o in zip(a,off)]; V,F=grid(np.stack(R),cu=True); M.add(node,mat,V,F,deg=deg); v,f=tri2([offset(L,off[-1])]); M.add(node,mat,np.c_[np.full(len(v),a[-1]),v],f,deg=20)
def caliper_f(M,node,side=1):
    c='x_caliper'; q0,q1=133,209; o=[CAL(q,216-2*abs(q-171)/38) for q in np.linspace(q0+3,q1-4,17)]; i=[CAL(q,r) for q,r in zip(np.linspace(q1,q0,17),np.r_[139,136,134,133,138,143,143,140,137,137,137,143,143,139,137,138,140])]
    L=rnd(Polygon(o+i),5.); L=np.array(L.exterior.coords)[:-1]; slabs(M,node,c,L,[-62,8,36,47,52.5,54],[0,0,2,8,14,17])
    # raised centre face with the bolts
    o=[CAL(q,203) for q in np.linspace(147,197,12)]; i=[CAL(q,151) for q in np.linspace(198,145,12)]; L=np.array(rnd(Polygon(o+i),6.).exterior.coords)[:-1]; slabs(M,node,c,L,[50,56.5,58.3,59],[0,.6,2.2,5.])
    for q,r in ((CAL(140,159),12),(CAL(191,190),11)):
        p=(0,q[0],q[1]); M.add(node,'x_bolt',*lathe([(r+.6,48),(r+.4,59.5),(r-1.2,61),(r-4.4,61),(r-5,59),(.01,59)],p,(1,0,0),20),deg=30); M.add(node,'x_bolt#.4',*lathe([(3.6,61.),(3.4,59.4),(.01,59.3)],p,(1,0,0),6),deg=20)
    n=bd.nbadge(66.); cc=(59,-163,42)
    B=Model(); 
    for g,m in ((n['sil'],'x_white'),(n['red'],'x_white'),(n['bar'],'x_ink')): bd.plate(B,node,m,g,(cc[0]*1,cc[1],cc[2]),(1,0,0),up=(0,-1,.12*1),t=.5,r=.1,sink=1.)
    return B
def caliper_r(M,node):
    c='x_caliper'; S=lambda L,a,o:slabs(M,node,c,np.array(rnd(Polygon(L),3.).exterior.coords)[:-1],a,o)
    S([(-136,52),(-121,53),(-112,20),(-104,-30),(-96,-84),(-100,-96),(-113,-92),(-117,-60),(-122,-10),(-131,30)],[0,34,38,39.5],[0,0,1.5,4])
    S([(-200,44),(-190,60),(-160,71),(-136,64),(-122,52),(-128,44),(-150,47),(-180,38)],[-50,36,42,44],[0,0,3,7])
    S([(-172,-88),(-148,-87),(-118,-83),(-98,-88),(-104,-100),(-124,-113),(-140,-120),(-166,-117)],[-50,36,42,44],[0,0,3,7])
    S([(-201,14),(-188,24),(-160,28),(-137,20),(-129,2),(-128,-20),(-122,-44),(-130,-52),(-140,-66),(-168,-78),(-182,-70),(-188,-40),(-200,-8)],[-60,38,48,51,52],[0,0,4,9,14])
    M.add(node,c+'#.45',*lathe([(20,52.4),(18.5,51),(17,40),(.01,39)],(0,-146,-20),(1,0,0),24),deg=30)
def build():
    M=Model(); wheel(M); W=M.P; T=Model(); tyre(T); Hf,Hr=Model(),Model(); hubs(Hf,'shell',True); Bf=caliper_f(Hf,'shell'); hubs(Hr,'shell',False); caliper_r(Hr,'shell'); return M,T,Hf,Hr,Bf
def capn():
    B=Model(); n=bd.nbadge(43.)
    for k,m in (('sil','x_silver'),('red','x_red'),('bar','x_ink')): bd.plate(B,'wheel',m,n[k],(A0+.7,0,0),(1,0,0),t=.9,r=.2,sink=1.6)
    return B
if __name__=='__main__':
    M,T,Hf,Hr,Bf=build(); C=capn(); nt=lambda m:sum(len(p[3]) for p in m.P); print('wheel',nt(M)+nt(C),'tyre',nt(T),'hub f',nt(Hf)+nt(Bf),'hub r',nt(Hr)); pickle.dump(dict(wheel=M.P,tyre=T.P,hf=Hf.P,hr=Hr.P,bf=Bf.P,cap=C.P),open('whl.pkl','wb'))
    # preview in the photo frame: phases as in the photographs S34 (left) and S55b (right)
    K=.988; out=[]
    def place(L,yc,ph,sd):
        """turn, lean in, move to the hub, to the photographs' x scale"""
        for node,mat,V,F,N,uv,deg in L:
            c,s=np.cos(ph),np.sin(ph); q=np.sin(CAMB); u=np.cos(CAMB); Q=np.array([[u,0,-q],[0,1,0],[q,0,u]])@np.array([[1,0,0],[0,c,-s],[0,s,c]]); V2=(np.asarray(V,float)@Q.T)*[sd,1,1]+[sd*XC,yc,0]; V2[:,0]/=K; out.append((node,mat,V2,F if sd>0 else F[:,::-1],None if N is None else (N@Q.T)*[sd,1,1],uv,deg))
    for yc,pl,pr,H,B in ((0,14.4,66.25,Hf,Bf.P),(3000,69.9,32.4,Hr,[])):
        for sd,ph in ((1,pl),(-1,pr)):
            place(M.P,yc,np.radians(ph),sd); place(T.P,yc,0,sd); place(H.P,yc,0,sd); 
            if sd>0: place(B+C.P,yc,0,1)
    pickle.dump(out,open('p_wheel.pkl','wb'))
