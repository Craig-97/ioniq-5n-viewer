import sys; sys.argv=['x']
from meas import *
NM={}
def rectify(k,im,A,B,y0,y1,ppm=24):
    A=np.array(A,float);B=np.array(B,float);L_=np.hypot(*(B-A)); w=int(L_*ppm); h=int((y1-y0)*ppm); X,Y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h); P=np.stack([A[0]+(B[0]-A[0])*X,y1-(y1-y0)*Y,A[1]+(B[1]-A[1])*X],-1).reshape(-1,3)
    q=np.nan_to_num(proj(P_[k],P),nan=-999); q=q.reshape(h,w,2).astype(np.float32); o=cv2.remap(im,q[...,0],q[...,1],cv2.INTER_CUBIC,borderValue=(60,0,60)); 
    for x in range(0,int(L_)+1,5): cv2.putText(o,str(x),(int(x*ppm),12),0,.4,(0,0,255),1); cv2.line(o,(int(x*ppm),0),(int(x*ppm),5),(0,0,255),1)
    return o
def at_(s,l): i=int(s)%n; u=s-int(s); m=mid[i,[0,2]]*(1-u)+mid[(i+1)%n,[0,2]]*u; return m+nl[i]*l
if __name__=='__main__':
    rows=[]
    A,B=(-360.8,-55.0),(-313.8,-50.7)
    for k,f in(('nhd3','nhdEPkt4FVU_maxres3'),('zpd2','zpdY9j-MTD4_maxres2'),('nhd2','nhdEPkt4FVU_maxres2'),('zpd1','zpdY9j-MTD4_maxres1')):
        im=r(f); p=proj(P_[k],np.array([[A[0],-1.75,A[1]],[B[0],-1.75,B[1]]])); print(k,p.round()); rows.append(rectify(k,im,A,B,-7,2,32))
    w=max(x.shape[1] for x in rows); cv2.imwrite(SC+'w_gfx/r1.jpg',np.concatenate([np.pad(x,((0,6),(0,w-x.shape[1]),(0,0))) for x in rows]))
