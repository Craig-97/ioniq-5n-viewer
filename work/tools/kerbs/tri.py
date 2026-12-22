import cv2,numpy as np,sys
S='/tmp/claude-0/s/702872811153/scratchpad/'; out,W=sys.argv[1],int(sys.argv[2]); H=W*9//16; R=[]
for a in sys.argv[3:]:
    k,f=a.split('='); im=[cv2.imread(S+'yt_2026/'+f+'.jpg'),cv2.imread(S+'w_kh/a/B_'+k+'.png'),cv2.imread(S+'w_kh/a/A_'+k+'.png')]; R.append(np.hstack([cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA) for i in im]))
cv2.imwrite(S+'w_kh/a/'+out,np.vstack(R))
