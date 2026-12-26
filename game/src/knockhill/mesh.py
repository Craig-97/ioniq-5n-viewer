"""Builds every triangle and writes circuit.bin.   usage: mesh.py OUT.bin ATLAS.json"""
import sys,struct
from light import *
from scipy.spatial import Delaunay
from scipy.interpolate import LinearNDInterpolator
GROUND_Y=None; GMAX=41000
import mapbox_earcut as earcut
import pit,roads
UVA=json.load(open(sys.argv[2])); R0=np.random.default_rng(99)
QLO=np.array([NX0-1.,-90.,NZ0-1.]); QX=np.array([1026.,220.,1026.])                                    # one quantisation box for everything in the near square
def snap(P): return np.round((P-QLO)/QX*65535)/65535*QX+QLO
def chunk_s(s): s=np.asarray(s); return np.where((s>=1745)|(s<190),0,np.where(s<640,1,np.where(s<1090,2,3)))                # chunks along the lap (metres); the first one runs over the line
def chunk_p(P2): return chunk_s(frenet(P2)[0])
OUTM=[]
def emit(mat,chunk,P,F,**attr):
    if len(F)==0: return
    F=np.asarray(F); u,inv=np.unique(F.ravel(),return_inverse=True); OUTM.append(dict(mat=mat,chunk=int(chunk),P=P[u],F=inv.reshape(-1,3),A={k:v[u] for k,v in attr.items()}))
# ------------------------------------------------------------------ road, kerbs, painted aprons
STEP=2.; ns=int(round(L/STEP)); kk=G1(np.abs(k),6,mode='wrap')
def steps():                                                                           # every 2 m, closer where the road bends, so that lines and kerbs stay round
    o=[]; b=G1(np.abs(k),2,mode='wrap')
    for i in range(ns): q=b[int(i*L/ns/ds):int((i+1)*L/ns/ds)+1].max(); m=1 if q<.008 else 2 if q<.025 else 4; o+=[(i+j/m)*L/ns for j in range(m)]
    return np.array(o)
