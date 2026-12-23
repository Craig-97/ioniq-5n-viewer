"""Shapes drawn on the skin: outlines traced in a photograph (through its camera) or given in side, top, front or rear view, and what is done with them."""
import numpy as np
from matplotlib.path import Path
from .mesh import *
from . import rt
from .glb import join
def curve(P, closed=False, step=None, corner=35.):
    """smooth line through the points; bends sharper than `corner` degrees that are marked by doubling the point stay sharp"""
    P = np.asarray(P, float); keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-9]; hard = np.zeros(len(P), bool); hard[:-1] |= ~keep[1:]; hard = hard[keep]; P = P[keep]
    if closed and np.linalg.norm(P[0] - P[-1]) < 1e-9: P = P[:-1]; hard = hard[:-1]
    n = len(P); out = []; seg = range(n if closed else n - 1); L = np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1); step = step or np.median(L) / 6
    def tan(i, a, b):
        if closed: q, r = (i - 1) % n, (i + 1) % n
        else: q, r = max(i - 1, 0), min(i + 1, n - 1)
        d0, d1 = np.linalg.norm(P[i] - P[q]), np.linalg.norm(P[r] - P[i])
        if d0 < 1e-12 or d1 < 1e-12: return (P[r] - P[q]) / max(d0 + d1, 1e-12)
        return ((P[i] - P[q]) / d0 * d1 + (P[r] - P[i]) / d1 * d0) / (d0 + d1)
    for i in seg:
        j = (i + 1) % n; l = np.linalg.norm(P[j] - P[i]); m = max(2, int(np.ceil(l / step))); t = np.linspace(0, 1, m + 1)[:-1, None]; ch = (P[j] - P[i]) / max(l, 1e-12); a = ch if hard[i] else tan(i, 0, 0); b = ch if hard[j] else tan(j, 0, 0)
        out.append(P[i] * (2 * t ** 3 - 3 * t ** 2 + 1) + a * l * (t ** 3 - 2 * t ** 2 + t) + P[j] * (3 * t ** 2 - 2 * t ** 3) + b * l * (t ** 3 - t ** 2))
    return np.vstack(out + ([] if closed else [P[-1:]]))
def dist(Q, L, closed):
    """distance of points to a line (dense polyline)"""
    from scipy.spatial import cKDTree
    A = L; B = np.roll(L, -1, 0) if closed else L[1:]; A = A if closed else L[:-1]; t = cKDTree((A + B) / 2); k = min(6, len(A)); _, i = t.query(Q, k=k); i = i.reshape(len(Q), k); a, b = A[i], B[i]; d = b - a; u = np.clip(((Q[:, None] - a) * d).sum(2) / np.maximum((d * d).sum(2), 1e-18), 0, 1); return np.linalg.norm(Q[:, None] - a - d * u[..., None], axis=2).min(1)
VIEW = dict(side=(2, 1, 0, 1), top=(2, 0, 1, 1), front=(0, 1, 2, 1), rear=(0, 1, 2, -1))
class Shape:
    """view: 'side','top','front','rear' (metres: z,y / z,x / x,y) or a camera (pixels). mirror: the photograph shows the car's right side. zone(p) limits where it counts"""
    def __init__(s, view, pts, closed=True, smooth=True, mirror=False, zone=None, face=.05, both=False):
        s.view, s.mir, s.zone, s.face, s.closed = view, mirror, zone, face, closed; P = np.asarray(pts, float); s.L = curve(P, closed) if smooth else P; s.both = both
        if both and closed: pass
    def flat(s, p):
        q = p * [-1, 1, 1] if s.mir else p
        if isinstance(s.view, str): a, b, _, _ = VIEW[s.view]; return q[:, [a, b]], np.ones(len(q))
        z = (q @ np.asarray(s.view['R']).T + s.view['t'])[:, 2]; return rt.project(s.view, q), np.maximum(z, .1) / s.view['f']
    def ok(s, p, n):
        if isinstance(s.view, str): _, _, o, g = VIEW[s.view]; m = n[:, o] * g > s.face
        else: e = -np.asarray(s.view['R']).T @ s.view['t']; e = e * [-1, 1, 1] if s.mir else e; m = np.einsum('ij,ij->i', n, nz(e - p)) > s.face
        return m & (s.zone(p) if s.zone else True)
    def d(s, p, n):
        """metres; below zero inside (closed) or simply the distance (open)"""
        q, k = s.flat(p); m = s.ok(p, n); out = np.full(len(p), .5); lo, hi = s.L.min(0) - .03 / k.min() if not isinstance(s.view, str) else s.L.min(0) - .1, s.L.max(0) + .03 / k.min() if not isinstance(s.view, str) else s.L.max(0) + .1; m &= ((q > lo) & (q < hi)).all(1); i = np.where(m)[0]
        if len(i): e = dist(q[i], s.L, s.closed) * k[i]; e = np.where(Path(s.L).contains_points(q[i]), -e, e) if s.closed else e; out[i] = e
        return out
