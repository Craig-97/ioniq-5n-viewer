import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
la=np.arange(-34,34,1.)
for s in(89.6,90.6,91.6): p=at(np.full(len(la),s),la); print(s,[(int(a),round(float(v),1)) for a,v in zip(la,height(p[:,0],p[:,1],'dsm')-Y0-road_y(s,0))])
print('bridge way',frenet(np.array(BRIDGE.coords)))
