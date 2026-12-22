"""The lap: middle line and width from line.py, heights and cross fall from the raw survey points, racing line and speed.
Writes KH/track.npz.  s runs in driving direction (clockwise) from the start line."""
from osm import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as G1
import json
def resample(C,n=None,step=1.):
    C=np.r_[C,C[:1]]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; n=n or int(round(d[-1]/step)); s=np.arange(n)*d[-1]/n; return np.stack([np.interp(s,d,C[:,k]) for k in range(C.shape[1])],1),d[-1]
def smooth(C,sig): return np.stack([G1(C[:,k],sig,mode='wrap') for k in range(C.shape[1])],1)
def unshrink(C,sig,it=3):       # gaussian smoothing without the corner cutting (Taubin-like)
    o=C.copy(); 
    for _ in range(it): o=o+(C-smooth(o,sig))*.0 if False else o
    a=smooth(C,sig); return a+(smooth(C-a,sig))
def nrm(C):
    t=(np.roll(C,-1,0)-np.roll(C,1,0)); t/=np.hypot(*t.T)[:,None]; return t,np.stack([t[:,1],-t[:,0]],1)     # tangent; left-hand normal (x east, z south): left of heading (tx,tz) is (tz,-tx)
def curv(C,sig=4):
    t,_=nrm(C); h=np.unwrap(np.arctan2(t[:,1],t[:,0])); w=h[-1]-h[0]; w=round((w)/(2*np.pi))*2*np.pi if abs(w)>3 else 0; n=len(C); lin=np.arange(n)/n*w
    return -np.gradient(G1(h-lin,sig,mode='wrap'))+(-w/n)          # + = turning left
def main():
    """middle line and half width traced from the survey by line.py"""
    d=np.load(KH+'line.npz'); return np.stack([(d['EN'][:,0]-E0)/K,-(d['EN'][:,1]-N0)/K],1),float(d['L']),d['hw']
def heights(C,L,hw,win=2.5):
    """Asphalt heights from the raw survey points (both flights, 7.7 per square metre): at every metre a robust fit h = a + b*lateral + c*lateral**2 over 5 m of road.  No other smoothing than 1.5 m along the lap."""
    from survey import lap_points
    Q=lap_points(C,L,14); n=len(C); ds=L/n; w=np.interp(Q[:,0],np.arange(n)*ds,hw,period=L); br=np.abs(Q[:,0]-BRIDGE_S)<5; q=Q[(np.abs(Q[:,1])<w-.15)&(Q[:,5]>0)&(Q[:,7]==1)&(~br|(Q[:,4]==2))]; q=q[np.argsort(q[:,0])].astype(float); s=np.r_[q[:,0]-L,q[:,0],q[:,0]+L]; A=np.r_[q,q,q]; o=np.zeros((n,3)); sg=np.zeros(n)
    for i in range(n):
        a,b=np.searchsorted(s,[i*ds-win,i*ds+win]); y=A[a:b,1]; h=A[a:b,2]; d=s[a:b]-i*ds; w=1-(d/win)**2; M=np.stack([np.ones(len(d)),y,y*y,d,d*y],1); v=np.abs(h-np.median(h))<1.5
        for _ in range(5): W_=M*(w*v)[:,None]; c=np.linalg.solve(W_.T@M+1e-6*np.eye(5),W_.T@h); r=h-M@c; sg[i]=1.4826*np.median(np.abs(r))+1e-3; v=1/(1+(r/(2.5*sg[i]))**2)**2
        o[i]=c[:3]
    np.save(KH+'road_points.npy',q.astype(np.float32)); print('asphalt points',len(q),'scatter about the fit, m',np.percentile(sg,[50,95]).round(3)); return np.stack([G1(o[:,j],1.5,mode='wrap') for j in range(3)],1)
BRIDGE_S=90.6
# A plain first line inside the white lines, so that the later steps have one to start from; raceline.py replaces it with the fastest line over the kerbs.
def raceline(C,k,hw):
    """line of least bending within the road (car's middle at least 1.55 m from the edge).  A quadratic with bounds has one minimum; it is solved exactly by active sets, so the same lap always gives the same line"""
    from scipy.sparse import identity,diags,vstack
    from scipy.sparse.linalg import spsolve
    n=len(C); t,nl=nrm(C); lim=hw-1.55; I=identity(n,format='csr'); R=lambda m:I[(np.arange(n)+m)%n]; A=R(3)-2*I+R(-3); M=vstack([10*A@diags(nl[:,0]),10*A@diags(nl[:,1]),.02**.5*(R(1)-I)]).tocsr(); r=np.r_[10*(A@C[:,0]),10*(A@C[:,1]),np.zeros(n)]
    H=(M.T@M).tocsr(); g=M.T@r; w=H.diagonal(); o=np.zeros(n); st=np.zeros(n,int)
    for it in range(400):
        F=np.where(st==0)[0]; B=np.where(st!=0)[0]; o[B]=st[B]*lim[B]; o[F]=spsolve(H[F][:,F].tocsc(),-(g[F]+H[F][:,B]@o[B])); q=-(H@o+g)        # q: push of the bounds
        new=np.where(st==0,np.where(o>lim+1e-9,1,np.where(o<-lim-1e-9,-1,0)),np.where(st*q>=-1e-7*w,st,0))
        if (new==st).all(): break
        ch=np.where(new!=st)[0]
        if it>40: ch=ch[:1] if it>200 else ch[::2]                     # against going round in circles
        st[ch]=new[ch]
    q=-(H@o+g); print('racing line: rounds',it,'over the bounds',float(np.maximum(np.abs(o)-lim,0).max()),'left over push',float(np.abs(np.where(st==0,q,np.minimum(st*q,0))/w).max()),'at the edge on %.0f %% of the lap'%(100*(st!=0).mean())); return G1(o,6,mode='wrap')