def signed(sh, p, n):
    """for an open line: distance with a side (+/-), and whether the foot lies between its ends"""
    q, k = sh.flat(p); m = sh.ok(p, n); L = sh.L; out = np.full(len(p), .5); inn = np.zeros(len(p), bool); r = .06 / (k.min() if not isinstance(sh.view, str) else 1.); m &= ((q > L.min(0) - r) & (q < L.max(0) + r)).all(1); i = np.where(m)[0]
    if not len(i): return out, inn
    Q = q[i]; a, b = L[:-1], L[1:]; d = b - a; best = np.full(len(i), 9e9); sg = np.zeros(len(i)); en = np.zeros(len(i), bool)
    for j in range(len(a)):
        l2 = d[j] @ d[j] + 1e-18; t0 = (Q - a[j]) @ d[j] / l2; t = np.clip(t0, 0, 1); e = Q - a[j] - t[:, None] * d[j]; w = np.linalg.norm(e, axis=1); b_ = w < best - 1e-12; c = d[j][0] * (Q[:, 1] - a[j][1]) - d[j][1] * (Q[:, 0] - a[j][0]); best[b_] = w[b_]; sg[b_] = np.where(c >= 0, 1, -1)[b_]; en[b_] = ~(((j == 0) & (t0 < 0)) | ((j == len(a) - 1) & (t0 > 1)))[b_]
    out[i] = best * sg * k[i]; inn[i] = en; return out, inn
def slit(p, sh, w):
    """(strip along the open line, rest): both edges are cut exactly, however coarse the mesh"""
    for s in (1, -1):
        d, _ = signed(sh, p['V'], p['N']); d = d - s * w; F = p['F']; far = np.abs(d)[F].max(1) > .055      # triangles that straddle the back of the line or lie far away stay whole
        near, rest = take(p, ~far), take(p, far); near, _ = split_level(near, d_of(near, sh) - s * w); p = join([near, rest])
    d, i = signed(sh, p['V'], p['N']); F = p['F']; c = np.abs(d[F]).max(1) < w + 2e-4; c &= i[F].sum(1) >= 2; return take(p, c), take(p, ~c)
def d_of(p, sh): return signed(sh, p['V'], p['N'])[0]
def cut(p, shape, grow=0.):
    """(inside, outside): split along the outline, moved outwards by `grow` metres (for an open line: half its width)"""
    v = shape(p['V']) if callable(shape) else shape.d(p['V'], p['N']); q, d = split_level(p, v - grow); s = d[q['F']]; ins = s.sum(1) < 0; return take(q, ins), take(q, ~ins)
def paint(p, C=None, P=None, M=None, R=None, L=None, A=None, m=slice(None)):
    r = {k: v.copy() for k, v in p.items() if hasattr(v, 'copy')}
    for k, x in dict(C=C, P=P, M=M, R=R, L=L, A=A).items():
        if x is not None: r[k][m] = x
    return r
def edges(p, tol=1e-6):
    """open edges as pairs of corners, in the order of their faces"""
    V, F = p['V'], p['F']; _, w = np.unique(np.round(V / tol).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); k = np.sort(w[e], 1); _, i, c = np.unique(k, axis=0, return_inverse=True, return_counts=True); return e[c[i.ravel()] == 1]
def push(p, depth, wall=None, direction=None, keep=None, **mat):
    """move a cut-out piece inwards by depth (number or per corner) and close the step with a wall. keep(V): corners of the open edge that get a wall"""
    r = {k: v.copy() for k, v in p.items() if hasattr(v, 'copy')}; d = -r['N'] if direction is None else np.broadcast_to(np.asarray(direction, float), r['N'].shape); depth = np.broadcast_to(np.asarray(depth, float), (len(r['V']),)); r['V'] = r['V'] + d * depth[:, None]; o = [r]
    if wall is not None:
        e = edges(p); 
        if keep is not None: e = e[keep(p['V'][e].mean(1))]
        a, b = p['V'][e[:, 0]], p['V'][e[:, 1]]; c, f = r['V'][e[:, 1]], r['V'][e[:, 0]]; n = len(e); V = np.vstack([a, b, c, f]); N = nz(np.cross(b - a, f - a)); i = np.arange(n); w = part(V, np.vstack([np.c_[i, i + n, i + 2 * n], np.c_[i, i + 2 * n, i + 3 * n]]), np.vstack([N] * 4), **wall); w = tidy(w, corner=.8); w['F'] = w['F'][:, ::-1]; w['N'] = -w['N']; o.append(w)
        g = np.cross(w['V'][w['F'][:, 1]] - w['V'][w['F'][:, 0]], w['V'][w['F'][:, 2]] - w['V'][w['F'][:, 0]])
        if np.einsum('ij,ij->', g, w['N'][w['F']].sum(1)) < 0: w['F'] = w['F'][:, ::-1]
    o[0] = paint(o[0], **mat) if mat else o[0]; return join(o)
def flange(p, vec, keep=None, **mat):
    """a strip from the open edges of p along vec (metres), e.g. the return of a wheel arch"""
    e = edges(p); e = e[keep(p['V'][e].mean(1))] if keep is not None else e; vec = np.broadcast_to(np.asarray(vec, float), (len(e), 3)) if np.ndim(vec) == 1 else vec(p['V'][e].mean(1)); a, b = p['V'][e[:, 0]], p['V'][e[:, 1]]; n = len(e); V = np.vstack([a, b, b + vec, a + vec]); N = nz(np.cross(b - a, vec)); i = np.arange(n); return tidy(part(V, np.vstack([np.c_[i, i + n, i + 2 * n], np.c_[i, i + 2 * n, i + 3 * n]]), np.vstack([N] * 4), **mat), corner=.7)