SR=steps()
from raceline import kerb_h                     # on top of the surveyed ground
def road():
    s=np.r_[SR,L]; V=[];A=[];B=[];F=[]; hwv=col(hw,s); rows_=[]
    def strip(la,lb,ka,kb,ha,hb,on):
        """quads between lateral la and lb (arrays over s)"""
        base=sum(len(v) for v in V); 
        for lt,hh,kd in((la,ha,ka),(lb,hb,kb)):
            p=at(s%L,lt); V.append(np.c_[p[:,0],road_y(s%L,lt)+hh,p[:,1]]); A.append(np.c_[lt,s]); B.append(np.c_[hwv,kd])
        m=len(s); i=np.where(on[:-1]|on[1:])[0]; a=base+i; b=base+m+i; up=np.stack([np.c_[a,b,a+1],np.c_[b,b+1,a+1]],1).reshape(-1,3); F.append(up)          # la to the left of lb: seen from above counter-clockwise
    z=np.zeros(len(s)); al=np.ones(len(s),bool)
    for f0,f1 in((1,.5),(.5,0),(0,-.5),(-.5,-1)): strip(hwv*f0,hwv*f1,z,z,z,z,al)                       # four strips: the real road is slightly arched
    for sd in(1,-1):
        w=col(ED[sd][0],s); ap=col(ED[sd][1],s); st=ED[sd][2][(np.floor(s/ds).astype(int))%n]; k1=10.+np.interp(s%L,np.arange(n+1)*ds,KU[sd]); k1[-1]=10.+KU[sd][-1] if len(s)==len(SR)+1 else k1[-1]; on=w>.02
        mid=np.minimum(.28,w*.5); L0,L1,L2,L3=hwv*sd,(hwv+mid)*sd,(hwv+w)*sd,(hwv+w+ap)*sd; h1=kerb_h(mid,w); h2=kerb_h(w,w); code=st+1.; hr=np.where(ap>.02,np.where(st==2,h2+.03,.012),h2)
        for a,b,ka,kb,ha,hb,o in((L0,L1,k1,k1,z,h1,on),(L1,L2,k1,k1,h1,h2,on),(L2,L3,code,code,np.where(w>.3,h2,0),hr,ap>.02)): (strip(a,b,ka,kb,ha,hb,o) if sd<0 else strip(b,a,kb,ka,hb,ha,o))
    def patch(sd,sg,xg,hf,kd):
        """a raised piece on the strip: grid of distances sg and widths xg from the edge of the blocks, hf its height over the strip"""
        S_,X_=np.meshgrid(sg,xg,indexing='ij'); S_=S_.ravel(); X_=X_.ravel(); lt=(col(hw,S_)+col(ED[sd][0],S_)+X_)*sd; p=at(S_,lt); b=sum(len(v) for v in V); V.append(np.c_[p[:,0],road_y(S_,lt)+kerb_h(9.,col(ED[sd][0],S_))+.012+hf(S_,X_),p[:,1]]); A.append(np.c_[lt,S_]); B.append(np.c_[col(hw,S_),np.full(len(S_),kd)])
        m=len(xg); i=(np.arange(len(sg)-1)[:,None]*m+np.arange(m-1)).ravel()+b; q=np.stack([np.c_[i,i+m,i+1],np.c_[i+m,i+m+1,i+1]],1).reshape(-1,3); v=V[-1][q-b]; F.append(q if np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])[:,1].sum()>0 else q[:,::-1])          # seen from above
    for sd,a,b,w,t in SAUSAGE: patch(sd,np.r_[a,a+.15,a+.4,a+.9,np.linspace(a+2,b-1.2,14),b-.4,b-.17,b-.05,b],w*np.array([0,.03,.08,.17,.3,.45,.6,.75,.88,.96,1.]),lambda s_,x_:sausage_h(s_,x_,sd)-.01*(sausage_h(s_,x_,sd)<.002),3.)
    for sd,c_ in HUMPS:                                                                # low round caps on the middle of the red strip
        r,t=HUMP; m=14; q=np.r_[0,np.repeat([.45,.75,.93,1.02],m)]; g=np.r_[0,np.tile(np.arange(m)*2*np.pi/m,4)]; S_=c_+r*q*np.cos(g); X_=r*q*np.sin(g); w_=float(col(ED[sd][0],c_)); a_=float(col(ED[sd][1],c_)); lt=lambda x:(col(hw,S_)+w_+x)*sd; f=.5+X_/a_; p=at(S_,lt(a_*f))
        if a_<2*r+.1: continue
        y=(road_y(S_,lt(0.))+kerb_h(9.,w_))*(1-f)+(road_y(S_,lt(a_))+kerb_h(9.,w_)+.03)*f; b=sum(len(v) for v in V); V.append(np.c_[p[:,0],y+t*np.sqrt(np.maximum(1-q*q,0))-.012*(q>1),p[:,1]]); A.append(np.c_[lt(a_*f),S_]); B.append(np.c_[col(hw,S_),np.full(len(S_),8.)])
        k_=np.arange(m); l_=(k_+1)%m; T_=[np.c_[np.zeros(m,int),1+k_,1+l_]]+[x for h_ in range(3) for x in(np.c_[1+h_*m+k_,1+(h_+1)*m+k_,1+h_*m+l_],np.c_[1+(h_+1)*m+k_,1+(h_+1)*m+l_,1+h_*m+l_])]; T_=np.concatenate(T_); v=V[-1][T_]; T_=T_ if np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])[:,1].sum()>0 else T_[:,::-1]; F.append(T_+b)
    V=np.concatenate(V);A=np.concatenate(A);B=np.concatenate(B);F=np.concatenate(F); V=snap(V)
    fs=A[F][:,:,1].mean(1); c=chunk_s(fs%L); column=np.minimum((fs/L*8).astype(int),7)
    for q in range(4):
        P_=[];A_=[];B_=[];F_=[];b=0
        for co in range(8):
            m=(c==q)&(column==co)
            if not m.any(): continue
            u,inv=np.unique(F[m].ravel(),return_inverse=True); P_.append(V[u]); F_.append(inv.reshape(-1,3)+b); b+=len(u); a=A[u]; u_=(co*128+64+a[:,0]/col(MW,a[:,1])*64)/1024*2/3; v_=(4+(a[:,1]/(L/8)-co)*1016)/1024; A_.append(np.c_[a,B[u]]); B_.append(np.c_[u_,v_])
        emit('road',q,np.concatenate(P_),np.concatenate(F_),track=np.concatenate(A_).astype(np.float32),map=np.concatenate(B_).astype(np.float32))
