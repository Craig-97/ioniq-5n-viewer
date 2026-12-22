import json,struct,numpy as np
T={5123:'<u2',5122:'<i2',5121:'u1',5125:'<u4',5120:'i1',5126:'<f4'}; C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def load(f):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t=np.dtype(T[a['componentType']]); c=C[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',t.itemsize*c)
        r=np.stack([np.frombuffer(B,t,offset=o+j*t.itemsize,count=1+(a['count']-1)*st//t.itemsize)[::st//t.itemsize] for j in range(c)],1).astype(float)
        return r/{5123:65535,5122:32767,5121:255,5120:127}[a['componentType']] if a.get('normalized') else r
    par={c:i for i,x in enumerate(J['nodes']) for c in x.get('children',[])}; o=[]
    for i,x in enumerate(J['nodes']):
        if 'mesh' not in x: continue
        q=J['nodes'][par[i]] if i in par else {}; g=lambda d,k,e: np.array(d.get(k,e),float)
        for p in J['meshes'][x['mesh']]['primitives']:
            V=((acc(p['attributes']['POSITION'])*g(x,'scale',[1,1,1])+g(x,'translation',[0,0,0]))*g(q,'scale',[1,1,1])+g(q,'translation',[0,0,0]))*1000
            o.append((x['name'],J['materials'][p['material']]['name'],np.c_[V[:,0]/.988,-V[:,2]-40+1673,V[:,1]-35-44],acc(p['indices']).astype(int).reshape(-1,3)))
    return o
