import numpy as np,json,struct
KH='/tmp/claude-0/s/702872811153/scratchpad/w_track/kh/'; f=dict(np.load(KH+'track.npz')); f['ht']=f['ht']+f['camber']*0; from scipy.ndimage import gaussian_filter1d as G1
z=G1(f['tyres'],1.4,axis=0,mode='wrap'); f['ht']=z.mean(1)-f['camber']*f['rl']; np.savez(KH+'track.npz',**f)
for p in('/tmp/claude-0/s/702872811153/scratchpad/w_kh/out/c0.bin','/tmp/claude-0/s/702872811153/scratchpad/w_kh/site/assets/circuit.bin'):
    b=bytearray(open(p,'rb').read()); jl=struct.unpack('<I',b[4:8])[0]; H=json.loads(b[12:12+jl]); o,c=H['track']['data']; a=np.frombuffer(b,'<f4',c,12+jl+o).reshape(-1,8).copy(); print(p[-14:],a.shape,'line equal',np.abs(a[:,4]-f['rl']).max()); a[:,1]=f['ht']; b[12+jl+o:12+jl+o+c*4]=a.astype('<f4').tobytes(); open(p,'wb').write(b)