def outline(sd):
    s=SR; lt=edge_lat(s,sd)*sd; w=col(ED[sd][0],s); ap=col(ED[sd][1],s); st=ED[sd][2][(np.floor(s/ds).astype(int))%n]; h=np.where(w>.02,kerb_h(w,w),0); h=np.where(ap>.02,np.where(st==2,h+.03,.012),h); p=at(s,lt); return snap(np.c_[p[:,0],road_y(s,lt)+h,p[:,1]])
def pit_mesh():
    """the pit lane: same material as the road, with its own two columns in the road picture"""
    m=pit.surface_mesh(PITEDGE(),snap)
    for P,F,tr,mp in pit.emit_surface(m):
        c=chunk_p(P[F][:,:,[0,2]].mean(1))
        for q in np.unique(c): emit('road',int(q),P,F[c==q],track=tr,map=mp)
def road_meshes():
    for r in roads.ALL:
        P,F,tr,mp,_=r.mesh(snap); c=chunk_p(P[F][:,:,[0,2]].mean(1))
        for q in np.unique(c): emit('road',int(q),P,F[c==q],track=tr,map=mp)
def PITEDGE():
    e=outline(1); w=[]
    for u in(pit.U0,pit.U1): p=pit.P2(u,float(pit.HWU(u))); w.append([p[0],road_y(u%L,pit.HWU(u)),p[1]])
    return np.r_[e,snap(np.array(w))]
