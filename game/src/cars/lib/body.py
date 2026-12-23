"""A car skin as smooth height maps blended together: side x = S(z,y), top y = T(x,z), front z = F(x,y), rear z = R(x,y), and the same for the cabin.
The maps are cubic B-splines with few, evenly spaced control values; `fit` pulls them onto measured points and onto outlines seen in photographs, with a stiffness that keeps the panels free of waves."""
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.ndimage import map_coordinates
from .mesh import *
AX = dict(S=(2, 1, 0, 1), T=(0, 2, 1, 1), F=(0, 1, 2, 1), R=(0, 1, 2, -1))      # first and second coordinate, the one it gives, outward sign
class Map:
    def __init__(s, kind, a, b, stiff=1., extra=None, aniso=(1., 1.)):
        """a = (from, to, step) of the first coordinate, b of the second; extra(p) adds a fixed shape"""
        s.kind = kind; s.ia, s.ib, s.io, s.sg = AX[kind]; s.a, s.b = a, b; s.na = int(round((a[1] - a[0]) / a[2])) + 3; s.nb = int(round((b[1] - b[0]) / b[2])) + 3; s.c = np.zeros((s.na, s.nb)); s.stiff = stiff; s.extra = extra; s.aniso = aniso
    def uv(s, p):
        a, b = p[:, s.ia], p[:, s.ib]
        if s.kind in 'TFR': a = np.abs(a)
        return (a - s.a[0]) / s.a[2] + 1, (b - s.b[0]) / s.b[2] + 1
    def val(s, p):
        u, v = s.uv(p); U, W = np.clip(u, 1, s.na - 2), np.clip(v, 1, s.nb - 2); q = map_coordinates(s.c, [U, W], order=3, prefilter=False, mode='nearest')
        for d, t in ((u - U, 0), (v - W, 1)):     # straight on beyond the edge
            m = np.abs(d) > 0
            if m.any(): e = np.array([[1e-3], [0]]) if t == 0 else np.array([[0], [1e-3]]); g = (map_coordinates(s.c, np.stack([U[m], W[m]]) + e, order=3, prefilter=False, mode='nearest') - map_coordinates(s.c, np.stack([U[m], W[m]]) - e, order=3, prefilter=False, mode='nearest')) / 2e-3; q[m] += g * d[m]
        return q + (s.extra(p) if s.extra else 0)
    def f(s, p, e=2e-3):
        """signed distance (nearly) to the map's surface, below zero on the car's side"""
        v = s.val(p); a = np.zeros(3); a[s.ia] = e; b = np.zeros(3); b[s.ib] = e; ga = (s.val(p + a) - v) / e; gb = (s.val(p + b) - v) / e; o = np.abs(p[:, s.io]) if s.io == 0 else p[:, s.io]; n = np.sqrt(1 + ga * ga + gb * gb); return s.sg * (o - v) / n, n
    def rows(s, p):
        u, v = s.uv(p); u = np.clip(u, 1, s.na - 2 - 1e-6); v = np.clip(v, 1, s.nb - 2 - 1e-6); iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); B = lambda t: np.stack([(1 - t) ** 3, 3 * t ** 3 - 6 * t ** 2 + 4, -3 * t ** 3 + 3 * t ** 2 + 3 * t + 1, t ** 3], 1) / 6
        bu, bv = B(u - iu), B(v - iv); n = len(u); w = (bu[:, :, None] * bv[:, None, :]).reshape(n, 16); ci = (np.clip(iu[:, None, None] - 1 + np.arange(4)[None, :, None], 0, s.na - 1) * s.nb + np.clip(iv[:, None, None] - 1 + np.arange(4)[None, None, :], 0, s.nb - 1)); return sp.csr_matrix((w.ravel(), (np.repeat(np.arange(n), 16), (ci + np.zeros((n, 4, 4), int)).ravel())), (n, s.na * s.nb))
    def bend(s):
        """rows that measure bending, scaled to m of departure per control cell"""
        D = lambda n: sp.diags([1., -2., 1.], [0, 1, 2], shape=(n - 2, n)); d = lambda n: sp.diags([-1., 1.], [0, 1], shape=(n - 1, n)); I = sp.identity; r = [sp.kron(D(s.na), I(s.nb)) * s.aniso[0], sp.kron(I(s.na), D(s.nb)) * s.aniso[1], sp.kron(d(s.na), d(s.nb)) * 1.0]
        if s.kind in 'TF' 'R':       # level across the centre line
            k = int(round(-s.a[0] / s.a[2])) + 1; M = sp.lil_matrix((s.nb * 1, s.na * s.nb))
            for j in range(s.nb): M[j, (k - 1) * s.nb + j] = 3; M[j, (k + 1) * s.nb + j] = -3
            r.append(M.tocsr())
        return sp.vstack(r) * s.stiff
    def start(s, fn):
        """first guess from fn(first, second)"""
        A, B = np.meshgrid(s.a[0] + (np.arange(s.na) - 1) * s.a[2], s.b[0] + (np.arange(s.nb) - 1) * s.b[2], indexing='ij'); s.c = np.broadcast_to(fn(A, B), A.shape).astype(float).copy(); s.c0 = s.c.copy(); return s

