"""Bundle adjustment: symmetric seat-back key points + cameras. Units mm. Image units: 1900-wide."""
import numpy as np, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
# seat frame: X viewer's right from the FRONT, Y rearward, Z up. m=mirror sign
def g(x0,y0,s,*p): return (x0+p[0]/s, y0+p[1]/s)
C={ # crop origins + scale
'K28':(270,440,1500/590),'B':(1230,280,1500/450),'S':(1000,380,1500/640),'G':(720,580,1500/480),
'54L':(360,320,3.0),'54R':(1040,320,1500/520),'54D':(820,320,1500/270),'55D':(800,390,1500/360),'55R':(1090,370,1500/610),
'Un':(1180,360,3.125),'Ut':(1180,0,1500/680),'Kt':(380,100,1500/520),'Bt':(1330,0,1500/370),'Gt':(820,340,1500/480)}
q=lambda c,x,y: g(*C[c],x,y)
# observations: view -> {(point,side): (u,v,w)}   side -1 = image-left from front (x<0)
O={}
O['K28']={('PB',-1):q('K28',556,250),('PB',1):q('K28',998,240),('PT',-1):q('K28',535,133),('PT',1):q('K28',1020,127),
 ('n1',0):q('K28',669,235),('n2',0):q('K28',884,155),('n3',0):q('K28',845,232),('n4',0):q('K28',855,148),
 ('H1',-1):q('K28',517,72),('H1',1):q('K28',1054,70),('H2',-1):q('K28',398,73),('H2',1):q('K28',1158,73),
 ('I1',-1):q('K28',95,355),('I1',1):q('K28',1421,322),('I2',-1):q('K28',385,345),('I2',1):q('K28',1174,322),
 ('SH',-1):q('Kt',45,695),('SH',1):q('Kt',1077,723)}
O['B56']={('PT',-1):q('B',580,237),('PB',-1):q('B',570,380),('PB',1):q('B',893,468),
 ('n1',0):q('B',638,376),('n2',0):q('B',822,325),('n3',0):q('B',768,417),('n4',0):q('B',803,308),
 ('H1',-1):q('B',497,165),('H1',1):q('B',918,262),('H2',-1):q('B',402,152),('H2',1):q('B',1003,272),
 ('I1',-1):q('B',120,372),('I2',-1):q('B',352,408),('I2',1):q('B',925,613),('SH',1):q('Bt',1060,968),('DB',1):q('B',1362,163)}
O['S12']={('PT',-1):q('S',775,220),('PB',-1):q('S',790,432),('PB',1):q('S',1250,530),('PT',1):q('S',1283,308),
 ('n1',0):q('S',881,430),('n2',0):q('S',1114,320),('n3',0):q('S',1070,470),('n4',0):q('S',1084,297),
 ('H1',-1):q('S',640,112),('H1',1):q('S',1195,190),('H2',1):q('S',1290,210),
 ('I1',-1):q('S',118,515),('I2',-1):q('S',480,545),('I2',1):q('S',1300,762),('SH',1):(1617,190),('DB',1):(1745,373)}
O['G']={('PT',-1):q('G',665,332),('PB',-1):q('G',712,435),('PB',1):q('G',1045,352),('PT',1):q('G',1035,240),
 ('n1',0):q('G',780,404),('n2',0):q('G',930,287),('n3',0):q('G',916,375),('n4',0):q('G',905,285),
 ('H1',-1):q('G',583,291),('H1',1):q('G',1025,172),('H2',-1):q('G',502,306),('H2',1):q('G',1115,150),
 ('I1',-1):q('G',333,615),('I1',1):q('G',1403,393),('I2',-1):q('G',552,555),('I2',1):q('G',1190,418),('SH',1):q('Gt',782,515)}
# rear views: image-left = +X
def rear(c,n,ex,db=None):
    d={(k,0):q(c,*p) for k,p in zip(('r1','r2','r3','r4'),n)}
    d[('RT',1)]=q(c,*ex[0]); d[('RT',-1)]=q(c,*ex[1])
    return d
