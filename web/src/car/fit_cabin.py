"""python fit_cabin.py car.glb cabin.glb out.glb   pulls the parts of the cabin that stick out of the outer skin back inside it.
The skin of the car (panels and glass) is measured on outside photos, the cabin on inside photos; along the windscreen, the roof edge and the boot sill they disagree by up to 6 cm.
Every corner of the cabin moves along the skin's inward direction by a(1-u)^2: a = how far its neighbourhood sticks out (smooth over 15 cm), u = its own depth / (4a+30 mm). So nothing jumps,
layers keep their order and whatever lies deeper than about 20 cm stays where it is.  Faces that still lie outside (floor sides inside the wheel arch) are dropped."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,json,struct,trimesh; from scipy import ndimage as ni; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates as mc; from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
KEEP=('outer','driver','arm_l','arm_u','hands','rim','shoes'); RIGID=('mirror',); M=9.; H=25.; AMAX=75.; DROP=('hard_soft','gap','floor_carpet','cap')
class Glb:
    T={5123:'<u2',5122:'<i2',5121:'u1',5125:'<u4',5126:'<f4',5120:'i1'}; C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def __init__(s,f): b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.J=json.loads(b[20:20+n]); s.b=bytearray(b[28+n:])
    def acc(s,i):
        a=s.J['accessors'][i]; v=s.J['bufferViews'][a['bufferView']]; t=np.dtype(s.T[a['componentType']]); c=s.C[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',t.itemsize*c)//t.itemsize
        q=np.frombuffer(s.b,t,offset=o,count=(a['count']-1)*st+c); return q,st,c,a['count']
    def get(s,i): q,st,c,n=s.acc(i); return np.stack([q[j::st][:n] for j in range(c)],1)
    def put(s,i,A):
        q,st,c,n=s.acc(i); 
        for j in range(c): q[j::st][:n]=A[:,j]
    def prims(s):
        for nd in s.J['nodes']:
            if 'mesh' in nd:
                for p in s.J['meshes'][nd['mesh']]['primitives']: yield nd,s.J['materials'][p['material']]['name'],p
    def save(s,f): j=json.dumps(s.J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(s.b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(s.b),0x004E4942)+bytes(s.b))
def pos(g,nd,p): t=np.array(nd.get('translation',[0,0,0]),float); k=np.array(nd.get('scale',[1,1,1]),float); return g.get(p['attributes']['POSITION'])/65535.*k+t
def skin(car):
    Vs,Fs,n=[],[],0
    for nd,m,p in car.prims():
        if nd['name'] in('shell','glass_out') and m not in('x_void','x_disc','x_caliper'): V=pos(car,nd,p)*1000; Vs.append(V); Fs.append(car.get(p['indices']).reshape(-1,3).astype(int)+n); n+=len(V)
    return trimesh.Trimesh(np.vstack(Vs),np.vstack(Fs),process=False)
def depth(S):
    """signed depth under the skin (+ inside) on a grid over the left half; three.js axes, mm"""
    lo=np.array([-12.5,60.,-2200.]); n=np.array([41,49,150]); g=np.stack(np.meshgrid(*[lo[i]+H*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3); R=RI(S); rng=np.random.default_rng(0); D=rng.normal(size=(40,3)); D/=np.linalg.norm(D,axis=1)[:,None]; c=np.zeros(len(g))
    for d in D: c+=~R.intersects_any(g,np.repeat(d[None],len(g),0))
    a=S.area_faces; m=700000; t=np.searchsorted(np.cumsum(a)/a.sum(),(np.arange(m)+.5)/m).clip(0,len(a)-1); u=rng.random((m,2)); u=np.where(u.sum(1)[:,None]>1,1-u,u); T=S.triangles[t]; d=cKDTree(T[:,0]+u[:,:1]*(T[:,1]-T[:,0])+u[:,1:]*(T[:,2]-T[:,0])).query(g)[0]; d=np.where(c>=9,-d,d).reshape(n); return lo,ni.gaussian_filter(d,.8)
def run(car,cab,out):
    S=skin(Glb(car)); lo,sd=depth(S); G=Glb(cab); gr=np.stack(np.gradient(ni.gaussian_filter(sd,1.2)),0); gr/=np.maximum(np.linalg.norm(gr,axis=0),.05*H)
    f=lambda A,P:mc(A,((np.c_[np.abs(P[:,0]),P[:,1:]]-lo)/H).T,order=1,mode='nearest'); L=[(nd,m,p) for nd,m,p in G.prims() if nd['name'] not in KEEP]
    need=np.zeros(sd.shape)
    for nd,m,p in L:
        if m in DROP or nd['name'] in RIGID: continue
        V=pos(G,nd,p)*1000; F=G.get(p['indices']).reshape(-1,3).astype(int); Q=np.r_[V,V[F].mean(1)]; a=np.clip(M-f(sd,Q),0,AMAX); k=a>0; i=np.round((np.c_[np.abs(Q[k,0]),Q[k,1:]]-lo)/H).astype(int); i=np.clip(i,0,np.array(sd.shape)-1); np.maximum.at(need,tuple(i.T),a[k])
    r=5; z=np.stack(np.meshgrid(*[np.arange(-r,r+1)]*3,indexing='ij')); ball=(z**2).sum(0)<=r*r; a=ni.gaussian_filter(ni.maximum_filter(need,footprint=ball),2.2)
    def warp(P):
        s=f(sd,P); A=f(a,P); l=4*A+30; u=np.clip((s-(M-A))/l,-1,1); d=A*(1-u)**2*(u<1); d=np.minimum(d,A*2); g=np.stack([f(gr[i],P) for i in range(3)],1); g[:,0]*=np.sign(P[:,0]); return P+d[:,None]*g
    big=[]; dropped=0
    for nd,m,p in L:
        V=pos(G,nd,p)*1000; F=G.get(p['indices']).reshape(-1,3).astype(int); N=G.get(p['attributes']['NORMAL'])/32767.
        if nd['name'] in RIGID: continue
        W=warp(V); mv=np.linalg.norm(W-V,axis=1)
        if mv.max()>.05:
            J=np.stack([(warp(V+e)-warp(V-e))/2 for e in np.eye(3)*2],2)/2; n=np.linalg.solve(np.transpose(J,(0,2,1))+np.eye(3)*1e-3,N[...,None])[...,0]; n/=np.linalg.norm(n,axis=1)[:,None]; n=np.where((mv>.05)[:,None],n,N)
            t=np.array(nd.get('translation',[0,0,0]),float); k=np.array(nd.get('scale',[1,1,1]),float); G.put(p['attributes']['POSITION'],np.clip(np.round((W/1000-t)/k*65535),0,65535)); q=G.get(p['attributes']['NORMAL']).copy(); q[:,:3]=np.round(n*32767); G.put(p['attributes']['NORMAL'],q); big.append((mv.max(),nd['name'],m,int((mv>1).sum()),len(V)))
        if m in DROP and os.environ.get('CUT'):   # off: without these faces the road shows through the footwell; from outside the wheel arch hides them
            c=W[F].mean(1); o=f(sd,c)<-3; 
            if o.any(): F=F.copy(); F[o]=0; dropped+=o.sum(); G.put(p['indices'],F.reshape(-1,1))
    # the inside mirror moves as one piece
    P=[pos(G,nd,p)*1000 for nd,m,p in L if nd['name'] in RIGID]
    if P:
        V=np.vstack(P); w=warp(V)-V; w=w[np.argsort(-np.linalg.norm(w,axis=1))[:max(1,len(w)//10)]].mean(0); w[0]=0; print('inside mirror moves',w.round(1))
        for nd in G.J['nodes']:
            if nd['name'] in RIGID: nd['translation']=[float(x) for x in np.array(nd['translation'])+w/1000]
    for b in sorted(big,reverse=True)[:14]: print('  moved up to %.0f mm  %s %s  (%d of %d corners)'%b)
    print('faces dropped',dropped); G.save(out)
if __name__=='__main__': run(*sys.argv[1:4])
