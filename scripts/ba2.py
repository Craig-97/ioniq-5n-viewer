"""Second bundle adjustment: everything in the car/display frame (X right seen from the rear, Y toward the front, Z up; origin = centre display).
Scale comes from the 292.5x109.7 mm active areas; lateral seat positions are shared by all photos (mirrored for RHD)."""
import numpy as np,sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import ba
O={k:dict(v) for k,v in ba.O.items()}
cr=lambda x0,y0,s: (lambda x,y:(x0+x*s,y0+y*s))
k28=cr(260,440,.413333);k28f=cr(1310,440,.3);k36=cr(80,380,.226667);k36f=cr(455,460,.136667);b=cr(1200,330,.266667);bf=cr(1000,240,.133333);s12=cr(960,400,.466667);gt=cr(780,560,.306667);uf=cr(720,360,.16);un=cr(1180,340,.306667)
O['K28'].update({('FT',-1):k28(58,275),('FT',1):k28(1420,250)})
O['K28L']={('PB',1):k28f(745,252),('PT',1):k28f(775,131),('n1',0):k28f(487,238),('n3',0):k28f(632,236),('n2',0):k28f(666,157),('n4',0):k28f(641,151),('FT',1):k28f(1298,295),('I1',1):k28f(1252,350)}
O['B56'].update({('FT',-1):b(224,185)})
O['B56R']={('FT',-1):bf(62,430),('PB',-1):bf(612,478),('PT',-1):bf(625,300),('n1',0):bf(663,470),('n3',0):bf(775,500),('n2',0):bf(830,368),('n4',0):bf(813,350),('I1',-1):bf(85,495)}
O['S12'][('FT',-1)]=s12(142,350); O['G'].update({('FT',-1):gt(98,665),('FT',1):gt(1278,425)})
O['K36R']={('PB',1):k36(541,518),('PT',1):k36(550,295),('n1',0):k36(252,465),('n3',0):k36(430,483),('n2',0):k36(458,322),('n4',0):k36(428,297),('FT',1):k36(1274,620),('I1',1):k36(1232,700)}
O['K36L']={('FT',1):k36f(1422,600),('I1',1):k36f(1385,680)}
O['U57R']=O.pop('U57'); O['U57L']={('RT',-1):uf(1328,515),('r1',0):uf(497,382),('r3',0):uf(627,390),('r2',0):uf(632,265),('r4',0):uf(605,250)}
O['B56L']=O.pop('B56')
O['K28R']=O.pop('K28')
# display points, mm, from homography of full-screen CarPlay photo, cross-checked on studio-13
Dm=dict(uL=(-138.5,28.9),uR=(-106.4,29),tx=(-69,35.3),wl=(-49.5,16.1),wr=(8.7,16.1),kn=(-64.4,-2.9),ho=(-111.4,-48),ic=(-138,46.8),BR=(146.25,-54.85),knR=(23.4,-2.8),tkR=(13.4,-2.8),circC=(36.1,35.3),lapL=(35.9,-18.6),txN=(-69,35.5))
D={'K54':{k:v for k,v in ba.D54.items() if k!='dot'},'K55':dict(ba.D55),'U57':dict(txN=(1686,355.4),wl=(1699.4,370.8),wr=(1744.6,372.8),tkR=(1746,389.2),knR=(1753.6,389.6),circC=(1768.4,356.4),lapL=(1761.8,403.6))}
# B56 display edges: (kind, value mm) -> image points
dB={('X',-146.25):[(206.1,295.5),(214.8,326.6),(229.7,373.2),(239.6,410.4),(244.6,432.2)],('X',176.5):[(270.9,256.4),(279.8,288.1),(287.2,314.7),(296.8,348.6)],
 ('Z',64):[(235,247.5),(250,240),(200,265.0)],('Z',-70):[(210,514),(173.3,565.3),(146.9,607.1)],('Z',-54.85):[(199,494.2),(180.7,519.9),(162.3,544.8),(150.6,563.1)],
 ('C',1):[(186.2,300.5),(196.1,332.8),(217.3,410.4),(226,439)],('C',-1):[(60,368.4),(76,420.4),(92,467.6),(107.3,521.3),(114.7,544),(130,585.9)]}
