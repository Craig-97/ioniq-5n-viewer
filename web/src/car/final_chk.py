import json,struct,sys,numpy as np
np.set_printoptions(precision=1,suppress=True,linewidth=180)
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
T={5123:'<u2',5122:'<i2',5121:'u1',5125:'<u4',5120:'i1',5126:'<f4'}; C={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t=np.dtype(T[a['componentType']]); c=C[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',t.itemsize*c)
    r=np.stack([np.frombuffer(B,t,offset=o+j*t.itemsize,count=1+(a['count']-1)*st//t.itemsize)[::st//t.itemsize] for j in range(c)],1).astype(float)
    return r/{5123:65535,5122:32767,5121:255,5120:127}[a['componentType']] if a.get('normalized') else r
par={c:i for i,x in enumerate(J['nodes']) for c in x.get('children',[])}; tri={}; box={}
for i,x in enumerate(J['nodes']):
    if 'mesh' not in x: continue
    q=J['nodes'][par[i]] if i in par else {}; t=np.array(x.get('translation',[0,0,0]),float); s=np.array(x.get('scale',[1,1,1]),float); r=q.get('rotation'); qs=np.array(q.get('scale',[1,1,1]),float); qt=np.array(q.get('translation',[0,0,0]),float)
    if r: print('rotation on',q['name'],r)
    for p in J['meshes'][x['mesh']]['primitives']:
        V=((acc(p['attributes']['POSITION'])*s+t)*qs+qt)*1000; m=J['materials'][p['material']]['name']; k=J['accessors'][p['indices']]['count']//3; tri[x['name']]=tri.get(x['name'],0)+k; W=np.c_[V[:,0],-V[:,2],V[:,1]]; box.setdefault(x['name'],[]).append((m,W))
        if 'plate_' in m:
            I=acc(p['indices']).astype(int).ravel(); U=acc(p['attributes']['TEXCOORD_0'])*(1 if 'KHR' else 1); print(m,k,'tri; box',W.min(0),W.max(0),'uv',U.min(0),U.max(0)); sc=(65535/1 if 0 else 1)
            for a,b_ in ((0,0),(1,0),(1,1),(0,1)):
                uu=(U-U.min(0))/np.ptp(U,axis=0); j=np.argmin(np.hypot(*(uu-[a,b_]).T)); print('   uv',a,b_,'->',W[j])
            A=[W[np.argmin(np.hypot(*(uu-c).T))] for c in ((0,0),(1,0),(0,1))]; print('   width %.1f height %.1f'%(np.linalg.norm(A[1]-A[0]),np.linalg.norm(A[2]-A[0])))
print(tri,'sum',sum(tri.values()),'body',sum(v for k,v in tri.items() if 'wheel' not in k),'draws',sum(len(v) for v in box.values()))
A=np.vstack([w for k,v in box.items() for m,w in v if k!='shade']); print('all',A.min(0),A.max(0),'size',np.ptp(A,axis=0))
body=np.vstack([w for m,w in box['shell'] if m=='x_paint']); f=body[(body[:,1]<-1673-300+900)&(body[:,2]<500)]; print('paint',body.min(0),body.max(0),np.ptp(body,axis=0))
g=np.vstack([w for k,v in box.items() if 'wheel' in k for m,w in v]); print('wheels',g.min(0),g.max(0)); print('top above road',A[:,2].max()-g[:,2].min())
r=[w for m,w in box['shell'] if m in('x_paint','x_gloss')]; r=np.vstack(r); mid=r[(np.abs(r[:,0])<30)&(r[:,1]<700)]; print('roof at centre above road',mid[:,2].max()-g[:,2].min())
