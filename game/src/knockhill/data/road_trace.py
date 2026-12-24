"""Outlines read off the brightness of the open laser survey (tile NT0694, phases 4 and 5). usage, in game/src/knockhill: python data/road_trace.py OUT_DIR/ LAZ_DIR"""
import sys; sys.path.insert(0,'.')
import numpy as np,cv2,laspy
from survey import from_osgb,to_osgb
from scipy.ndimage import gaussian_filter1d as G1,map_coordinates,median_filter
O=sys.argv[1]; B=(-230,-385,600,90); R=.25; W=int((B[2]-B[0])/R); H=int((B[3]-B[1])/R); A=np.zeros((H,W)); D=A.copy()
for f in('p4','p5'):
    l=laspy.read(sys.argv[2]+f'/{f}.laz'); k=np.asarray(l.classification)==2; x,z=from_osgb(np.asarray(l.x)[k],np.asarray(l.y)[k]); I=np.asarray(l.intensity)[k].astype(float); s=np.asarray(l.point_source_id)[k]; m=(x>B[0])&(x<B[2])&(z>B[1])&(z<B[3]); x,z,I,s=x[m],z[m],I[m],s[m]
    for q in np.unique(s):
        c=s==q; 
        if c.sum()<20000: continue
        r=np.argsort(np.argsort(I[c]))/c.sum(); j=((z[c]-B[1])/R).astype(int); i=((x[c]-B[0])/R).astype(int); np.add.at(A,(j,i),r); np.add.at(D,(j,i),1)
A=cv2.GaussianBlur(A,(0,0),1.3); D=cv2.GaussianBlur(D,(0,0),1.3); I=np.where(D>.02,A/np.maximum(D,1e-6),.6).astype('f4')
WAY={'a823':([[-20,-391],[51.5,-328.5],[138.6,-255.3],[234.7,-167.3],[298.6,-109.5],[333.9,-80.7],[379.8,-47.8],[427.5,-19.1],[496.2,16.9],[511.9,23.4],[573.4,48.5]],3.6),'drive':([[51.5,-328.5],[-188.9,-188.6],[-186.6,-148.4],[-187,-130]],3.)}
def rs(P,st=1.):
    u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=int(round(u[-1]/st)); q=np.linspace(0,u[-1],n+1); return np.stack([np.interp(q,u,P[:,i]) for i in(0,1)],1)
f=lambda P:map_coordinates(I,[(P[...,1]-B[1])/R-.5,(P[...,0]-B[0])/R-.5],order=1,mode='nearest'); t=np.arange(-7,7.01,.1); out={}; im=cv2.cvtColor((np.clip(I,0,1)*255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
for nm,(P,h0) in WAY.items():
    C=rs(np.array(P,float)); C[2:-2]=G1(C,3,axis=0)[2:-2]; hw=np.full(len(C),h0)
    for it in range(10):
        T=np.gradient(C,axis=0); T/=np.hypot(*T.T)[:,None]; N=np.stack([T[:,1],-T[:,0]],1); V=G1(f(C[:,None]+N[:,None]*t[None,:,None]),6,axis=0); g=np.gradient(V,axis=1); lim=3. if it<3 else 1.2
        L=np.array([t[np.argmax(g[i]*np.exp(-((t-hw[i])/lim)**2)*(t>1))] for i in range(len(C))]); Q=np.array([t[np.argmax(-g[i]*np.exp(-((t+hw[i])/lim)**2)*(t<-1))] for i in range(len(C))])
        L=G1(median_filter(L,41),8); Q=G1(median_filter(Q,41),8); C=C+N*((L+Q)/2*.6)[:,None]; C=G1(C,6,axis=0,mode='nearest') if nm=='a823' else G1(C,2,axis=0,mode='nearest'); hw=(L-Q)/2
    out[nm+'_C']=C; out[nm+'_hw']=hw; print(nm,len(C),'half width',np.percentile(hw,[5,50,95]).round(2),C[[0,-1]].round(1).tolist()); T=np.gradient(C,axis=0); T/=np.hypot(*T.T)[:,None]; N=np.stack([T[:,1],-T[:,0]],1)
    for sd in(1,-1): cv2.polylines(im,[np.round((C+N*(hw*sd)[:,None]-[B[0],B[1]])/R).astype(np.int32).reshape(-1,1,2)],False,(0,255,0) if nm=='a823' else (0,128,255),2)
np.savez(O+'road_lines.npz',**out); cv2.imwrite(O+'roads.jpg',cv2.resize(im,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
