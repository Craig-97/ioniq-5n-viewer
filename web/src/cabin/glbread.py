import json,struct,numpy as np
def load_xf(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=b[20+n+8:]; V,F,o=[],[],0
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5123:'<u2',5125:'<u4',5126:'<f4',5122:'<i2',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; st=v.get('byteStride',0) or np.dtype(t).itemsize*k; r=np.frombuffer(d,'u1',v['byteLength'],v.get('byteOffset',0)); m=np.lib.stride_tricks.as_strided(r,(a['count'],np.dtype(t).itemsize*k),(st,1)).copy().view(t); return m
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        s=np.array(nd.get('scale',[1,1,1])); tr=np.array(nd.get('translation',[0,0,0]))
        for p in j['meshes'][nd['mesh']]['primitives']:
            q=acc(p['attributes']['POSITION']).astype(float)/65535; f=acc(p['indices']).reshape(-1,3).astype(np.int64); V.append(q*s+tr); F.append(f+o); o+=len(q)
    return np.concatenate(V),np.concatenate(F)
