"""Shared by all steps. Frame D: the driver's own frame in three.js axes, metres: x to the driver's left, y up, z forward; origin under the middle of the steering wheel's x.
The page puts D at x = +-0.3716. Cabin frame (X, Y, Z) mm, wheel-centred x  ->  D = (X, Z+35, -(Y+40)) / 1000."""
import json,struct,os,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); SITE=os.path.join(HERE,'../../site'); W=os.environ.get('DW','/tmp/claude-0/s/702872811153/scratchpad/w_driver'); K=os.path.join(W,'k'); MH=os.path.join(W,'mh'); OUT=os.environ.get('DOUT',os.path.join(HERE,'out'))
os.makedirs(K,exist_ok=True)
def cab(P): P=np.asarray(P,float); return np.stack([P[...,0],P[...,2]+35,-(P[...,1]+40)],-1)*.001      # cabin mm (x from the wheel's middle) -> D
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def glb(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[20+n+8:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); c=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride') or t.itemsize*c
        q=np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',count=s*(a['count']-1)+t.itemsize*c,offset=o),(a['count'],t.itemsize*c),(s,1)); r=np.ascontiguousarray(q).view(t).reshape(a['count'],c)
        if a.get('normalized'): r=np.maximum(r/float(np.iinfo(t).max),-1)
        return r
    return j,acc
def nodes(path):
    """{node: [(material, V, F)]} with each node's own move and scale applied"""
    j,acc=glb(path); O={}
    def walk(i,M):
        n=j['nodes'][i]; m=np.eye(4)
        if 'matrix' in n: m=np.array(n['matrix'],float).reshape(4,4).T
        else:
            if 'scale' in n: m[:3,:3]=np.diag(n['scale'])
            if 'rotation' in n: x,y,z,w=n['rotation']; R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); m[:3,:3]=R@m[:3,:3]
            if 'translation' in n: m[:3,3]=n['translation']
        M=M@m
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']: V=acc(p['attributes']['POSITION']).astype(float)@M[:3,:3].T+M[:3,3]; O.setdefault(n.get('name',str(i)),[]).append((j['materials'][p['material']]['name'],V,acc(p['indices']).reshape(-1,3).astype(int)))
        for c in n.get('children',[]): walk(c,M)
    for i in j['scenes'][0]['nodes']: walk(i,np.eye(4))
    return O
def join(L):
    V,F,o=[],[],0
    for v,f in L: V.append(v); F.append(f+o); o+=len(v)
    return np.concatenate(V),np.concatenate(F)
def rodr(ax,a):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); x,y,z=ax; C=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+np.sin(a)*C+(1-np.cos(a))*C@C
def nz(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-20)
WC=np.array([0,.716,.645]); AXLE=np.array([0,np.sin(np.radians(23)),-np.cos(np.radians(23))])      # wheel centre; the page turns it about AXLE
# ---- MakeHuman (CC0): neutral mesh + targets, scaled to a height
def obj(path=None):
    V,F,G,g=[],[],[],''
    for l in open(path or MH+'/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l[2:].strip()
        elif l.startswith('f '): F.append([int(x.split('/')[0])-1 for x in l.split()[1:]]); G.append(g)
    return np.array(V),F,G
def target(name,V,k):
    for l in open(f'{MH}/{name}.target'):
        if l[0]=='#' or not l.strip(): continue
        i,x,y,z=l.split(); V[int(i)]+=k*np.array([float(x),float(y),float(z)])