dB[('Z',64)]=[(235,247.5),(250,240),(257.4,236.2)]
pairs=['PB','PT','H1','H2','I1','I2','SH','DB','RT','RB','FT']; singles=['n1','n2','n3','n4','r1','r2','r3','r4']
H={'K28':1267,'B56':1267,'S12':1267,'G':1425,'K54':1267,'K55':1267,'U57':1268,'K36':1267}
carviews=['K54','K55','U57','B56']; free=['S12','G','K28']
W=dict(RT=.35,RB=.6,DB=.6,SH=.7,FT=.7,I1=.7)
LP=[('K54','L'),('K54','R'),('K55','L'),('K55','R'),('U57','L'),('U57','R'),('B56','L'),('B56','R')]
def proj(X,f,rv,t,h):
    c=Rot.from_rotvec(rv).apply(X)+t; return np.stack([f*c[:,0]/c[:,2]+950,f*c[:,1]/c[:,2]+h/2],1)
def seatR(pitch,yaw,roll): # seat frame -> car frame: Rz(180) then pitch
    return Rot.from_euler('zxy',[np.pi+yaw,pitch,roll])
def unpack(x):
    i=0;P={}
    for k in pairs+singles: P[k]=x[i:i+3]*100; i+=3
    cam={}
    for v in carviews+free: cam[v]=(x[i]*1000,x[i+1:i+4],x[i+4:i+7]*1000); i+=7
    xL,xR,xc=x[i:i+3]*1000; i+=3
    pose={}
    for vs in LP: pose[vs]=x[i:i+5]; i+=5   # y,z (m), pitch,yaw,roll
    k28=x[i:i+5]
    return P,cam,xL,xR,xc,pose,k28
pts=ba.pts
SC=float(sys.argv[2]) if __name__=='__main__' and len(sys.argv)>2 else None
def resid(x,full=False):
    P,cam,xL,xR,xc,pose,k28=unpack(x); r=[];rep={}
    def add(v,obs,uv):
        o=np.array([p[:2] for p in obs.values()]); w=np.array([W.get(k,1) for k,_ in obs]); e=uv-o; rep[v]={f'{k}{s:+d}':tuple(np.round(a,1)) for (k,s),a in zip(obs,e)}; r.append((e*w[:,None]).ravel())
    for v in ('K54','K55','U57'):
        X=np.array([[Dm[k][0],0,Dm[k][1]] for k in D[v]]); uv=proj(X,*cam[v],H[v]); o=np.array(list(D[v].values())); rep[v+'D']=np.round(uv-o,1).tolist(); r.append(((uv-o)*2).ravel())
    e=[]
    for (kd,val),ps in dB.items():
        if kd=='Z': X=np.array([[-487 if val<0 else 0,0,val],[146,0,val]],float)
        else:
            xx=val if kd=='X' else xc+val*146.25; X=np.array([[xx,0,55],[xx,0,-55]],float)
        a,b_=proj(X,*cam['B56'],H['B56']); n=np.array([-(b_-a)[1],(b_-a)[0]]); n/=np.linalg.norm(n); d=(np.array(ps)-a)@n; e.append(d); rep.setdefault('B56D',{})[(kd,val)]=np.round(d,1).tolist()
    r.append(np.concatenate(e))
    for (v,s) in LP:
        y,z,pi_,ya,ro=pose[(v,s)]; xx={'L':xL,'R':xR}[s]
        if v=='U57': xx={'L':-xR,'R':-xL}[s]
        X=seatR(pi_,ya,ro).apply(pts(P,O[v+s]))+np.array([xx,y*1000,z*1000]); add(v+s,O[v+s],proj(X,*cam[v],H[v]))
        r.append(np.array([ya/np.radians(.7),ro/np.radians(.5),(pi_-np.radians(14))/np.radians(6)]))
    for v in ('S12','G'): add(v,O[v],proj(pts(P,O[v]),*cam[v],H[v]))
    add('K28R',O['K28R'],proj(pts(P,O['K28R']),*cam['K28'],H['K28']))
    y,z,pi_,ya,ro=k28; X=Rot.from_euler('zxy',[ya,pi_,ro]).apply(pts(P,O['K28L']))+np.array([xR-xL,y*1000,z*1000]); add('K28L',O['K28L'],proj(X,*cam['K28'],H['K28']))
    r.append(np.array([ya/np.radians(.7),ro/np.radians(.5)]))
    r.append(np.array([P['PB'][1],P['PB'][2],P['PT'][1]])*5)
    F=np.array([P[k] for k in ('n1','n2','n3','n4')]); Rr=np.array([P[k] for k in ('r1','r2','r3','r4')])
    r.append((F[:,1]-F[:,1].mean())*.5); r.append((Rr[:,1]-Rr[:,1].mean())*.12); r.append((Rr[:,2]-F[:,2])*.1); r.append((-Rr[:,0]-F[:,0])*.15); r.append((Rr[:,1:2].mean(0)-62)*.03)
    r.append(np.array([(cam['G'][0]-911)*.05,(xc+341)*.3,((xL+xR)/2-12)/4,(xL+358)/4]))
    if SC: r.append(np.array([(P['RT'][0]-SC)*20]))
    return (np.concatenate(r),rep) if full else np.concatenate(r)
