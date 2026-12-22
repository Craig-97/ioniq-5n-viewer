"""Plan of the lap out of the laser survey: the edge of the asphalt on both sides (asphalt sends back half as much light as grass, gravel or paint), the middle between them, and the walls of tyres
along the run-off.  Starts from the earlier line (data/line0.npz, OpenStreetMap and a drawn map).  Writes KH/line.npz (UTM metres; s = 0 on the painted start line) and KH/walls.npz"""
from survey import *
from track import nrm,resample,curv,G1
import scipy.sparse as sp,scipy.sparse.linalg as sl
from scipy.spatial import cKDTree
def img(Q,L,rs,rl,wide,sig=(1.5,.7)):
    """mean intensity on a grid of s (columns) and lateral (rows, +wide at the top)"""
    m=(abs(Q[:,1])<wide)&(Q[:,5]>0); w,h=int(round(L/rs)),int(2*wide/rl); a=(Q[m,0]/rs).astype(int)%w; b=((wide-Q[m,1])/rl).astype(int).clip(0,h-1); k_=b*w+a; F=np.bincount(k_,minlength=w*h).reshape(h,w).astype(np.float32); A=np.bincount(k_,weights=Q[m,3].astype(float),minlength=w*h).reshape(h,w).astype(np.float32); p=20
    g=lambda M:cv2.GaussianBlur(np.pad(M,((0,0),(p,p)),mode='wrap'),(0,0),sigmaX=sig[0]/rs,sigmaY=sig[1]/rl)[:,p:-p]; return g(A)/np.maximum(g(F),1e-5)
