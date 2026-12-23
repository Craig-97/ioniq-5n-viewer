"""The outlet in the rear wheel arch of the IONIQ 5 N, made anew in assets/car.glb: smooth ramp, clean step on the wheel's side, three wedge fins.
Shape and proportions after Hyundai's press photos studio-0623-08 and -09 (looked at only). The outline is the one already in the model, measured on -34 and -55b; depth (22 mm) is estimated.
    python game/src/ioniq/vent.py IN.glb OUT.glb"""
import json,struct,sys,numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
T={5121:'u1',5123:'<u2',5125:'<u4',5122:'<i2',5126:'<f4'}; C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
OLD=[(.875,.172,-1.019,.915,.427,-.856),(.875,.172,-1.019,.931,.427,-.856),(.897,.361,-1.006,.932,.383,-.978),(.890,.289,-.959,.924,.308,-.929),(.886,.215,-.932,.920,.232,-.902)]   # ramp, step, three fins
A=np.array([[.9154,.4265,-.9767],[.9145,.4142,-.9668],[.9135,.4016,-.9573],[.9125,.3887,-.9482],[.9114,.3754,-.9395],[.9104,.362,-.9312],[.9093,.3483,-.9234],[.9082,.3343,-.9159],[.9072,.3203,-.9088],[.9062,.306,-.9021],[.9051,.2914,-.8958],[.9042,.2768,-.8899],[.9033,.2621,-.8843],[.9025,.2472,-.8791],[.9017,.2322,-.8741],[.9011,.2171,-.8694],[.9004,.202,-.865],[.8999,.1868,-.8607],[.8995,.1715,-.8565]])
B=np.array([[.9309,.4050,-1.0050],[.9309,.3976,-1.0006],[.9279,.3617,-.974],[.9257,.3395,-.959],[.922,.3096,-.9397],[.921,.2932,-.9324],[.9179,.2343,-.9116],[.9169,.2085,-.9042],[.9167,.2002,-.9024]])
DEEP=.022; unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def along(P,n):
    from scipy.interpolate import PchipInterpolator as I
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t/=t[-1]; c=np.polyfit(t,P,4); f=np.stack([np.polyval(c[:,k],np.linspace(0,1,n)) for k in range(3)],1); e=np.linspace(0,1,n)[:,None]; g=I(t,P)(np.linspace(0,1,n)); w=np.clip(np.minimum(e,1-e)*12,0,1); return g*(1-w)+f*w
def grid(P):
    a,b=P.shape[:2]; k=np.arange(a*b).reshape(a,b); q=[k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]]; return np.r_[np.stack([q[0],q[1],q[2]],-1).reshape(-1,3),np.stack([q[0],q[2],q[3]],-1).reshape(-1,3)]
def smooth(P): return unit(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)))
def build(nu=73,nv=17):
    out=[]; v=np.linspace(0,1,nv); v=1-(1-v)**1.25; a,b=along(A,nu),along(B,nu); S=a[:,None]*(1-v[None,:,None])+b[:,None]*v[None,:,None]; n=smooth(S); n*=np.sign(n[...,:1]); D=DEEP*(v**1.35)[None,:]; R=S-n*D[...,None]
    def add(P,F,N,c,face): # face: direction the surface looks in
        g=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); F=np.where(((g*face).sum(1)<0)[:,None],F[:,::-1],F); out.append((P,N,c,F))
    N=smooth(R); N*=np.sign(N[...,:1]); u=np.linspace(0,1,nu); end=np.clip(np.minimum(u,1-u)*9,0,1)[:,None]; c=(1-.55*v[None]**1.6)*(.62+.38*np.maximum(end,1-v[None]**.7)); add(R.reshape(-1,3),grid(R),N.reshape(-1,3),c.ravel(),np.array([1.,0,0]))
    lip=S-n*.0006
    for top,bot,look in ((lip[:,-1],R[:,-1],a.mean(0)-b.mean(0)),(lip[0],R[0],a[-1]-a[0]),(lip[-1],R[-1],a[0]-a[-1])):   # step and the two ends
        W=np.stack([top,(top+bot)/2,bot],1); m=unit(np.cross(np.gradient(W,axis=0),(n[0,0])[None,None])); m*=np.sign((m*look).sum(-1,keepdims=True)); m=np.where(np.isfinite(m),m,0); m=unit(m); add(W.reshape(-1,3),grid(W),m.reshape(-1,3),np.tile([.62,.40,.26],len(W)),look)
    for f in (.185,.47,.745):   # wedges: level with the skin at the step, running out on the ramp
        i=int(round(f*(nu-1))); t=unit(b[min(i+1,nu-1)]-b[max(i-1,0)]); w=np.linspace(1,.42,9); s=np.stack([a[i]*(1-x)+b[i]*x for x in w]); d=np.stack([[np.interp(x,v,R[i,:,k]) for k in range(3)] for x in w]); k=((w-w[-1])/(w[0]-w[-1]))[:,None]**.8; top=d+(s-n[i,-1]*.0012-d)*k; h=.0017*(.45+.55*k); L,Q=top-t*h,top+t*h; up=n[i,-1]
        P=np.stack([L,L+up*.0005+t*h*.35,Q+up*.0005-t*h*.35,Q],1); m=unit(np.stack([-t*.8+up*np.ones_like(L)*.6,up+0*L,up+0*L,t*.8+up*.6+0*L],1)); add(P.reshape(-1,3),grid(P),m.reshape(-1,3),np.repeat(.55+.35*k.ravel(),4),up)
        for E,g in ((L,-t),(Q,t)): P=np.stack([E,d+g*(E-L if 0 else 0)-up*.0015+(E-top)],1); add(P.reshape(-1,3),grid(P),np.broadcast_to(g,(len(P)*2,3)).copy(),np.stack([.5+.3*k.ravel(),.34+0*k.ravel()],1).ravel(),g)
    return out
