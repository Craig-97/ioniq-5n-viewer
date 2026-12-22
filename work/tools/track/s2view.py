import numpy as np,cv2
D='/tmp/claude-0/s/702872811153/scratchpad/kh/'
z=np.load(D+'s2/stack.npz'); A=z['A'].astype(np.float32); ox,oy=z['org']; M=np.median(A[:3],0)
def im(M,s=1): x=np.clip(M[[2,1,0]].transpose(1,2,0)/2500,0,1)**(1/2.0)*255; return cv2.resize(x.astype(np.uint8),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
cx,cy=468516,6220608; c=int((cx-ox)/10); r=int((oy-cy)/10)
cv2.imwrite(D+'out/s2_near.png',im(M[:,r-55:r+55,c-70:c+70],10)); cv2.imwrite(D+'out/s2_far.png',im(M,.75))
