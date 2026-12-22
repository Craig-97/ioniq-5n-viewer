import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
import cv2
q=np.array(BRIDGE.coords); s,l,_=frenet(q); print('bridge line s',s.round(1),'lat',l.round(1),'length',round(BRIDGE.length,1))
ss=np.arange(70,112,.5); ll=np.arange(34,-34.1,-1.); Sg,Lg=np.meshgrid(ss,ll,indexing='ij'); P=np.stack([at(ss,l_) for l_ in ll],1); H=height(P[...,0],P[...,1],'dsm')-Y0; G=height(P[...,0],P[...,1])-Y0; rd=float(road_y(90.6,0.)); print('road y at the bridge',round(rd,2))
D=H-G
for i in range(0,len(ss),2): print(int(ss[i]),' '.join(f'{H[i,j]-rd:4.1f}' if D[i,j]>.6 else '  . ' for j in range(0,len(ll),2)))
print('lat',ll[::2].astype(int))
v=cv2.resize(np.clip((D)/8,0,1).astype(np.float32),None,fx=12,fy=8,interpolation=cv2.INTER_NEAREST); cv2.imwrite('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/brd.png',v*255)
# mast, hut near stand and left of it
for nm,(x0,x1,z0,z1) in dict(stand_left=(-395,-355,-75,-45)).items():
    X,Z=np.meshgrid(np.arange(x0,x1,1.),np.arange(z0,z1,1.)); D=height(X,Z,'dsm')-height(X,Z); print(nm); [print(int(Z[i,0]),' '.join(f'{D[i,j]:3.1f}' if D[i,j]>.5 else ' . ' for j in range(X.shape[1]))) for i in range(X.shape[0])]
