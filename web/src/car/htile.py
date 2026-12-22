import sys,json,numpy as np,cv2,ph,fit,hold
k=sys.argv[1]; C=np.array(json.load(open(sys.argv[2]))[k]); hw=float(sys.argv[3]); N=sys.argv[4].split(','); T=[]; z=300/(2*hw)
for n in N:
    p=fit.cam(C[None],hold.nd(n)[None])[0]; b=(p[0]-hw,p[1]-hw,p[0]+hw,p[1]+hw); a=np.asarray(ph.crop(k,b,300,.4)[0]).copy(); a=cv2.resize(a,(300,300)); g=max(1,round(hw/5)); 
    for t in np.arange(np.ceil(b[0]/g)*g,b[2],g): x=int((t-b[0])*z); cv2.line(a,(x,0),(x,5 if t%(5*g) else 300),(0,255,255),1); t%(5*g)==0 and cv2.putText(a,'%g'%t,(x+2,10),0,.35,(0,255,255),1)
    for t in np.arange(np.ceil(b[1]/g)*g,b[3],g): y=int((t-b[1])*z); cv2.line(a,(0,y),(5 if t%(5*g) else 300,y),(0,255,255),1); t%(5*g)==0 and cv2.putText(a,'%g'%t,(2,y-2),0,.35,(0,255,255),1)
    cv2.drawMarker(a,(150,150),(0,0,255),cv2.MARKER_CROSS,14,1); cv2.putText(a,n,(200,290),0,.6,(0,0,255),2); T.append(a)
while len(T)%5: T.append(np.zeros((300,300,3),'u1'))
cv2.imwrite(sys.argv[5],np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)]),[1,93])
