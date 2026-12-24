"""Tyres, discs, callipers and rims. x = outwards (left wheel), origin at the hub."""
import numpy as np
from .mesh import *
def lathe(prof, n, C=(.1, .1, .1), M=0., R=.5, sharp=25., a0=0., a1=2 * np.pi, A=1., L=0., flip=False):
    """prof [(x, r)] turned about x; the outside is on the right when walking along the profile from +x at the hub outwards (flip turns it round). Corners sharper than `sharp` degrees split"""
    P = np.asarray(prof, float); d = np.diff(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; nn = np.stack([d[:, 1], -d[:, 0]], 1) * (-1 if flip else 1); full = abs(a1 - a0 - 2 * np.pi) < 1e-6; t = np.linspace(a0, a1, n + 1); Vs, Ns, Fs = [], [], []; o = 0; c, s = np.cos(t), np.sin(t); runs = [[0]]
    for i in range(1, len(P) - 1):
        runs[-1].append(i)
        if np.degrees(np.arccos(np.clip(nn[i - 1] @ nn[i], -1, 1))) > sharp: runs.append([i])
    runs[-1].append(len(P) - 1)
    for r in runs:
        for j, i in enumerate(r):
            m = nn[max(i - 1, r[0])] + nn[min(i, r[-1] - 1)]; m = m / max(np.linalg.norm(m), 1e-9); Vs.append(np.stack([np.full(n + 1, P[i, 0]), P[i, 1] * c, P[i, 1] * s], 1)); Ns.append(np.stack([np.full(n + 1, m[0]), m[1] * c, m[1] * s], 1))
            if j: a = o + (j - 1) * (n + 1) + np.arange(n); b = a + n + 1; Fs += [np.c_[a, b, a + 1], np.c_[a + 1, b, b + 1]]
        o += len(r) * (n + 1)
    V, N, F = np.vstack(Vs), np.vstack(Ns), np.vstack(Fs); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(g, axis=1) > 1e-12; F = F[ok]; g = g[ok]
    if np.einsum('ij,ij->', g, N[F].sum(1)) < 0: F = F[:, ::-1]
    return part(V, F, N, C=C, M=M, R=R, A=A, L=L)
RUB = (.0105, .0107, .0112)
def tyre(r, w, rim, n=96, detail=1, side=None):
    """r outer radius, w width of the tyre (m), rim radius of the rim edge. x = 0 is the middle"""
    h = r - rim; b = w / 2; tr = b * .84
    if detail: half = [(b * .86, rim - .004), (b * .93, rim + .004), (b * .985, rim + .10 * h), (b * .955, rim + .16 * h), (b * .99, rim + .24 * h), (b * 1.02, rim + .42 * h), (b * 1.015, rim + .60 * h), (b * .975, rim + .78 * h), (b * .925, rim + .90 * h), (b * .88, rim + .965 * h), (tr, r - .0025)]
    else: half = [(b * .88, rim), (b * 1.0, rim + .25 * h), (b * 1.0, rim + .65 * h), (b * .9, rim + .93 * h), (tr, r - .002)]
    gr = [(.32, .010), (-.0, .011), (-.32, .010)] if detail else []; top = []
    for c, g in gr: x = c * b; top += [(x + g / 2, r - .0005), (x + g / 2 - .001, r - .008), (x - g / 2 + .001, r - .008), (x - g / 2, r - .0005)]
    prof = [(x, q) for x, q in half] + top + [(-x, q) for x, q in half[::-1]]; p = lathe(prof, n, RUB, R=.88, sharp=38.); q = np.hypot(p['V'][:, 1], p['V'][:, 2]); side_ = np.abs(p['N'][:, 0]) > .35; p['R'][side_] = .62; p['A'] = np.where(q < r - .004, np.where(side_, .85, .25), 1.) if detail else np.where(side_, .85, 1.)
    m = q > r - .02; p['C'][m] = (.0165, .0165, .017); return p
def disc(r, t, x, n=48, bell=.42, col=(.32, .32, .33)):
    p = lathe([(x + t / 2 + .012, 0), (x + t / 2 + .012, r * bell), (x + t / 2, r * (bell + .06)), (x + t / 2, r), (x - t / 2, r), (x - t / 2, r * .5)], n, col, M=.95, R=.33, sharp=30); q = np.hypot(p['V'][:, 1], p['V'][:, 2]); m = q < r * (bell + .05); p['C'][m] = (.05, .05, .052); p['M'][m] = .3; p['R'][m] = .5; p['A'][:] = .62; return p
def sector(poly, n, phase=0.):
    """polygons [(r, t)] (outwards along the spoke, sideways) repeated n times; returns polygons in the wheel plane (y, z)"""
    out = []
    for k in range(n):
        a = phase + 2 * np.pi * k / n; c, s = np.cos(a), np.sin(a)
        for P in poly: P = np.asarray(P, float); out.append(np.c_[P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c])
    return out
def mirrored(P): P = np.asarray(P, float); return P[::-1] * [1, -1]
def face(polys, dish, r0, r1, hub, h=.0045, bevel=.006, bevd=.004, depth=.05, groove=None, col=(.05, .05, .055), side=None, M=.6, R=.35, n=4000, fold=1, cut_=None, cutcol=None, tilt=None):
    """spokes: union of polygons (y, z) inside radius r1, solid inside `hub`, with rounded edges and side walls `depth` deep. dish(r) = x of the face; tilt(y, z, d) adds to it.
    cut_: machined front: where d < -cut_ the face gets the colour cutcol. Computed for one of `fold` equal sectors"""
    from matplotlib.path import Path; from shapely.geometry import Polygon; from shapely.ops import unary_union; from .cut import dist, edges
    U = unary_union([Polygon(P).buffer(0) for P in polys]); g = list(U.geoms) if hasattr(U, 'geoms') else [U]; rings = [np.asarray(r.coords)[:-1] for q in g for r in [q.exterior, *q.interiors]]
    a1 = 2 * np.pi / fold; nr = int((r1 - r0) / h); na = max(8, int(a1 * r1 * .8 / h)); r = np.linspace(r0, r1, nr + 1); a = np.linspace(0, a1, na + 1); Rr, Aa = np.meshgrid(r, a, indexing='ij'); Y, Z = (Rr * np.cos(Aa)).ravel(), (Rr * np.sin(Aa)).ravel(); i = np.arange(nr * (na + 1)).reshape(nr, na + 1)[:, :-1].ravel(); F = np.vstack([np.c_[i, i + na + 2, i + 1], np.c_[i, i + na + 1, i + na + 2]])
    Q = np.c_[Y, Z]
    def sd(Q): d = np.min([dist(Q, L, True) for L in rings], 0); ins = np.zeros(len(Q), bool); [np.logical_xor(ins, Path(np.vstack([L, L[:1]])).contains_points(Q), out=ins) for L in rings]; return np.where(ins, -d, d)
    f = lambda Q: np.minimum(sd(Q), np.hypot(Q[:, 0], Q[:, 1]) - hub)
    p = part(np.c_[np.zeros(len(Q)), Q], F, np.tile([1., 0, 0], (len(Q), 1)), C=col, M=M, R=R); p, d = split_level(p, f(Q)); s = d[p['F']].sum(1) < 0; p = take(p, s)
    for lev in ([-bevel] if bevel else []) + ([-cut_] if cut_ else []): p, d = split_level(p, f(p['V'][:, 1:]) - lev)
    def X(Q): r = np.hypot(Q[:, 0], Q[:, 1]); d = np.minimum(f(Q), 0); t = np.clip(1 + d / bevel, 0, 1) if bevel else 0 * d; x = dish(r) - bevd * t * t; x = x + tilt(Q[:, 0], Q[:, 1], d) if tilt else x; return x
    Q = p['V'][:, 1:]; e = 4e-4; x = X(Q); gy = (X(Q + [e, 0]) - X(Q - [e, 0])) / 2 / e; gz = (X(Q + [0, e]) - X(Q - [0, e])) / 2 / e; p['V'][:, 0] = x; p['N'] = nz(np.c_[np.ones(len(x)), -gy, -gz]); d = f(Q)
    if cut_: m = d < -cut_ + 1e-5; fm = d[p['F']].mean(1) < -cut_; a_, b_ = take(p, fm), take(p, ~fm); a_['C'][:] = cutcol; a_['M'][:] = .9; a_['R'][:] = .25; p = join([a_, b_])
    e = edges(p); E_ = p['V'][e]; m = E_.mean(1); rr = np.hypot(m[:, 1], m[:, 2]); an = np.arctan2(m[:, 2], m[:, 1]) % (2 * np.pi); ok = (rr < r1 - 1e-4) & (rr > r0 + 1e-4) & ((np.abs((an + 1e-4) % a1) > 2e-4) if fold > 1 else True); e = e[ok]; a, b = p['V'][e[:, 0]], p['V'][e[:, 1]]; k = np.arange(len(e)); nn = len(e); q = np.array([depth, 0, 0])
    w = part(np.vstack([a, b, b - q, a - q]), np.vstack([np.c_[k, k + nn, k + 2 * nn], np.c_[k, k + 2 * nn, k + 3 * nn]]), np.vstack([nz(np.cross(b - a, -q))] * 4), C=side if side is not None else col, M=M, R=min(1, R + .1)); c = nz(np.cross(w['V'][w['F'][:, 1]] - w['V'][w['F'][:, 0]], w['V'][w['F'][:, 2]] - w['V'][w['F'][:, 0]]))
    y = w['V'][w['F']].mean(1); out = f(y[:, 1:] + c[:, 1:] * .0015); fl = out < f(y[:, 1:]); w['F'][fl] = w['F'][fl][:, ::-1]; sg = nz(np.cross(w['V'][w['F'][:, 1]] - w['V'][w['F'][:, 0]], w['V'][w['F'][:, 2]] - w['V'][w['F'][:, 0]])); N = np.zeros_like(w['N']); [np.add.at(N, w['F'][:, j], sg) for j in range(3)]; w['N'] = nz(N); w['A'][2 * nn:] = .35; w['A'][:2 * nn] = .8; w = tidy(w, corner=.6)
    p = keep(p, n * .62 / fold, wn=.004, wc=.01); w = keep(w, n * .38 / fold, wn=.002, wc=.003, wa=.002); o = [p, w]; al = join(o); return join([moved(al, R=rotx(a1 * j)) for j in range(fold)]) if fold > 1 else al
def keep(p, n, **k):
    """simplify, but with more triangles than asked for when the part would lose surface"""
    ar = lambda q: np.linalg.norm(np.cross(q['V'][q['F'][:, 1]] - q['V'][q['F'][:, 0]], q['V'][q['F'][:, 2]] - q['V'][q['F'][:, 0]]), axis=1).sum(); a = ar(p)
    while n < len(p['F']):
        q = simplify(p, n, **k)
        if len(q['F']) and ar(q) > .95 * a: return q
        n *= 1.4
    return p
def moved(p, R): r = {k: v.copy() for k, v in p.items() if hasattr(v, 'copy')}; r['V'] = r['V'] @ R.T; r['N'] = r['N'] @ R.T; return r
def barrel(ro, x0, x1, n=64, lip=.006, col=(.05, .05, .055), M=.6, R=.35, well=.03):
    """rim ring: outer lip at x0 (outside), inside to x1"""
    prof = [(x0 - .012, ro + .002), (x0 - .002, ro + .0025), (x0, ro - .001), (x0 - .001, ro - lip), (x0 - .006, ro - lip - .003), (x0 - .03, ro - lip - .012), (x0 - .06, ro - well), (x1, ro - well + .004)]; p = lathe(prof, n, col, M=M, R=R, sharp=40, flip=True); g = p['V'][:, 0] < x0 - .02; p['A'] = np.clip(1 - (x0 - .015 - p['V'][:, 0]) / .16, .25, 1); return p
def bolts(r, n, x, a0=0., s=.011, col=(.3, .3, .31), h=.012, M=.9):
    o = []
    for k in range(n): a = a0 + 2 * np.pi * k / n; p = lathe([(x + h, 0), (x + h, s * .8), (x + h - .002, s), (x, s)], 6, col, M=M, R=.35, sharp=30); p['V'] += [0, r * np.cos(a), r * np.sin(a)]; o.append(p)
    return join(o)
def cap_(x, r, n=24, col=(.02, .02, .02), M=.2, R=.3, h=.004): return lathe([(x + h, 0), (x + h, r * .85), (x + h * .4, r), (x - .012, r)], n, col, M=M, R=R, sharp=50)
def caliper(r, a, x, w=.075, span=.95, h=.055, col=(.5, .01, .01), n=260, R=.3):
    """a = direction (degrees, 0 = forwards, 90 = up) seen from the outside; for the body node, relative to the hub"""
    t = np.radians(a)
    def f(p): q = np.hypot(p[:, 1], p[:, 2]); an = np.arctan2(p[:, 1], p[:, 2]) - t; an = (an + np.pi) % (2 * np.pi) - np.pi; d = np.stack([np.abs(p[:, 0] - x) - w / 2 + .012, np.abs(q - r + h * .35) - h / 2 + .012, np.abs(an) * r - r * span / 2 + .012], 1); return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0) - .012
    V, N, F = mc(f, (x - w / 2 - .02, -r - .05, -r - .05), (x + w / 2 + .02, r + .05, r + .05), .009); return simplify(part(V, F, N, C=col, R=R), n, wn=.004)
