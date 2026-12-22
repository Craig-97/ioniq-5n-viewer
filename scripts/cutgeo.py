"""Shoulder cut-out trim, built only from measured edges (refs/cutba.pkl, cutmid, reray). Seat frame, mm, x>=0 half (mirrored)."""
import numpy as np,pickle,curves as cu
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
D=pickle.load(open('../refs/cutba.pkl','rb')); N=460
_d=lambda q:cu.basis(len(q),np.linspace(0,1,4000))@q
def al(P): return np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
#      0 top centre ... 5 top x=137 | 6 shoulder 7,8,9 wall 10 corner | 11.. bottom ... 19 bottom centre
LX=[0,60,85,105,120,137.5,159]; LZ=[19,6,-4]; LB=[173,146,125,104,88,76,60,30,0]
def marks(P):
    i=int(np.argmax(P[:,0])); c=int(np.argmax(P[:,0]-1.1*P[:,2])); m=[int(np.argmin(abs(P[:i,0]-x))) for x in LX]; k=m[-1]
    m+= [k+int(np.argmin(abs(P[k:c,2]-z))) for z in LZ]+[c]+[c+int(np.argmin(abs(P[c:,0]-x))) for x in LB]; m[0]=0; m[-1]=len(P)-1; return np.array(m)
tr=_d(D['C']['tr']); rt=_d(D['C']['rt']); tr[0,0]=tr[-1,0]=rt[0,0]=rt[-1,0]=0
mt,mr=marks(tr),marks(rt); st,sr_=al(tr),al(rt); U=st[mt]/st[-1]; u=np.linspace(0,1,N)
def on(P,s,m):
    t=np.interp(u,U,s[m]); t=gaussian_filter1d(t-u*s[-1],6,mode='nearest'); t=t-(t[0]+(t[-1]-t[0])*u)+u*s[-1]; return np.stack([np.interp(t,s,P[:,k]) for k in range(3)],1),t
TR,tt=on(tr,st,mt); RT,_t=on(rt,sr_,mr)
def loop(L,base,sig=5.,step=False,crease=0.):
    """dense closed half-loop through 20 measured landmarks, carried as a smooth offset from an outline"""
    L=np.array(L,float); assert len(L)==20; B=np.stack([np.interp(U,u,base[:,k]) for k in range(3)],1); o=PchipInterpolator(U,L-B)(u); s=np.full(N,sig)
    a=gaussian_filter1d(np.r_[o[1:41][::-1],o,o[-41:-1][::-1]],sig,axis=0)[40:-40]
    if step: b=gaussian_filter1d(np.r_[o[1:41][::-1],o,o[-41:-1][::-1]],1.0,axis=0)[40:-40]; w=np.exp(-((u-(U[15]+U[16])/2)/(.9*(U[16]-U[15])))**4)[:,None]; a=a*(1-w)+b*w
    a[:,0]+=(L[0,0]-B[0,0]-a[0,0])*np.exp(-u/.02); X=base+a
    if crease:   # flat wall and flat floor meeting in a tight fold (radius ~2 mm), as moulded
        A=gaussian_filter1d(np.stack([np.interp(u,U,L[:,k]) for k in range(3)],1),2.0,axis=0,mode='nearest'); s=np.interp(u,[U[8],U[9]-.004,U[11]+.004,U[12]],[0,1,1,0]); s=s*s*(3-2*s)*crease; X=X*(1-s[:,None])+A*s[:,None]
    return X
