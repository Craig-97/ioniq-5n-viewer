import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
R=.45; x0,z0,x1,z1=-1600,-1400,1700,1900; xs=np.arange(x0,x1,1/R); X,Z=np.meshgrid(xs,np.arange(z0,z1,1/R)); I=np.clip(sat(X,Z)[...,[2,1,0]]/.2,0,1)**.5*255; I=I.astype(np.uint8).copy(); q=lambda c:np.round((np.asarray(c)-[x0,z0])*R*8).astype(np.int32).reshape(-1,1,2)
for g in WOOD:
    for p in getattr(g,'geoms',[g]):
        if p.geom_type=='Polygon': cv2.polylines(I,[q(p.exterior.coords)],True,(0,255,255),1,cv2.LINE_AA,3)
nt=0
for r in rows('land_far'):
    if r['class'] in('tree','tree_row','scrub'):
        g=local_geom(r['geometry']); c=g.centroid
        if not(x0<c.x<x1 and z0<c.y<z1): continue
        if g.geom_type=='Point': cv2.circle(I,tuple(int(v) for v in ((np.array(g.coords[0])-[x0,z0])*R)),3,(255,0,255),-1); nt+=1
        elif g.geom_type=='LineString': cv2.polylines(I,[q(g.coords)],False,(255,0,255),2,cv2.LINE_AA,3)
        elif g.geom_type=='Polygon': cv2.polylines(I,[q(g.exterior.coords)],True,(255,120,0),1,cv2.LINE_AA,3)
cv2.polylines(I,[q(C)],True,(0,0,255),1,cv2.LINE_AA,3)
for r in rows('infrastructure_far'):
    if r['class'] in('generator','communication_tower','hedge','power_pole','power_tower'):
        g=local_geom(r['geometry']); c=g.centroid
        if x0<c.x<x1 and z0<c.y<z1:
            if g.geom_type=='LineString': cv2.polylines(I,[q(g.coords)],False,(0,255,0),1,cv2.LINE_AA,3)
            else: cv2.circle(I,tuple(int(v) for v in ((np.array([c.x,c.y])-[x0,z0])*R)),4,{'generator':(255,255,255),'communication_tower':(0,0,255)}.get(r['class'],(255,255,0)),1)
print(nt); cv2.imwrite(KH+'out/woods.png',I)
