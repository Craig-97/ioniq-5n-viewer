"""Tyres, discs, callipers and rims. x = outwards (left wheel), origin at the hub."""
import numpy as np
from .mesh import *
def lathe(prof, n, C=(.1, .1, .1), M=0., R=.5, sharp=25., a0=0., a1=2 * np.pi, A=1., L=0.):
    """prof [(x, r)], turned about x; corners sharper than `sharp` degrees split. Outside is on the left when walking along the profile with x to the right... normals are checked by caller through `flip`"""
    P = np.asarray(prof, float); d = np.diff(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); full = abs(a1 - a0 - 2 * np.pi) < 1e-6; t = np.linspace(a0, a1, n + 1); Vs, Ns, Fs = [], [], []; o = 0; c, s = np.cos(t), np.sin(t); runs = [[0]]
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