class Skin:
    """maps {name: Map}; combine(dict name -> value, p) -> value, must be built from smin / smax so that slopes pass through"""
    def __init__(s, maps, combine): s.m = maps; s.combine = combine
    def parts(s, p): return {k: m.f(p) for k, m in s.m.items()}
    def f(s, p): return s.combine({k: v[0] for k, v in s.parts(p).items()}, p)
    def fw(s, p):
        q = s.parts(p); d = {k: v[0] for k, v in q.items()}; f0 = s.combine(d, p); w = {}
        for k in d: e = dict(d); e[k] = d[k] + 1e-5; w[k] = (s.combine(e, p) - f0) / 1e-5 / q[k][1]
        return f0, w
    def nearest(s, o, d, t0, t1, n=240):
        """place on each ray where f is smallest"""
        t = np.linspace(0, 1, n)[None] * (t1 - t0)[:, None] + t0[:, None]; P = o[:, None] + d[:, None] * t[..., None]; v = s.f(P.reshape(-1, 3)).reshape(len(o), n); i = v.argmin(1); a = t[np.arange(len(o)), np.maximum(i - 1, 0)]; b = t[np.arange(len(o)), np.minimum(i + 1, n - 1)]
        for _ in range(14): m1 = a + (b - a) * .382; m2 = a + (b - a) * .618; l = s.f(o + d * m1[:, None]) < s.f(o + d * m2[:, None]); b = np.where(l, m2, b); a = np.where(l, a, m1)
        return o + d * ((a + b) / 2)[:, None]
    def fit(s, pts=None, wp=None, rays=(), prior=.02, it=8, verbose=1, which=None, bend=.3):
        """pts (n,3) on the skin, wp weights; rays [(origin, direction, weight)] that only touch it"""
        names = [k for k in s.m if which is None or k in which]; off = np.cumsum([0] + [s.m[k].c.size for k in names]); B = sp.vstack([sp.hstack([s.m[k].bend() if j == i else sp.csr_matrix((s.m[k].bend().shape[0], s.m[q].c.size)) for j, q in enumerate(names)]) for i, k in enumerate(names)]).tocsr(); bad = None
        pts = np.zeros((0, 3)) if pts is None else np.asarray(pts, float) * 1.; wp = np.ones(len(pts)) if wp is None else np.asarray(wp, float); O = np.vstack([r[0] for r in rays]) if len(rays) else np.zeros((0, 3)); D = np.vstack([r[1] for r in rays]) if len(rays) else O; wr = np.concatenate([np.full(len(r[0]), r[2]) for r in rays]) if len(rays) else np.zeros(0)
        for n in range(it):
            Q = pts
            if len(O): c = -np.einsum('ij,ij->i', O - [0, .6, 0], D); Q = np.vstack([pts, s.nearest(O, D, c - 3.2, c + 3.2)])
            w = np.r_[wp, wr]; f, g = s.fw(Q); k = [9, 9, 9, .5, .3, .2, .15, .1][min(n, 7)]; h = w / (1 + (f / k) ** 2)
            A = sp.hstack([-sp.diags(g[k] * s.m[k].sg * h) @ s.m[k].rows(Q) for k in names]).tocsr(); r = -f * h; c0 = np.concatenate([s.m[k].c.ravel() for k in names]); p0 = np.concatenate([s.m[k].c0.ravel() for k in names]); I = sp.identity(len(c0)) * prior * .1
            M = sp.vstack([A, B * bend, I]); y = np.r_[r, -(B @ (c0 - .5 * p0)) * bend, (p0 - c0) * prior * .1]; x = spsolve((M.T @ M).tocsc(), M.T @ y); lim = np.abs(x).max(); x *= min(1, .25 / max(lim, 1e-9))
            for i, k in enumerate(names): s.m[k].c += x[off[i]:off[i + 1]].reshape(s.m[k].c.shape)
        f, _ = s.fw(Q)
        if verbose: print('fit: points median %.1f mm, 90%% %.1f, worst %.1f; outlines %.1f, %.1f, %.1f' % (*([np.percentile(np.abs(f[:len(pts)]) * 1e3, q) for q in (50, 90, 100)] if len(pts) else (0, 0, 0)), *([np.percentile(np.abs(f[len(pts):]) * 1e3, q) for q in (50, 90, 100)] if len(O) else (0, 0, 0))))
        return f

def bump(p, c, a, b): d = ((p - np.asarray(c)) / np.asarray(a)); return b * np.exp(-(d * d).sum(1))
def ramp(t): t = np.clip(t, 0, 1); return t * t * t * (t * (6 * t - 15) + 10)
