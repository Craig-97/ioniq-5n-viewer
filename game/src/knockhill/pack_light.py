"""Puts the traced light into the circuit file.  pack_light.py IN.bin GIDIR OUT.bin
props: light = sky and surroundings (sqrt, /imax) + sun in the fourth byte; nrm = normal.   trees: four more bytes each (sun low, sky low, sun high, sky high)"""
import sys,json,struct,numpy as np
fin,gd,fout=sys.argv[1:]; b=open(fin,'rb').read(); n=struct.unpack('<I',b[4:8])[0]; H=json.loads(b[12:12+n]); blob=b[12+n:]; G=json.load(open(gd+'/gl.json')); P=np.load(gd+'/gl_props.npz'); T=np.load(gd+'/gl_trees.npz')['L']; new=bytearray(); W=G['imax']
def old(sz,k): return blob[k[0]:k[0]+k[1]*sz]
def put(raw,count):
    while len(new)%4: new.append(0)
    o=len(new); new.extend(raw); return [o,int(count)]
u1=lambda x: np.round(np.clip(x,0,1)*255).astype('u1'); i0=0
# parked vehicles: the stand-in shapes gave shade and caught light; only their places and the light on them go into the file
qlo,qx=np.array(H['q']['lo']),np.array(H['q']['ext'])
for m in [m for m in H['meshes'] if m['mat']=='props' and m['chunk']==9]:
    V=np.frombuffer(old(2,m['pos']),'<u2').reshape(-1,3)/65535*qx+qlo; up=P['props9_n'][:,1]>.45
    for c in H['parked']:
        k=(np.hypot(V[:,0]-c[2],V[:,2]-c[4])<1.7)&(V[:,1]>c[3]+.45)&(V[:,1]<c[3]+4.3)&up; k=k if k.any() else np.hypot(V[:,0]-c[2],V[:,2]-c[4])<4; assert k.any(),c; c+=[round(float(P['props9_s'][k].mean()),3)]+[round(float(v),4) for v in P['props9_e'][k].mean(0)]
    N9=P['props9_n']
    for c in H['fixed']:
        o=np.array([np.cos(c[5]),0,np.sin(c[5])]); d=V-np.array(c[2:5]); k=(np.hypot(d[:,0],d[:,2])<c[6]/2+.12)&(d[:,1]>-.1)&(d[:,1]<c[7]+.1)&(N9@o>.8); assert k.any(),c; c+=[round(float(P['props9_s'][k].mean()),3)]+[round(float(v),4) for v in P['props9_e'][k].mean(0)]
H['meshes']=[m for m in H['meshes'] if not(m['mat']=='props' and m['chunk']==9)]
for m in H['meshes']:
    k=m['mat']+str(m['chunk'])
    if m['mat']=='props': m['light']=put(np.c_[u1(np.sqrt(np.clip(P[k+'_e']/W,0,1))),u1(P[k+'_s'])].tobytes(),len(P[k+'_s'])*4); m['nrm']=put(np.c_[np.round(P[k+'_n']*127),np.zeros(len(P[k+'_n']))].astype('i1').tobytes(),len(P[k+'_n'])*4)
    elif 'light' in m: m['light']=put(old(1,m['light']),m['light'][1])
    m['pos']=put(old(4 if m['raw'] else 2,m['pos']),m['pos'][1]); m['idx']=put(old(4 if m['i32'] else 2,m['idx']),m['idx'][1])
    if 'tint' in m: m['tint']=put(old(1,m['tint']),m['tint'][1])
    for q in('uv','map'):
        if q in m: m[q]=put(old(2,m[q]),m[q][1])
    for q in('track','fence'):
        if q in m: m[q]=put(old(4,m[q]),m[q][1])
for t in H['trees']: L=T[i0:i0+t['n']]; i0+=t['n']; t['data']=put(old(4,t['data']),t['data'][1]); t['lit']=put(u1(L).tobytes(),L.size)
for q in('data','tyres'): H['track'][q]=put(old(4,H['track'][q]),H['track'][q][1])
H['fine']=G; j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*(-(len(j)+12)%4); open(fout,'wb').write(b'KHC1'+struct.pack('<II',len(j),len(new))+j+bytes(new)); print('bytes',12+len(j)+len(new),'was',len(b))
