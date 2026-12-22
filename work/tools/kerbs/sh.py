import cv2,numpy as np,sys
S='/tmp/claude-0/s/702872811153/scratchpad/yt_2026/'; out,W=sys.argv[1],int(sys.argv[2]); fs=sys.argv[3:]; H=W*9//16; R=[]
for f in fs:
    im=cv2.resize(cv2.imread(S+f+'.jpg'),(W,H),interpolation=cv2.INTER_AREA); cv2.putText(im,f,(8,H-10),0,.55,(0,0,0),3); cv2.putText(im,f,(8,H-10),0,.55,(0,255,255),1); R.append(im)
if len(R)%2: R.append(np.zeros_like(R[0]))
cv2.imwrite(out,np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]))
