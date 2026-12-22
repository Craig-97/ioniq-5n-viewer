"""The seated driver: torso against the backrest, feet on the pedals, hands on the rim for any steering angle. at(a) gives every bone's turn and place; a = what the page's bend(a) gets."""
from grip import *
X=np.array([1.,0,0]); Y=np.array([0,1.,0]); Z=np.array([0,0,1.]); d2=np.degrees; rd=np.radians
MIR=np.diag([-1.,1,1])
def lean(a): return rodr(X,rd(a))                       # + = forward
def fr(d,h): d=nz(d); h=nz(h-d*(h@d)); return np.stack([d,h,np.cross(d,h)],1)
def twist(R,ax): v=Ro.from_matrix(R).as_quat(); t=2*np.arctan2(v[:3]@ax,v[3]); return (t+np.pi)%(2*np.pi)-np.pi
SEATZ=.10                                               # how much further forward the driver's seat stands than in the page before (its z there goes from .07 to .17)
POSE=dict(root=(0,.247,.068+SEATZ),pelvis=-32,s5=-25,s4=-20,s3=-16,s2=-11,s1=-6.,n1=5,n2=8,n3=8,head=4)
# foot soles: heel on the floor, ball on the plate (D, metres); side + is the driver's left
FEET={1:dict(heel=(.190,.084,.985),pitch=33.,out=9.),-1:dict(heel=(-.160,.082,.990),pitch=54.5,out=-3.)}
class Figure:
    def __init__(s,**kw):
        s.B=B=Body(); s.P0={**POSE,**kw}; s.H,s.x=solve(B); s.G0={}; s.leg()
        h=B.h; s.dU=nz(h['lowerarm01.L']-h['upperarm01.L']); s.dF=nz(h['wrist.L']-h['lowerarm01.L']); s.hin=nz(np.cross(s.dU,s.dF)); s.L1=np.linalg.norm(h['lowerarm01.L']-h['upperarm01.L']); s.L2=np.linalg.norm(h['wrist.L']-h['lowerarm01.L']); s.cache={}
        rn=s.H.n-s.dF*(s.H.n@s.dF); s.TW0=-np.arctan2(np.cross(s.hin*g_,rn)@s.dF,s.hin*g_@rn) if (g_:=np.sign(s.hin@rn)) else 0; s.HG=s.H.turns(s.x); s.hw=s.x[:3]
        s.track()
    def torso(s,cl=(0,0),cr=(0,0)):
        """cl, cr: shoulder (forward, up) in radians for left and right"""
        p=s.P0; G={'root':lean(p['pelvis'])}
        for b,k in (('spine05','s5'),('spine04','s4'),('spine03','s3'),('spine02','s2'),('spine01','s1')): G[b]=lean(p[k])
        for b,k in (('neck01','n1'),('neck02','n2'),('neck03','n3'),('head','head')): G[b]=lean(p[k])
        for S,(f,u) in (('L',cl),('R',cr)):
            g=1 if S=='L' else -1; T=G['spine01']; G['clavicle.'+S]=T@rodr(Y,-g*f)@rodr(Z,g*u); G['shoulder01.'+S]=T@rodr(Y,-g*f*1.3)@rodr(Z,g*u*1.2)
        return G
    def leg(s):
        B=s.B; h=B.h; G=s.torso(); R,P=B.pose(G,np.array(s.P0['root'])); s.LG={}
        for g,S in ((1,'L'),(-1,'R')):
            f=FEET[g]; u='.'+S; hip=P[B.ix['upperleg01'+u]]
            # rest foot: sole flat on y=min, toes along +z turned out a little
            rest_dir=nz((h['toe3-1'+u]-h['foot'+u])*[1,0,1]); F0=fr(rest_dir,Y); d=nz(np.array([np.sin(rd(f['out'])),0,np.cos(rd(f['out']))])); d1=nz(d*np.cos(rd(f['pitch']))+Y*np.sin(rd(f['pitch']))); up=np.cross(np.cross(d1,Y),d1); GF=fr(d1,up)@F0.T
            sole=B.V[:,1].min(); heel0=np.array([h['foot'+u][0],sole,h['foot'+u][2]-.045]); ank=np.array(f['heel'])+GF@(h['foot'+u]-heel0)
            K0=h['lowerleg01'+u]; a,b=np.linalg.norm(K0-h['upperleg01'+u]),np.linalg.norm(h['foot'+u]-K0); D=ank-hip; l=min(np.linalg.norm(D),(a+b)*.9995); e=nz(D); q=(a*a-b*b+l*l)/(2*l); pole=nz(np.array([g*(.30 if g<0 else .42),1,0])); pole=nz(pole-e*(pole@e)); knee=hip+e*q+pole*np.sqrt(max(0,a*a-q*q))
            h0=nz(np.cross(nz(K0-h['upperleg01'+u]),X)); h1=lambda d:nz(np.cross(d,np.cross(pole,d)))      # front of the leg
            fT0=nz(Z-nz(K0-h['upperleg01'+u])*(Z@nz(K0-h['upperleg01'+u]))); fT1=nz(pole-nz(knee-hip)*(pole@nz(knee-hip))); GT=fr(knee-hip,fT1)@fr(K0-h['upperleg01'+u],fT0).T
            fS0=nz(Z-nz(h['foot'+u]-K0)*(Z@nz(h['foot'+u]-K0))); fS1=nz(pole-nz(ank-knee)*(pole@nz(ank-knee))); GS=fr(ank-knee,fS1)@fr(h['foot'+u]-K0,fS0).T
            tw=twist(GS.T@GF,nz(h['foot'+u]-K0)); s.LG.update({'upperleg01'+u:GT@rodr(nz(K0-h['upperleg01'+u]),0),'upperleg02'+u:GT,'lowerleg01'+u:GS,'lowerleg02'+u:GS@rodr(nz(h['foot'+u]-K0),tw*.6),'foot'+u:GF}); s.__dict__['leg'+S]=(hip,knee,ank,round(float(np.linalg.norm(D)/(a+b)),3),round(float(d2(tw))))
            # the pelvis bones follow the thighs a little so that the seat of the body stays round
    # ---- arms, solved for the left; the right one is the mirror image at the opposite angle
    def hand(s,a,ro=0.,sl=0.,pv=0.):
        """wrist place and turn for the left hand at steering angle a; ro: the hand rolled round the rim's tube, sl: slid up along the rim, pv: swung in the palm"""
        T=rodr(AXLE,a-sl)@RWH; Q=rodr(Y,ro)@rodr(X,pv); c=np.array([.168,0,0]); return WC+T@(c+Q@(s.hw-c)),T@Q
    def arm(s,a,phi,f,u,ro=0.,sl=0.,pv=0.,full=False):
        B=s.B; h=B.h; G=s.torso((f,u)); R,P=B.pose(G,np.array(s.P0['root'])); S=P[B.ix['upperarm01.L']]; Pw,T=s.hand(a,ro,sl,pv); GH=T@s.HG['wrist.L']
        D=Pw-S; l=np.linalg.norm(D); lm=(s.L1+s.L2)*.998; over=max(0,l-lm); l=min(l,lm); e=nz(D); q=(s.L1**2-s.L2**2+l*l)/(2*l); r=np.sqrt(max(1e-9,s.L1**2-q*q)); p0=nz(-Y-e*(-Y@e)); p1=np.cross(e,p0); pole=p0*np.cos(phi)+p1*np.sin(phi); pole=pole if True else pole; E=S+e*q+pole*r
        hin=nz(np.cross(E-S,Pw-E)); GU=fr(E-S,hin)@fr(s.dU,s.hin).T; GL=fr(Pw-E,hin)@fr(s.dF,s.hin).T; rel=GL.T@GH; tw=twist(rel,s.dF); sw=GL@rodr(s.dF,tw); bend=Ro.from_matrix(sw.T@GH).as_rotvec()
        if not full: return S,E,Pw,tw,bend,over,GU
        return G,P,GU,GL,GH,tw,T
    def cost(s,a,v):
        """how uncomfortable: turned forearm, bent wrist, raised shoulder, elbow in the seat's side, the door or the ribs"""
        S,E,Pw,tw,bend,over,GU=s.arm(a,*v); lat,palm=s.H.lat,s.H.n; dev,flx=bend@palm,bend@lat; pro=tw-s.TW0; x,y,z=E; b=lambda t,lo,hi:max(0,lo-t,t-hi)
        return np.array([pro*.45,b(pro,-1.35,1.25)*4,dev*.7,b(dev,-.60,.40)*5,flx*.55,b(flx,-.75,.75)*5,over*200,(v[1]-.10)*1.6,b(v[1],-.1,.40)*20,v[2]*1.6,b(v[2],-.1,.28)*20,b(x,.215,.272)*60,max(0,.262-x)*max(0,.27-z)*0,b(y,.40,1.)*20,max(0,E[1]-S[1]+.05)*14,v[3]*1.1,b(v[3],-.06,.42)*20,(E-S)@X*2.,v[4]*1.3,b(v[4],-.0,.50)*30,v[5]*1.6,b(v[5],-.26,.26)*20])
    def track(s):
        """elbow swing and shoulder for a table of steering angles, each started from its neighbour"""
        f=K+'/arms.npz'; s.A=np.radians(np.arange(-110,111,10.)); n=len(s.A); m=n//2; Vv=np.zeros((n,6))
        if os.path.exists(f) and not os.environ.get('REARM'): Vv=np.load(f)['v']
        else:
            best=None
            for p in np.linspace(-1.4,1.4,15):
                q=least_squares(lambda v:s.cost(0,v),[p,.05,0,.02,.01,.01]); 
                if best is None or q.cost<best.cost: best=q
            Vv[m]=best.x
            for d in (1,-1):
                v=best.x
                for i in range(m+d,n if d>0 else -1,d): q=least_squares(lambda w:np.r_[s.cost(s.A[i],w),(w-v)*[.8,3,3,3,2,3]],v); v=q.x; Vv[i]=v
            k=np.array([1,2,1])/4; 
            for _ in range(2): Vv[1:-1]=.25*Vv[:-2]+.5*Vv[1:-1]+.25*Vv[2:]
            np.savez(f,v=Vv)
        from scipy.interpolate import CubicSpline; s.fv=CubicSpline(s.A,Vv,axis=0)
    def side(s,a):
        """turns for the left arm at angle a"""
        v=s.fv(np.clip(a,s.A[0],s.A[-1])); G,P,GU,GL,GH,tw,T=s.arm(a,*v,full=True); h=s.B.h; o={}
        T0=G['shoulder01.L']; # the upper arm's own turn builds up along its length
        t=twist(((lambda d0,d1:_mini(d0,d1))(T0@s.dU,GU@s.dU)@T0).T@GU,s.dU); o['clavicle.L']=G['clavicle.L']; o['shoulder01.L']=G['shoulder01.L']; o['upperarm01.L']=GU@rodr(s.dU,-t*.5); o['upperarm02.L']=GU; o['lowerarm01.L']=GL@rodr(s.dF,tw*.22); o['lowerarm02.L']=GL@rodr(s.dF,tw*.72)
        for b,M in s.HG.items(): o[b]=T@M
        return o,dict(E=P[s.B.ix['upperarm01.L']]+GU@(h['lowerarm01.L']-h['upperarm01.L']),tw=tw,v=v,t=t)
    def at(s,a,yaw=0.,pitch=0.):
        L,il=s.side(a); Rr,ir=s.side(-a); G=s.torso(tuple(il['v'][1:3]),tuple(ir['v'][1:3])); G.update(s.LG); G.update(L)
        for b,M in Rr.items(): G[b[:-1]+'R']=MIR@M@MIR
        if yaw or pitch:
            for b,k in (('neck01',.15),('neck02',.35),('neck03',.6),('head',1.)): G[b]=rodr(Y,yaw*k)@rodr(X,pitch*k)@G[b]
        R,P=s.B.pose(G,np.array(s.P0['root'])); return R,P,(il,ir)
