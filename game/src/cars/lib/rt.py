"""Small ray tracer (embree + numpy) that shows the finished GLB with the same data the game gets: vertex colour, paint mask, metalness, roughness, lamps, baked shade."""
import numpy as np, trimesh, cv2
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
from . import glb
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
SUN = nz(np.array([.55, .75, .45])); SUNC = np.array([3.0, 2.75, 2.4])

def env(d, r=None):
    """sky, trees on the horizon, asphalt"""
    y = d[:, 1]; r = np.zeros(len(d)) if r is None else r; w = .015 + r * .8
    sky = np.array([.30, .47, .80]) * .95 + (np.array([.95, .98, 1.02]) - np.array([.30, .47, .80]) * .95) * np.exp(-np.clip(y, 0, 1)[:, None] * 4.5)
    az = np.arctan2(d[:, 0], d[:, 2]); cl = np.clip(np.sin(az * 3 + 1.3 * np.sin(y * 9)) * np.sin(y * 11 + az * 2) - .35, 0, 1)[:, None] * np.clip(y * 5, 0, 1)[:, None] * (1 - r[:, None]); sky = sky + cl * .55
    tree = .045 + .02 * np.sin(az * 9) + .012 * np.sin(az * 31); s = lambda x: 1 / (1 + np.exp(-np.clip(x, -40, 40)))
    up = s((y - tree) / w * 2)[:, None]; gr = s((y + .005) / w * 2)[:, None]
    return (sky * up + np.array([.045, .06, .03]) * (1 - up)) * gr + np.array([.13, .13, .135]) * (1 - gr)

def irr(n): t = (n[:, 1:2] * .5 + .5); return np.array([.62, .74, .95]) * t + np.array([.13, .13, .135]) * (1 - t)

