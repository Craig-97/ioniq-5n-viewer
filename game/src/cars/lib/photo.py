"""Cameras of photographs from hand-set marks. Marks file: lines 'photo NAME' then 'mark u v'. A mark named *L / *R is one of a mirrored pair (left has x > 0),
*C lies on the centre line. hubFL.. hub centres; gFL.. where the tyre meets the road."""
import numpy as np, json, cv2, os
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
def read(path):
    out, cur = {}, None
    for l in open(path):
        l = l.split('#')[0].split()
        if not l: continue
        if l[0] == 'photo': cur = out.setdefault(l[1], {})
        else: cur[l[0]] = (float(l[1]), float(l[2]))
    return out
def solve(marks, size, wb, known={}, soft={}, guess={}, verbose=1, fprior=None, loss=2.):
    """size {photo: (w, h)}; known {mark base: (x, y, z)} exact, None free; soft {base: ((x,y,z), sigma)}; guess {photo: (azimuth deg from the nose towards the left side, distance, height, focal/width[, weight of that focal length, how far the optical centre may be off (part of the width: cropped pictures)])}"""
    ph = sorted(marks); base = lambda n: n[:-1] if n[-1] in 'LRC' else n; side = lambda n: {'L': 1, 'R': -1, 'C': 0}[n[-1]]; names = sorted({base(n) for p in ph for n in marks[p]}); ctr = {base(n) for p in ph for n in marks[p] if n[-1] == 'C'}; free = [n for n in names if n not in known]
    X0 = []
    for n in free: X0 += list(soft[n][0]) if n in soft else [0. if n in ctr else .7, .6, 0.]
    C0 = []
    for p in ph:
        az, d, h, f = guess[p][:4]; a = np.radians(az); eye = np.array([d * np.sin(a), h, d * np.cos(a)]); from .rt import camera; c = camera(eye, (0, .55, 0), 40, *size[p]); C0 += list(Ro.from_matrix(c['R']).as_rotvec()) + list(c['t']) + [np.log(f), 0, 0]
    nX = len(X0); obs = [(i, n, *marks[p][n]) for i, p in enumerate(ph) for n in marks[p]]
    ix = {n: k for k, n in enumerate(free)}; oi = np.array([o[0] for o in obs]); ok = np.array([ix.get(base(o[1]), -1) for o in obs]); os_ = np.array([side(o[1]) for o in obs], float); ouv = np.array([o[2:] for o in obs], float); K = np.array([known.get(base(o[1]), (0, 0, 0)) for o in obs], float); W = np.array([size[p][0] for p in ph], float); ce = np.array([(size[p][0] / 2, size[p][1] / 2) for p in ph])
    def pts(v): P = v[:nX].reshape(-1, 3); Q = np.where((ok >= 0)[:, None], P[np.maximum(ok, 0)] if len(P) else K, K).copy(); Q[:, 0] = np.abs(Q[:, 0]) * os_; return Q
    def proj(v): C = v[nX:].reshape(-1, 9); q = Ro.from_rotvec(C[:, :3])[oi].apply(pts(v)) + C[oi, 3:6]; return q[:, :2] / np.maximum(q[:, 2:], .1) * (np.exp(C[oi, 6]) * W[oi])[:, None] + ce[oi] + C[oi, 7:] * W[oi, None]
    ss = [(ix[n], np.array(a, float), np.broadcast_to(np.array(s, float), 3)) for n, (a, s) in soft.items() if n in ix]
    off = np.array([guess[p][5] if len(guess[p]) > 5 else 1e-4 for p in ph])
    def res(v):
        r = [((proj(v) - ouv) / (W[oi, None] / 1920)).ravel()]; P = v[:nX].reshape(-1, 3)
        for k, a, s in ss: r.append((P[k] - a) / s)
        r.append((P - [.6, .6, 0]).ravel() * .02)
        r.append((v[nX:].reshape(-1, 9)[:, 6] - np.log([guess[p][3] for p in ph])) * np.array([(guess[p][4] if len(guess[p]) > 4 else .5) for p in ph])); r.append((v[nX:].reshape(-1, 9)[:, 7:] / off[:, None]).ravel()); return np.concatenate(r)
    s = least_squares(res, np.array(X0 + C0), loss='soft_l1', f_scale=loss * 4, max_nfev=80, ftol=1e-5, x_scale='jac'); s = least_squares(res, s.x, loss='soft_l1', f_scale=loss, max_nfev=120, ftol=1e-6, x_scale='jac'); v = s.x; e = proj(v) - ouv; C = v[nX:].reshape(-1, 9); cams = {}
    for i, p in enumerate(ph): cams[p] = dict(R=Ro.from_rotvec(C[i, :3]).as_matrix().tolist(), t=C[i, 3:6].tolist(), f=float(np.exp(C[i, 6]) * W[i]), c=(ce[i] + C[i, 7:] * W[i]).tolist(), w=size[p][0], h=size[p][1])
    P = v[:nX].reshape(-1, 3); X = {n: [float(abs(P[ix[n]][0]) if n not in ctr else 0), *map(float, P[ix[n]][1:])] if n in ix else list(map(float, known[n])) for n in names}
    if verbose:
        for i, p in enumerate(ph):
            m = oi == i; r = np.linalg.norm(e[m], axis=1); R = Ro.from_rotvec(C[i, :3]).as_matrix(); eye = -R.T @ C[i, 3:6]; w = np.argsort(-r)[:5]; nm = [o[1] for o in obs if o[0] == i]; print(p, 'n', m.sum(), 'median', round(np.median(r), 1), 'eye', eye.round(2), 'f/w', round(float(np.exp(C[i, 6])), 2), 'worst', [(nm[k], [int(x) for x in e[m][k].round()]) for k in w])
    return cams, X
def cam(c): return {k: np.array(v) if k in ('R', 't') else v for k, v in c.items()}
def lines(path):
    """traced lines: 'crop PHOTO x0 y0 scale [name]' then u v pairs in that crop -> [(photo, points in photo pixels, name)]"""
    out = []; h = None; num = []
    def end():
        if h: P = np.array(num, float).reshape(-1, 2); out.append((h[1], P / float(h[4]) + [float(h[2]), float(h[3])], h[5] if len(h) > 5 else ''))
    for l in open(path):
        l = l.split('#')[0].split()
        if not l: continue
        if l[0] == 'crop': end(); h = l; num = []
        else: num += l
    end(); return out
def dense(P, step=12.):
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; from scipy.interpolate import PchipInterpolator as I; return I(L, P)(np.linspace(0, L[-1], max(2, int(L[-1] / step)))) if len(P) > 2 else P
