"""Outlines read off the brightness of the open laser survey (tile NT0694, phases 4 and 5). usage, in game/src/knockhill: python data/kart_brightness.py OUT_DIR/ LAZ_DIR"""
import sys; sys.path.insert(0,'.')
import numpy as np,laspy,cv2
from survey import from_osgb,to_osgb
O=sys.argv[1]; B=(30,-135,230,-15); R=.2; W=int((B[2]-B[0])/R); H=int((B[3]-B[1])/R); acc=0; al=[]
for f in('p4','p5'):
    l=laspy.read(sys.argv[2]+f'/{f}.laz'); E,N=np.asarray(l.x),np.asarray(l.y); c=[to_osgb(a,b) for a in(B[0],B[2]) for b in(B[1],B[3])]; c=np.array(c); m=(E>c[:,0].min())&(E<c[:,0].max())&(N>c[:,1].min())&(N<c[:,1].max()); x,z=from_osgb(E[m],N[m]); k=np.asarray(l.classification)[m]==2; I=np.asarray(l.intensity)[m].astype(float); src=np.asarray(l.point_source_id)[m]
    for s in np.unique(src[k]):
        q=k&(src==s); 
        if q.sum()<2000: continue
        i=((x[q]-B[0])/R).astype(int); j=((z[q]-B[1])/R).astype(int); ok=(i>=0)&(i<W)&(j>=0)&(j<H); r=np.argsort(np.argsort(I[q]))/q.sum(); A=np.zeros((H,W)); D=A.copy(); np.add.at(A,(j[ok],i[ok]),r[ok]); np.add.at(D,(j[ok],i[ok]),1); al.append((A,D)); print(f,s,q.sum())
A=sum(a for a,_ in al); D=sum(d for _,d in al); A=cv2.GaussianBlur(A,(0,0),1.3); D=cv2.GaussianBlur(D,(0,0),1.3); I=np.where(D>.02,A/np.maximum(D,1e-6),.5); np.save(O+'int.npy',I.astype('f4'))
im=cv2.resize((np.clip(I,0,1)*255).astype(np.uint8),None,fx=1.6,fy=1.6); im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR); S=1.6/R
import osm
w=osm.way(88284572); cv2.polylines(im,[np.round((w-[B[0],B[1]])*S).astype(np.int32).reshape(-1,1,2)],False,(255,0,255),1)
for v in range(40,230,20): cv2.putText(im,str(v),(int((v-B[0])*S),12),0,.45,(0,255,255),1)
for v in range(-130,-15,20): cv2.putText(im,str(v),(2,int((v-B[1])*S)),0,.45,(0,255,255),1)
cv2.imwrite(O+'int.png',im); print(im.shape, w.round(1).tolist())