# ------------------------------------------------------------------ ground
def ground_mesh():
    """Points along the road edge, both faces of every tyre wall and a loose net; then more points wherever the surface is still further from the survey than the eye would notice"""
    E={sd:outline(sd) for sd in(1,-1)}; pts=[E[1][:,[0,2]],E[-1][:,[0,2]]]; ys=[E[1][:,1],E[-1][:,1]]; inner=[]; CLR=lambda p:(lambda q,l,_:np.abs(l)-np.where(l>0,edge_lat(q,1),edge_lat(q,-1)))(*frenet(p)); box_=lambda p:np.abs(p-[45,150]).max(1)
    wp=[];wy=[]
    for b in BAR:
        if b['kind']=='pitwall': continue
        p=np.array(LineString(b['P']).segmentize(3.05).coords); t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]+1e-9; nn=np.stack([-t[:,1],t[:,0]],1)*b['side']; f=p+nn*.10; g=p-nn*.45; yf=front_y(p,b['side']); yb=ground_y(*(p-nn*1.5).T); ok=CLR(f)>.7; wp+=[f[ok],g[ok]]; wy+=[yf[ok],np.minimum(yb,yf+b['h']-.10)[ok]]
    wp=np.concatenate(wp); wy=np.concatenate(wy)
    for off,st in((1.5,2.),(3.8,3.4),(7.5,5.)):
        for sd in(1,-1): s=np.arange(0,L,st)+R0.uniform(0,st); p=at(s,(edge_lat(s,sd)+off)*sd); inner.append(p[CLR(p)>off*.93])
    a=np.arange(-512+11,512,22.); X,Zz=np.meshgrid(a,a); g=np.stack([X.ravel()+45,Zz.ravel()+150],1)+R0.uniform(-7,7,(X.size,2)); inner.append(g[(CLR(g)>11)&(box_(g)<500)])
    b=np.linspace(-512,512,65); bd=np.unique(np.concatenate([np.c_[b,np.full(65,-512)],np.c_[b,np.full(65,512)],np.c_[np.full(65,-512),b],np.c_[np.full(65,512),b]]),axis=0)+[45,150]
    pm=pit.surface_mesh(PITEDGE(),snap); RP=unary_union([pit.region(),roads.region()]); RB=RP.buffer(.45); RC=RP.buffer(1.2); [shapely.prepare(g) for g in(RP,RB,RC)]; outp=lambda p,g:~shapely.contains_xy(g,p[:,0],p[:,1]); k_=outp(wp,RB); wp,wy=wp[k_],wy[k_]
    pb=np.concatenate([pm['B'].reshape(-1,3)]+[r.mesh(snap)[4] for r in roads.ALL]); pts.append(pb[:,[0,2]]); ys.append(pb[:,1]); a_=np.arange(-.2,pit.GL+.3,.8); t_=a_<37.6; up=pit.G2(a_,np.full(len(a_),11.2)); yu=gh(up[:,0],up[:,1]); fl=pit.surf(*pit.G2(a_,np.full(len(a_),8.)).T)
    for v_,k_,y_ in((9.72,t_,fl+.02),(9.86,t_,yu),(8.80,~t_,yu)): g_=pit.G2(a_[k_],np.full(k_.sum(),v_)); pts.append(g_); ys.append(y_[k_])          # behind the garages: a trench with a wall, further along the bank comes up to the building
    rest=np.concatenate(inner); rest=rest[np.abs(wall_off(rest)[0])>1.05]; rest=rest[outp(rest,RB)&outp(rest,pit.rectg(-.6,pit.GL+.6,8.,11.))]; by=yy(bd[:,0]*1.,bd[:,1]*1.); gc=CLR(GP); wo=np.abs(wall_off(GP)[0]); use=outp(GP,RC)&outp(GP,pit.rectg(-1.,pit.GL+1.,8.,11.))&(gc>1.3)&(wo>1.1)&(box_(GP)<509); SP_=GP[use]; SY=gh(SP_[:,0],SP_[:,1]).astype(float); r=gc[use]; TOL=np.interp(r,[0,10,40,120,300,600],[.045,.06,.11,.24,.45,.8]); y=gh(rest[:,0],rest[:,1]).astype(float)
    for it in range(20):
        P=np.concatenate(pts+[wp,bd,rest]); Y=np.concatenate(ys+[wy,by,y]); dt=Delaunay(P); f=LinearNDInterpolator(dt,Y)(SP_); er=np.abs(f-SY)/TOL; tri_=dt.find_simplex(SP_); bad=np.nan_to_num(er)>1; print('  round',it,'triangles',len(dt.simplices),'share outside tolerance',bad.mean().round(4))
        if bad.mean()<.0012 or len(dt.simplices)>GMAX: break
        i=np.where(bad)[0]; o=i[np.lexsort((-er[i],tri_[i]))]; _,fi=np.unique(tri_[o],return_index=True); i=o[fi]; i=i[np.argsort(-er[i])][:1700]; rest=np.r_[rest,SP_[i]]; y=np.r_[y,SY[i]]
    P=np.concatenate(pts+[wp,bd,rest]); Y=np.concatenate(ys+[wy,by,y]); V=snap(np.c_[P[:,0],Y,P[:,1]]); dt=Delaunay(V[:,[0,2]]); t=dt.simplices; global GROUND_Y; GROUND_Y=LinearNDInterpolator(dt,V[:,1]); n0_=sum(map(len,pts))+len(wp); BD=slice(n0_,n0_+len(bd))
    c=V[t][:,:,[0,2]].mean(1); q,l,d=frenet(c); ins=np.abs(l)<np.where(l>0,edge_lat(q,1),edge_lat(q,-1)); t=t[~(ins&(d<17))]; c=V[t][:,:,[0,2]].mean(1); t=t[outp(c,RP)&(box_(c)<512.)]      # a road that ends just past the square must not pull walls along its edge
    a,b_,c_=V[t[:,0]],V[t[:,1]],V[t[:,2]]; ny=(b_[:,2]-a[:,2])*(c_[:,0]-a[:,0])-(b_[:,0]-a[:,0])*(c_[:,2]-a[:,2]); t=np.where((ny<0)[:,None],t[:,::-1],t); t=t[np.abs(ny)>1e-3]
    ch=chunk_p(V[t][:,:,[0,2]].mean(1))
    for q in range(4): emit('ground',q,V,t[ch==q])
    e_=np.abs(GROUND_Y(SP_)-SY); print('ground',len(t),'mesh against the survey raster, m: 50/95/99.5 % within 15 m of the road',np.nanpercentile(e_[r<15],[50,95,99.5]).round(3),'15-60 m',np.nanpercentile(e_[(r>=15)&(r<60)],[50,95,99.5]).round(3),'beyond',np.nanpercentile(e_[r>=60],[50,95,99.5]).round(3))
    return V[BD]
