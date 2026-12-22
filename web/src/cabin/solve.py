"""Cabin geometry from five official photographs (two left-hand, three right-hand drive; the right-hand ones are mirrored).
Unknown: every camera and every marked point.  Scale: the 12.3 in screen's lit area, 292 x 110 mm.  Units mm, X toward the driver's door, Y rearward, Z up."""
import numpy as np,json; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as R
CR=dict(F=(0,0,1),E=(370,240,2.1),C=(100,100,1.75),B=(330,90,1.65),A=(540,200,1.9),H=(380,180,1.65)); SZ=dict(F=(1500,1000),E=(1500,1000),C=(1500,996.4),B=(1500,1001),A=(1500,1001),H=(1500,863.4)); MIR=dict(F=1,E=1,C=-1,B=-1,A=-1,H=1)
# display pixels on the gridded crops; 'o' = already in the 1500 px frame
D={
'pan_to':dict(E=(25,72),C=(1757,137),B=(1812,212),A=(1527,160)),'pan_bo':dict(E=(18,333),C=(1752,415),B=(1762,527),A=(1478,505)),
'pan_ti':dict(E=(1612,83),C=(76,132),B=(436,100),A=(402,90),H=(1248,275)),'pan_bi':dict(E=(1606,340),C=(80,405),B=(440,293),A=(374,290),H=(1230,452)),
'split_t':dict(E=(273,73),C=(1492,137),B=(1504,196),A=(1247,147),H=(578,233)),'split_b':dict(C=(1492,412),B=(1457,475),A=(1197,452)),
'nav_tp':dict(C=(133,150),B=(462,110),H=(1208,287),E=(1556,98)),'nav_td':dict(C=(730,152),H=(884,262),E=(1000,96)),'nav_bd':dict(C=(735,378),H=(868,398),E=(998,314)),'nav_bp':dict(C=(140,374),B=(470,281),H=(1190,428),E=(1552,315)),
'haz':dict(E=(1268,386),C=(448,455),B=(641,366),H=(1011,455)),'tune':dict(E=(1586,527),C=(109,616),B=(393,455),A=(269,420),H=(1119,565)),'vol':dict(E=(1143,527),C=(579,618),H=(860,515)),'start':dict(E=(1044,586),C=(682,678),B=(716,584),H=(808,540)),
'logo':dict(E=(583,385),C=(1160,530),B=(932,565),A=(560,409),H=(497,378)),'btn_o':dict(E=(413,551),C=(1348,701),B=(1083,759),A=(663,615),H=(433,450)),'btn_i':dict(E=(766,541),C=(972,690),B=(789,663),A=(455,533),H=(565,478)),
'vent_d':dict(E=(1102,378),C=(625,457),H=(917,437)),'vent_p':dict(E=(1448,380),C=(287,457),B=(537,351),H=(1118,467)),'vent_o':dict(A=(1275,527),B=(1553,543),C=(1630,464)),
'slot_t':dict(B=(50,180),A=(92,196)),'slot_b':dict(B=(56,229),A=(96,236)),
'usb_dt':dict(E=(1182,757),C=(551,842),H=(935,680)),'usb_pt':dict(E=(1398,757),C=(330,836),B=(563,622)),'usb_db':dict(E=(1180,815),C=(548,901),H=(928,717)),'usb_pb':dict(E=(1396,815),C=(328,893),B=(556,670)),
'soc_d':dict(E=(1298,1085),C=(418,1217),B=(418,942),A=(122,858),H=(746,833)),'soc_p':dict(E=(1548,1083),C=(173,1212),B=(303,880),H=(875,877)),'pod':dict(E=(1419,890),C=(294,1016),B=(367,777),A=(120,686),H=(838,732)),
'brake':dict(E=(651,960),C=(1183,1015),B=(1285,900),A=(1205,1140)),'accel':dict(C=(1422,990),B=(1505,940),A=(1480,1243)),
'auto':dict(E=(50,560),C=(1718,655),B=(1637,777),A=(1302,770)),'pbtn':dict(C=(1605,645),B=(1421,761),A=(1003,666)),'glove':dict(E=(1313,517,'o'),B=(268,419),A=(213,425),H=(1510,685)),
'dot':dict(C=(491,117),B=(800,88)),'hud_ti':dict(C=(975,25),B=(1205,38)),'hud_to':dict(C=(1335,38),B=(1592,38)),
'handle':dict(E=(243,503,'o'),C=(1270,483,'o'),H=(272,411)),'switch':dict(E=(284,610,'o'),C=(1212,620,'o')),'tweet':dict(E=(312,283,'o'),C=(1190,188,'o'))}
for k_,q_ in {'nav_td': (790, 215), 'nav_tp': (1123, 215), 'nav_bp': (1120, 345), 'nav_bd': (790, 343), 'pan_ti': (1160, 206), 'pan_bi': (1152, 372), 'haz': (952, 386), 'vent_d': (851, 379), 'vent_p': (1058, 385), 'vol': (846, 467), 'tune': (1110, 474), 'start': (790, 497), 'btn_i': (572, 451), 'usb_dt': (904, 608), 'usb_pt': (1038, 612), 'soc_d': (871, 780), 'soc_p': (1005, 783)}.items(): D[k_]['F']=q_
for k_ in ('logo','btn_o','btn_i','brake'): D[k_].pop('E',None)
D['vent_o'].pop('C'); D['vent_p'].pop('C')
PAS={'handle':dict(A=(442,355,'o'),B=(198,293,'o')),'tweet':dict(A=(576,238,'o'),B=(317,127,'o'))}     # same item on the passenger's side
PASB={'belt1':dict(A=(560,272,'o')),'belt2':dict(A=(20,281,'o'))}
def px(v,q):
    if len(q)==3: x,y=q[:2]
    else: a,b,k=CR[v]; x,y=a+q[0]/k,b+q[1]/k
    w=SZ[v][0]; return (w-x if MIR[v]<0 else x),y        # mirror right-hand-drive pictures so the driver is on the left
