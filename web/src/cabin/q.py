import numpy as np,json,sys; from scipy.spatial.transform import Rotation as R
J=json.load(open('solve.json')); 
def ray(v,x,y,mir=None):
    W=1500; c=np.array(J['cams'][v]); m={'F':1,'E':1,'C':-1,'B':-1,'A':-1,'H':1}[v]; x=W-x if m<0 else x
    d=R.from_rotvec(c[:3]).inv().apply([(x-750)/c[6],(y-c[7])/c[6],1.]); return c[3:6],d
def onx(v,x,y,X): o,d=ray(v,x,y); return o+d*(X-o[0])/d[0]
def ony(v,x,y,Yv): o,d=ray(v,x,y); return o+d*(Yv-o[1])/d[1]
def onz(v,x,y,Z): o,d=ray(v,x,y); return o+d*(Z-o[2])/d[2]
