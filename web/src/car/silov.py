"""photo crops with the traced outline (green) and the model's outline (red)"""
import sys,pickle,json,numpy as np,fit,cv2,ph
C=json.load(open('fit.json'))['C']; S=json.load(open('sil.json')); o=pickle.load(open(sys.argv[2],'rb')); V=np.vstack([o['body']['V'],o['roof']['V']]); F=[]; n=0
F=np.vstack([o['body']['F'],o['roof']['F']+len(o['body']['V'])]); R=[]
for it in sys.argv[3:]:
    k,b=it.split(':'); b=[float(v) for v in b.split(',')]; W=900; a,z,_=ph.crop(k,b,W,.4); a=a.copy(); m=np.zeros(a.shape[:2],'u1')
    for sg in (1,-1):
        px=fit.cam(np.repeat(np.array(C[k])[None],len(V),0),V*[sg,1,1]); T=((px-[b[0],b[1]])*z*8).round().astype(np.int32)[F]
        ok=(T.max(1)>-4000).all(1)&(T.min(1)<np.array(a.shape[:2][::-1])*8+4000).all(1)
        for t in T[ok]: cv2.fillConvexPoly(m,t,255,cv2.LINE_8,3)
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(a,cs,-1,(0,0,255),1)
    for q in S:
        if q.split(':')[0]==k: cv2.polylines(a,[((np.array(S[q])-[b[0],b[1]])*z*8).round().astype(np.int32)],False,(0,255,0),1,cv2.LINE_AA,3)
    cv2.putText(a,it,(6,16),0,.45,(0,255,255),1); R.append(a)
h=max(r.shape[0] for r in R); R=[np.vstack([r,np.zeros((h-r.shape[0],r.shape[1],3),'u1')]) for r in R]; cv2.imwrite(sys.argv[1],np.hstack(R),[1,92])
