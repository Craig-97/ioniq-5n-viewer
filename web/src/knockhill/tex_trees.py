"""Cut-out atlas (own work, all procedural): trees grown as leaf clouds, lit through their own density, seen from the side.
1024 x 1024: left half = R light from the open sky, G sun from the left, B sun from the right; right half = coverage. 2 x 4 cells of 256."""
import numpy as np,cv2,sys,os
KH=os.environ.get('KH','/tmp/claude-0/s/702872811153/scratchpad/w_track/kh/'); r=np.random.default_rng(11)
def seg(a,b,m,rad): t=r.random(m)[:,None]; return a+(b-a)*t+r.normal(0,1,(m,3))*rad
def spruce(h=1.,w=.19,dens=1.,ragged=.25,bare=.06,seed=1):
    P=[];S=[];K=[]; nw=int(34)
    for i in range(nw):
        y=bare+(1-bare)*(i+.5+r.uniform(-.3,.3))/nw; f=(1-y)/(1-bare); R=w*(f**.8)*(1+r.normal(0,ragged*.5))+.006; nb=int(8+7*f)
        for b in range(nb):
            a=r.uniform(0,2*np.pi); L=R*r.uniform(.6,1.12); d=np.array([np.cos(a),0,np.sin(a)]); st=np.array([0,y,0]); en=st+d*L+[0,-L*r.uniform(.2,.75)+L*L*1.1,0]; m=int(105*dens*(.25+L/w)); t=r.random(m)**.7; p=st+(en-st)*t[:,None]; sp=.010+.030*L/w*(1-.55*t); p+=np.c_[r.normal(0,1,m)*sp,-np.abs(r.normal(0,1,m))*sp*.75,r.normal(0,1,m)*sp]; P.append(p); S.append(np.full(m,.0042)); K.append(r.normal(.0,.12,m)+.25*(t-.5)+r.normal(0,.1))
    tr=np.c_[r.normal(0,.0035,900),r.random(900)*.96,r.normal(0,.0035,900)]; P.append(tr); S.append(np.full(900,.004)); K.append(np.full(900,-.45)); return np.concatenate(P),np.concatenate(S),np.concatenate(K)
def broad(w=.42,trunk=.16,blobs=30,dens=1.,flat=1.,leaf=.0075,seed=1,open_=.0):
    P=[];S=[];K=[]; c=[]
    for i in range(blobs):
        for _ in range(60):
            q=r.uniform(-1,1,3); 
            if (q**2).sum()<1: break
        q=q/np.linalg.norm(q)*np.linalg.norm(q)**.45; cy=(1+trunk)/2; c.append([q[0]*w*.72,cy+q[1]*(1-trunk)/2*.76*flat,q[2]*w*.72,r.uniform(.10,.20)*(w/.42)])
    c=np.array(c)
    for x,y,z,rad in c:
        q=int(95*dens*(rad/.15)**2); d=r.normal(0,1,(q,3)); d/=np.linalg.norm(d,axis=1)[:,None]; tw=np.c_[x,y,z]+d*(rad*(.35+.85*r.random(q)**.6))[:,None]*[1,.8,1]; m=34; o=r.normal(0,1,(q,m,3))*np.array([.0135,.0085,.0135]); p=(tw[:,None]+o+d[:,None]*r.random((q,m,1))*.02).reshape(-1,3); kk=np.repeat(r.normal(0,.13,q),m)
        keep=p[:,1]>trunk*.75; P.append(p[keep]); S.append(np.full(keep.sum(),leaf*.72)); K.append(kk[keep]+r.normal(0,.12,keep.sum()))
        a=np.array([0,trunk*.9,0]); mm=260; b=seg(a,np.array([x,y,z]),mm,.003); P.append(b); S.append(np.full(mm,.0045)); K.append(np.full(mm,-.5))
    t=seg(np.array([0,0,0.]),np.array([.0,trunk*1.6,0]),1500,.010*(w/.42)); P.append(t); S.append(np.full(1500,.007)); K.append(np.full(1500,-.45)); return np.concatenate(P),np.concatenate(S),np.concatenate(K)
