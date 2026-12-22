"""cushion front roll: compare model and photo silhouette in B56, print the needed setback"""
import geo,numpy as np,pickle,cutfit as cf,curves as cu
from scipy.spatial.transform import Rotation as Rot
np.set_printoptions(precision=1,suppress=True,linewidth=160)
M=pickle.load(open('../refs/mesh.pkl','rb')); A=(geo.TILT*geo.Rp).as_matrix(); b=-A@geo.J0-[0,0,geo.FLOOR]; c=geo.CAM['B56']
def proj(W): S=(np.asarray(W)-b)@A; return cu.project(c,S,1267)   # world -> S frame -> image (1900 wide)
sil=np.array([[536,905],[537,953],[537,1000],[539,1035],[543,1080],[548,1125],[556,1160],[566,1190],[578,1215],[590,1235],[602,1258]],float)
ms=[m for m in M if m['name'].startswith(('cushion_centre','cushion_front_gusset'))]
for m in ms:
    W=m['v']; q=proj(W)
    print(m['name'],len(W),W.min(0),W.max(0))
W=np.concatenate([m['v'] for m in ms]); q=proj(W); 
for u,v in sil:
    k=np.where(np.abs(q[:,1]-v)<4)[0]; 
    if len(k)==0: print(u,v,'none'); continue
    i=k[np.argmin(q[k,0])]; d=(proj(W[i:i+1]+[0,10,0])-q[i])[0]; dz=(proj(W[i:i+1]+[0,0,10])-q[i])[0]; print('photo',u,v,'model x %.0f'%q[i,0],'at world',W[i],'10mm back ->',d,'10mm up ->',dz,'need back %.0f mm'%((u-q[i,0])/d[0]*10))
