import json,struct,numpy as np,sys
def read(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]; out={}
    T={5123:'<u2',5122:'<i2',5121:'u1',5125:'<u4',5120:'i1'}; C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t=np.dtype(T[a['componentType']]); c=C[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',t.itemsize*c); k=st//t.itemsize; q=np.frombuffer(B,t,offset=o,count=(a['count']-1)*k+c); return np.stack([q[j::k][:a['count']] for j in range(c)],1)
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for p in J['meshes'][nd['mesh']]['primitives']:
            V=acc(p['attributes']['POSITION'])/65535*nd['scale'][0]+nd['translation']; N=acc(p['attributes']['NORMAL'])/32767; F=acc(p['indices']).reshape(-1,3).astype(int); K=acc(p['attributes']['COLOR_0'])/255 if 'COLOR_0' in p['attributes'] else None; out[nd['name'],J['materials'][p['material']]['name']]=(V,N,F,K)
    return out,J
if __name__=='__main__':
    o,_=read(sys.argv[1])
    for k,(V,N,F,K) in o.items():
        n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); a=np.linalg.norm(n,axis=1)+1e-15; d=(n[:,None]*N[F]).sum(2)/a[:,None]; print(k,len(F),'area %.3f'%(a.sum()/2),'wrong way: %.3f'%((a*(d.mean(1)<0)).sum()/a.sum()),'corner<0 %.3f'%((a[:,None]*(d<0)).sum()/3/a.sum()),'shade %.2f'%np.median(K[:,0]) if K is not None else '')
