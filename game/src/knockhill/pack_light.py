"""Puts the traced light into the circuit file.  pack_light.py IN.bin GIDIR OUT.bin
props: light = sky and surroundings (sqrt, /imax) + sun in the fourth byte; nrm = normal.   trees: four more bytes each (sun low, sky low, sun high, sky high)"""
import sys,json,struct,numpy as np
fin,gd,fout=sys.argv[1:]; b=open(fin,'rb').read(); n=struct.unpack('<I',b[4:8])[0]; H=json.loads(b[12:12+n]); blob=b[12+n:]; G=json.load(open(gd+'/gl.json')); P=np.load(gd+'/gl_props.npz'); T=np.load(gd+'/gl_trees.npz')['L']; new=bytearray(); W=G['imax']
def old(sz,k): return blob[k[0]:k[0]+k[1]*sz]
def put(raw,count):
    while len(new)%4: new.append(0)
    o=len(new); new.extend(raw); return [o,int(count)]
u1=lambda x: np.round(np.clip(x,0,1)*255).astype('u1'); i0=0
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
