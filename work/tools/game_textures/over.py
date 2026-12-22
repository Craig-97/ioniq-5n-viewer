import pickle,numpy as np,cv2
from scipy.optimize import least_squares
SC='/tmp/claude-0/s/702872811153/scratchpad/'; W=pickle.load(open(SC+'w_gfx/lines.pkl','rb')); LN=W['LN']; L=W['L']; T=W['T']; n=len(T)
def hgt(x,z,H=None):
    x,z=np.nan_to_num(x),np.nan_to_num(z); H=W['H'] if H is None else H; i=np.clip((np.asarray(x)-W['X'][0])/4.,0,len(W['X'])-1.01); j=np.clip((np.asarray(z)-W['Z'][0])/4.,0,len(W['Z'])-1.01); a,b=i.astype(int),j.astype(int); u,v=i-a,j-b; return (H[b,a]*(1-u)+H[b,a+1]*u)*(1-v)+(H[b+1,a]*(1-u)+H[b+1,a+1]*u)*v
def pose(p):
    """p: s, lat, yaw (deg, + to the right of the track), pitch (+ up), roll, f, height"""
    s,la,yw,pt,rl,f,h=p[:7]; i=s%L; a=int(i)%n; u=i-int(i); M=LN['mid']; c=M[a]*(1-u)+M[(a+1)%n]*u; t=T[a]*(1-u)+T[(a+1)%n]*u; t=t/np.hypot(*t); nl=np.array([t[1],-t[0]]); C=c+np.array([nl[0]*la,h,nl[1]*la])
    y=np.radians(yw); fw=np.array([t[0]*np.cos(y)-nl[0]*np.sin(y),0,t[1]*np.cos(y)-nl[1]*np.sin(y)]); q=np.radians(pt); up=np.array([0,1.,0]); F=fw*np.cos(q)+up*np.sin(q); R=np.cross(F,up); R/=np.linalg.norm(R); U=np.cross(R,F); r=np.radians(rl); R2=R*np.cos(r)+U*np.sin(r); U2=-R*np.sin(r)+U*np.cos(r); return C,R2,U2,F,f
def proj(p,X,k1=0.):
    C,R,U,F,f=pose(p); q=X-C; z=q@F; z=np.where(z>.3,z,np.nan); x,y=q@R/z,q@U/z; k=p[7] if len(p)>7 else k1; r=np.hypot(x,y); s=1+0*r if k==0 else np.where(r>1e-6,np.tan(np.arctan(r)*k)/(k*r),1); return np.stack([640+f*x*s,360-f*y*s],-1)       # k<1: barrel lens
def visible(p,X):
    C=pose(p)[0]; t=np.linspace(.04,.96,60)[:,None,None]; P=C+(X-C)*t; g=hgt(P[...,0],P[...,2]); return ((P[...,1]-g)>-.15).all(0)|~np.isfinite(X[:,0])
def fit(p0,feat,free,w=None):
    """feat: list of (px list, 3D polyline) ; residual: distance to the projected line"""
    p0=np.array(p0,float); ix=[i for i,q in enumerate(free) if q]
    def res(v):
        p=p0.copy(); p[ix]=v; o=[]
        for px,X in feat:
            u=proj(p,X); a,b=u[:-1],u[1:]; ok=np.isfinite(a).all(1)&np.isfinite(b).all(1); a,b=a[ok],b[ok]
            for q in px:
                if len(X)==1: d=u[0]-np.array(q); o+=list(np.where(np.isfinite(d),d,300)); continue
                if len(a)==0: o.append(300.); continue
                e=b-a; t=np.clip(((q-a)*e).sum(1)/np.maximum((e*e).sum(1),1e-9),0,1); o.append(np.hypot(*(a+e*t[:,None]-q).T).min())
        return np.r_[o,(p-p0)[ix]*np.array([.02,.3,.10,1.2,2.0,.002,8.,20.])[ix]]
    s=least_squares(res,p0[ix],loss='soft_l1',f_scale=6,x_scale=np.array([3,1,2,2,1,40,.1,.1])[ix],diff_step=1e-4); p=p0.copy(); p[ix]=s.x; return p,res(s.x)
def skyline(p):
    C=pose(p)[0]; F=pose(p)[3]; a0=np.arctan2(F[2],F[0]); out=[[],[]]
    r=np.r_[np.arange(12,200,3),np.arange(200,900,6)]
    for a in a0+np.radians(np.arange(-70,70,.25)):
        for k,H in enumerate((W['H'],W['HS'])): x,z=C[0]+r*np.cos(a),C[2]+r*np.sin(a); e=(hgt(x,z,H)-C[1])/r; j=e.argmax(); out[k].append([x[j],C[1]+e[j]*r[j],z[j]])
    return [np.array(o) for o in out]
def draw(img,p,near=700):
    I=img.copy(); C=pose(p)[0]
    def pl(X,c,w=1,occ=True):
        u=proj(p,X); v=visible(p,X) if occ else np.ones(len(X),bool); d=np.linalg.norm(X-C,axis=1)<near
        for a,b,va,vb,da in zip(u[:-1],u[1:],v[:-1],v[1:],d[:-1]):
            if va and vb and da and np.isfinite(a).all() and np.isfinite(b).all() and max(abs(a).max(),abs(b).max())<4000: cv2.line(I,tuple(int(q) for q in a),tuple(int(q) for q in b),c,w,cv2.LINE_AA)
    for sd in(1,-1): pl(LN[f'kerb{sd}'],(255,200,0),1); pl(LN[f'edge{sd}'],(0,120,255),2)
    for nm,P,h in W['BA']: pl(P,(0,255,255),1); pl(P+[0,h,0],(0,255,255),1)
    for nm,P,top in W['BL']:
        Q=P.copy(); Q[:,1]=top; pl(P,(255,0,255),1); pl(Q,(255,0,255),1); [pl(np.stack([a,b]),(255,0,255),1) for a,b in zip(P,Q)]
    a,b=skyline(p); pl(a,(0,200,0),1,False); pl(b,(255,255,255),1,False)
    return I
