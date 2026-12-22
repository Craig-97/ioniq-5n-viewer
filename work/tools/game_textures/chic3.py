exec(open('chic2.py').read().split("# across the road")[0])
NX0,NZ0=45-512.,190-512.; N=np.load(KH+'near.npz'); g=N['grav']; h=N['hard']; X,Y=np.meshgrid(lo[0]+(np.arange(W)+.5)/k,lo[1]+(np.arange(H)+.5)/k); f=lambda A:cv2.remap(A.astype(np.float32),(X-NX0-.5).astype(np.float32),((Y-NZ0)-.5).astype(np.float32),cv2.INTER_LINEAR); 
for A,c in((g,(0,200,255)),(h,(255,120,255))):
    m=(f(A)>0).astype(np.uint8); cs,_=cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(J,cs,-1,c,2)
cv2.imwrite('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/chic3.jpg',J[:, :])