FL=loop([(0,-15,40),(60,-13.3,39.8),(85,-10.5,39.8),(105,-11,38.6),(119,-13.5,36),(134.5,-20.5,32),(153.5,-31.5,25),(165.5,-40.5,16),(172.8,-46,4.5),(175,-49,-4),(174.3,-50.5,-11.6),(167,-47,-16.2),(146,-35,-17),(125,-26,-16.6),(104,-20,-16),(88,-16.5,-15.7),(76,-15,-15.5),(60,-13.5,-15.3),(30,-12.5,-15),(0,-12,-15)],TR)
P2=loop([(0,-6,36.8),(60,-5,36.8),(85,-4,36.3),(105,-4,35),(120,-6,32.6),(135.5,-11,28.6),(152,-20.5,23),(164.5,-29,15.8),(169.6,-34.5,7),(170.4,-38.5,0),(168.6,-41,-7.4),(163,-31.5,-14.8),(145.6,-27.7,-12.9),(125,-21.6,-10.7),(105,-14.3,-10.2),(88,-10.8,-9.3),(76,-9.2,-8),(60,-8,-7.6),(30,-7.5,-7.5),(0,-7.5,-7.5)],TR,crease=.8)
T3=loop([(0,3,32.6),(62,3,32.6),(85,3,32.2),(105,3,30.6),(119,2.5,28.4),(136,0,24.3),(150.5,-4.5,19.4),(159,-10.5,13.5),(163.3,-13.6,5),(165,-13.3,0),(165.3,-12.6,-4.9),(158,-19,-9.6),(144.8,-20.8,-9.2),(124.7,-15.6,-8),(104.3,-11.5,-7.3),(87.6,-8.3,-5.3),(76,-6.5,-3.1),(62,-5.2,-2.6),(30,-2.5,-3),(0,-2.5,-3)],TR,3.5,crease=1.)
G4=loop([(0,8,33.4),(62,8,33.4),(85,8,33),(105,8,31.3),(119,7.5,29),(136,5,25),(150.5,0,20),(159.3,-6,14),(163.3,-10,5.3),(164.8,-10.6,0),(164,-10.8,-5.6),(157,-8,-8.2),(138,.3,-6.7),(124.9,4.4,-5.8),(104,8.8,-5.4),(87.9,13.6,-2.7),(77,14.8,-1.5),(62,16,-1.9),(30,16,-2),(0,16,-2)],TR,3.,crease=1.)
R5=loop([(0,30,35.6),(62,30,35.6),(85,30,35.2),(105,28,33.9),(121,25,31.1),(138,20,27.3),(153.5,14,21.4),(162,9.3,14),(165.6,6.7,5),(166.3,5.6,-1),(164.8,6,-7.4),(157,7.5,-9),(138,12.5,-8),(122,16,-7.2),(105,18.7,-6.9),(88,21.5,-5.3),(76,23,-4),(60,24,-3.8),(30,24,-4),(0,24,-4)],RT,4.,crease=1.)
R6=loop([(0,53,36),(62,51,36),(86,47.5,36),(104,43.5,35.4),(120,39.8,33),(137,35.5,29.4),(153.5,29.3,24.2),(163.5,24,17.6),(168.3,19,7),(169.4,16.4,-1),(164.6,14.8,-8.6),(157,18.3,-9.1),(138,22.2,-8.7),(120,25.6,-8.4),(105,27.9,-8.2),(82,28.9,-7.4),(72.5,37.2,-5.5),(60,38.2,-5.4),(30,38,-5.8),(0,37.4,-6.1)],RT,3.,True,crease=.9)
R7=loop([(0,57.6,41),(62,55,41),(86,51,40.8),(106,46.8,39.6),(123.5,42.8,36.9),(141.5,37.4,33),(159,31.4,26.4),(169.5,25.9,18),(174.3,21.6,6.6),(175.6,19.7,-2.4),(172.3,20.4,-10.8),(164,20.5,-15.6),(142,27.5,-15.5),(123.5,31.7,-15.4),(103,36,-15.3),(84.5,39.4,-15),(75.5,45.4,-13.7),(62,47.6,-14),(30,49.6,-14.4),(0,50.4,-14.4)],RT,3.,True,crease=.35)
def outw(L):
    t=np.gradient(L,axis=0); n=np.c_[-t[:,2],np.zeros(N),t[:,0]]; n/=np.linalg.norm(n,axis=1)[:,None]; c=L-L.mean(0)*[0,1,1]; 
    return n*np.sign((n*c).sum(1).mean())
def loft(S,R,ns=3,nf=5):
    """flat faces between stations, each station a fold with its own fillet length R (scalar or per-row), mm"""
    S=[np.asarray(s,float) for s in S]; n=len(S); seg=[S[i+1]-S[i] for i in range(n-1)]; ln=[np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None] for d in seg]; out=[S[0]]; tag=[0.]; last=S[0]; li=0.
    for i in range(1,n):
        if i==n-1: a=S[i]; ra=None
        else:
            r=np.broadcast_to(np.asarray(R[i],float),(N,))[:,None]; r=np.minimum(r,.46*np.minimum(ln[i-1],ln[i])); a=S[i]-seg[i-1]/ln[i-1]*r; b=S[i]+seg[i]/ln[i]*r
        for t in np.linspace(0,1,ns+1)[1:]: out.append(last+(a-last)*t); tag.append(li+(i-li)*t)
        if i<n-1:
            for t in np.linspace(0,1,nf)[1:]: out.append((1-t)**2*a+2*t*(1-t)*S[i]+t*t*b); tag.append(i+.4*t)
            last=b; li=i+.4
    return np.stack(out,1),np.array(tag)
