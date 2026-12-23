"""Implicit surfaces -> triangles, cutting along lines, thinning that keeps edges, visible parts, baked shade."""
import numpy as np, ctypes as ct, trimesh, meshoptimizer as mo
from meshoptimizer.simplifier import lib as _l
from skimage.measure import marching_cubes
from trimesh.ray.ray_pyembree import RayMeshIntersector as RI
from . import glb
from .glb import KEYS, part, join
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def sph(p, c, r): return np.linalg.norm(p - np.asarray(c, float), axis=1) - r
def ell(p, c, r): q = (p - np.asarray(c, float)) / np.asarray(r, float); k = np.linalg.norm(q, axis=1); return (k - 1) * np.min(r)
def cap(p, a, b, ra, rb=None):
    a, b = np.asarray(a, float), np.asarray(b, float); rb = ra if rb is None else rb; d = b - a; t = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)
def box(p, c, h, r=0., R=None):
    q = p - np.asarray(c, float); q = q if R is None else q @ R; q = np.abs(q) - (np.asarray(h, float) - r); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def rotx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def roty(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rotz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def grad(f, V, e=1e-4): return np.stack([(f(V + d) - f(V - d)) / (2 * e) for d in np.eye(3) * e], 1)
def mc(f, lo, hi, h, newton=3, chunk=2000000):
    """surface f = 0 (f < 0 inside), corners moved exactly onto it"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]; D = np.empty(n[0] * n[1] * n[2], np.float32)
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3) if n.prod() < 3e7 else None
    for i in range(0, len(D), chunk): D[i:i + chunk] = f(G[i:i + chunk])
    V, F, _, _ = marching_cubes(D.reshape(n), 0., spacing=(h, h, h)); V = V.astype(float) + lo; F = F[:, ::-1].astype(np.int64)
    for _ in range(newton): g = grad(f, V); d = f(V); s = d / np.maximum((g * g).sum(1), .05); V -= np.clip(s, -h, h)[:, None] * g
    N = nz(grad(f, V)); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if np.einsum('ij,ij->', n, N[F].sum(1)) < 0: F = F[:, ::-1]
    return V, N, F

def simplify(p, target=None, err=None, wn=.02, wc=.02, lock=None, flags=12, wa=.0):
    """thin a part. err in metres; corners at one place with different normals or colours stay a seam. wn, wc: metres of error per unit of normal / colour"""
    p = tidy(p); wn, wc = [w(p) if callable(w) else w for w in (wn, wc)]; wn = np.broadcast_to(np.asarray(wn, float), (len(p['V']),))[:, None]; wc = np.broadcast_to(np.asarray(wc, float), (len(p['V']),))[:, None]; V = p['V'].astype(np.float32); at = np.c_[p['N'] * wn, np.sqrt(np.clip(p['C'], 0, 1)) * wc, p['P'][:, None] * wc, p['M'][:, None] * wc * .5, p['R'][:, None] * wc * .5, p['L'][:, None] * wc * 2, p['A'][:, None] * wa]
    F = p['F']; k = np.arange(len(V)); _, k2, w2 = np.unique(np.round(p['V'] * 1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); V = np.ascontiguousarray(V[k2][w2.ravel()], '<f4'); at = np.ascontiguousarray(at, '<f4')
    f = _l.meshopt_simplifyWithAttributes; P, Z = ct.c_void_p, ct.c_size_t; f.argtypes = [P, P, Z, P, Z, Z, P, Z, P, Z, P, Z, ct.c_float, ct.c_uint, P]; f.restype = Z; I = np.ascontiguousarray(F.ravel(), '<u4'); dst = np.zeros_like(I); W = np.ones(at.shape[1], '<f4'); g = lambda a: a.ctypes.data; res = ct.c_float(0)
    lk = np.ascontiguousarray((np.zeros(len(V)) if lock is None else lock[k]).astype(np.uint8)); n = f(g(dst), g(I), len(I), g(V), len(V), 12, g(at), at.shape[1] * 4, g(W), at.shape[1], g(lk), int(target * 3) if target else 0, float(err if err is not None else 1.), flags, ct.byref(res))   # 4 absolute error, 8 drop small loose pieces, 32 seams may close
    F = dst[:n].reshape(-1, 3).astype(np.int64); u, i = np.unique(F.ravel(), return_inverse=True); r = {a: p[a][k][u] for a in ('V', 'N', 'U') + KEYS}; r['F'] = i.reshape(-1, 3); r['err'] = res.value; return r

def tidy(p, i=None, corner=.9):
    """one corner per place, colour and direction: normals nearer than acos(corner) are averaged, the rest stay a sharp edge"""
    r = dict(p); V, F = r['V'], r['F']
    if i is None: _, i = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_inverse=True); i = i.ravel()
    col = np.round(np.c_[np.sqrt(np.clip(r['C'], 0, 1)) * 40, r['P'] * 4, r['L'] * 10, r['M'] * 4, r['R'] * 8, r['U'] * 4000]).astype(np.int64); _, g = np.unique(np.c_[i, col], axis=0, return_inverse=True); g = g.ravel(); ar = np.zeros(len(V)); fa = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    for k in range(3): np.add.at(ar, F[:, k], fa)
    lab = np.full(len(V), -1); n = 0; left = np.arange(len(V)); o = np.argsort(-ar, kind='stable'); left = o
    for _ in range(12):
        if not len(left): break
        u, f = np.unique(g[left], return_index=True); rep = left[f]; ix = np.searchsorted(u, g[left]); ok = np.einsum('ij,ij->i', r['N'][left], r['N'][rep[ix]]) > corner; ok[f] = True; lab[left[ok]] = n + ix[ok]; n += len(u); left = left[~ok]
    lab[left] = n + np.arange(len(left)); _, k, lab = np.unique(lab, return_index=True, return_inverse=True); lab = lab.ravel(); w = ar + 1e-12; q = {}
    for a in ('N', 'C', 'U') + KEYS[1:]:
        x = r[a]; q[a] = np.bincount(lab, x * w) / np.bincount(lab, w) if x.ndim == 1 else np.stack([np.bincount(lab, x[:, j] * w) for j in range(x.shape[1])], 1) / np.bincount(lab, w)[:, None]
    q['N'] = nz(q['N']); q['V'] = V[k]; q['F'] = lab[F]; a = i[F]; q['F'] = q['F'][(a[:, 0] != a[:, 1]) & (a[:, 1] != a[:, 2]) & (a[:, 0] != a[:, 2])]; return q

def sloppy(p, target, err=.05):
    """rough thinning that ignores how pieces hang together, for dark parts far away"""
    p = weld(p, .004, .2); V = np.ascontiguousarray(p['V'], '<f4'); I = np.ascontiguousarray(p['F'].ravel(), '<u4'); dst = np.zeros_like(I); n = mo.simplify_sloppy(dst, I, V, len(I), len(V), target_index_count=int(target) * 3, target_error=err); n = n if isinstance(n, (int, np.integer)) else n[0]; r = dict(p); r['F'] = dst[:n].reshape(-1, 3).astype(np.int64); return take(r, np.ones(len(r['F']), bool))

def weld(p, tol, corner=.85):
    """bring corners closer than tol together (closes panel gaps for the far version)"""
    from scipy.spatial import cKDTree
    V = p['V']; q = np.round(V / tol).astype(np.int64); _, i = np.unique(q, axis=0, return_inverse=True); i = i.ravel(); n = i.max() + 1; c = np.stack([np.bincount(i, V[:, k], n) for k in range(3)], 1) / np.bincount(i, minlength=n)[:, None]
    for _ in range(3):      # cells that share a cluster across a cell wall
        pr = cKDTree(c).query_pairs(tol * .7, output_type='ndarray')
        if not len(pr): break
        m = np.arange(len(c)); np.minimum.at(m, pr[:, 1], pr[:, 0]); m = m[m]; _, j = np.unique(m, return_inverse=True); i = j.ravel()[i]; n = i.max() + 1; c = np.stack([np.bincount(i, V[:, k], n) for k in range(3)], 1) / np.bincount(i, minlength=n)[:, None]
    r = {k: v.copy() for k, v in p.items() if k in ('V', 'N', 'U', 'F') + KEYS}; _, e = np.unique(i[np.argsort(np.linalg.norm(V - c[i], axis=1), kind='stable')], return_index=True); c = V[np.argsort(np.linalg.norm(V - c[i], axis=1), kind='stable')[e]]; r['V'] = c[i]; return tidy(r, i, corner)

def drop_small(p, size, keep=None):
    c = components(p['V'], p['F']); m = p['V'][p['F']]; n = c.max() + 1; lo = np.full((n, 3), 9e9); hi = -lo
    for k in range(3): np.minimum.at(lo, c, m[:, k]); np.maximum.at(hi, c, m[:, k])
    ok = np.linalg.norm(hi - lo, axis=1) > size
    if keep is not None: ok |= np.bincount(c, keep[p['F'][:, 0]], n) > 0
    return take(p, ok[c])

def split_level(p, d, extra=()):
    """cut the triangles along d = 0 (one value per corner). Returns the part and d; corners on the line get d = 0"""
    d = d.copy(); d[np.abs(d) < 1e-6] = 0; F = p['F']; q = {k: p[k] for k in ('V', 'N', 'U') + KEYS}; s = np.sign(d)[F]; cut = (s.min(1) < 0) & (s.max(1) > 0); K = F[~cut]; out = [K]; f = F[cut]
    if not len(f): return p, d
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); m = d[e[:, 0]] * d[e[:, 1]] < 0; eu, inv = np.unique(e[m], axis=0, return_inverse=True); t = d[eu[:, 0]] / (d[eu[:, 0]] - d[eu[:, 1]]); n0 = len(d); M = np.full(len(e), -1); M[m] = n0 + inv.ravel(); M = M.reshape(3, -1).T
    r = {k: np.concatenate([a, a[eu[:, 0]] + (a[eu[:, 1]] - a[eu[:, 0]]) * (t if a.ndim == 1 else t[:, None])]) for k, a in q.items()}; r['N'][n0:] = nz(r['N'][n0:]); d = np.r_[d, np.zeros(len(eu))]
    for k in range(3):      # rotate so that the odd corner (or the zero corner) comes first
        g = np.roll(f, -k, 1); a, b, c = np.roll(M, -k, 1).T; two = (a >= 0) & (c >= 0); one = (b >= 0) & (a < 0) & (c < 0)
        out += [np.c_[g[two, 0], a[two], c[two]], np.c_[a[two], g[two, 1], g[two, 2]], np.c_[a[two], g[two, 2], c[two]], np.c_[g[one, 0], g[one, 1], b[one]], np.c_[g[one, 0], b[one], g[one, 2]]]
    r['F'] = np.concatenate(out); return r, d

def take(p, faces):
    F = p['F'][faces]; u, i = np.unique(F.ravel(), return_inverse=True); r = {k: p[k][u] for k in ('V', 'N', 'U') + KEYS}; r['F'] = i.reshape(-1, 3); return r

def components(V, F):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, w = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_inverse=True); f = w.ravel()[F]; k = w.max() + 1; return connected_components(coo_matrix((np.ones(3 * len(f)), (f.ravel(), np.roll(f, -1, 1).ravel())), shape=(k, k)), directed=False)[1][f[:, 0]]

def fib(n, lo=-1., hi=1.): i = np.arange(n) + .5; y = lo + (hi - lo) * i / n; ph = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - y * y); return np.stack([r * np.cos(ph), y, r * np.sin(ph)], 1)
def seen(V, F, n=120, res=.006, low=-.15, see=None, share=0.):
    """faces that can be seen from outside, by parallel rays from n directions. see: faces that do not hide what lies behind"""
    solid = np.ones(len(F), bool) if see is None else ~see; ix = np.where(solid)[0]; ri = RI(trimesh.Trimesh(V, F[ix], process=False)); out = np.zeros(len(F), bool); c = (V.max(0) + V.min(0)) / 2; R = np.linalg.norm(V.max(0) - V.min(0)) / 2; rng = np.random.default_rng(3); cnt = np.zeros(len(F)); ex = np.zeros(len(F)); gn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) / 2 / res ** 2
    for d in fib(n, low, 1.):
        a = nz(np.cross(d, [0, 1, 0]) if abs(d[1]) < .99 else np.array([1., 0, 0])); b = np.cross(d, a); q = (V - c) @ np.stack([a, b], 1); lo, hi = q.min(0), q.max(0); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], res), np.arange(lo[1], hi[1], res)), -1).reshape(-1, 2) + rng.random(2) * res
        o = c + g[:, :1] * a + g[:, 1:] * b + d * R * 1.5; h = ri.intersects_first(o, np.repeat(-d[None], len(o), 0)); h = ix[h[h >= 0]]; out[h] = True; np.add.at(cnt, h, 1); ex += np.abs(gn @ d)
    if share:       # what only shows through gaps does not count: judged over each face's neighbours
        for _ in range(3): a = np.zeros(len(V)); b = np.zeros(len(V)); [(np.add.at(a, F[:, k], cnt), np.add.at(b, F[:, k], ex)) for k in range(3)]; cnt = a[F].sum(1); ex = b[F].sum(1)
        out &= cnt > share * ex
    if see is not None: out |= see
    return out

def bake(p, occ, n=96, dist=1.2, eps=.004, ground=True, floor=.03, two=False):
    """share of the open sky each corner sees; near things count more; occ = trimesh of everything (metres)"""
    ri = RI(occ); D = fib(n); V, N = p['V'], nz(p['N']); s = np.zeros(len(V)); w = np.zeros(len(V))
    for d in D:
        c = N @ d; m = np.where(c > .02)[0]; o = V[m] + N[m] * eps; l, r, _ = ri.intersects_location(o, np.repeat(d[None], len(m), 0), multiple_hits=False); v = np.ones(len(m)); v[r] = np.clip(np.linalg.norm(l - o[r], axis=1) / dist, 0, 1) ** .7
        if ground and d[1] < 0: t = -o[:, 1] / d[1]; v = np.minimum(v, np.where(t < 1.5, np.clip(t / 1.5, 0, 1) ** .7 * .5 + .5, 1.))
        s[m] += c[m] * v; w[m] += c[m]
    p['A'] = np.clip(s / np.maximum(w, 1e-6), floor, 1); return p

def backs(p, off=.004, n=90, res=.008, col=(.018, .018, .019), low=-.05, above=.8, n_max=900):
    """faces whose rear side can be seen from outside get a dark second face behind them, so that the file needs no two-sided drawing"""
    V, F = p['V'], p['F']; ri = RI(trimesh.Trimesh(V, F, process=False)); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); hit = np.zeros(len(F), bool); c = (V.max(0) + V.min(0)) / 2; R = np.linalg.norm(np.ptp(V, 0)) / 2; rng = np.random.default_rng(5)
    for d in fib(n, low, 1.):
        a = nz(np.cross(d, [0, 1, 0])); b = np.cross(d, a); q = (V - c) @ np.stack([a, b], 1); lo, hi = q.min(0), q.max(0); G = np.stack(np.meshgrid(np.arange(lo[0], hi[0], res), np.arange(lo[1], hi[1], res)), -1).reshape(-1, 2) + rng.random(2) * res
        h = ri.intersects_first(c + G[:, :1] * a + G[:, 1:] * b + d * R * 1.5, np.repeat(-d[None], len(G), 0)); h = np.unique(h[h >= 0]); hit[h[g[h] @ d < 0]] = True
    hit &= V[F].mean(1)[:, 1] > above
    if not hit.any(): return p
    r = weld(take(p, hit), .01); r = simplify(r, n_max, wn=.0005, wc=0., err=.012); r['V'] = r['V'] - r['N'] * off; r['N'] = -r['N']; r['F'] = r['F'][:, ::-1]; r['C'][:] = col; r['P'][:] = 0; r['M'][:] = 0; r['R'][:] = .8; r['L'][:] = 0; r['A'] = np.minimum(r['A'], .5); return join([p, r])

def groups(p, sel):
    """split a part by a yes/no per corner"""
    m = sel[p['F'][:, 0]]; return take(p, m), take(p, ~m)

def compare(p, q, n=110, res=.008, low=-.1, repair=True):
    """look at the thinned part q and the original p along the same rays: normal error in degrees on paint, and faces of q that show where p shows something else (dropped when repair)"""
    A, B = [RI(trimesh.Trimesh(x['V'], x['F'], process=False)) for x in (p, q)]; bad = np.zeros(len(q['F'])); al = np.zeros(len(q['F'])); err = []; V = p['V']; c = (V.max(0) + V.min(0)) / 2; R = np.linalg.norm(np.ptp(V, 0)) / 2; rng = np.random.default_rng(9)
    def at(x, k, P, key): f = x['F'][k]; a, b, c_ = [x['V'][f[:, i]] for i in range(3)]; m = np.cross(b - a, c_ - a); d = np.maximum((m * m).sum(1), 1e-20); u = (np.cross(c_ - b, P - b) * m).sum(1) / d; v = (np.cross(a - c_, P - c_) * m).sum(1) / d; w = np.stack([u, v, 1 - u - v], 1); return np.einsum('ij,ijk->ik', w, x[key][f])
    for d in fib(n, low, 1.):
        a = nz(np.cross(d, [0, 1, 0])); b = np.cross(d, a); g = (V - c) @ np.stack([a, b], 1); lo, hi = g.min(0), g.max(0); G = np.stack(np.meshgrid(np.arange(lo[0], hi[0], res), np.arange(lo[1], hi[1], res)), -1).reshape(-1, 2) + rng.random(2) * res; o = c + G[:, :1] * a + G[:, 1:] * b + d * R * 1.5; D = np.repeat(-d[None], len(o), 0)
        la, ra, ka = A.intersects_location(o, D, multiple_hits=False); lb, rb, kb = B.intersects_location(o, D, multiple_hits=False); r, i, j = np.intersect1d(ra, rb, return_indices=True); la, ka, lb, kb = la[i], ka[i], lb[j], kb[j]; pa, pb = p['P'][p['F'][ka, 0]] > .5, q['P'][q['F'][kb, 0]] > .5; np.add.at(al, kb, 1); np.add.at(bad, kb[pa & ~pb], 1)
        m = pa & pb & (np.linalg.norm(la - lb, axis=1) < .02); err.append(np.degrees(np.arccos(np.clip((nz(at(p, ka[m], la[m], 'N')) * nz(at(q, kb[m], lb[m], 'N'))).sum(1), -1, 1))))
    e = np.concatenate(err); drop = (bad > np.where(q['L'][q['F'][:, 0]] > 0, .5, .12) * al) & (bad > 2); print('paint normals off by', np.percentile(e, [50, 90, 97]).round(1), 'deg; stray faces', drop.sum()); return take(q, ~drop) if repair else q