def shrub():
    P=[];S=[];K=[]
    for i in range(620):
        x=r.uniform(-.49,.49); top=.50*(1-(abs(x)/.53)**2.2)*(.8+.35*np.sin(x*17+1)*np.sin(x*7))+.05; y=top*r.random()**.45; m=60; p=np.array([x,y,r.uniform(-.16,.16)])+r.normal(0,1,(m,3))*[.018,.014,.018]+np.outer(r.random(m),[r.normal(0,.03),.035,r.normal(0,.03)]); g=p[:,1]>0; P.append(p[g]); S.append(np.full(g.sum(),.0042)); K.append(np.full(g.sum(),r.normal(0,.14))+r.normal(0,.12,g.sum()))
    return np.concatenate(P),np.concatenate(S),np.concatenate(K)
def rushes():
    """a strip of long grass gone to seed: clumps of blades of uneven height, thinning towards both ends"""
    P=[];S=[];K=[]; cl=[(r.uniform(-.44,.44),r.uniform(.45,1.),r.uniform(.03,.08)) for _ in range(17)]
    for i in range(900):
        x0,hc,w=cl[r.integers(len(cl))]; x=np.clip(x0+r.normal(0,w),-.485,.485); h=hc*r.uniform(.35,.97)*(1-(abs(x)/.56)**3); lean=(x-x0)*2.2+r.normal(0,.14); m=int(40+90*h); t=np.linspace(0,1,m); p=np.c_[x+lean*t**1.8*h*.6,t*h-.10*h*abs(lean)*t**3,np.full(m,r.normal(0,.10))]; P.append(p); S.append(np.full(m,.0030)*(1.25-.6*t)); K.append(np.full(m,r.normal(0,.22))+.45*(t-.5))
        if r.random()<.22: q=p[-1]+np.c_[r.normal(0,.006,26),r.uniform(-.07,.01,26),r.normal(0,.006,26)]; P.append(q); S.append(np.full(26,.0034)); K.append(np.full(26,.35)+r.normal(0,.15,26))
    return np.concatenate(P),np.concatenate(S),np.concatenate(K)
def shade(P,S,dirs,G=72,ext=1.0):
    lo=P.min(0)-.02; hi=P.max(0)+.02; q=((P-lo)/(hi-lo).max()*(G-1)).astype(int); V=np.zeros((G,G,G),np.float32); np.add.at(V,tuple(q.T),(S/.006)**2); V=cv2.GaussianBlur(V.reshape(G,-1),(0,0),.8).reshape(G,G,G); out=[]
    x=(P-lo)/(hi-lo).max()*(G-1)
    for d in dirs:
        tau=np.zeros(len(P))
        for t in np.arange(1.2,26,1.2):
            c=np.round(x+np.array(d)*t).astype(int); ok=((c>=0)&(c<G)).all(1); tau[ok]+=V[tuple(c[ok].T)]
        out.append(np.exp(-tau*ext))
    return np.array(out)