PH0=-.6
def _mini(a,b): c=np.cross(a,b); n=np.linalg.norm(c); return np.eye(3) if n<1e-9 else rodr(c,np.arctan2(n,a@b))
if __name__=='__main__':
    from look import *; os.environ['REARM']='1'; g=Figure(); B=g.B; print('legs',g.legL,g.legR)
    for a in np.radians([-100,-75,-50,-25,0,25,50,75,100]):
        S,E,Pw,tw,bend,over,GU=g.arm(a,*g.fv(a)); print(int(round(d2(a))),'S',np.round(S,3),'E',np.round(E,3),'W',np.round(Pw,3),'twist',round(d2(tw-g.TW0)),'side',round(d2(bend@g.H.n)),'flex',round(d2(bend@g.H.lat)),'over',round(over*1000,1),'v',np.round(g.fv(a),2),'elbow',round(d2(np.arccos(np.clip((g.L1**2+g.L2**2-((S-Pw)**2).sum())/(2*g.L1*g.L2),-1,1)))))
    R,P,_=g.at(0); V=B.skin(R,P); s=dict(np.load(K+'/seat.npz')); s['V']=s['V']+[0,0,SEATZ]; r=np.load(K+'/rim.npz'); c=np.load(K+'/cabin.npz'); fz=c['F'][((c['V'][c['F']].mean(1)*[1,0,0]).sum(1)**2<.35**2)&(c['V'][c['F']][:,:,2].min(1)>.75)&(c['V'][c['F']][:,:,1].max(1)<.45)]
    parts=[(V,B.F,(.75,.55,.45)),(s['V'],s['F'],(.25,.3,.4)),(r['V'],r['F'],(.12,.12,.13)),(c['V'],fz,(.2,.2,.2))]; print('head',np.round(P[B.ix['head']],3),'top',V[:,1].max())
    import trimesh; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI; I=RI(trimesh.Trimesh(s['V'],s['F'],process=False)); q=V[(np.abs(V[:,0])<.12)&(V[:,2]<.3)]
    for y in (.36,.4,.45,.5,.55,.6,.65,.7,.75): k=np.abs(q[:,1]-y)<.012; l,_,_=I.intersects_location([[0.03,y,.6]],[[0,0,-1.]],multiple_hits=False); print('back y',y,'body z',round(q[k][:,2].min(),3),'seat z',np.round(l[:,2],3)) if k.any() and len(l) else 0
    q=V[(np.abs(V[:,0])<.2)]; 
    for z in (.05,.1,.15,.2,.25,.3,.35,.4,.45): k=(np.abs(q[:,2]-z)<.012)&(np.abs(np.abs(q[:,0])-.1)<.03); l,_,_=I.intersects_location([[0.1,.62,z]],[[0,-1.,0]],multiple_hits=False); print('under z',z,'body y',round(q[k][:,1].min(),3),'seat y',np.round(l[:,1],3))
    save(W+'/pics/pose.jpg',[shade(parts,e,t,f,(760,760)) for e,t,f in (((2.2,.7,.4),(0,.55,.4),32),((-.95,1.05,.10),(0,.7,.45),50),((.3,.9,2.4),(0,.6,.3),32),((0,2.6,.5),(0,.5,.45),30))]+[shade([(B.skin(*g.at(a)[:2]),B.F,(.75,.55,.45))]+parts[1:],(-.95,1.05,.10),(0,.7,.45),50,(760,760)) for a in np.radians([-100,-50,50,100])],4)
