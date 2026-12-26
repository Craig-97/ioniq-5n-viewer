"""The rally school's Fiesta: the Zetec S (fiestazetecs.glb, "2009 Ford Fiesta Zetec S" by Ddiaz Design, CC BY-NC-SA 4.0) with roll cage, white rally wheels, tall roof wing, a co-driver, aerial, tow strap, and carriers for the stickers (rally_print.py).
Paint, stripes and door stickers are laid on in the shader (view/rally.js). Sizes of the wing, cage and wheels are judged from pictures."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import glb
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/'); L = glb.load(A + 'cars/fiestazetecs.glb'); BK = (.010, .010, .011); WH = (.74, .74, .72)
def grid(P, close=False, **k):
    """rows x columns x 3 -> part"""
    P = np.asarray(P, float); n, m = P.shape[:2]; i, j = np.meshgrid(np.arange(n - 1), np.arange(m if close else m - 1), indexing='ij'); a = (i * m + j).ravel(); b = (i * m + (j + 1) % m).ravel(); c = a + m; d = b + m; return glb.part(P.reshape(-1, 3), np.r_[np.c_[a, b, c], np.c_[b, d, c]], **k)
def tube(path, r, n=10, **k):
    p = np.array(path, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; rows = []
    u = np.cross(t[0], [0, 0, 1.] if abs(t[0][2]) < .8 else [1., 0, 0]); 
    for q, d in zip(p, t): u = u - d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u); a = np.arange(n) * 2 * np.pi / n; rows.append(q + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v))
    g = grid(rows, True, **k); f = (g['N'] * (g['V'] - np.repeat(p, n, 0))).sum(1).mean(); return g if f > 0 else flip(g)
def flip(p): q = dict(p); q['F'] = p['F'][:, ::-1]; q['N'] = -p['N']; return q
def bend(P, r=.06, n=5):
    """corners of a tube rounded"""
    P = [np.array(p, float) for p in P]; o = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        d, e = a - b, c - b; k = min(r, np.linalg.norm(d) / 2.1, np.linalg.norm(e) / 2.1); s, t = b + d / np.linalg.norm(d) * k, b + e / np.linalg.norm(e) * k; o += [(1 - u) ** 2 * s + 2 * u * (1 - u) * b + u * u * t for u in np.linspace(0, 1, n)]
    return np.array(o + [P[-1]])
def slab(sec, x0, x1, n, dy, **k):
    """a section (z, y) drawn out across the car; dy(x): how far it hangs"""
    X = np.linspace(x0, x1, n); sec = np.array(sec, float); P = np.stack([np.c_[np.full(len(sec), x), sec[:, 1] + dy(x), sec[:, 0]] for x in X]); g = grid(P, True, **k); c = P.mean(1); f = (g['N'] * (g['V'] - np.repeat(c, len(sec), 0))).sum(1).mean(); g = g if f > 0 else flip(g); m = len(sec); caps = []
    for q, s in ((P[0], x0 - x1), (P[-1], x1 - x0)): e = glb.part(np.r_[q, q.mean(0)[None]], [[i, (i + 1) % m, m] for i in range(m)], **k); caps.append(e if e['N'][:, 0].mean() * s > 0 else flip(e))
    return glb.join([g, *caps])
def take(p, m): q = {k: v for k, v in p.items()}; f = p['F'][m]; u, i = np.unique(f, return_inverse=True); return {**{k: p[k][u] for k in p if k != 'F'}, 'F': i.reshape(-1, 3)}
cen = lambda p: p['V'][p['F']].mean(1)
def cell(x, y, w, h): return x / 2048, y / 1024, w / 2048, h / 1024
def sticker(P, c, up):
    """grid of points (rows from the top down, columns from the reader's left) over a cell of the print"""
    n, m = np.shape(P)[:2]; u, v = np.meshgrid(np.linspace(.004, .996, m), np.linspace(.01, .99, n)); g = grid(P, C=(.5, .5, .5), R=.35, A=1., U=np.c_[c[0] + u.ravel() * c[2], c[1] + v.ravel() * c[3]]); return g if (g['N'] @ np.array(up)).mean() > 0 else flip(g)
def wing(n):
    k = dict(C=BK, R=.22, A=.9); w = .60; hang = lambda x: -.17 * np.clip((abs(x) - .47) / (w - .47), 0, 1) ** 2.2; a = np.linspace(0, 2 * np.pi, n, endpoint=False); sec = np.c_[-1.60 + .135 * np.cos(a), 1.565 + .013 * np.sin(a) + .035 * (np.cos(a) * -.5 + .5) ** 2]
    o = [slab(sec, -w, w, 25 if n > 8 else 9, hang, **k)]; 
    for x in (-.24, .24): o.append(slab(np.c_[[-1.52, -1.66, -1.62, -1.44], [1.565, 1.575, 1.375, 1.405]], x - .008, x + .008, 2, lambda _: 0, **k))
    for s in (1, -1): o.append(slab(np.c_[[-1.48, -1.74, -1.72, -1.50], [1.43, 1.45, 1.30, 1.34]], s * w - .009, s * w + .009, 2, lambda _: 0, **k))
    return o
def cage():
    k = dict(C=(.012, .012, .013), R=.4, A=.55); r = .019; o = []; T = lambda *P: o.append(tube(bend(P), r, 8, **k)); hz = -.62
    T((.60, .35, hz), (.60, .98, hz), (.49, 1.345, hz), (-.49, 1.345, hz), (-.60, .98, hz), (-.60, .35, hz)); T((-.58, .40, hz), (.47, 1.33, hz)); T((-.60, .80, hz), (.60, .80, hz))
    for s in (1, -1): T((s * .66, .40, .72), (s * .655, .86, .70), (s * .515, 1.335, .16), (s * .49, 1.345, hz)); T((s * .49, 1.33, hz), (s * .52, .72, -1.38))
    T((.51, 1.335, .16), (-.51, 1.335, .16)); T((.49, 1.32, hz), (-.52, .72, -1.38)); return o
def crew(b):
    """the driver once more on the other side: helmet, body and arms, without wheel"""
    c = cen(b); i = b['F'][:, 0]; m = (c[:, 0] < -.04) & (c[:, 0] > -.68) & (c[:, 1] > .45) & (c[:, 1] < 1.36) & (c[:, 2] > -.75) & (c[:, 2] < .22) & (b['P'][i] < .5); t = cKDTree(c[c[:, 0] > 0]); d, _ = t.query(c * [-1, 1, 1]); return glb.mirror(take(b, m & (d > .022)))
def wheel(tyre, fine):
    n = 60 if fine else 20; R = lambda P, **k: grid([[(x, r * np.cos(a), r * np.sin(a)) for a in np.arange(n) * 2 * np.pi / n] for x, r in P], True, **k)
    def out(p, inward=False): V = p['V']; f = np.sign((p['N'] * (V - np.r_[-.3, 0, 0])).sum(1).mean()); return p if (f > 0) != inward else flip(p)
    k = dict(C=WH, R=.38, A=.95); o = [tyre, out(R([(.052, .1975), (.070, .199), (.074, .194), (.066, .186), (.040, .180), (.028, .174)], **k)), out(R([(.028, .174), (-.085, .176)], C=(.42, .42, .41), R=.5, A=.5), True), out(R([(.030, .001), (.032, .030), (.026, .040), (.030, .070), (.034, .078)], **k))]
    c = 15 if fine else 12; w = 9 if fine else 3
    for i in range(c):
        a = i * 2 * np.pi / c; e, f = np.array([0, np.cos(a), np.sin(a)]), np.array([0, -np.sin(a), np.cos(a)]); r = np.linspace(.068, .183, w); hw = .0062 + .0085 * (np.abs(np.linspace(-1, 1, w)) ** 3); x = .034 + .010 * np.sin(np.linspace(0, np.pi, w)); P = [[np.array([xx - .024, 0, 0]) + e * rr - f * h, np.array([xx, 0, 0]) + e * rr - f * h, np.array([xx, 0, 0]) + e * rr + f * h, np.array([xx - .024, 0, 0]) + e * rr + f * h] for rr, h, xx in zip(r, hw, x)]; g = grid(P, **k); o.append(g if (g['N'][:, 0]).mean() > 0 else flip(g))
    if fine: 
        for i in range(4): a = i * np.pi / 2 + .4; o.append(out(tube([(.022, .052 * np.cos(a), .052 * np.sin(a)), (.041, .052 * np.cos(a), .052 * np.sin(a))], .009, 6, C=(.2, .2, .2), M=.8, R=.4)))
        o.append(out(R([(.031, .024), (.040, .020), (.041, .001)], C=(.03, .03, .03), R=.4)))
    return glb.join(o)
def tyre_of(w): r = np.hypot(w['V'][:, 1], w['V'][:, 2]); f = w['F']; return take(w, r[f].min(1) > .1965)
def stickers(l, fine):
    g = L['glass0']['V']; o = []; f = g[(g[:, 2] > .2) & (np.abs(g[:, 0]) < .72) & (g[:, 1] > .95)]; Zf = LinearNDInterpolator(f[:, :2], f[:, 2]); X = np.linspace(-.545, .545, 15 if fine else 5); Y = np.linspace(1.352, 1.262, 4 if fine else 2)
    P = np.array([[(x * (1 + (1.352 - y) * .55), y, 0) for x in X] for y in Y]); Z = Zf(P[..., 0], P[..., 1] ); 
    for i in range(Z.shape[0]): k_ = np.isfinite(Z[i]); Z[i] = np.polyval(np.polyfit(np.abs(X[k_]) ** 2, Z[i][k_], 2), X ** 2)
    P[..., 2] = Z + .005; P[..., 1] += .004; o.append(sticker(P, cell(6, 428, 1288, 122), (0, .6, 1)))
    for s in (1, -1):                                                                              # start number in the rear side windows
        e = g[(g[:, 0] * s > .4) & (g[:, 2] < -.45) & (g[:, 2] > -1.4)]; Xw = LinearNDInterpolator(e[:, [2, 1]], e[:, 0]); zc = -.72; P = np.array([[(0, y, zc - s * d) for d in np.linspace(-.075, .075, 3)] for y in np.linspace(1.315, 1.085, 3)]); x = Xw(P[..., 2], P[..., 1]); x = np.where(np.isfinite(x), x, np.nanmean(x)); P[..., 0] = x + s * .006; o.append(sticker(P, cell(720, 566, 140, 182), (s, .2, 0)))
    b = L['body0']; c = b['V']
    for s, y0, y1 in ((1, .345, .462), (-1, .72, .835)):
        m = (np.abs(c[:, 0]) < .24) & (c[:, 1] > y0 + .02) & (c[:, 1] < y1 - .02) & (c[:, 2] * s > 1.5); z = lambda y: np.max(c[m][np.abs(c[m][:, 1] - y) < .035][:, 2] * s) * s; za, zb = z(y1 - .02), z(y0 + .02); o.append(sticker([[(s * d * .262, y, zz + s * .007) for d in (-1, 0, 1)] for y, zz in ((y1, za), (y0, zb))], cell(0, 566, 700, 140), (0, 0, s)))
    return o
def main():
    b = L['body0']; print('co-driver', len(crew(b)['F'])); ex = [tube([(.0, 1.44, .10), (.0, 1.62, .06), (.0, 1.80, .0)], .0028, 5, C=BK, R=.5), tube([(.36, .262, 1.90), (.36, .235, 1.99), (.36, .175, 2.0)], .011, 6, C=(.45, .01, .012), R=.7)]
    N = {'body0': glb.join([b, crew(b), *cage(), *wing(16), *stickers(L, True), *ex]), 'glass0': L['glass0'], 'wheel0_l': wheel(tyre_of(L['wheel0_l']), True), 'body1': glb.join([L['body1'], *wing(6), *stickers(L, False)]), 'glass1': L['glass1'], 'wheel1_l': wheel(tyre_of(L['wheel1_l']), False)}
    print(glb.write(A + 'cars/rally.glb', N))
if __name__ == '__main__': main()