O['K54L']=rear('54L',[(627,306),(783,242),(760,306),(760,237)],[(212,340),(1236,330)]); O['K54L'][('RB',-1)]=q('54L',1195,150)
O['K54R']=rear('54R',[(707,307),(863,249),(838,307),(838,245)],[(285,340),(1270,310)])
O['K55L']=rear('55D',[(432,189),(558,131),(541,188),(540,127)],[(125,235),(955,205)]); O['K55L'][('RB',-1)]=q('55D',910,38)
O['K55R']=rear('55R',[(714,158),(816,118),(797,157),(800,117)],[(460,180),(1097,155)])
O['U57']=rear('Un',[(460,332),(652,250),(621,348),(623,240)],[(100,300),(1373,455)]); O['U57'][('RB',-1)]=q('Ut',878,872); O['U57'][('DB',-1)]=q('Ut',985,765)
# rear top/bottom trim edges on the centre line: use mid logo height ties (weak)
D54={'uL':(838.9,363.6),'uR':(864.1,363.6),'tx':(892.7,358.7),'wl':(908.9,373.5),'wr':(953.4,373.5),'kn':(896.9,388.0),'ho':(860.5,423.1),'ic':(839.1,349.7),'BR':(1057.4,427.6),'dot':q('54D',918,358)}
s=0.766
Dmm={k:((u-833.5)/s-146.25,0,-((v-343.6)/s-54.85)) for k,(u,v) in D54.items()}
D55={'uL':q('55R',196,122),'uR':q('55R',231,122),'tx':q('55R',272,116),'wl':q('55R',291,135),'wr':q('55R',356,135),'kn':q('55R',276,157),'ho':q('55R',222,206),'ic':q('55R',197,104)}
pairs=['PB','PT','H1','H2','I1','I2','SH','DB','RT','RB']; singles=['n1','n2','n3','n4','r1','r2','r3','r4']
P0=dict(PB=(70,0,0),PT=(75,0,38),H1=(85,0,55),H2=(120,0,55),I1=(210,-20,-35),I2=(125,-5,-35),SH=(145,-5,115),DB=(170,30,90),RT=(195,60,-20),RB=(150,80,70),
 n1=(-38,0,3),n2=(38,0,33),n3=(25,0,3),n4=(28,0,35),r1=(38,60,3),r2=(-38,60,33),r3=(-25,60,3),r4=(-28,60,35))
AR=1900
Hh={'K28':1267,'B56':1267,'S12':1267,'G':1425,'K54':1267,'K55':1267,'U57':1268}
def proj(X,f,rv,t,h):
    c=Rot.from_rotvec(rv).apply(X)+t   # camera: x right, y down, z fwd
    return np.stack([f*c[:,0]/c[:,2]+950, f*c[:,1]/c[:,2]+h/2],1)
def look(eye,tgt,roll=0):
    eye=np.array(eye,float);z=np.array(tgt,float)-eye;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1]);x/=np.linalg.norm(x);y=np.cross(z,x)
    R=np.stack([x,y,z]); R=Rot.from_euler('z',roll).as_matrix()@R
    return Rot.from_matrix(R).as_rotvec(), -R@eye
views=['K28','B56','S12','G','U57']; f0=dict(K28=1300,B56=1300,S12=1800,G=911,U57=1200,K54=1600,K55=1300)
init={}
init['K28']=look((60,-900,250),(100,0,-60)); init['B56']=look((-450,-1100,350),(-200,0,-250)); init['S12']=look((-500,-700,300),(-150,0,0))
init['G']=look((-250,-750,100),(-50,0,0),-0.25); init['U57']=look((-400,900,250),(150,0,-100))
# initial pose by PnP-like refinement per view
import cv2
def pnp(v,obs,Pt,f):
    X=np.array([[ (s if s else 1)*Pt[k][0],Pt[k][1],Pt[k][2]] for (k,s) in obs],float); uv=np.array([o[:2] for o in obs.values()],float)
    K=np.array([[f,0,950],[0,f,Hh[v]/2],[0,0,1]],float)
    ok,r,t=cv2.solvePnP(X,uv,K,None,flags=cv2.SOLVEPNP_SQPNP); return r.ravel(),t.ravel()
