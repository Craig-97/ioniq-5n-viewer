"""Writes pit.json for the game: pit_json.py OUT.json.  Everything in circuit metres (x east, y up, z south, origin on the start line).
lane: centre line from leaving the lap to joining it; walls: solid lines that barriers.json does not have. The things placed by pit_props.py come from $KH/pit_solid.json, which that script writes."""
import sys,json
from pit import *
BAR=barriers()[0]
r3=lambda a:[[round(float(v),3) for v in p] for p in a]; W=[]
def add(name,h,p): W.append(dict(name=name,h=round(float(h),2),p=r3(p)))
u,la,P,y,w=lane()
# pit wall: face to the lane and its two ends (the face to the track is 'pit' in barriers.json)
b=[b for b in BAR if b['kind']=='pitwall'][0]; F=np.array(b['P']); s,l,_=frenet(F); us=np.where(s<1000,s+L,s); k_=np.argsort(us); F,us,l=F[k_],us[k_],l[k_]; B=P2(us,l+.37); add('pit wall',1.24,np.r_[F[:1],B,F[-1:]])
for a,e in RAIL: q=np.r_[np.arange(a,e,4.),e]; add('signalling rail',1.05,P2(q,np.full(len(q),RLAT)))
# garages: outside with gaps at the open doors, partitions between the bays, back wall
ys=.15
for i in range(NBAY+1):
    a=END+BAYW*i; a0=max(0,a-POST/2); a1=min(GL,a+POST/2); add(f'garage post {i}',3.,G2(np.array([a0,a1,a1,a0,a0]),np.array([0,0,POST,POST,0])))
    if 0<i<NBAY: add(f'garage partition {i}',3.,G2(np.array([a-.06,a-.06]),np.array([POST,GW-.3]))); add(f'garage partition {i}',3.,G2(np.array([a+.06,a+.06]),np.array([POST,GW-.3])))
for i in range(NBAY):
    a,e=bay(i)
    if not OPEN[i]: add(f'garage door {i+1}',3.,G2(np.array([a,e]),np.array([.1,.1])))
add('garages outside',4.,G2(np.array([0,0,GL,GL]),np.array([0,GW,GW,0]))); add('garages back inside',3.,G2(np.array([.16,.16,GL-.16,GL-.16]),np.array([.16,GW-.3,GW-.3,.16])))
# pier of the footbridge beside the exit
su=lambda s,l:P2(np.array([L+s-l_*.045 for l_ in np.atleast_1d(l)]),np.atleast_1d(l)); q=[(89.5,13.1),(91.7,13.1),(91.7,14.6),(89.5,14.6),(89.5,13.1)]; add('footbridge pier',4.3,[P2(np.array([L+s_-l_*.045]),np.array([l_]))[0] for s_,l_ in q])
f=KH+'pit_solid.json'
if os.path.exists(f): W+=json.load(open(f))
# ---- walls of barriers.json that stand in the way
O=[]; ln=LineString(P); game=json.load(open(sys.argv[2])) if len(sys.argv)>2 else {'walls':[]}
for g in game['walls']:
    q=LineString(g['p']); d=q.distance(ln); half=1.5
    if d<half+.3 and g['name']!='pit': c=q.intersection(ln.buffer(half+.6)); O.append(dict(wall=g['name'],distance=round(d,2),open=[r3(h.coords) for h in getattr(c,'geoms',[c])]))
    print(g['name'],'distance to the lane',round(d,2))
for g in W:
    d=LineString(g['p']).distance(ln)
    if d<1.35: print('CLOSE',g['name'],round(d,2))
ix=lambda v:int(np.argmin(np.abs(u-v)))
J=dict(note='made by game/src/knockhill/pit_json.py; circuit metres, y up',lane=r3(np.c_[P[:,0],y,P[:,1]]),width=[round(float(max(v,2.6)),2) for v in w],entryS=round(U0,1),exitS=round(U1-L,1),speedLimitMph=37,limitFrom=ix(LIMIT_IN),limitTo=ix(LIMIT_OUT),garages=bays(),playerGarage=PLAYER,walls=W,openings=O)
json.dump(J,open(sys.argv[1],'w'),separators=(',',':')); print('lane',len(P),'walls',len(W),'openings',len(O),'narrowest',min(J['width']))
