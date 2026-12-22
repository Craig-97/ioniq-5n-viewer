"""ruled, contrast-raised crops: python crz.py OUT W PHOTO:x0,y0,x1,y1 …  (labels in photo px at 1500 wide)"""
import cv2,numpy as np,sys; from ph import crop
A=[]
for s in sys.argv[3:]:
    k,b=s.split(':'); b=tuple(float(v) for v in b.split(',')); W=int(sys.argv[2]); a,_,_=crop(k,b,W,0); g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); g=cv2.GaussianBlur(g,(0,0),1.5); g=cv2.createCLAHE(3,(3,3)).apply(g); a=cv2.cvtColor(g,cv2.COLOR_GRAY2BGR); q=a.shape[1]/(b[2]-b[0]); st=next(v for v in (5,10,20,50) if v*q>70)
    for x in np.arange(np.ceil(b[0]/st)*st,b[2],st): X=int((x-b[0])*q); cv2.line(a,(X,0),(X,8),(0,0,255),1); a[:, X]=(a[:,X]*.75+np.array([0,0,255])*.25).astype('u1'); cv2.putText(a,f'{x:.0f}',(X+2,18),0,.45,(0,0,255),1)
    for y in np.arange(np.ceil(b[1]/st)*st,b[3],st): Y=int((y-b[1])*q); a[Y]=(a[Y]*.75+np.array([0,0,255])*.25).astype('u1'); cv2.putText(a,f'{y:.0f}',(2,Y-2),0,.45,(0,0,255),1)
    cv2.putText(a,k,(W-60,40),0,.8,(0,255,255),2); A.append(a)
w=max(x.shape[1] for x in A); cv2.imwrite(sys.argv[1],np.vstack([np.hstack([x,np.zeros((len(x),w-x.shape[1],3),'u1')]) for x in A]),[1,92])