N=list(D); I={n:i for i,n in enumerate(N)}; Vw=list(CR); O=[]
for n,d in D.items():
    for v,q in d.items(): O.append((Vw.index(v),I[n],1,*px(v,q)))
for n,d in PAS.items():
    for v,q in d.items(): O.append((Vw.index(v),I[n],-1,*px(v,q)))
O=np.array(O,float); vi,pi=O[:,0].astype(int),O[:,1].astype(int); sg=O[:,2]
# starting guess from the earlier rough cabin (driver on +X)
G=dict(pan_to=(530,-905,790),pan_bo=(530,-890,655),pan_ti=(-150,-905,790),pan_bi=(-150,-890,655),split_t=(420,-905,790),split_b=(420,-890,655),nav_tp=(-120,-900,777),nav_td=(172,-900,777),nav_bd=(172,-890,667),nav_bp=(-120,-890,667),haz=(0,-880,630),tune=(-160,-850,560),vol=(110,-850,560),start=(180,-850,530),logo=(371,-660,690),btn_o=(430,-690,630),btn_i=(310,-690,630),vent_d=(90,-870,630),vent_p=(-90,-870,630),vent_o=(500,-870,630),slot_t=(-700,-880,700),slot_b=(-700,-870,650),usb_dt=(60,-800,480),usb_pt=(-60,-800,480),usb_db=(60,-800,440),usb_pb=(-60,-800,440),soc_d=(60,-420,340),soc_p=(-60,-420,340),pod=(-20,-450,470),brake=(371,-1100,200),accel=(480,-1100,220),auto=(560,-850,540),pbtn=(500,-800,580),glove=(-350,-880,520),dot=(0,-1050,780),hud_ti=(300,-1150,800),hud_to=(480,-1150,800),handle=(700,-600,660),switch=(660,-520,600),tweet=(690,-960,820))
P0=np.array([G[n] for n in N],float)
C0=dict(F=(0,900,1250),E=(300,80,1150),C=(350,60,1180),B=(560,-60,1230),A=(800,-150,1000),H=(-560,250,1080)); F0=dict(F=1800,E=1150,C=1150,B=1150,A=1150,H=1400); TG=dict(F=(40,-900,560),E=(200,-900,600),C=(230,-900,600),B=(150,-900,600),A=(100,-900,600),H=(180,-900,620))
def look(c,t): z=np.subtract(t,c).astype(float); z/=np.linalg.norm(z); x=np.cross(z,(0,0,1)); x/=np.linalg.norm(x); return np.array([x,np.cross(z,x),z])
c0=[]
for v in Vw: c0+=[*R.from_matrix(look(C0[v],TG[v])@np.eye(3)).as_rotvec(),*C0[v],F0[v],SZ[v][1]/2]
nc=len(Vw); x0=np.r_[c0,P0.ravel()]; sc=np.r_[np.tile([.05,.05,.05,50,50,50,100,20],nc),np.full(P0.size,30.)]
def split(x): return x[:nc*8].reshape(nc,8),x[nc*8:].reshape(-1,3)
def proj(c,X): q=(R.from_rotvec(c[:,:3]).apply(X-c[:,3:6])); return np.stack([750+c[:,6]*q[:,0]/q[:,2],c[:,7]+c[:,6]*q[:,1]/q[:,2]],1)
FIX=np.array([371.,-660,690])
def res(x):
    c,p=split(x); X=p[pi]*np.c_[sg,np.ones(len(sg)),np.ones(len(sg))]; e=(proj(c[vi],X)-O[:,3:5])/2.; g=lambda n:p[I[n]]; r=[]
    r+=[(np.linalg.norm(g('nav_tp')-g('nav_td'))-292.3)/1,(np.linalg.norm(g('nav_bp')-g('nav_bd'))-292.3)/1,(np.linalg.norm(g('nav_tp')-g('nav_bp'))-109.6)/1,(np.linalg.norm(g('nav_td')-g('nav_bd'))-109.6)/1]
    pl=[g(k) for k in ('pan_to','pan_bo','pan_ti','pan_bi','split_t','split_b','nav_tp','nav_td','nav_bd','nav_bp')]; Q=np.array(pl); Q=Q-Q.mean(0); n=np.linalg.svd(Q,full_matrices=False)[2][2]; n=n*np.sign(n[1]); r+=list(Q@n/2.); r+=[n[0]*300]      # one flat panel, square to the car
    r+=[(g('soc_d')[0]+g('soc_p')[0])/6,(g('soc_d')[1]-g('soc_p')[1])/6,(g('soc_d')[2]-g('soc_p')[2])/4,(g('btn_o')[2]-g('btn_i')[2])/4,(g('btn_o')[1]-g('btn_i')[1])/4,(g('btn_o')[0]+g('btn_i')[0]-2*g('logo')[0])/6]
    r+=[(g('pan_ti')[2]-g('pan_to')[2])/4]; r+=list((g('logo')-FIX)*[.2,.2,.2]); r+=[(np.degrees(np.arctan2(n[2],n[1]))-TILT)/.3]
    r+=list((c[:,7]-[SZ[v][1]/2 for v in Vw])/[4,4,4,4,4,60]); return np.r_[e.ravel(),r]
TILT=6.6
def run(t):
    global TILT; TILT=t; return least_squares(res,x0,x_scale=sc,loss='soft_l1',f_scale=1.5,max_nfev=400)
if __name__=='__main__':
    s=run(6.6); c,p=split(s.x); X=p[pi]*np.c_[sg,np.ones(len(sg)),np.ones(len(sg))]; e=np.linalg.norm(proj(c[vi],X)-O[:,3:5],axis=1); print('cost',round(s.cost,1),'median px',np.median(e).round(2),'p90',np.percentile(e,90).round(1))
    for i,v in enumerate(Vw): print(v,'f',c[i,6].round(),'pos',c[i,3:6].round(),'cy',c[i,7].round(),'err',np.median(e[vi==i]).round(2),'max',N[pi[vi==i][np.argmax(e[vi==i])]],e[vi==i].max().round(1))
    for n in N: print(f'{n:8s}',p[I[n]].round().astype(int),e[pi==I[n]].round(1))
    json.dump(dict(pts={n:p[I[n]].tolist() for n in N},cams={v:c[i].tolist() for i,v in enumerate(Vw)}),open('solve.json','w'))