def pack():
    x=[]
    for k in pairs+singles: x+=list(P0[k])
    for v in views:
        r,t=pnp(v,O[v],P0,f0[v]); x+=[f0[v]/1000,*r,*(t/1000)]
    # car frame = display centre; X right as seen from rear, Y fwd?, use same axes as camera-ish: X right(rear view), Y toward front, Z up
    for v in ('K54','K55'):
        dd=D54 if v=='K54' else D55
        X=np.array([Dmm[k] for k in dd],float); uv=np.array(list(dd.values()),float); K=np.array([[f0[v],0,950],[0,f0[v],633.5],[0,0,1]],float)
        ok,r,t=cv2.solvePnP(X,uv,K,None,flags=cv2.SOLVEPNP_SQPNP); x+=[f0[v]/1000,*r.ravel(),*(t.ravel()/1000)]
    for sgn in (-1,1): # seat L,R pose in car frame: rotate 180 about z, behind display
        x+=[0,0,np.pi,sgn*.37,-0.9,-0.02]
    return np.array(x)
def unpack(x):
    i=0;P={}
    for k in pairs+singles: P[k]=x[i:i+3]; i+=3
    cam={}
    for v in views+['K54','K55']: cam[v]=(x[i]*1000,x[i+1:i+4],x[i+4:i+7]*1000); i+=7
    seat={}
    for v in 'LR': seat[v]=(x[i:i+3],x[i+3:i+6]*1000); i+=6
    return P,cam,seat
W=dict(RT=.35,RB=.6,DB=.6,SH=.7)
def pts(P,obs): return np.array([[ (s if s else 1)*P[k][0],P[k][1],P[k][2]] for (k,s) in obs])
def resid(x,full=False):
    P,cam,seat=unpack(x); r=[];rep={}
    def add(v,obs,uv):
        o=np.array([p[:2] for p in obs.values()]); w=np.array([W.get(k,1) for k,_ in obs]); e=(uv-o); rep[v]={k:np.round(a,1) for k,a in zip(obs,e)}; r.append((e*w[:,None]).ravel())
    for v in views: add(v,O[v],proj(pts(P,O[v]),*cam[v],Hh[v]))
    for v,dd in (('K54',D54),('K55',D55)):
        X=np.array([Dmm[k] for k in dd]); uv=proj(X,*cam[v],1267); o=np.array(list(dd.values())); r.append(((uv-o)*1.0).ravel()); rep[v+'D']=np.round(uv-o,1)
        for sd in 'LR':
            rr,tt=seat[sd]; X=Rot.from_rotvec(rr).apply(pts(P,O[v+sd]))+tt; add(v+sd,O[v+sd],proj(X,*cam[v],1267))
    # gauge: PB y=z=0, PT y=0 ; weak priors
    r.append(np.array([P['PB'][1],P['PB'][2],P['PT'][1]])*5)
    # front logo coplanar w/ plate (y small), rear logo planar & same size as front logo (mirrored)
    F=np.array([P[k] for k in ('n1','n2','n3','n4')]); Rr=np.array([P[k] for k in ('r1','r2','r3','r4')])
    r.append((F[:,1]-F[:,1].mean())*.5)
    r.append(((-Rr[:,0])-F[:,0])*.05); r.append((Rr[:,2]-F[:,2])*.02)
    r.append(np.array([cam['G'][0]-911])*.05)
    return (np.concatenate(r),rep) if full else np.concatenate(r)
if __name__=='__main__':
    x0=pack(); print('init',np.abs(resid(x0)).mean())
    s=least_squares(resid,x0,loss='soft_l1',f_scale=1.5,x_scale='jac',max_nfev=600)
    P,cam,seat=unpack(s.x); r,rep=resid(s.x,True)
    print('cost',s.cost,'median |e| px',np.median(np.abs(r)),'rms',np.sqrt((r**2).mean()))
    for k in pairs+singles: print(k,np.round(P[k],1))
    for v,(f,rv,t) in cam.items(): R=Rot.from_rotvec(rv).as_matrix(); print(v,'f',round(f),'eye',np.round(-R.T@t))
    for k,(a,b) in seat.items(): print('seat',k,np.round(np.degrees(Rot.from_rotvec(a).as_euler('zyx')),1),np.round(b))
    for v in rep: print(v,rep[v] if isinstance(rep[v],dict) else rep[v].tolist())
    np.save('../refs/ba.npy',s.x)