def main(src,dst):
    b=open(src,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); X=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(T[a['componentType']]); c=C[a['type']]; s=v.get('byteStride',t.itemsize*c); o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.lib.stride_tricks.as_strided(np.frombuffer(X,t,offset=o,count=s*(a['count']-1)//t.itemsize+c),(a['count'],c),(s,t.itemsize)).copy()
    nd=j['nodes'][0]; assert nd['name']=='shell'; tr=np.array(nd['translation']); sc=nd['scale'][0]; new={}; made=build(); gone=0
    for p in j['meshes'][nd['mesh']]['primitives']:
        name=j['materials'][p['material']]['name']
        if name not in('x_paint','x_void'): continue
        a=p['attributes']; P,N,Q=acc(a['POSITION']),acc(a['NORMAL']),acc(a['COLOR_0']); F=acc(p['indices']).reshape(-1,3).astype(np.int64); W=P/65535*sc+tr; _,w=np.unique(np.round(W*20000).astype(int),axis=0,return_inverse=True); w=w.ravel(); f=w[F]; _,l=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(w.max()+1,)*2),False); lf=l[f[:,0]]; keep=np.ones(len(F),bool)
        for c in np.unique(lf):
            q=W[F[lf==c]].reshape(-1,3); q=np.c_[abs(q[:,0]),q[:,1:]]; box=np.r_[q.min(0),q.max(0)]
            if any(np.allclose(box,o,atol=.0012) for o in OLD): keep[lf==c]=False; gone+=1
        F=F[keep]; u,i=np.unique(F.ravel(),return_inverse=True); F=i.reshape(-1,3); P,N,Q=P[u],N[u],Q[u]
        if name=='x_paint':
            for V,M,c,G in made:
                for m in (1,-1):
                    G_=G if m>0 else G[:,::-1]; F=np.r_[F,G_+len(P)]; P=np.r_[P,np.clip(np.round((V*[m,1,1]-tr)/sc*65535),0,65535).astype('u2')]; r=np.clip(np.round(c*255),0,255).astype('u1'); N=np.r_[N,np.round(unit(M*[m,1,1])*32767).astype('i2')]; Q=np.r_[Q,np.stack([r,np.full_like(r,255),r,np.full_like(r,255)],1)]
        assert len(P)<65536,len(P); new[a['POSITION']],new[a['NORMAL']],new[a['COLOR_0']],new[p['indices']]=P,N,Q,F.astype('<u2').reshape(-1,1); print(name,len(F),'triangles',len(P),'corners')
    assert gone==10,gone; buf=b''; bv=[]
    for i,a in enumerate(j['accessors']):
        v=j['bufferViews'][a['bufferView']]; D=new.get(i); D=acc(i) if D is None else D; t=np.dtype(T[a['componentType']]); s=v.get('byteStride'); a['count']=len(D); a.pop('byteOffset',None)
        if 'min' in a: a['min'],a['max']=[x.item() for x in D.min(0)],[x.item() for x in D.max(0)]
        w=D.astype(t)
        if s: z=np.zeros((len(D),s//t.itemsize),t); z[:,:D.shape[1]]=w; w=z
        w=w.tobytes(); buf+=b'\0'*(-len(buf)%4); o=dict(buffer=0,byteOffset=len(buf),byteLength=len(w)); o.update({k:v[k] for k in('byteStride','target') if k in v}); a['bufferView']=len(bv); bv.append(o); buf+=w
    assert not j.get('images'); j['bufferViews']=bv; buf+=b'\0'*(-len(buf)%4); j['buffers']=[{'byteLength':len(buf)}]; h=json.dumps(j,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(buf))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(buf),0x4E4942)+buf)
if __name__=='__main__': main(*sys.argv[1:])
