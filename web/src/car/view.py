"""ray cast views of the skin. OUT MODE SPEC ... ; SPEC = photo key[:x0,y0,x1,y1] (same camera as the photo) or 'cam:px,py,pz,tx,ty,tz,f'"""
import pickle,sys,json,numpy as np,cv2,trimesh,fit,ph
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
D=json.load(open('fit.json'))
def scene(f='skin.pkl',both=True):
    S=pickle.load(open(f,'rb')); Vs=[];Fs=[];Ns=[];C=[];n=0
    for k,p in S.items():
        V,F=p['V'],p['F']; cr=p.get('crease',{})
        N=corner(V,F,cr)
        for sg in ((1,-1) if both else (1,)):
            f=F if sg>0 else F[:,::-1]; Vs.append(V*[sg,1,1]); Fs.append(f+n); Ns.append((N if sg>0 else N[:,::-1])*[sg,1,1]); C+=[p.get('col',(.32,.45,.62))]*len(F); n+=len(V)
    return np.vstack(Vs),np.vstack(Fs),np.vstack(Ns),np.array(C)
def corner(V,F,cr):
    """corner normals, split at crease edges"""
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); m=len(F); par=np.arange(3*m)
    def fd(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    ed={}
    for f in range(m):
        for c in range(3):
            i,j=int(F[f,c]),int(F[f,(c+1)%3]); ed.setdefault((min(i,j),max(i,j)),[]).append((f,c if i<j else (c+1)%3,(c+1)%3 if i<j else c))
    for k,l in ed.items():
        if len(l)==2 and cr.get(k,1)>=.5:
            (f,a,b),(g,c,d)=l; par[fd(3*f+a)]=fd(3*g+c); par[fd(3*f+b)]=fd(3*g+d)
    r=np.array([fd(i) for i in range(3*m)]); N=np.zeros((3*m,3)); np.add.at(N,r,np.repeat(fn,3,0)); N=N[r]; return (N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]).reshape(m,3,3)
def rays(cam,box,W):
    x0,y0,x1,y1=box; H=int(W*(y1-y0)/(x1-x0)); z=W/(x1-x0); u,v=np.meshgrid(x0+(np.arange(W)+.5)/z,y0+(np.arange(H)+.5)/z); import ba; o,d=ba.rays(cam,np.stack([u.ravel(),v.ravel()],1)); return o,d,H,z
def shade(n,d,col,mode):
    r=d-2*(n*d).sum(1)[:,None]*n
    if mode=='zebra':
        a=np.degrees(np.arctan2(r[:,2],np.hypot(r[:,0],r[:,1]))); s=(np.floor(a/6)%2)[:,None]; return np.repeat(.15+.75*s,3,1)
    up=r[:,2]; sky=np.interp(up,[-1,-.05,.02,.35,.6,.75,1],[.10,.16,.5,.62,1.25,1.5,1.6])[:,None]; c=np.abs((n*d).sum(1)); fr=(.04+.96*(1-c)**5)[:,None]; dif=np.interp(n[:,2],[-1,0,1],[.12,.55,1.05])[:,None]
    return np.clip(col*dif*.85+(fr+.10)*sky,0,1)
def render(S,cam,box,W,mode,bg=.86):
    V,F,N,C=S; o,d,H,z=rays(cam,box,W); d=d/np.linalg.norm(d,axis=1)[:,None]; m=trimesh.Trimesh(V,F,process=False); t=RI(m)
    fi=t.intersects_first(np.repeat(o[None],len(d),0),d); im=np.full((len(d),3),bg); h=np.where(fi>=0)[0]; f=fi[h]
    A=V[F[f]]; e1=A[:,1]-A[:,0]; e2=A[:,2]-A[:,0]; p=np.cross(d[h],e2); det=(e1*p).sum(1); s=o-A[:,0]; u=(s*p).sum(1)/det; q=np.cross(s,e1); v=(d[h]*q).sum(1)/det; w=np.stack([1-u-v,u,v],1)
    n=(N[f]*w[:,:,None]).sum(1); n/=np.linalg.norm(n,axis=1)[:,None]; n*=np.where((n*d[h]).sum(1)>0,-1,1)[:,None]
    im[h]=shade(n,d[h],C[f],mode); return (im.reshape(H,W,3)[...,::-1]*255).astype('u1'),(fi>=0).reshape(H,W),z
def look(p,t,f):
    p,t=np.array(p,float),np.array(t,float); fw=(t-p)/np.linalg.norm(t-p); rt=np.cross(fw,[0,0,1]); rt/=np.linalg.norm(rt); dn=np.cross(fw,rt); R=np.stack([rt,dn,fw]); return np.r_[cv2.Rodrigues(R)[0].ravel(),p,f,500,750,0]
if __name__=='__main__':
    a=sys.argv[1:]; S=scene(); out=[]
    for sp in a[2:]:
        k,*r=sp.split(':'); W=1400
        if k=='cam': v=[float(q) for q in r[0].split(',')]; im,_,_=render(S,look(v[:3],v[3:6],v[6]),(0,150,1500,850),W,a[1])
        else:
            b=[float(q) for q in r[0].split(',')] if r else (0,150,1500,850); im,h,z=render(S,np.array(D['C'][k]),b,W,a[1])
            if len(r)>1: # blend with the photo
                g,_,_=ph.crop(k,b,W,0); g=cv2.resize(g,(im.shape[1],im.shape[0])); e=cv2.Canny((h*255).astype('u1'),50,150); im=np.where(h[...,None],(g*.5+im*.5).astype('u1'),g)
        out.append(im)
    cv2.imwrite(a[0],np.vstack(out),[1,90])