def build(add):
    oF,oR,oG=outw(TR),outw(RT),outw(G4); e=lambda y:np.array([0,y,0.])
    sm01=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    top=u<U[6]; cen=(1-sm01(60,72,TR[:,0]))*top; cen=cen[:,None]            # flat gloss fascia over the plate
    d=FL-TR; roll=[TR+.10*d*[1,0,1]+e(-1.5),TR+.34*d*[1,.4,1]+e(-2.5),TR+.68*d*[1,.6,1]+e(-1.9)]
    flat=[TR*1+[0,-1.2,-.35],TR+[0,-1.6,-2.4],TR+[0,-1.5,-4.5]]; roll=[a*(1-cen)+b*cen for a,b in zip(roll,flat)]
    # side panel: recessed 0.9 mm between the lip and the measured edge PA
    pan=(sm01(U[6]+.35*(U[7]-U[6]),U[6]+.55*(U[7]-U[6]),u)*(1-sm01(U[9]+.55*(U[10]-U[9]),U[9]+.8*(U[10]-U[9]),u))); oP=outw(P2)*pan[:,None]; unit=lambda d:d/np.linalg.norm(d,axis=1)[:,None]; f1=unit(P2-FL); f2=unit(P2-FL)
    bot=sm01(U[10],U[11],u); step=np.exp(-((u-(U[15]+U[16])/2)/(1.1*(U[16]-U[15])))**4)
    S=[TR+oF*7+e(17),TR+oF*.6+e(1),*roll,FL,FL+f1*1.6+oP*.9,P2-f2*1.0+oP*.9,P2,T3,G4,G4+oG*.7+e(.35),G4+oG*4+e(.5)]
    G,v=loft(S,[0,1.,3.,6.,6.,3.5,.7,.6,.6*pan+2.2*(1-pan),3.5+5*bot,.35,.3,0],3,5)
    satin=(1-sm01(4.7,6.2,v))[None]*(1-cen)*np.ones((N,1))
    g=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1))[:,5:16,1].mean(); add('trim_front',G,'trim','S',attr=satin,flip=g>0)
    # rear moulding: duct wall, floor, ledge with crisp crest, lip
    gp=np.array([0,.75,0]); d=R7-RT; o=[RT+oR*6+e(-14),RT+oR*.5+e(-.6),RT+.12*d*[1,0,1]+e(1.5),RT+.45*d*[1,.75,1]+e(1.6)]
    S=[G4+oG*4.5+gp,G4+oG*.9+gp,G4+oG*.35+gp*1.4,R5,R6,R7,o[3],o[2],o[1],o[0]]
    G,v=loft(S,[0,.3,.4,14.,1.3*bot+3.5*(1-bot),1.3*bot+5*(1-bot),4.,1.6,.7,0],4,6); g=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1))[:,-26:-12,1].mean(); add('trim_rear',G,'trim_rear','S',attr=np.zeros(G.shape[:2]),flip=g<0)
    block(add)
def block(add):
    """N plate bridge: flared body, joint line at y=18, rear face leaning 4 deg, base bead"""
    lv=np.r_[-6,-4.4,-3.6,-3.1,-2.5,-1.8,-1.1,-.4,.4,1.6,np.linspace(4,31,8),34,38]; R=[]
    for z in lv:
        w=np.clip(z,-3,34)/32; L=lambda a,b:a+(b-a)*w; yr=42.2+.068*np.clip(z,0,40)
        side=[(L(54.7,59.8),0.),(L(57.8,63.),.45),(L(60.,65.3),1.6),(L(61.2,66.4),3.2),(L(62.6,67.4),8.),(L(64.,68.4),17.6),(L(63.5,67.9),17.75),(L(63.5,67.9),18.35),(L(64.1,68.5),18.5),(L(63.8,68.2),25.),(L(62.3,67.),31.),(L(60.6,65.6),35.2),(L(57.8,63.),yr-2.6),(L(54,59.4),yr-.5),(L(50,55.5),yr)]
        P=np.array([(0,0),(18,0),(36,0),(48,0)]+side+[(38,yr),(20,yr),(0,yr)],float)
        # foot: undercut 1.6..4 mm below z=0 with a round bead at z=-3
        uc=np.clip(-z/1.2,0,1); bead=1.35*np.sqrt(np.clip(1-((z+2.9)/1.35)**2,0,1)); c=np.array([0,20.]); t=np.gradient(P,axis=0); n=np.c_[t[:,1],-t[:,0]]; n/=np.linalg.norm(n,axis=1)[:,None]; n=n*np.sign((n*(P-c)).sum(1))[:,None]; rear=np.clip((P[:,1]-30)/8,0,1)[:,None]; P=P-n*uc*(1.2+3.3*rear)+n*bead; P[0,0]=P[-1,0]=0; R.append(np.c_[P,np.full(len(P),z)])
    G=np.array(R); k=G.shape[1]; s=np.arange(k); t=np.concatenate([np.linspace(a,a+1,3,endpoint=False) for a in range(k-1)]+[[k-1]]); G=PchipInterpolator(s,G,axis=1)(t); g=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1))[:,:8,1].mean(); add('centre_block',G,'plate','S',attr=np.zeros(G.shape[:2]),flip=g>0)
if __name__=='__main__':
    import curves,cutfit as cf
    for n,L in dict(FL=FL,P2=P2,T3=T3,G4=G4,R5=R5,R6=R6,R7=R7).items(): t=np.diff(L,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; print(n,'len %.0f'%al(L)[-1],'max turn/step %.1f deg'%np.degrees(np.arccos(np.clip((t[1:]*t[:-1]).sum(1),-1,1))).max())
    print('clear opening per side: x %.0f..%.0f'%(66,T3[:,0].max()),' height at x=100: %.1f'%(np.interp(100,T3[:150,0],T3[:150,2])-np.interp(-100,-T3[260:,0],T3[260:,2])))