def on_ground(P):
    """height of the finished road and ground triangles at the points P (x,z): what is drawn and driven on, not the survey"""
    P=np.asarray(P,float); lo,hi=P.min(0)-25,P.max(0)+25; T=np.concatenate([m['P'][m['F']] for m in OUTM if m['mat'] in('road','ground')]).astype(float); q=T[:,:,[0,2]]; T=T[((q.max(1)>lo)&(q.min(1)<hi)).all(1)]; q=T[:,:,[0,2]]
    e=shapely.STRtree(shapely.box(*(q.min(1)-1e-3).T,*(q.max(1)+1e-3).T)); i,j=e.query(shapely.points(P)); a,b,c=q[j].transpose(1,0,2); p=P[i]; d=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); d=np.where(np.abs(d)<1e-9,1e-9,d)
    u=((b[:,1]-c[:,1])*(p[:,0]-c[:,0])+(c[:,0]-b[:,0])*(p[:,1]-c[:,1]))/d; v=((c[:,1]-a[:,1])*(p[:,0]-c[:,0])+(a[:,0]-c[:,0])*(p[:,1]-c[:,1]))/d; k=(u>-.004)&(v>-.004)&(u+v<1.004); y=u*T[j,0,1]+v*T[j,1,1]+(1-u-v)*T[j,2,1]; out=np.full(len(P),-1e9); np.maximum.at(out,i[k],y[k]); return np.where(out<-1e8,np.nan,out)
def tongue():
    """green paint that leaves the wide area at Leslie's and runs behind the grass and the raised red kerb to the end of the blocks (photographs of 2022)"""
    a,b=at(np.array([368.,409.5]),np.array([float(col(hw,s_)+col(ED[1][0],s_))+o for s_,o in((368.,2.55),(409.5,.35))])); m=60; f=np.linspace(0,1,m+1); g=np.linspace(-.5,.5,5); t=(b-a)/np.hypot(*(b-a)); nn=np.array([t[1],-t[0]]); w=np.interp(f,[0,.6,1],[1.3,1.25,.95])
    P=(a+(b-a)*f[:,None])[:,None]+nn*(w[:,None]*g)[:,:,None]; P=P.reshape(-1,2); y=on_ground(P); y=np.where(np.isnan(y),ground_y(*P.T),y)+.03; i=(np.arange(m)[:,None]*5+np.arange(4)).ravel(); F=np.stack([np.c_[i,i+5,i+1],np.c_[i+5,i+6,i+1]],1).reshape(-1,3); V=snap(np.c_[P[:,0],y,P[:,1]]); v=V[F]; F=F if np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])[:,1].sum()>0 else F[:,::-1]
    s,l,_=frenet(P); co=int(s.mean()/L*8); emit('road',int(chunk_s(np.array([s.mean()]))[0]),V,F,track=np.c_[l,s,col(hw,s),np.full(len(s),6.)].astype(np.float32),map=np.c_[(co*128+64+np.clip(l/col(MW,s),-.98,.98)*64)/1024*2/3,(4+(s/(L/8)-co)*1016)/1024].astype(np.float32))
