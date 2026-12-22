import numpy as np,json,struct
f=dict(np.load('/tmp/claude-0/s/702872811153/scratchpad/w_track/kh/track.npz')); T=np.c_[f['tyres'],f['boost']]
for p in('/tmp/claude-0/s/702872811153/scratchpad/w_kh/out/c0.bin','/tmp/claude-0/s/702872811153/scratchpad/w_kh/site/assets/circuit.bin'):
    b=open(p,'rb').read(); jl=struct.unpack('<I',b[4:8])[0]; H=json.loads(b[12:12+jl]); print(p[-12:],H['track']['tyres'],H['track']['data']); o,c=H['track']['tyres']; a=np.frombuffer(b,'<f4',c,12+jl+o).reshape(-1,3); print(np.abs(a-T).max(0),a[291],T[291])