def start(k=1.18):
    P,cam,seat=ba.unpack(np.load('../refs/ba.npy')); x=[]
    P=dict(P); P['FT']=np.array([152,-45,-12.])
    for p in pairs+singles: x+=list(P[p]*k/100)
    import cv2
    def pnp(v,X,uv,f):
        K=np.array([[f,0,950],[0,f,H[v]/2],[0,0,1]],float); ok,r,t=cv2.solvePnP(np.array(X,float),np.array(uv,float),K,None,flags=cv2.SOLVEPNP_ITERATIVE if len(X)>5 else cv2.SOLVEPNP_SQPNP); return r.ravel(),t.ravel()
    cams={}
    for v in ('K54','K55','U57'):
        f=dict(K54=2300,K55=1300,U57=1500)[v]; X=[[Dm[q][0],0,Dm[q][1]] for q in D[v]]; cams[v]=(f,*pnp(v,X,list(D[v].values()),f))
    # B56 corners from line intersections
    def ln(p): p=np.array(p); c=p.mean(0); u=np.linalg.svd(p-c)[2][0]; return np.cross([*c,1],[*(c+u),1])
    L={k:ln(p) for k,p in dB.items()}; X=[];uv=[]
    for a,xx in ((('X',-146.25),-146.25),(('X',176.5),176.5),(('C',1),-194.8),(('C',-1),-487.2)):
        for b_,zz in ((('Z',64),64),(('Z',-70),-70),(('Z',-54.85),-54.85)):
            q=np.cross(L[a],L[b_]); X.append([xx,0,zz]); uv.append(q[:2]/q[2])
    cams['B56']=(1300,*pnp('B56',X,uv,1300)); 
    for v in ('S12','G','K28'): f,rv,t=cam[v]; cams[v]=(f,rv,t*k)
    for v in carviews+free: f,rv,t=cams[v]; x+=[f/1000,*rv,*(t/1000)]
    xL,xR=-.33,.41; x+=[xL,xR,-.341]
    for (v,s) in LP:
        # choose y,z by scanning
        best=None; f,rv,t=cams[v]; xx={'L':xL,'R':xR}[s]*1000
        if v=='U57': xx={'L':-xR,'R':-xL}[s]*1000
        obs=O[v+s]; o=np.array([p[:2] for p in obs.values()]); X0=pts({q:P[q]*k for q in P},obs)
        for y in np.arange(-1300,-400,50):
            for z in np.arange(-150,350,50):
                for pi_ in (.1,.25,.4):
                    X=seatR(pi_,0,0).apply(X0)+np.array([xx,y,z]); c=Rot.from_rotvec(rv).apply(X)+t
                    if (c[:,2]<50).any(): continue
                    e=np.abs(proj(X,f,rv,t,H[v])-o).mean()
                    if best is None or e<best[0]: best=(e,y/1000,z/1000,pi_)
        x+=[*best[1:],0,0]
    x+=[0,0,0,0,0]
    return np.array(x)
if __name__=='__main__':
    x0=start(); s=least_squares(resid,x0,loss='soft_l1',f_scale=1.0,x_scale='jac',max_nfev=1500)
    x=s.x; P,cam,xL,xR,xc,pose,k28=unpack(x); r,rep=resid(x,True)
    print('cost',round(s.cost,1),'nfev',s.nfev,s.message[:40]); print('xL %.0f xR %.0f spacing %.0f cluster %.0f'%(xL,xR,xR-xL,xc))
    for k in pairs+singles: print(k,np.round(P[k],1),end='; ')
    print()
    for v,(f,rv,t) in cam.items(): R=Rot.from_rotvec(rv).as_matrix(); print(v,'f',round(f),'eye',np.round(-R.T@t))
    for k,p in pose.items(): print(k,np.round(p[:2]*1000),np.round(np.degrees(p[2:]),1))
    print('K28 rel',np.round(k28,3))
    if not SC: [print(v,rep[v]) for v in rep]
    1/0 if 0 else None; J=s.jac; C=np.linalg.pinv(J.T@J); n=3*pairs.index('RT'); print('sigma RT x mm (per 1px noise)',100*np.sqrt(C[n,n]))
    np.save('../refs/'+(sys.argv[1] if len(sys.argv)>1 else 'ba2')+'.npy',x)