class Scene:
    def __init__(s, parts, paint=(.3, .3, .32), glass=(), lamps=1., brake=0., flat=None, paintM=0., paintR=.45):
        p = glb.join(parts); s.p = p; s.n = nz(p['N'][:, :]); s.mesh = trimesh.Trimesh(p['V'], p['F'], process=False); s.ri = RI(s.mesh); s.F = p['F']; s.paint = np.array(paint, float); s.lamps = lamps; s.brake = brake; s.flat = flat; s.pm = paintM; s.pr = paintR
        s.g = None; s.showback = False
        if len(glass): g = glb.join(glass); s.g = g; s.gri = RI(trimesh.Trimesh(g['V'], g['F'], process=False)); s.gn = nz(g['N'])
    def hit(s, ri, V, F, o, d):
        t = ri.intersects_first(o, d) if False else None
        l, r, k = ri.intersects_location(o, d, multiple_hits=False); T = np.full(len(o), 1e9); K = np.full(len(o), -1); T[r] = np.einsum('ij,ij->i', l - o[r], d[r]); K[r] = k; return T, K
    def bary(s, p, F, V, k):
        a, b, c = V[F[k, 0]], V[F[k, 1]], V[F[k, 2]]; n = np.cross(b - a, c - a); d = np.maximum(np.einsum('ij,ij->i', n, n), 1e-20); u = np.einsum('ij,ij->i', np.cross(c - b, p - b), n) / d; v = np.einsum('ij,ij->i', np.cross(a - c, p - c), n) / d; w = np.clip(np.stack([u, v, 1 - u - v], 1), 0, 1); return w / w.sum(1, keepdims=True), n
    def shade(s, o, d, depth=1, noground=False):
        n = len(o); col = env(d); T, K = s.hit(s.ri, s.p['V'], s.F, o, d); tg = np.where(d[:, 1] < -1e-6, -o[:, 1] / np.minimum(d[:, 1], -1e-6), 1e9); g = (tg < T) & (tg < 1e8) & (o[:, 1] > 0)
        gi = np.where(g)[0]; s.mask = (K >= 0) & ~g
        if len(gi):
            P = o[gi] + d[gi] * tg[gi, None]; near = (np.abs(P[:, 0]) < 4) & (np.abs(P[:, 2]) < 5.5); c = np.full((len(gi), 3), 1.) * np.array([.105, .105, .11]); sun = np.ones(len(gi)); ao = np.ones(len(gi))
            q = np.where(near)[0]
            if len(q) and depth > 0:
                sun[q] = 1 - s.ri.intersects_any(P[q] + [0, .001, 0], np.repeat(SUN[None], len(q), 0)); rng = np.random.default_rng(1); a = np.zeros(len(q))
                for i in range(8): ph = 2 * np.pi * (i + rng.random(len(q))) / 8; u = np.sqrt((i * .618 % 1 + rng.random(len(q)) * .3) % 1); D = np.stack([u * np.cos(ph), np.sqrt(1 - u * u), u * np.sin(ph)], 1); a += s.ri.intersects_any(P[q] + [0, .001, 0], D)
                ao[q] = 1 - a / 8
            f = np.exp(-tg[gi] / 120)[:, None]; col[gi] = (c * (irr(np.tile([0, 1., 0], (len(gi), 1))) * ao[:, None] + SUNC * SUN[1] * sun[:, None])) * f + np.array([.55, .6, .66]) * (1 - f)
        h = np.where((K >= 0) & ~g)[0]
        if len(h):
            k = K[h]; P = o[h] + d[h] * T[h, None]; w, gn = s.bary(P, s.F, s.p['V'], k); f = s.F[k]; I = lambda a: np.einsum('ij,ij...->i...', w, a[f]); N = nz(I(s.n)); back = np.einsum('ij,ij->i', gn, d[h]) > 0; dk = d[h]
            c = I(s.p['C']); pm = I(s.p['P']); m = I(s.p['M']); r = np.clip(I(s.p['R']), .03, 1); A = I(s.p['A']); L = I(s.p['L'])
            if s.flat is not None: c = np.full_like(c, s.flat); m = m * 0; r = r * 0 + .35; pm = pm * 0
            c = c * (1 - pm[:, None]) + s.paint * pm[:, None]; m = m * (1 - pm) + s.pm * pm; r = r * (1 - pm) + s.pr * pm
            nv = np.einsum('ij,ij->i', N, dk); N = np.where((nv > 0)[:, None], nz(N - (nv + .02)[:, None] * dk), N); nv = np.clip(-np.einsum('ij,ij->i', N, dk), .02, 1); R = nz(dk + 2 * nv[:, None] * N); R = np.where((np.einsum('ij,ij->i', R, nz(gn) * np.where(back, -1, 1)[:, None]) < 0)[:, None], nz(R - 1.02 * np.einsum('ij,ij->i', R, nz(gn))[:, None] * nz(gn)), R)
            gs = nz(gn) * np.where(back, -1, 1)[:, None]; po = P + gs * 1e-3
            sun = np.einsum('ij,j->i', N, SUN); lit = np.where(sun > 0)[0]; vis = np.zeros(len(h)); vis[lit] = 1 - s.ri.intersects_any(po[lit], np.repeat(SUN[None], len(lit), 0)); E = irr(N) * A[:, None] + SUNC * (np.clip(sun, 0, 1) * vis)[:, None]
            dif = c * (1 - m)[:, None] * E; so = np.clip(A * 1.4, 0, 1)[:, None]
            def refl(rough): 
                e = env(R, rough) * so; 
                if depth > 0:
                    sel = np.where(rough < .35)[0]
                    if len(sel): 
                        a = s.ri.intersects_any(po[sel], R[sel]); q = sel[a]
                        if len(q): e[q] = s.shade(po[q], R[q], 0)
                        fl = sel[~a]; fl = fl[R[fl, 1] < 0]
                        if len(fl): e[fl] = np.minimum(e[fl], env(R[fl], rough[fl])) * .8
                hl = np.clip(np.einsum('ij,j->i', R, SUN), 0, 1); al = np.maximum(rough ** 2, .012); e = e + (SUNC * .35) * (np.exp(-(1 - hl) / (al ** 2 * .5 + 1e-5)) * np.minimum(.25 / al ** 1.2, 60) * vis)[:, None]; return e
            F0 = .04 * (1 - m)[:, None] + c * m[:, None]; fr = F0 + (np.maximum(1 - r, .04)[:, None] - F0).clip(0) * ((1 - nv) ** 5)[:, None]; e = refl(r); out = dif + e * fr
            cc = pm > .5
            if cc.any(): ff = (.04 + .96 * (1 - nv) ** 5)[:, None] * pm[:, None]; out = np.where(cc[:, None], out * (1 - ff) + refl(np.full(len(h), .03)) * ff, out)
            code = np.round(L * 5).astype(int); glow = {1: np.array([1, 1, 1.05]) * 1.3 * s.lamps, 2: np.array([1, .03, .02]) * .9 * s.lamps, 3: np.array([1, .03, .02]) * (2 * s.brake), 4: np.zeros(3), 5: np.zeros(3)}
            if s.flat is None:
                for q, v in glow.items(): out[code == q] += v
            out[back] = np.array([1, 0, 1.]) if s.showback else .015; col[h] = out; 
        if s.g is not None and depth > 0:
            Tg, Kg = s.hit(s.gri, s.g['V'], s.g['F'], o, d); q = np.where((Kg >= 0) & (Tg < np.minimum(T, np.where(g, tg, 1e9))))[0]
            if len(q):
                P = o[q] + d[q] * Tg[q, None]; w, gn = s.bary(P, s.g['F'], s.g['V'], Kg[q]); f = s.g['F'][Kg[q]]; N = nz(np.einsum('ij,ijk->ik', w, s.gn[f])); front = np.einsum('ij,ij->i', gn, d[q]) < 0; nv = np.einsum('ij,ij->i', N, d[q]); N = np.where((nv > 0)[:, None], -N, N); nv = np.abs(nv)
                C = np.einsum('ij,ijk->ik', w, s.g['C'][f]); al = np.einsum('ij,ij->i', w, s.g['A'][f]); R = nz(d[q] + 2 * nv[:, None] * N); fr = (.04 + .8 * (1 - nv) ** 5) * front; e = env(R); hl = np.clip(R @ SUN, 0, 1); e = e + SUNC * 6 * np.exp(-(1 - hl) / 2e-4)[:, None]
                a = s.ri.intersects_any(P + N * .002, R); e[a] = .05; col[q] = col[q] * (1 - al * front)[:, None] * (1 - fr)[:, None] + e * fr[:, None] + C * (al * front)[:, None]
        return col

