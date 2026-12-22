"""grid.py OUT.jpg PHOTO [x0,y0,x1,y1] [WIDTH=1400] [BRIGHT=.36]   a photo (or part of it) with its 1500 px frame ruled on it, for reading off positions"""
import sys; from cam import *
o,v,*r=sys.argv[1:]; b=[float(a) for a in r[0].split(',')] if r and ',' in r[0] else [0,0,1500,PH[v]['h']]; r=[a for a in r if ',' not in a]; W=int(r[0]) if r else 1400; t=float(r[1]) if len(r)>1 else .36
z=W/(b[2]-b[0]); im=photo(v,3000 if z<=2 else min(9000,int(1500*z))); s=im.shape[1]/1500; a=im[int(b[1]*s):int(b[3]*s),int(b[0]*s):int(b[2]*s)]; a=tone(cv2.resize(a,(W,round(W*(b[3]-b[1])/(b[2]-b[0]))),interpolation=cv2.INTER_AREA if z<s else cv2.INTER_CUBIC),t)
st=next(q for q in (5,10,20,50,100) if q*z>=70); a=a.copy()
for ax in (0,1):
    for g in np.arange(np.ceil(b[ax]/st)*st,b[ax+2],st):
        p=int((g-b[ax])*z); ov=a.copy(); cv2.line(ov,(p,0) if ax==0 else (0,p),(p,a.shape[0]) if ax==0 else (a.shape[1],p),(0,220,255),1); a=cv2.addWeighted(ov,.38,a,.62,0); q=(p+3,11) if ax==0 else (2,p+12); cv2.putText(a,f'{g:g}',q,0,.4,(0,0,0),3,cv2.LINE_AA); cv2.putText(a,f'{g:g}',q,0,.4,(0,235,255),1,cv2.LINE_AA)
cv2.imwrite(o,a,[1,88]); print(a.shape[1],'x',a.shape[0])