def path(cost,mv,k):
    """cheapest closed way through cost (rows x columns), at most mv rows per column, k: price of a slanting step"""
    h,w=cost.shape; c=np.concatenate([cost,cost],1); D=c[:,0].copy(); B=np.zeros(c.shape,np.int16); pen=[k*(d/max(mv,1))**2 for d in range(-mv,mv+1)]
    for j in range(1,2*w):
        S=np.stack([np.concatenate([np.full(max(0,-d),1e9),D[max(0,d):h+min(0,d)],np.full(max(0,d),1e9)])+pen[d+mv] for d in range(-mv,mv+1)]); a=S.argmin(0); D=S[a,np.arange(h)]+c[:,j]; B[:,j]=a-mv
    p=np.zeros(2*w,int); p[-1]=D.argmin()
    for j in range(2*w-1,0,-1): p[j-1]=p[j]+B[p[j],j]
    return np.r_[p[w:w+w//2],p[w//2:w]]
def edges(Q,L,mask,lo,hi,rs=.5,rl=.1,wide=16):
    M=img(Q,L,rs,rl,wide,(1.6,.22)); h,w=M.shape; lat=wide-(np.arange(h)+.5)*rl; c=np.cumsum(np.pad(M,((1,0),(0,0))),0); i=np.arange(h); K_=int(.9/rl); box=lambda a,b:(c[np.clip(i+b,0,h)]-c[np.clip(i+a,0,h)])/np.maximum(np.clip(i+b,0,h)-np.clip(i+a,0,h),1)[:,None]; up,dn=box(-K_,0),box(0,K_); out={}; x=np.arange(w)*rs
    for sd in(1,-1):
        inn=dn if sd>0 else up; e=np.clip((up-dn)*sd,-200,700)-.45*np.clip(inn-1180,0,900); ok=(lat*sd>lo)&(lat*sd<hi); e=np.where(ok[:,None],e,-4000.)
        for a,b in mask[sd]: m=(x>=a)&(x<=b); e[:,m]=np.where(ok[:,None],0,-4000)
        out[sd]=lat[path(-e,2,180.)]
    return out,x
def spl(y,wl,w):
    """periodic smoothing, sixth-order cut-off at wavelength wl"""
    n=len(y); D=sp.eye(n,format='csr')
    for _ in range(3): D=D-D[(np.arange(n)+1)%n]
    return sl.spsolve((sp.diags(w)+D.T@sp.diags((np.broadcast_to(wl,n)/2/np.pi)**6)@D).tocsc(),w*y)
MASK={1:[(186,232),(1795,1885)],-1:[(396,414),(1488,1540),(1800,1850)]}          # metres along line0 where another road joins and there is no edge to see
START=2033.55                                                                      # where the painted start line lies along the traced line, counted from the start of line0
def step(C,L,Q,mask,lo,hi):
    R,x=edges(Q,L,mask,lo,hi); n=len(C); s=np.arange(n)*L/n; k=np.abs(G1(curv(C,5),8,mode='wrap')); wl=G1(np.interp(k,[0,.008,.03],[60,30,14]),8,mode='wrap'); E={}
    for sd in(1,-1):
        y=np.interp(s,x,G1(R[sd],1.,mode='wrap'),period=L); w=np.ones(n)
        for a,b in mask[sd]: w[(s>=a)&(s<=b)]=1e-4
        for _ in range(3): f=spl(y,wl,w); w=np.where(np.abs(y-f)>.6,w*.05,w)
        E[sd]=f; r=np.abs(y-f)[w>.5]
    print('edge noise, m, 50/90/99 %:',np.percentile(r,[50,90,99]).round(2),'line moved',np.abs((E[1]+E[-1])/2).max().round(2)); T,N=nrm(C); C2,L2=resample(np.c_[C+N*((E[1]+E[-1])/2)[:,None],(E[1]-E[-1])/2]); return C2[:,:2],L2,C2[:,2]
def curve_fit(P,G,wl,step=.5):
    """a smooth open curve through noisy points P on the ground, near the guide G (points in order): the points are put in bins along the guide and smoothed along the curve's own length, not along the lap.  Both ends stay on the guide"""
    d=lambda c:np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; o=G
    for it in range(6):
        l=d(o); m=int(round(l[-1]/step))+1; x=np.linspace(0,l[-1],m); o=np.stack([np.interp(x,l,o[:,j]) for j in(0,1)],1); t=np.gradient(o,axis=0); t/=np.hypot(*t.T)[:,None]; nn=np.stack([t[:,1],-t[:,0]],1); q=cKDTree(o).query(P)[1]; e=((P-o[q])*nn[q]).sum(1); y=np.zeros(m); w=np.zeros(m)
        for i in np.unique(q): v=e[q==i]; v=v[np.abs(v)<.8]; y[i]=np.median(v) if len(v) else 0; w[i]=min(len(v),4)
        w[:3]=w[-3:]=1e3; y[:3]=y[-3:]=0; o=o+0; T_=o+nn*y[:,None]; D=sp.eye(m,format='csr'); D=(sp.eye(m-3,m,k=3)-3*sp.eye(m-3,m,k=2)+3*sp.eye(m-3,m,k=1)-sp.eye(m-3,m)).tocsr(); A=(sp.diags(w)+(wl/step/2/np.pi)**6*D.T@D).tocsc(); o=np.stack([sl.spsolve(A,w*T_[:,j]) for j in(0,1)],1)
    return o,y[w>0]
def hairpin(C,L,hw,Q,a=1600,b=1736):
    """The inside edge of the hairpin is so much shorter than the middle line that smoothing along the lap leaves a corner in it.  Here both edges are smoothed along themselves, and the middle line is laid again half way between them"""
    n=len(C); ds=L/n; T,N=nrm(C); R,x=edges(Q,L,{1:[],-1:[]},2.5,11.5); s=np.arange(a,b+.1,.5); i=np.arange(int(a/ds),int(b/ds)+1); E={}; f=lambda A:np.stack([np.interp(s,np.arange(n)*ds,A[:,j]) for j in(0,1)],1)
    for sd in(1,-1):
        P=f(C)+f(N)*np.interp(s,x,R[sd])[:,None]; G=C[i]+N[i]*(sd*hw[i])[:,None]; keep=np.hypot(*(P-G[cKDTree(G).query(P)[1]]).T)<.9; E[sd],r=curve_fit(P[keep],G,20.); print('hairpin',{1:'outside',-1:'inside'}[sd],'edge: survey points off the curve, m, 50/90 %',np.percentile(np.abs(r),[50,90]).round(2))
    m=len(i); F={sd:np.stack([np.interp(np.linspace(0,1,3000),np.linspace(0,1,len(E[sd])),E[sd][:,j]) for j in(0,1)],1) for sd in E}; fade=np.clip(np.minimum(np.arange(m),np.arange(m)[::-1])/14.,0,1); M=C[i].copy(); D=(sp.eye(m-3,m,k=3)-3*sp.eye(m-3,m,k=2)+3*sp.eye(m-3,m,k=1)-sp.eye(m-3,m)).tocsr(); w=np.ones(m); w[:4]=w[-4:]=1e4; A=sl.splu((sp.diags(w)+(24/2/np.pi)**6*D.T@D).tocsc())
    def across(M):                                                                     # where the line square to the middle meets both edges
        t=np.gradient(M,axis=0); t/=np.hypot(*t.T)[:,None]; q=np.stack([t[:,1],-t[:,0]],1); o={}
        for sd in F:
            V=F[sd][None]-M[:,None]; al=(V*t[:,None]).sum(2); la=(V*q[:,None]).sum(2)*sd; c=(al[:,:-1]*al[:,1:]<=0)&(la[:,1:]>1)&(la[:,1:]<16); f_=al[:,:-1]/(al[:,:-1]-al[:,1:]+1e-12); o[sd]=np.where(c,la[:,:-1]*(1-f_)+la[:,1:]*f_,99).min(1)
        return q,o[1],o[-1]
    for it in range(150):                                                              # half way between the edges, smooth over 24 m
        q,dl,dr=across(M); M=M+q*(np.where((dl<90)&(dr<90),(dl-dr)/2,0)*.4*fade)[:,None]; M=np.stack([A.solve(w*M[:,j]) for j in(0,1)],1); l=np.r_[0,np.cumsum(np.hypot(*np.diff(M,axis=0).T))]; M=np.stack([np.interp(np.linspace(0,l[-1],m),l,M[:,j]) for j in(0,1)],1)
    q,dl,dr=across(M); e=np.abs(dl-dr)/2*(fade>=1); print('hairpin: middle line off the exact middle by at most',e.max().round(3),'m'); O=np.c_[C,hw]; O[i]=np.c_[M,(dl+dr)/2*fade+hw[i]*(1-fade)]; O,L2=resample(O,n); return O[:,:2],L2,O[:,2],E
# where the tyre walls run, read off the unrolled survey pictures: s, lateral; the exact place is then found within 2.5 m of this
WALLS=dict(
 L1=(1,[(97,17),(150,20.5),(219,22.5),(222,23.5),(280,25.5),(292,27.5),(300,32),(330,38),(360,42)]), L2=(1,[(402,42),(430,35),(450,29),(470,20),(485,18),(500,17.5),(508,20),(514,24),(522,27),(540,21.5),(600,21.5),(628,24.5),(642,22),(655,23.5),(700,31),(735,35),(748,31),(762,23),(778,29),(800,27.5),(830,22.5),(870,21),(900,20),(943,20.5)]),
 L3=(1,[(954,21.5),(980,23),(1020,29),(1050,30),(1056,29.5),(1066,21.5),(1085,20),(1100,22),(1130,22),(1150,19),(1170,15),(1220,12.5),(1260,14.5),(1300,15),(1350,14),(1380,16),(1440,17),(1500,16),(1560,17.7),(1630,17),(1648,22),(1657,28)]), L4=(1,[(1680,30),(1688,22),(1700,16.5),(1750,15),(1790,14),(1819,12.7)]), L5=(1,[(1832,12),(1870,14.5),(1900,15),(1912,14.5),(1926,12.7)]),
 R1=(-1,[(2026,18),(2036,16.5),(2049,15.8),(2085,13.5),(2126,11.2),(2131,11),(2138,14),(2180,14),(2321,14.2),(2331,19.7),(2370,20.5),(2391,25),(2408,24.3)]), R2=(-1,[(556,33),(564,25),(575,25),(600,27.5),(625,33.5),(650,33.5),(680,29),(700,26),(725,23.5),(734,17),(742,16.7),(748,20)]), R3=(-1,[(779,21),(792,21),(797,24.5),(850,24),(900,23.5),(950,23.5),(1000,21.7),(1040,20.5),(1065,23.5),(1085,25.5),(1100,23),(1130,21.7),(1180,24),(1215,27.5),(1219,31)]),
 R4=(-1,[(1285,38),(1310,30),(1340,18),(1360,12.2),(1400,13.5),(1435,15.5),(1460,14.2),(1490,11.2),(1497,13),(1503,21),(1508,32)]), R5=(-1,[(1833,30),(1840,22),(1850,16.7),(1870,15),(1900,17),(1960,16),(1980,16),(2010,17.5),(2017,19)]))
def walls(C,L):
    T,N=nrm(C); n=len(C); Q=lap_points(C,L,48); out={}; rl=.1
    for nm,(sd,P) in WALLS.items():
        a,b=P[0][0],P[-1][0]; s=np.arange(a,b+.01,.5); g=np.interp(s,*np.array(P,float).T); m=(Q[:,1]*sd>3)&(Q[:,5]>0); q=Q[m]; qs=(q[:,0]-a+3)%L; k_=qs<b-a+6; q=q[k_]; qs=qs[k_]-3; o=q[:,1]*sd-np.interp(qs+a,s,g); k_=abs(o)<5; i=((qs[k_]+3)/.5).astype(int); j=((o[k_]+5)/rl).astype(int).clip(0,99); w=len(s)+14
        F=np.bincount(j*w+i,minlength=100*w).reshape(100,w).astype(np.float32); A=np.bincount(j*w+i,weights=q[k_,3],minlength=100*w).reshape(100,w).astype(np.float32); B=lambda M,x:cv2.GaussianBlur(M,(0,0),sigmaX=1.8,sigmaY=x/rl); I=B(A,.2)/(B(F,.2)+1e-3); J=B(A,1.3)/(B(F,1.3)+1e-3); c=np.clip((I-J)[:,6:6+len(s)],-500,200); off=(np.arange(100)+.5)*rl-5; c=c+np.where(abs(off)>2.6,2000,0)[:,None]+(off**2*8)[:,None]
        D=c[:,0].copy(); Bk=np.zeros(c.shape,np.int16); mv=3; pen=[14*d*d for d in range(-mv,mv+1)]
        for t in range(1,len(s)): S_=np.stack([np.concatenate([np.full(max(0,-d),1e9),D[max(0,d):100+min(0,d)],np.full(max(0,d),1e9)])+pen[d+mv] for d in range(-mv,mv+1)]); x=S_.argmin(0); D=S_[x,np.arange(100)]+c[:,t]; Bk[:,t]=x-mv
        p=np.zeros(len(s),int); p[-1]=D.argmin()
        for t in range(len(s)-1,0,-1): p[t-1]=p[t]+Bk[p[t],t]
        lat=g+G1(off[p],2.5,mode='nearest'); dark=c[p,np.arange(len(s))]; out[nm]=np.stack([s,sd*lat],1); print(nm,'found on',(dark<-120).mean().round(2),'of its length; moved from the reading by',np.abs(lat-g).mean().round(2),'m')
    np.savez(KH+'walls.npz',**out)
if __name__=='__main__':
    if os.path.exists(KH+'origin.npy'): E_,N_=np.load(KH+'origin.npy')[:2]
    d=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/line0.npz')); import geo; C=np.stack([(d['EN'][:,0]-geo.E0)/K,-(d['EN'][:,1]-geo.N0)/K],1); L=float(d['L']); C0,L0=C,L
    C,L,hw=step(C,L,lap_points(C,L,32),MASK,1.5,12.)
    for it in range(3):
        T_=cKDTree(C); to=lambda a:float(T_.query(C0[int(a/L0*len(C0))])[1]*L/len(C)); C,L,hw=step(C,L,lap_points(C,L,32),{sd:[(to(a),to(b)) for a,b in MASK[sd]] for sd in MASK},2.5,11.5)
    i=int(round(START/L*len(C))); C=np.roll(C,-i,0); hw=np.roll(hw,-i); print('lap',round(L,1),'m; width',(2*hw.min()).round(1),(2*np.median(hw)).round(1),(2*hw.max()).round(1),'m; line0 was off by (50/90/100 %)',np.percentile(cKDTree(C).query(C0)[0],[50,90,100]).round(2))
    C,L,hw,_=hairpin(C,L,hw,lap_points(C,L,32))
    np.savez(KH+'line.npz',EN=np.stack([C[:,0]*K+geo.E0,geo.N0-C[:,1]*K],1),L=L,hw=hw); walls(C,L)
