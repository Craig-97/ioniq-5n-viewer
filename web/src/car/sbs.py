"""side by side: python sbs.py OUT PHOTO:box …  model left, photo right"""
import sys,subprocess,cv2,numpy as np
o=[]
for s in sys.argv[2:]:
    subprocess.run([sys.executable,'show.py','_s.jpg','paint',s+':s'],check=True); a=cv2.imread('_s.jpg'); h=a.shape[0]//2; o.append(np.hstack([a[:h],a[h:2*h]]))
w=max(x.shape[1] for x in o); cv2.imwrite(sys.argv[1],np.vstack(o),[1,88])