# ------------------------------------------------------------------ land beyond, hills, turbines, farms
def land(bd):
    q=np.random.default_rng(8); P=[]; r=0
    d=14.
    while d<46000:
        st=16+.058*d; per=8*(512+d); m=int(per/st); u=(np.arange(m)+q.random(m)*.7)/m*8; e=512+d+q.uniform(-.3,.3,m)*st; k_=np.floor(u/2).astype(int); f=(u%2)-1; rr=np.where(True,1.,1.); 
        sq=np.stack([np.where(k_==0,f,np.where(k_==1,1,np.where(k_==2,-f,-1))),np.where(k_==0,-1,np.where(k_==1,f,np.where(k_==2,1,-f)))],1); rad=np.hypot(sq[:,0],sq[:,1]); mix=sm(0,2500,d); sq=sq/(rad[:,None]**mix); P.append(sq*e[:,None]+[45,150]); d+=st*.92
    P=np.concatenate(P); 
    for r in rows('land_far'):                                # hill tops, so that skylines keep their height
        if r['class']=='peak': g=local_geom(r['geometry']); P=np.r_[P,[[g.x,g.y]]] if max(abs(g.x-45),abs(g.y-150))>560 else P
    y=yy(P[:,0],P[:,1]); r=np.hypot(P[:,0]-45,P[:,1]-150); y=y+np.interp(np.hypot(P[:,0]+1139,P[:,1]-319),[0,220,420],[7.,3.,0.]); V=np.r_[bd,np.c_[P[:,0],y,P[:,1]]]
    t=Delaunay(V[:,[0,2]]).simplices; c=V[t][:,:,[0,2]].mean(1); t=t[(np.abs(c-[45,150]).max(1)>511.5)]; a,b_,c_=V[t[:,0]],V[t[:,1]],V[t[:,2]]; fn=np.cross(b_-a,c_-a); t=np.where((fn[:,1]<0)[:,None],t[:,::-1],t); fn=np.where((fn[:,1]<0)[:,None],-fn,fn); N=np.zeros_like(V); [np.add.at(N,t[:,i],fn) for i in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]
    asl=V[:,1]+Y0+np.hypot(V[:,0]-45,V[:,2]-150)**2/(2*7.4e6); rr=np.hypot(V[:,0]-45,V[:,2]-150); from tex_maps import cloudshade
    ns_=noise(1024,40,31,3); f=bil(ns_,(V[:,0]/70+512),(V[:,2]/70+512))[:,None]
    low=np.array([.050,.082,.030])*(1+.16*f)+np.array([.03,.012,.008])*np.clip(f-.6,0,1); moor=np.array([.070,.072,.038])*(1+.12*f); c=low+(moor-low)*sm(190,330,asl)[:,None]; insat=rr<8200; cs=sat(V[:,0],V[:,2],sm=2)[:,:3]*[1.,1.1,.92]; c=np.where(insat[:,None],cs,c); c=np.where((asl<1.5)[:,None],[.10,.135,.17],c)
    lit=c*(SUNC*(np.clip(N@SUN,0,1)*cloudshade(V[:,0],V[:,2]))[:,None]+SKYC*.95); w=1-sm(4700,5050,np.abs(V[:,[0,2]]-[45,150]).max(1))
    Vs=[V];Cs=[np.c_[lit,w]];Fs=[t];base=len(V)
    def add(P,F,rgb):
        nonlocal base; P=np.asarray(P,float); F=np.asarray(F); Q=P[F].reshape(-1,3); n_=np.cross(Q[1::3]-Q[::3],Q[2::3]-Q[::3]); n_/=np.linalg.norm(n_,axis=1)[:,None]+1e-9; li=np.asarray(rgb)*(SUNC*np.clip(n_@SUN,0,1)[:,None]+SKYC*(.55+.45*n_[:,1:2])); Vs.append(Q); Cs.append(np.c_[np.repeat(li,3,0),np.zeros(len(Q))]); Fs.append(np.arange(len(Q)).reshape(-1,3)+base); base+=len(Q)
    nt=0
    for r_ in rows('infrastructure_far'):
        if r_['class']=='generator' and 'wind' in str(r_.get('source_tags')):
            g=local_geom(r_['geometry']).centroid; dist=np.hypot(g.x-45,g.y-150)
            if not 560<dist<6500: continue
            nt+=1; H_=62.; y=float(yy(g.x,g.y)); ph=q.uniform(0,2.1); w=np.array([-.72,0,.69]); rt=np.array([.69,0,.72]); hub=np.array([g.x,y+H_,g.y]); 
            ring=lambda yb,rad:[[g.x+rad*np.cos(a),yb,g.y+rad*np.sin(a)] for a in np.arange(5)*2*np.pi/5]; Pp=ring(y-1,2.1)+ring(y+H_,1.2); add(Pp,[[i,5+i,(i+1)%5] for i in range(5)]+[[(i+1)%5,5+i,5+(i+1)%5] for i in range(5)],[.78,.79,.80])
            fr=hub+w*3; 
            for b in range(3):
                a=ph+b*2*np.pi/3; u=np.array([0,1,0])*np.cos(a)+rt*np.sin(a); v=np.array([0,1,0])*-np.sin(a)+rt*np.cos(a); Pp=[fr+v*1.1,fr-v*1.1,fr+u*9-v*1.6,fr+u*9+v*1.3,fr+u*33-v*.35,fr+u*33+v*.15]; f_=[[0,1,2],[0,2,3],[3,2,4],[3,4,5]]; add(Pp,f_+[x[::-1] for x in f_],[.80,.81,.82])
    nb=0
    for b in BLD:
        g=b['g']; c=g.centroid; e=max(abs(c.x-45),abs(c.y-150))
        if e<540 or e>1500 or b['area']<45: continue
        r_=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; y=float(yy(r_[:,0],r_[:,1]).min()); h=3.2 if b['area']<260 else 5.; l1=np.hypot(*(r_[1]-r_[0])); l2=np.hypot(*(r_[2]-r_[1])); r_=r_ if l1>=l2 else np.roll(r_,-1,0); rd=h+min(l1,l2)*.28; P4=[[*r_[i]] for i in range(4)]; m1=(r_[1]+r_[2])/2; m2=(r_[3]+r_[0])/2
        Pp=[[p[0],y,p[1]] for p in P4]+[[p[0],y+h,p[1]] for p in P4]+[[m1[0],y+rd,m1[1]],[m2[0],y+rd,m2[1]]]; f_=[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[5,6,8],[7,4,9]]; rf=[[4,5,8],[4,8,9],[6,7,9],[6,9,8]]
        a=np.cross(np.array(Pp[1])-Pp[0],np.array(Pp[5])-Pp[0]); cen=np.array([c.x,y,c.y]); fl=a@(np.array(Pp[0])-cen)<0; f_=[x[::-1] for x in f_] if fl else f_; rf=[x[::-1] for x in rf] if fl else rf; add(Pp,f_,[.62,.60,.55] if q.random()<.6 else [.34,.40,.34]); add(Pp,rf,[.17,.17,.18]); nb+=1
    V=np.concatenate(Vs); C_=np.concatenate(Cs); F_=np.concatenate(Fs); OUTM.append(dict(mat='land',chunk=9,P=V,F=F_,A=dict(tint=np.sqrt(np.clip(C_/np.array([LG,LG,LG,1]),0,1))),raw=True)); print('land',len(F_),'turbines',nt,'farms',nb)
