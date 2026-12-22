"""Puts all parts into out/driver.glb: skinned meshes with their bones' places for every steering angle, corrective shapes, pictures. In: k/suit.npz and k/part_*.npz.
A part: V, N (D, wheel straight), F, uv, W (n, bones by name in 'bones'), g (second colour number), mat, optional 'side' (belt)."""
from bake import *; from figure import Figure,rodr,Ro; from panels import Cut
import glob
SKIP=(75,)                                                                       # degrees of the wheel whose folds are not kept: halfway between two others
S=1.25                                                                           # metres that the largest number stands for
BONES=['still','head']+[b+s for s in ('.L','.R') for b in ('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist')]
YAW=lambda a: .19*np.tanh(a/.8)
class Out:
    def __init__(s): s.b=bytearray(); s.v=[]; s.a=[]
    def view(s,by,target=None,stride=None):
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(by)); s.b+=by
        if target: v['target']=target
        if stride: v['byteStride']=stride
        s.v.append(v); return len(s.v)-1
    def acc(s,a,ty,norm=False,target=34962,mm=False):
        ct={'i1':5120,'u1':5121,'i2':5122,'u2':5123,'u4':5125,'f4':5126}[a.dtype.str[1:]]; n=len(a); b=a
        if target==34962:
            w=a.itemsize*a.shape[1]; p=-(-w//4)*4; b=np.zeros((n,p//a.itemsize),a.dtype); b[:,:a.shape[1]]=a
        q=dict(bufferView=s.view(b.tobytes(),target,b.itemsize*b.shape[1] if target==34962 else None),componentType=ct,count=n if a.ndim>1 else a.size,type=ty)
        if norm: q['normalized']=True
        if mm: q['min'],q['max']=a.min(0).tolist(),a.max(0).tolist()
        s.a.append(q); return len(s.a)-1
    def sparse(s,a,keep,ty):
        """numbers for some vertices only, the rest are nothing"""
        i=np.where(keep)[0].astype('<u2'); 
        if not len(i): i=np.array([0],'<u2')
        v=a[i]; ct={'i1':5120,'i2':5122}[a.dtype.str[1:]]; s.a.append(dict(componentType=ct,normalized=True,count=len(a),type=ty,min=[-1,-1,-1],max=[1,1,1],sparse=dict(count=len(i),indices=dict(bufferView=s.view(i.tobytes()),componentType=5123),values=dict(bufferView=s.view(v.tobytes()),componentType=ct)))); return len(s.a)-1
i2=lambda x:np.round(np.clip(x,-1,1)*32767).astype('<i2'); i1=lambda x:np.round(np.clip(x,-1,1)*127).astype('i1'); u1=lambda x:np.round(np.clip(x,0,1)*255).astype('u1')
def top4(W):
    o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w=w/w.sum(1)[:,None]; q=np.floor(w*255+1e-6).astype(int); q[:,0]+=255-q.sum(1); o=np.where(q>0,o,0); return o.astype('u1'),q.astype('u1')
class Rig:
    def __init__(s):
        s.g=Figure(); B=s.g.B; s.B=B; s.tab=np.radians(np.arange(-105,106,5.)); s.ix=[None]+[B.ix[b] for b in BONES[1:]]
        # every body bone goes to one bone of ours
        s.to=[]
        for b in B.B:
            while b and b not in BONES: b=B.par[b]
            s.to.append(BONES.index(b) if b else 0)
    def at(s,a,yaw=True):
        R,P,_=s.g.at(a,yaw=YAW(a) if yaw else 0.); r=np.stack([np.eye(3)]+[R[i] for i in s.ix[1:]]); p=np.stack([np.zeros(3)]+[P[i] for i in s.ix[1:]]); return r,p
    def weights(s,W): 
        w=np.zeros((len(W),len(BONES))); np.add.at(w.T,np.array(s.to),W.T); return w
    def move(s,a,W,yaw=True):
        """4 numbers x 3 for each vertex: from the wheel straight to angle a"""
        r0,p0=s.at(0.); r,p=s.at(a,yaw); R=np.einsum('bij,bkj->bik',r,r0); T=p-np.einsum('bij,bj->bi',R,p0); return np.einsum('vb,bij->vij',W,R),W@T
def main():
    G=Out(); rig=Rig(); meshes=[]; nodes=[]; mats=[]; mi={}; info={}
    def mat(n):
        if n not in mi: mi[n]=len(mats); mats.append(dict(name=n))
        return mi[n]
    z=np.load(K+'/suit.npz'); keys=z['keys']; k0=int(np.where(keys==0)[0][0]); W=rig.weights(z['W']); j,w=top4(W); Wq=np.zeros_like(W); np.add.at(Wq,(np.arange(len(W))[:,None],j.astype(int)),w/255.); src,F,uv=z['src'],z['F'],z['uv']; P,N=z['P'],z['N']
    parts=[dict(np.load(f,allow_pickle=True)) for f in sorted(glob.glob(K+'/part_*.npz'))]; kj=json.load(open(K+'/kit.json')); st=np.load(K+'/seat.npz');
    for q in parts:
        if 'tile' in q: t=str(q['tile']); g_=lambda u,t:(u*kj['sz'][t][::-1]+kj['pos'][t])/kj['size']; u0=q['uv'].copy(); q['uv']=g_(u0,t)
        if 'tile2' in q: a_,b_=int(q['from2']),int(q['to2']); q['uv'][a_:b_]=g_(u0[a_:b_],str(q['tile2']))
    solid=[(st['V']+[0,0,.10],st['F'])]
    for q in parts:
        if 'side' not in q: solid.append((q['V'],q['F']))
    Fq=tris(z['Q']); 
    if os.environ.get('QUICK'): A=np.ones(len(P[k0]))
    else: A=np.mean([ao(P[k]+N[k]*.003,N[k],join([(P[k],Fq)]+solid),n=48,far=.4,bias=.003,seed=k) for k in (k0-2,k0,k0+2)],0)
    # turn order of the faces: sleeves first, so that the view from the driver's eyes can stop there
    L=z['L']; lab=np.r_[L,L]; o=np.argsort(~(lab%10<2),kind='stable'); F=F[o]; arms=int((lab%10<2).sum())*3
    iN=np.array([2048*1.0]*1); uvq=uv; M=[]; Q2=z['Q2']; nv=len(src); sc=np.zeros(nv); d1,d2=uv[F[:,1]]-uv[F[:,0]],uv[F[:,2]]-uv[F[:,0]]; au=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]); a3=np.linalg.norm(np.cross(P[k0][src][F[:,1]]-P[k0][src][F[:,0]],P[k0][src][F[:,2]]-P[k0][src][F[:,0]]),axis=1); 
    lf=lab[o]%10; r=np.array([np.sqrt(np.median((a3/au)[lf==l])) for l in range(7)]); r[:2]=r[:2].mean(); r[4:6]=r[4:6].mean(); sc[F.ravel()]=np.repeat(r[lf],3); info['metres']=np.round(r,3).tolist()
    col=np.stack([A[src],sc/4,np.ones(nv),np.ones(nv)],1); at=dict(POSITION=G.acc(i2(P[k0][src]/S),'VEC3',True,mm=True),NORMAL=G.acc(i1(N[k0][src]),'VEC3',True),TEXCOORD_0=G.acc(np.round(uv*65535).astype('<u2'),'VEC2',True),COLOR_0=G.acc(u1(col),'VEC4',True),JOINTS_0=G.acc(j[src],'VEC4'),WEIGHTS_0=G.acc(w[src],'VEC4',True)); T=[]; sh=[]
    for k,a in enumerate(keys):
        if k==k0 or abs(a) in SKIP: continue
        R,t=rig.move(np.radians(a),Wq,yaw=False); I=np.linalg.inv(R); dp=np.einsum('vij,vj->vi',I,P[k]-t)-P[k0]; dn=nz(np.einsum('vij,vj->vi',I,N[k]))-N[k0]; dn=dn[src]; dp=dp[src]; keep=(np.linalg.norm(dp,axis=1)>.0014); print('shape',a,'moves',keep.sum(),'largest mm',round(np.linalg.norm(dp,axis=1).max()*1000)); T.append(dict(POSITION=G.sparse(i2(dp/S),keep,'VEC3'),NORMAL=G.sparse(i1(dn),keep,'VEC3'))); sh.append(float(np.radians(a)))
    meshes.append(dict(name='suit',primitives=[dict(attributes=at,indices=G.acc(F.ravel().astype('<u2'),'SCALAR',target=34963),material=mat('suit'),targets=T)],weights=[0]*len(T))); nodes.append(dict(name='suit',mesh=0,skin=0)); info.update(shapes=sh,arms=arms); tri=len(F)
    for q in parts:
        V,Nn,Fp=q['V'],q['N'],q['F']; name=str(q['name']); Wp=q['W']; Wb=np.zeros((len(V),len(BONES))); 
        for i,b in enumerate(q['bones']): Wb[:,BONES.index(str(b))]+=Wp[:,i]
        jp,wp=top4(Wb); tri+=len(Fp); oc=join(solid+[(P[k0],Fq)]) if 'side' not in q else join(solid+[(P[k0],Fq),(V,Fp)]); A=np.ones(len(V)) if os.environ.get('QUICK') else ao(V+Nn*.002,Nn,oc,n=64,far=.3,bias=.002)
        c=np.stack([A,q['g'] if 'g' in q else np.ones(len(V)),np.ones(len(V)),np.ones(len(V))],1); at=dict(POSITION=G.acc(i2(V/S),'VEC3',True,mm=True),NORMAL=G.acc(i1(Nn) if name!='head' else i2(Nn),'VEC3',True),COLOR_0=G.acc(u1(c),'VEC4',True),JOINTS_0=G.acc(jp,'VEC4'),WEIGHTS_0=G.acc(wp,'VEC4',True))
        at['TEXCOORD_0']=G.acc(np.round(q['uv']*65535).astype('<u2'),'VEC2',True) if q['uv'].min()>=0 and q['uv'].max()<=1 else G.acc(q['uv'].astype('<f4'),'VEC2')
        meshes.append(dict(name=name,primitives=[dict(attributes=at,indices=G.acc(Fp.ravel().astype('<u2'),'SCALAR',target=34963),material=mat(str(q['mat'])))])); nodes.append(dict(name=name,mesh=len(meshes)-1,skin=0)); print(name,len(V),'verts',len(Fp),'tris')
    r0,p0=rig.at(0.); ibm=[]
    for r,p in zip(r0,p0): m=np.eye(4); m[:3,:3]=r.T*S; m[:3,3]=-r.T@p; ibm.append(m.T.ravel())
    ib=G.acc(np.array(ibm,'<f4'),'MAT4',target=None); n0=len(nodes)
    for b,r,p in zip(BONES,r0,p0): q=Ro.from_matrix(r).as_quat(); nodes.append(dict(name='b_'+b.replace('.','_'),translation=[float(x) for x in p],rotation=[float(x) for x in q]))
    tb=[]; last=None
    for a in rig.tab:
        r,p=rig.at(a); q=Ro.from_matrix(r).as_quat(); 
        if last is not None: q*=np.where((q*last).sum(1)<0,-1,1)[:,None]
        last=q; tb.append(np.c_[p,q])
    tb=np.array(tb,'<f4'); info.update(table=G.acc(tb.reshape(-1,1),'SCALAR',target=None),angles=[float(rig.tab[0]),float(rig.tab[1]-rig.tab[0]),len(rig.tab)],bones=len(BONES)); img={}
    for n in ('suit_n','suit_c','kit_n','kit_c'):
        f=f'{K}/{n}.jpg'
        if os.path.exists(f): img[n]=G.view(open(f,'rb').read())
    info['pictures']=img; nm=len(meshes); j=dict(asset=dict(version='2.0',generator='driver/export.py'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,skins=[dict(joints=list(range(n0,n0+len(BONES))),inverseBindMatrices=ib)],accessors=G.a,bufferViews=G.v,buffers=[dict(byteLength=len(G.b))],extras=info)
    js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); 
    while len(G.b)%4: G.b.append(0)
    j['buffers'][0]['byteLength']=len(G.b); js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); os.makedirs(OUT,exist_ok=True); open(OUT+'/driver.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(G.b))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(G.b),0x004E4942)+bytes(G.b)); print('triangles',tri,'file kB',os.path.getsize(OUT+'/driver.glb')//1000,'pictures kB',{k:G.v[v]['byteLength']//1000 for k,v in img.items()})
if __name__=='__main__': main()