def render(P,S,K,ext,N=256,ss=4,fit=None):
    W=N*ss; sx=P[:,0].min(),P[:,0].max(); H=P[:,1].max(); sc=min((N-6)*ss/H,(N-6)*ss/max(1e-6,2*max(-sx[0],sx[1])))
    c,s=np.cos(np.radians(40)),np.sin(np.radians(40)); up=[(0,1,0),(.7,.7,0),(-.7,.7,0),(0,.7,.7),(0,.7,-.7),(.95,.3,0),(-.95,.3,0),(0,.3,.95)]
    A=shade(P,S,up,ext=ext).mean(0); L=shade(P,S,[(-c*.94,s,c*.34)],ext=ext)[0]; R=shade(P,S,[(c*.94,s,c*.34)],ext=ext)[0]
    o=np.argsort(P[:,2]); X=np.round(W/2+P[o,0]*sc).astype(int); Y=np.round(W-3*ss-P[o,1]*sc).astype(int); rr=np.maximum(1,np.round(S[o]*sc)).astype(int); val=np.stack([A,L,R],1)[o]*(1+K[o])[:,None]*.86+.05; I=np.zeros((W,W,3),np.float32); M=np.zeros((W,W),np.uint8)
    for x,y,q,v in zip(X.tolist(),Y.tolist(),rr.tolist(),np.clip(val,0,1).tolist()): cv2.circle(I,(x,y),q,v,-1); cv2.circle(M,(x,y),q,255,-1)
    m=M.astype(np.float32)/255; a=cv2.resize(m,(N,N),interpolation=cv2.INTER_AREA); C=cv2.resize(I*m[...,None],(N,N),interpolation=cv2.INTER_AREA)/np.maximum(a,1e-3)[...,None]
    # bleed colour outwards so that mip levels stay clean
    w=(a>.02).astype(np.float32); B=C*w[...,None]; num=0;den=1e-6
    for g,k in((1.5,1),(5,.02),(20,.0004)): num=num+k*cv2.GaussianBlur(B,(0,0),g); den=den+k*cv2.GaussianBlur(w,(0,0),g)
    C=np.where(w[...,None]>0,C,num/den[...,None]); return np.clip(C,0,1),a,(P[:,0].max()-P[:,0].min())/H
def lattice(N=256,ss=4):
    W=N*ss; M=np.zeros((W,W),np.uint8); f=lambda t:W*(.115*(1-t)+.02); y=lambda t:int(W-4-t*(W-90)); k=0; ts=[1-(1-i/15)**1.15 for i in range(16)]
    for i in range(15):
        a,b=ts[i],ts[i+1]
        for s in(-1,1): cv2.line(M,(int(W/2+s*f(a)),y(a)),(int(W/2+s*f(b)),y(b)),255,11,cv2.LINE_AA)
        cv2.line(M,(int(W/2-f(a)),y(a)),(int(W/2+f(b)),y(b)),255,7,cv2.LINE_AA); cv2.line(M,(int(W/2+f(a)),y(a)),(int(W/2-f(b)),y(b)),255,7,cv2.LINE_AA); cv2.line(M,(int(W/2-f(b)),y(b)),(int(W/2+f(b)),y(b)),255,6,cv2.LINE_AA)
    for t,q in((.72,34),(.80,46),(.9,38),(.62,40)): cv2.ellipse(M,(int(W/2+(r.uniform(-1,1)*60)),y(t)),(q//2,q),0,0,360,255,-1)
    cv2.line(M,(W//2,y(1)),(W//2,4),255,9,cv2.LINE_AA); a=cv2.resize(M.astype(np.float32)/255,(N,N),interpolation=cv2.INTER_AREA); return np.full((N,N,3),.62,np.float32),a,.3
if __name__=='__main__':
    T=[('spruceA',lambda:spruce(w=.185),1.6),('spruceB',lambda:spruce(w=.235,ragged=.5,dens=1.05,bare=.03),1.5),('pine',lambda:broad(w=.30,trunk=.34,blobs=20,flat=.8,leaf=.006,dens=.9),1.4),('birch',lambda:broad(w=.30,trunk=.14,blobs=34,leaf=.0055,dens=.62),.8),('round',lambda:broad(w=.47,trunk=.12,blobs=44),1.3),('bush',shrub,1.2),('rush',rushes,.5),('mast',None,0)]
    A=np.zeros((1024,1024,3),np.float32); asp={}
    for i,(nm,f,e) in enumerate(T):
        C,a,w=render(*f(),e) if f else lattice(); y,x=(i//2)*256,(i%2)*256; A[y:y+256,x:x+256]=C; A[y:y+256,512+x:768+x]=a[...,None]; asp[nm]=round(float(w),3); print(nm,'aspect',asp[nm],'coverage',a.mean().round(3),flush=True)
    from PIL import Image; Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).save(sys.argv[1],quality=84,subsampling=0,optimize=True)