GRIP=1.148          # fitted so that the lap takes 58.8 s: a real lap by this car's owner took a high 58
def speed(k,dR,grade,bank=0.,vert=0.,mu=GRIP):
    """IONIQ 5 N: 448 kW less 10 % on the way to the road, 2,235 kg and a driver, drag area 0.88 m2.  Gives 0-100 km/h in 3.4 s and 0-200 in 11.1 s; Hyundai says 3.4 and 10.9.
    bank: slope towards the inside of the corner; vert: vertical curvature (+ = dip), which loads or lightens the tyres.  Grip used for cornering is not there for braking or speeding up"""
    g=9.81; M=2320.; ka=np.abs(k); n=len(k); v=np.minimum(np.sqrt((mu+bank)*g/np.maximum(ka-mu*vert,1e-4)),72.); air=.5*1.22*.88/M
    left=lambda v,i:np.sqrt(max(0.,1-min(1.,v*v*ka[i]/((mu+bank[i]+mu*vert[i]*v*v/g)*g))**2))
    for _ in range(3):
        for i in range(n): j=(i+1)%n; a=min(.80*mu*g*left(v[i],i),403e3/M/max(v[i],5))-air*v[i]**2-.013*g-g*grade[i]; v[j]=min(v[j],np.sqrt(max(v[i]**2+2*a*dR[i],1)))
        for i in range(n)[::-1]: j=(i+1)%n; a=.92*mu*g*left(v[j],i)+air*v[j]**2+g*grade[i]; v[i]=min(v[i],np.sqrt(v[j]**2+2*a*dR[i]))
    return G1(v,3,mode='wrap')
if __name__=='__main__':
    if os.path.exists(KH+'origin.npy'): os.remove(KH+'origin.npy'); import sys; os.execv(sys.executable,[sys.executable]+sys.argv)      # work in the provisional frame
    C,L,hw=main(); n=len(C); ds=L/n; HF=heights(C,L,hw); h=HF[:,0]; k=curv(C,2.); s=np.arange(n)*ds; t,nl=nrm(C)
    o=raceline(C,k,hw); R=C+nl*o[:,None]; dR=np.hypot(*(np.roll(R,-1,0)-np.roll(R,1,0)).T)/2; kR=curv(R,3.)/dR
    camber=HF[:,1]+2*HF[:,2]*o; hr=h+HF[:,1]*o+HF[:,2]*o*o; ht=hr-camber*o                                                   # the plane that touches the road under the racing line: what the car stands on
    gr=(np.roll(hr,-1)-np.roll(hr,1))/2/dR; kv=G1(np.roll(gr,-1)-np.roll(gr,1),3,mode='wrap')/2/dR; v=speed(kR,dR,gr,-np.sign(kR)*camber*np.clip(np.abs(kR)/.004,0,1),kv); T=(dR*ds/ds/v).sum()*1
    P,tg=lap(); K3=cKDTree(C); nm=[]; a=0
    for e,name in tg:
        b=K3.query(P[min(e,len(P)-1)])[1]; idx=np.arange(a,b if b>=a else b+n)%n
        if name in("Duffus Dip","Leslie's","Scotsman","Butcher's","Arnold Clark Chicane","Clark's","Hislop's","Taylor's Hairpin"): q=idx[np.abs(k[idx]).argmax()] if name!="Hislop's" else idx[0]-60+np.searchsorted(np.cumsum(np.abs(k[idx[0]-60:idx[-1]])),np.abs(k[idx[0]-60:idx[-1]]).sum()/2); nm.append((name.replace('Arnold Clark ','The '),round(float(q*ds),1))); print(name,'mapped',round(a*ds),'to',round(b*ds),'sharpest at',round(q*ds),'radius',round(1/k[q]))
        a=b
    G=np.gradient(np.r_[h[-3:],h,h[:3]])[3:-3]/ds; print('lap',L,'m; highest minus lowest',np.ptp(h),'sum of climbs',np.clip(np.diff(np.r_[h,h[0]]),0,None).sum(),'grade %',G.min()*100,G.max()*100,'cross fall',HF[:,1].min(),HF[:,1].max(),'lap time',T,'v km/h',v.min()*3.6,v.max()*3.6); print(nm)
    e0,n0=C[0][0]*K+E0,N0-C[0][1]*K; np.save(KH+'origin.npy',np.array([e0,n0,h[0]]))
    np.savez(KH+'track.npz',C=C-C[0],h=h-h[0],hb=HF[:,1],hc=HF[:,2],ht=ht-h[0],k=k,hw=hw,camber=camber,rl=o,v=v,L=L,kR=kR,names=np.array(json.dumps(nm)))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig,a=plt.subplots(5,1,figsize=(18,15))
    for x,y,l in zip(a,(h-h[0],G*100,k,o,v*3.6),('height','grade %','curvature','racing line','km/h')): x.plot(s,y); x.grid(); x.set_ylabel(l); [x.axvline(q,color='k',lw=.5) for _,q in nm]
    a[2].plot(s,kR); a[3].plot(s,hw-1.55,lw=.5); a[3].plot(s,1.55-hw,lw=.5); plt.tight_layout(); os.makedirs(KH+'out',exist_ok=True); plt.savefig(KH+'out/prof.png',dpi=60)
