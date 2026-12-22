from bar import *
im=r('xbBPRNTsHUA_maxres1'); a=cv2.resize(im[190:400,120:420],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC); b=cv2.resize(im[340:560,380:1280],None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC)
# plan of the road ahead, from the still: lat 6..-8, s 2040..2110
q=np.arange(2056,2110,.05); la=np.arange(9,-14,-.05); G=np.array([[*at_(v,l)] for v in q for l in la]).reshape(len(q),len(la),2); y=hgt(G[...,0],G[...,1]); P=np.stack([G[...,0],y,G[...,1]],-1); m=np.array([mid[int(v)%n,1] for v in q])[:,None]; LL=np.abs(la)<5; P[:,LL,1]=np.repeat(m,LL.sum(),1); u=np.nan_to_num(proj(P_['dash1'],P.reshape(-1,3)),nan=-99).reshape(len(q),len(la),2).astype(np.float32); o=cv2.remap(im,u[...,0],u[...,1],cv2.INTER_CUBIC)[::-1].copy()
for v in range(2060,2110,5): yy_=int((q[-1]-v)/.05); cv2.putText(o,f'{v-2039.8:.0f}',(2,yy_),0,.5,(0,0,255),1); cv2.line(o,(0,yy_),(8,yy_),(0,0,255),1)
for l in range(8,-14,-2): cv2.putText(o,str(l),(int((9-l)/.05),12),0,.4,(0,0,255),1)
w=max(a.shape[1],b.shape[1]); st=np.concatenate([np.pad(v,((0,4),(0,w-v.shape[1]),(0,0))) for v in(a,b)]); h=max(len(st),len(o)); cv2.imwrite(SC+'w_gfx/r4.jpg',np.concatenate([np.pad(st,((0,h-len(st)),(0,8),(0,0))),np.pad(o,((0,h-len(o)),(0,0),(0,0)))],1))
print('zpd1 blue start',[bar('zpd1',x,(316,)) for x in(300,310,318,322,326)])
from layout import height,Y0
def far(k,x,yb,yt,d0,d1):
    C,d=ray(k,x,yb); D=np.arange(d0,d1,.5); X=C+d*D[:,None]; g=height(X[:,0],X[:,2])-Y0; e=ray(k,x,yt)[1]; return [(float(a),round(float(C[1]+d[1]*a-gg),2),round(float(C[1]+e[1]*a-gg),2)) for a,gg in zip(D[::6],g[::6])]
for x in(891,996): print('nhd1 sign at',x,far('nhd1',x,333,316,24,70))
C,d=ray('nhd1',891,333); print('directions',C.round(1),d.round(3),ray('nhd1',996,333)[1].round(3))
