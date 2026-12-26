"""Puts today's number plate (lib/plate.py) in place of the older one in finished models, without building them again. python plates_new.py id ..."""
import sys, numpy as np
from lib import glb; from lib.glb import join; from lib.plate import plate; from lib.build import place
from lib.mesh import take
OLD = {True: (.76, .50, .012), False: (.78, .79, .77)}; OLD2 = {True: (.72, .50, .03), False: (.72, .72, .72)}
NOW = {True: (.78, .47, .006), False: (.80, .81, .79)}
def find(b, rear, kinds=((NOW, .09), (OLD, .3), (OLD2, .4))):
    """the plate in a body: which faces belong to it, the middle of its face, the way it looks, its width in metres; None without one"""
    V, F = b['V'], b['F']; M = V[F].mean(1); c = b['C'][F].mean(1); rough = b['R'][F].mean(1); zone = (b['P'][F].max(1) < .1) & (M[:, 2] * (-1 if rear else 1) > 1) & (np.abs(M[:, 0]) < .3); g0 = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for O, r in kinds:
        m = zone & (np.abs(c - O[rear]).max(1) < .02) & (np.abs(rough - r) < .03); g = g0 * m[:, None]
        if np.linalg.norm(g, axis=1).sum() / 2 > .025: break
    else: return None
    a = np.linalg.norm(g, axis=1); i0 = a.argmax(); z = g[i0].copy(); z /= np.linalg.norm(z); z *= np.sign(z[2]) * (-1 if rear else 1); y = np.cross(z, np.cross([0, 1, 0], z)); y /= np.linalg.norm(y); x = np.cross(y, z); R = np.stack([x, y, z], 1); q = V @ R; top = q[F[i0]][:, 2].mean(); f = q[np.unique(F[m & (g @ z > .9 * a) & (a > 0)])]; f = f[np.abs(f[:, 2] - top) < .003]; lo, hi = f.min(0), f.max(0)
    if O is NOW: e = (q[:, 1] > lo[1] - .01) & (q[:, 1] < hi[1] + .01) & (np.abs(q[:, 2] - top) < .0006) & (np.abs(q[:, 0] - (lo[0] + hi[0]) / 2) < .32); lo, hi = np.minimum(lo, q[e].min(0)), np.maximum(hi, q[e].max(0))
    ins = (q[:, 0] > lo[0] - .002) & (q[:, 0] < hi[0] + .002) & (q[:, 1] > lo[1] - .002) & (q[:, 1] < hi[1] + .002) & (np.abs(q[:, 2] - top) < .0085); return ins[F].all(1) & (b['P'][F].max(1) < .1), R @ np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, top]), z, hi[0] - lo[0]
def swap(id, text, path=None):
    p = path or f'../../assets/cars/{id}.glb'; n = glb.load(p)
    for k in (0, 1):
        b = n[f'body{k}']
        for rear in (True, False):
            h = find(b, rear)
            if h is None: print(id, k, rear, 'no plate found'); continue
            gone, at, z, w = h; new = place(plate(text, rear, w=min(520, round(w * 1000)), far=bool(k), turn=False), at + z * .0008, z)
            for key in b:
                if key not in new and hasattr(b[key], 'shape'): new[key] = np.zeros((len(new['V']), *b[key].shape[1:]), b[key].dtype)
            print(id, k, 'rear' if rear else 'front', 'at', at.round(3), 'wide', round(w, 3), 'faces', gone.sum(), '->', len(new['F'])); b = join([take(b, ~gone), new])
        n[f'body{k}'] = b
    glb.write(p, n)
T = dict(ioniq5n='N24 TRK', fiestast8='TD18 FST', golfgti75='TD67 GTI', gryaris='GR24 TRK', gt3='GT73 TRK', cliors182='TR05 ACK', bmwe36m3='L36 QIZ', bmwe46m3='SQ03 QIZ', bmwm2='SQ16 QIZ', bmwm3e30='E186 QZI', caterham7='SQ58 QIZ', civicek9='S198 QIZ', fiestazetecs='SQ09 QIZ', lotuselise='P111 QIZ', meganers250='SQ10 QIZ', minicooper='QIZ 65C', mx5na='J109 QIZ', peugeot205gti='G205 QIZ')
if __name__ == '__main__': [swap(i, T[i]) for i in (sys.argv[1:] or T)]