def camera(eye, at, fov, w, h, roll=0):
    f = nz(np.array(at, float) - eye); r = nz(np.cross(f, [0, 1, 0])); u = np.cross(r, f); fx = w / 2 / np.tan(np.radians(fov) / 2)
    R = np.stack([r, -u, f]); return dict(R=R, t=-R @ np.array(eye, float), f=fx, c=(w / 2, h / 2), w=w, h=h)

def project(cam, X): q = np.asarray(X) @ cam['R'].T + cam['t']; return np.c_[q[:, 0] / q[:, 2] * cam['f'] + cam['c'][0], q[:, 1] / q[:, 2] * cam['f'] + cam['c'][1]]

def rays(cam, uv): uv = np.asarray(uv, float); d = nz(np.c_[(uv - cam['c']) / cam['f'], np.ones(len(uv))] @ cam['R']); return np.repeat((-cam['R'].T @ cam['t'])[None], len(uv), 0), d

def render(sc, cam, ss=2, path=None, crop=None, expo=.85):
    w, h = cam['w'], cam['h']; x0, y0, x1, y1 = crop or (0, 0, w, h); W, H = int(round((x1 - x0) * ss)), int(round((y1 - y0) * ss)); yy, xx = np.mgrid[0:H, 0:W]; uv = np.stack([(xx.ravel() + .5) / ss + x0, (yy.ravel() + .5) / ss + y0], 1); out = np.zeros((len(uv), 3)); mk = np.zeros(len(uv), bool)
    for i in range(0, len(uv), 400000): o, d = rays(cam, uv[i:i + 400000]); out[i:i + 400000] = s = sc.shade(o, d); 
    x = out * expo; x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); x = np.clip(x, 0, 1); x = np.where(x < .0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - .055).reshape(H, W, 3); x = np.nan_to_num(x)
    if ss >= 2: x = cv2.resize(x.astype(np.float32), (int(round(W / ss)), int(round(H / ss))), interpolation=cv2.INTER_AREA)
    im = (np.clip(x, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy()
    if path: cv2.imwrite(path, im)
    return im

def assemble(nodes, spec, lod=0, steer=0.):
    """body, glass and four wheels at their places"""
    b = [nodes[f'body{lod}']]; g = [nodes[f'glass{lod}']] if f'glass{lod}' in nodes else []; w = nodes[f'wheel{lod}_l']; wr = nodes.get(f'wheelr{lod}_l', w); wb = spec['wheelbase'] / 2
    c, s = np.cos(steer), np.sin(steer); Q = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for p, z, t, r, q in ((w, wb, spec['trackF'], spec['radiusF'], Q), (wr, -wb, spec['trackR'], spec['radiusR'], np.eye(3))): b += [glb.moved(p, (t / 2, r, z), q), glb.moved(glb.mirror(p), (-t / 2, r, z), q)]
    return b, g
VIEWS = {'fq': ((2.9, 1.35, 5.2), (0, .62, .25), 38), 'rq': ((2.9, 1.5, -5.2), (0, .62, -.2), 38), 'side': ((9.5, 1.1, 0), (0, .66, 0), 28), 'front': ((0, 1.1, 8.5), (0, .68, 0), 17), 'rear': ((0, 1.1, -8.5), (0, .68, 0), 17), 'follow': ((0, 1.2, -6.3), (0, .75, 0), 34), 'top': ((3.5, 5.5, 5), (0, .4, .2), 36)}
