import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from osm import *
from track import nrm
d=np.load(KH+'track.npz'); C=d['C']; hw=d['hw']; t,nl=nrm(C); x0,z0,x1,z1=[float(v) for v in sys.argv[1:5]]; R=1500/(x1-x0); xs=np.arange(x0,x1,1/R); zs=np.arange(z0,z1,1/R); X,Zz=np.meshgrid(xs,zs); I=np.clip(sat(X,Zz)[...,[2,1,0]]/.25,0,1)**.5*255; I=I.astype(np.uint8).copy(); q=lambda c:np.round((np.asarray(c)-[x0,z0])*R*8).astype(np.int32).reshape(-1,1,2)
def P(g,col,cl=True):
    for g in getattr(g,'geoms',[g]): cv2.polylines(I,[q(np.array((g.exterior if g.geom_type=='Polygon' else g).coords))],cl,col,1,cv2.LINE_AA,3)
def lab(g,s,col): c=g.centroid; cv2.putText(I,str(s),(int((c.x-x0)*R),int((c.y-z0)*R)),0,.4,col,1,cv2.LINE_AA)
for r in rows('land_far'):
    if r['class'] in('shingle','wood','cliff'): g=local_geom(r['geometry']); P(g,(0,200,255) if r['class']=='shingle' else (0,100,0),r['class']!='cliff')
for r in rows('building_far'):
    g=local_geom(r['geometry'])
    if x0<g.centroid.x<x1 and z0<g.centroid.y<z1: P(g,(255,0,255)); lab(g,(r.get('names') or {}).get('primary') or r.get('class') or '',(255,200,255))
for r in rows('infrastructure_far'):
    if r['subtype']=='barrier' and r['class'] in('fence','wall','barrier','guard_rail','hedge','gate'):
        g=local_geom(r['geometry'])
        if g.geom_type=='LineString' and x0<g.centroid.x<x1: P(g,{'fence':(200,200,0),'wall':(255,255,255),'barrier':(0,0,0),'guard_rail':(0,255,0),'hedge':(0,120,0),'gate':(255,255,0)}[r['class']],False)
for r in rows('segment_far'):
    g=local_geom(r['geometry'])
    if x0<g.centroid.x<x1 and z0<g.centroid.y<z1: P(g,(150,150,255) if r['class'] not in('footway','steps','path') else (120,255,120),False)
for i,w in W.items():
    tg=dict(w['tags'])
    if tg.get('leisure')=='bleachers' or tg.get('area')=='yes':
        lo=np.array(to_local(w['min_lon'],w['min_lat'])); hi=np.array(to_local(w['max_lon'],w['max_lat'])); cv2.rectangle(I,tuple(int(v) for v in ((lo-[x0,z0])*R)),tuple(int(v) for v in ((hi-[x0,z0])*R)),(0,0,255),1); cv2.putText(I,tg.get('name','bleachers'),tuple(int(v) for v in ((lo-[x0,z0])*R)),0,.4,(0,0,255),1)
for s in(1,-1): P(__import__('shapely').LinearRing(C+nl*(hw*s)[:,None]),(0,255,255))
rl=C+nl*d['rl'][:,None]; P(__import__('shapely').LinearRing(rl),(0,0,255))
for i in range(0,len(C),50): cv2.putText(I,str(i),tuple(int(v) for v in ((C[i]-[x0,z0])*R)),0,.45,(255,255,255),1,cv2.LINE_AA)
for w in (5064300,170005874,170005869): P(__import__('shapely').LineString(way(w)),(180,180,255),False)
cv2.imwrite(sys.argv[5],I)
