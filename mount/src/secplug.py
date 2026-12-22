"""Sections through the opening with the plates in place, at several v (height) and u values."""
import sys,pickle,numpy as np,trimesh; from mframe import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S=pickle.load(open('seatS.pkl','rb')); near=lambda v,f:f[(np.linalg.norm(v[f].mean(1)-[0,-25,0],axis=1)<140)]
seat={k:(S2M(v.astype(float)),f) for k,(v,f) in S.items()}
P={n:trimesh.load(f'stl/{n}.stl') for n in ('front_plate','front_pad','rear_plate','rear_pad','arm')}; P['arm'].apply_translation([0,9.5,0])
C=dict(front_plate='tab:blue',front_pad='tab:orange',rear_plate='tab:green',rear_pad='tab:red',arm='.4')
fig,ax=plt.subplots(2,3,figsize=(24,15)); 
cuts=[((0,0,1),(0,0,10)),((0,0,1),(0,0,0)),((0,0,1),(0,0,-14)),((1,0,0),(-25,0,0)),((1,0,0),(12,0,0)),((1,0,0),(42,0,0))]
for a,(n,o) in zip(ax.flat,cuts):
    ij=(0,1) if n[2] else (1,2)
    for k,(v,f) in seat.items():
        f=near(v,f)
        if len(f)==0: continue
        sg=trimesh.intersections.mesh_plane(trimesh.Trimesh(v,f,process=False),n,o)
        for q in sg: a.plot(q[:,ij[0]],q[:,ij[1]],c='k',lw=.7)
    for k,m in P.items():
        for q in trimesh.intersections.mesh_plane(m,n,o): a.plot(q[:,ij[0]],q[:,ij[1]],c=C[k],lw=1.4)
    a.set_aspect('equal'); a.grid(alpha=.3); a.set_title(f'{n} at {o}'); a.set_xlim((-75,95) if n[2] else (-85,30)); a.set_ylim((-85,30) if n[2] else (-50,50))
plt.tight_layout(); plt.savefig('/tmp/claude-0/s/702872811153/scratchpad/m/secplug.png',dpi=62)
