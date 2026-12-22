"""cmp.py OUT.jpg RENDERDIR PHOTO[:x0,y0,x1,y1] ...   each row: photo | model | photo with the model's edges in cyan.   env W=total width, N=2 to leave out the third"""
import sys; from cam import *
o,rd,*V=sys.argv[1:]; W=int(os.environ.get('W',1950)); N=int(os.environ.get('N',3)); w=W//N-4; R=[]
for s in V:
    v,*b=s.split(':'); b=[float(q) for q in b[0].split(',')] if b else [0,0,1500,PH[v]['h']]; h=round(w*(b[3]-b[1])/(b[2]-b[0])); r=cv2.imread(f'{rd}/{v}.png'); z=w/(b[2]-b[0]); p=flat(v,photo(v,3000 if z<=2 else min(7500,int(1500*z))))
    def cut(im): k=im.shape[1]/1500; q=im[int(b[1]*k):int(b[3]*k),int(b[0]*k):int(b[2]*k)]; return cv2.resize(q,(w,h),interpolation=cv2.INTER_AREA if q.shape[1]>w else cv2.INTER_CUBIC)
    a,c=tone(cut(p)),tone(cut(r)); L=[a,c]
    if N==3: g=cv2.GaussianBlur(cv2.cvtColor(c,6),(0,0),1.1); e=cv2.dilate(cv2.Canny(g,22,55),np.ones((2,2))); q=a.copy(); q[e>0]=(q[e>0]*.25+np.array([255,230,0])*.75).astype('u1'); L.append(q)
    R.append(np.hstack([np.pad(q,((0,6),(0,4),(0,0))) for q in L]))
S=np.vstack(R); cv2.imwrite(o,S,[1,86]); print(S.shape[1],'x',S.shape[0])
