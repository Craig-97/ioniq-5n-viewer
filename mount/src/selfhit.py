"""Do the mount's own parts touch over their whole ranges?  Tests convex-ish pairs with embree-free signed checks: sampled points of one part inside the other."""
import numpy as np,trimesh,sys; from kin import *
L=lambda n:trimesh.load(f'stl/{n}.stl')
names=['front_plate','rear_plate','arm','slider','clamp_bar','head','fork','knob','camera']; M={n:L(n) for n in names}
rng=np.random.default_rng(1); S={n:np.vstack([M[n].vertices,trimesh.sample.sample_surface(M[n],9000,seed=2)[0]]) for n in names}
ths=trimesh.load('stl/thumbscrew.stl')
def depth(a,Ta,b,Tb):
    """deepest point of a's surface inside b, mm"""
    X=trimesh.transform_points(S[a],np.linalg.inv(Tb)@Ta); lo,hi=M[b].bounds; X=X[np.all((X>lo+.05)&(X<hi-.05),axis=1)]
    if len(X)==0: return 0.
    ins=M[b].contains(X)
    if not ins.any(): return 0.
    return float(trimesh.proximity.closest_point(M[b],X[ins])[1].max())
def run(pairs,poses):
    for a,b in pairs:
        w=[]
        for kw in poses:
            P=pose(**kw); d=max(depth(a,P[a],b,P[b]),depth(b,P[b],a,P[a])); w.append((d,kw))
        bad=[(round(d,2),kw) for d,kw in w if d>.15]; print(f'{a:10s} {b:12s} worst {max(w,key=lambda t:t[0])[0]:.2f} mm', 'OK' if not bad else f'TOUCH in {len(bad)}/{len(w)}: {bad[0]} … {bad[-1]}',flush=True)
job=sys.argv[1]
if job=='pan': run([('camera','head'),('camera','slider'),('camera','arm')],[dict(h=h,ext=0,lev=h+l,pan=p,tilt=t) for h in (-18,27,54) for l in (0,) for p in range(-90,91,30) for t in (-45,0,45)])
if job=='fork': run([('fork','slider'),('fork','arm'),('camera','fork')],[dict(h=h,ext=0,pan=p,tilt=t) for h in (-18,27,54) for p in range(-90,91,30) for t in (-45,0,45)])
if job=='lev': run([('head','slider'),('head','arm'),('camera','slider'),('fork','slider')],[dict(h=27,ext=e,lev=27+l,pan=p,tilt=0) for e in (0,60) for l in range(-27,28,9) for p in (-90,0,90)])
if job=='arm': run([('arm','rear_plate'),('slider','rear_plate'),('clamp_bar','rear_plate'),('head','rear_plate'),('camera','rear_plate'),('knob','arm')],[dict(h=h,ext=e) for h in range(-18,55,9) for e in (0,60)])
