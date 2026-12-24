"""The three fins of the rear diffuser of the IONIQ 5 N, made anew in assets/car.glb: prows with a sharp edge to the rear and flanks that run out on the panel, instead of thin blades.
Shape after Hyundai's press photos studio-0623-10 and -37 (looked at only). Places, height and rear edge are those already in the model; the width of the flanks (92 mm to each side) is estimated. Run it on a file that still has the blades.
    python game/src/ioniq/fins.py IN.glb OUT.glb"""
import json,struct,sys,numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from vent import T,C,unit
OLD=[(.386,.019,-2.143,.400,.129,-1.992),(0,.019,-2.156,.025,.129,-2.007)]
def panel(tri,x,y):
    """rearmost place of the panel at x, y"""
    a,b,c=[tri[:,i] for i in range(3)]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); d=np.where(abs(d)<1e-12,1e-12,d); u=((x-a[:,0])*(c[:,1]-a[:,1])-(y-a[:,1])*(c[:,0]-a[:,0]))/d; v=((b[:,0]-a[:,0])*(y-a[:,1])-(b[:,1]-a[:,1])*(x-a[:,0]))/d; o=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6); return (a[o,2]+u[o]*(b[o,2]-a[o,2])+v[o]*(c[o,2]-a[o,2])).min()
def prow(tri,xc,half,push):
    """half: half the width of the rear edge; push: how far that edge lies behind the old blade's"""
    z=lambda x,y:panel(tri,x+1e-4,y)+.0015; back=lambda y:np.interp(y,[.019,.03,.05,.08,.11,.131],[-2.094,-2.098,-2.108,-2.122,-2.136,-2.146])+push; ys=np.linspace(.131,.0195,9); out=[]
    def face(P,look):
        P=np.array(P,float); n=unit(np.cross(P[1]-P[0],P[2]-P[0])); 
        if n@look<0: P=P[::-1]; n=-n
        out.append((P,n))
    q=lambda x,y,zz:(x,y,zz)
    for i in range(8):   # rear edge, 2 mm facet to each side
        a,b=ys[i],ys[i+1]; face([q(xc-half,a,back(a)),q(xc+half,a,back(a)),q(xc+half,b,back(b)),q(xc-half,b,back(b))],np.array([0,0,-1.]))
    for m in (1,-1):
        e=xc+m*half; A=q(e,.131,back(.131)); B=q(e,.0195,back(.0195)); x1,x2=xc+m*(half+.050),xc+m*(half+.092); P1=q(x1,.108,z(x1,.108)); P2=q(x2,.058,z(x2,.058)); P3=q(x2+m*.004,.0215,z(x2+m*.004,.0215)+.004); mid=q(xc+m*(half+.0),.131,z(e,.131))
        face([A,P1,P2],np.array([m*.5,.7,-.5])); face([A,P2,P3,B],np.array([m*.6,.1,-.7])); face([A,mid,P1],np.array([m*.2,.95,-.2]))
    face([q(xc-half,.131,back(.131)),q(xc+half,.131,back(.131)),q(xc+half,.131,z(xc+half,.131)),q(xc-half,.131,z(xc-half,.131))],np.array([0,1.,0])); return out
