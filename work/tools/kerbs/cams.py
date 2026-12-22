import sys,json; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
def cam(s,l,h,ts,tl,th,fov): 
    p=at(s,l); q=at(ts,tl); P=np.array([p[0],float(height(np.array([p[0]]),np.array([p[1]]))[0]-Y0)+h if abs(l)>8 else float(road_y(np.array([s]),np.array([l]))[0])+h,p[1]]); Q=np.array([q[0],float(road_y(np.array([ts%L]),np.array([float(tl)]))[0])+th,q[1]]); F=Q-P; F/=np.linalg.norm(F); R=np.cross(F,[0,1,0]); R/=np.linalg.norm(R); return dict(C=P.tolist(),F=F.tolist(),U=np.cross(R,F).tolist(),f=360/np.tan(np.radians(fov)/2),s=float(s))
W=dict(chR=(828,17,4.5,762,-4.5,0,20),chL=(704,7.5,5.,731,3.5,0,26),chR2=(806,-9,4.2,760,-5.5,0,17),chX2=(806,6,3.2,840,6.2,0,24),chR5=(784,-11,9,757,-6,0,34),chR3=(792,-4.5,3.6,757,-5.6,0,20),chR4=(733,-5,2.2,757,-5.5,.1,34),hp2=(1712,-3,5.,1672,-7,0,26),chX=(912,8.5,3.2,842,3.5,0,17),hpO=(1768,20,6,1682,-1,0,26),hpI=(1617,5,4.2,1652,-5,0,34),t1=(316,24,3.5,303,-1,0,30),sc=(552,13,3.6,511,-3,0,22),cl=(1036,15,3.6,994,2,0,24))
json.dump({k:cam(*v) for k,v in W.items()},open('cams.json','w')); print(len(W))
