import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
for b in BLD:
    if near(b['g'],480): q=np.array(b['g'].exterior.coords); s,l,_=frenet(q); print(b['name'],b['cls'],round(b['area']),'h',b['h'],'s',s.min().round(),s.max().round(),'lat',l.min().round(1),l.max().round(1))
for i,g in enumerate(GRAVEL):
    q=np.array(g.exterior.coords); s,l,_=frenet(q); print('gravel',i,round(g.area),'s',s.min().round(),s.max().round(),'lat',l.min().round(1),l.max().round(1))