def main(src,dst):
    b=open(src,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); X=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(T[a['componentType']]); c=C[a['type']]; s=v.get('byteStride',t.itemsize*c); o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.lib.stride_tricks.as_strided(np.frombuffer(X,t,offset=o,count=s*(a['count']-1)//t.itemsize+c),(a['count'],c),(s,t.itemsize)).copy()
    nd=j['nodes'][0]; assert nd['name']=='shell'; tr=np.array(nd['translation']); sc=nd['scale'][0]; p,=[p for p in j['meshes'][nd['mesh']]['primitives'] if j['materials'][p['material']]['name']=='x_gloss']
    a=p['attributes']; assert set(a)=={'POSITION','NORMAL','COLOR_0'},set(a); P,N,Q=acc(a['POSITION']),acc(a['NORMAL']),acc(a['COLOR_0']); F=acc(p['indices']).reshape(-1,3).astype(np.int64); W=P/65535*sc+tr; _,w=np.unique(np.round(W*2000).astype(int),axis=0,return_inverse=True); w=w.ravel(); f=w[F]; _,l=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(w.max()+1,)*2),False); lf=l[f[:,0]]; keep=np.ones(len(F),bool); gone=0; tri=None
    for c in np.unique(lf):
        q=W[F[lf==c]].reshape(-1,3); lo,hi=q.min(0),q.max(0); box=np.r_[0 if lo[0]*hi[0]<0 else min(abs(lo[0]),abs(hi[0])),lo[1:],max(abs(lo[0]),abs(hi[0])),hi[1:]]
        if any(np.allclose(box,o,atol=.0015) for o in OLD): keep[lf==c]=False; gone+=1
        if np.allclose(np.r_[lo,hi],[-.79,.008,-2.177,.79,.205,-1.957],atol=.002): tri=W[F[lf==c]]
    assert gone==3 and tri is not None,gone; F=F[keep]; u,i=np.unique(F.ravel(),return_inverse=True); F=i.reshape(-1,3); P,N,Q=P[u],N[u],Q[u]
    new={a['POSITION']:P,a['NORMAL']:N,a['COLOR_0']:Q,p['indices']:F.astype('<u2').reshape(-1,1)}
    p,=[p for p in j['meshes'][nd['mesh']]['primitives'] if j['materials'][p['material']]['name']=='x_black']; a=p['attributes']; assert set(a)=={'POSITION','NORMAL','COLOR_0'},set(a); P,N,Q=acc(a['POSITION']),acc(a['NORMAL']),acc(a['COLOR_0']); F=acc(p['indices']).reshape(-1,3).astype(np.int64)   # the new ones are grained black plastic
    for xc,half,push in ((-.393,.002,0),(0,.0135,-.0205),(.393,.002,0)):
        for V,m in prow(tri,xc,half,push):
            F=np.r_[F,[[len(P),len(P)+k,len(P)+k+1] for k in range(1,len(V)-1)]]; near=np.clip((-V[:,2]-2.05)/.09,0,1); r=np.round(255*(.16+.30*near)).astype('u1'); P=np.r_[P,np.clip(np.round((V-tr)/sc*65535),0,65535).astype('u2')]; N=np.r_[N,np.tile(np.round(m*32767),(len(V),1)).astype('i2')]; Q=np.r_[Q,np.stack([r,np.full_like(r,140),r,np.full_like(r,255)],1)]
    assert len(P)<65536; new.update({a['POSITION']:P,a['NORMAL']:N,a['COLOR_0']:Q,p['indices']:F.astype('<u2').reshape(-1,1)}); buf=b''; bv=[]
    for i,a in enumerate(j['accessors']):
        v=j['bufferViews'][a['bufferView']]; D=new.get(i); D=acc(i) if D is None else D; t=np.dtype(T[a['componentType']]); s=v.get('byteStride'); a['count']=len(D); a.pop('byteOffset',None)
        if 'min' in a: a['min'],a['max']=[x.item() for x in D.min(0)],[x.item() for x in D.max(0)]
        w=D.astype(t)
        if s: z=np.zeros((len(D),s//t.itemsize),t); z[:,:D.shape[1]]=w; w=z
        w=w.tobytes(); buf+=b'\0'*(-len(buf)%4); o=dict(buffer=0,byteOffset=len(buf),byteLength=len(w)); o.update({k:v[k] for k in('byteStride','target') if k in v}); a['bufferView']=len(bv); bv.append(o); buf+=w
    j['bufferViews']=bv; buf+=b'\0'*(-len(buf)%4); j['buffers']=[{'byteLength':len(buf)}]; h=json.dumps(j,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(buf))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(buf),0x4E4942)+buf); print('fins made,',len(F),'triangles in the matt black part')
if __name__=='__main__': main(*sys.argv[1:])
