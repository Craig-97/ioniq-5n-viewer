# the same steps as web/src/looks/pack.py, from the 8k photograph
import cv2,numpy as np,sys
SE=29; h=cv2.imread(sys.argv[1],-1)[...,::-1].astype('f4'); Hh,W=h.shape[:2]; k=h.sum(2); sj,si=np.unravel_index(cv2.GaussianBlur(k,(0,0),4).argmax(),k.shape); se=90-180*(sj+.5)/Hh; sa=360*(si+.5)/W; print('sun',se,sa)
w,hh=6144,1536; h=np.minimum(h,60)
el=(np.arange(hh)+.5)/hh; el=90*(.55*el+.45*el*el); az=(np.arange(w)+.5)/w*360
es=np.where(el<SE,el*(se/SE)**(el/SE)**2*1.,se+(el-SE)*(90-se)/(90-SE)); X=((az-222+sa)%360)/360*W-.5; Y=(90-es)/180*Hh-.5; P=np.pad(h,((0,0),(8,8),(0,0)),mode='wrap'); mx,my=np.meshgrid(X+8,Y); S=np.maximum(cv2.remap(P,mx.astype('f4'),my.astype('f4'),cv2.INTER_CUBIC),0)
d=np.arccos(np.clip(np.sin(np.radians(el))[:,None]*np.sin(np.radians(SE))+np.cos(np.radians(el))[:,None]*np.cos(np.radians(SE))*np.cos(np.radians(az-222))[None],-1,1))
SKYC=np.array([.47,.58,.77]); T=np.minimum(S,3.2*np.median(S.mean(-1))*1.6); wt=np.sin(np.radians(el))*np.cos(np.radians(el))*np.gradient(el); m=(T.mean(1)*wt[:,None]).sum(0)/wt.sum(); T=T*(SKYC/m); L=T.mean(-1,keepdims=True); T=np.clip(L+(T-L)*1.12,0,None); near=np.clip(1-d/np.radians(9),0,1)[...,None]**1.5; T=T*(1-near)+near*np.minimum(T,2.2)
cv2.imwrite(sys.argv[2],(np.sqrt(np.clip(T/4,0,1))[...,::-1]*255+.5).astype(np.uint8),[1,86,2,1])
