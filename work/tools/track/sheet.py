import cv2,glob,sys,os,numpy as np
d,out,cols,w,h=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); F=sys.argv[6:] or sorted(glob.glob(d+'/*.jpg')); R=[]
for f in F:
    f=f if '/' in f else f'{d}/{f}.jpg'; i=cv2.imread(f)
    if i is None: continue
    s=min(w/i.shape[1],h/i.shape[0]); i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); c=np.zeros((h,w,3),np.uint8); c[:i.shape[0],:i.shape[1]]=i; cv2.putText(c,os.path.basename(f)[:8],(4,h-6),0,.45,(0,255,255),1); R.append(c)
while len(R)%cols: R.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(R[i:i+cols]) for i in range(0,len(R),cols)]))
