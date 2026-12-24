"""Peugeot 205 GTI, from "Peugeot 205 Gti" by la_freizz, CC BY 4.0; cleaned: clear lamps, no dirt, silver wheels"""
from build import *
ID = 'peugeot205gti'; SRC = 'p205'
SPEC = dict(length=3.705, width=1.572, height=1.355, wheelbase=2.420, trackF=1.393, trackR=1.332, radiusF=.292, radiusR=.292, disc=(.124, .020, -.02)); TYRE = (.292, .188, .1905)
FIT, K = fitter(SPEC, .6625, -.6755, 1.0, -.999, .890, -.371, .372)
REDL = (.34, .010, .008); W = (.58, .58, .58); STRIPE = (.42, .008, .008); D = DROP; BODY = ('p', None, 0, .4, 0); TRIM = ('b', None, 0, .45, 0); INN = ('b', (.012, .012, .0125), 0, .8, 0); LET = ('f', (.55, .55, .56), .9, .2, 0)
I = {**{i: INN for i in (1, 6, 7, 8, 9, 10)}, **{i: WIN for i in range(26, 34)}, **{i: LET for i in (34, 35, 36, 37, 94, 95, 93, 96, 97)}, **{i: BLK for i in (38, 39, 40, 41, 42, 43, 44, 45, 61, 62, 63, 64, 65, 66, 67, 68, 103, 125, 104, 105, 126, 127, 117, 140, 118, 141, 119, 142)}, 46: CHROME, 69: CHROME, 91: ('b', (.45, .45, .46), .59, .2, 0),
     **{i: BODY for i in (112, 135, 107, 130, 109, 132, 110, 133, 111, 134, 120, 143)}, **{i: TRIM for i in (108, 131, 106, 128, 102, 129, 98, 99, 121, 122)}, **{i: ('b', None, 0, .1, 0) for i in (113, 136, 114, 137, 115, 138, 116, 139)}, 100: BLK, 101: BLK, 123: BLK, 124: BLK}
I = {i: I.get(i, D) for i in range(144)}
N = {94: 1100, 95: 800, 93: 700, 96: 400, 97: 400, 34: 700, 35: 160, 36: 200, 37: 400, 91: 1500, 46: 160, 69: 160, 100: 700, 124: 700, 101: 1300, 123: 1300, 104: 400, 105: 400, 126: 400, 127: 400, 103: 300, 125: 300, 98: 700, 99: 700, 121: 700, 122: 700}
def painted(a): a['P'][:] = 1; a['R'][:] = .4; a['M'][:] = 0; a['C'][:] = .4; return a
def stripe(p, v):
    """the red line of a bumper or side strip between two smooth curves, fitted to its edges in the texture"""
    q, d = split_level(p, v); V = p['V']; f = lambda V: np.stack([V[:, 0] * 0 + 1, V[:, 0], V[:, 0] ** 2, V[:, 2], V[:, 2] ** 2], 1); L = lambda V, y, W: np.linalg.lstsq(f(V) * W[:, None], y * W, rcond=None)[0]
    a, _ = patches(take(q, d[q['F']].sum(1) > 0), take(q, d[q['F']].sum(1) <= 0), .06); aF, a = a['F'], a['V']; k = L(a, a[:, 1], np.ones(len(a))); u = np.round(a / .0001).astype(int); _, w = np.unique(u, axis=0, return_inverse=True); g = w.ravel()[aF]; g = np.sort(np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]), 1); g, n = np.unique(g, axis=0, return_counts=True); r = np.zeros(w.max() + 1, bool); r[g[n == 1].ravel()] = True; e = a[r[w.ravel()]]; e = e[np.abs(e[:, 1] - f(e) @ k) < .03]; o = []
    for s in (1, -1): u = e[(e[:, 1] - f(e) @ k) * s > .003]; w = np.ones(len(u)); [w := 1 / (1 + (np.abs(u[:, 1] - f(u) @ L(u, u[:, 1], w)) / .002) ** 2) for _ in range(12)]; o.append(L(u, u[:, 1], w))
    print('    stripe', p['i'], len(e), 'height', np.percentile(f(a) @ (o[0] - o[1]), [5, 50, 95]).round(4)); z = np.percentile(a[:, 2], [.5, 99.5]); return hot(p, np.min([f(V) @ o[0] - V[:, 1], V[:, 1] - f(V) @ o[1], V[:, 2] - z[0], z[1] - V[:, 2]], 0), 0)
def tweak(p):
    i = p['i']; V, C = p['V'], p['C']
    if i in (100, 124):
        c = V[p['F']].mean(1); n = p['N'][p['F']].mean(1); m = (n[:, 2] < -.8) & (np.abs(c[:, 0]) > .77); return [pre(take(p, ~m), N[i]), tint(take(p, m), (.72, .75, .78), .03, 1)]
    if I[i] is BODY:        # black only inside: wells, floor, inner faces. The painted edges of the source texture are frayed
        f = V[p['F']]; c = f.mean(1); n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; m = (n[:, 1] < -.8) & (c[:, 1] < .30)
        for z in (1.21, -1.21): dy, dz = .292 - c[:, 1], z - c[:, 2]; r = np.hypot(dy, dz); m |= (r < .46) & ((np.abs(c[:, 0]) < .70) | (np.abs(n[:, 1] * dy + n[:, 2] * dz) > .55 * r) & (np.abs(n[:, 0]) < .5)) & (np.abs(c[:, 2] - z) < .42) & (c[:, 1] < .68)
        m |= (n[:, 0] * np.sign(c[:, 0]) < -.3) & (np.abs(c[:, 0]) > .3) & (c[:, 1] < .85); a, b = patches(take(p, ~m), take(p, m), .03); return [pre(painted(a), 9000, wn=.1), pre(tint(b, (.008, .008, .008), .8), 700, err=.006)]
    if i in (98, 99, 121, 122): a, b = hot(p, C[:, 0] - 3 * C[:, 1], .08); a, b = patches(a, b, .012); return [pre(tint(a, STRIPE, .35), 900, err=.001), pre(tint(b, (.012, .012, .0125), .45), 500, err=.0015)]
    if I[i] is TRIM: a, b = stripe(p, C[:, 0] - 3 * C[:, 1] - .08); return [pre(tint(a, STRIPE, .35), 700, err=.0012), pre(tint(b, (.012, .012, .0125), .45), 1300, err=.0015)]
    if i in (113, 136): return [pre(tint(p, (.50, .51, .52), .08, .5), 1500, err=.0004)]
    if i in (115, 138): return [tint(p, W, .1, 0, 1.) if V[:, 0].mean() > 0 else tint(p, REDL, .1)]
    if i in (114, 137): a, b = hot(p, C[:, 1] - .30 * C[:, 0], 0); return [tint(a, (.46, .13, .01), .08, 0, .8), tint(b, REDL, .08, 0, .6)]
    if i in (116, 139):
        a, b = hot(p, C[:, 0] - 3 * C[:, 2], 0); b = fine(b, .03); v = b['V']; e, b = hot(b, 1 - ((np.abs(v[:, 0]) - .515) / .062) ** 2 - ((v[:, 1] - .612) / .052) ** 2, 0); return [tint(a, (.50, .16, .015), .08, 0, .8), tint(e, (.55, .56, .57), .06, 0, .2), tint(b, (.40, .41, .42), .10, .55)]
    return [pre(p, N[i], err=.0012 if i in (93, 94, 95, 96, 97, 34, 35, 36, 37) else .004)] if i in N else [p]
def parts(): return simple(SRC, dict(fit=FIT, scale=K, refine=dict(uv_1=dict(tol=.12, small=.006, k=2))), I=I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE)
def rim():
    p = join([strip(q) for q in wheel_of(SRC, [60], 58, .1900, 1.8525)]); tint(p, (.52, .52, .53), .3, .85); p = rim_only(p); print('rim x', np.percentile(p['V'][:, 0], [0, 25, 50, 75, 100]).round(3)); return join([p, barrel(.190, -.09, .06, C=(.42, .42, .43))])
def main():
    o, t, g, l = saved(ID); cab = join([std(hip=(.40, -.12), x=.33, wheel=(.78, .33), dash_=(.855, .43), half=.60, rear=(.46, -.90), helmet=(.80, .80, .78), stripe=(.02, .12, .40), rearw=.50), lean(t), tub(.60, .27, -1.55, .84, .82)])
    k = wheels.caliper(.120, 0, -.01, w=.06, span=.9, col=(.14, .14, .145), R=.45, n=220); fx = at_hubs(SPEC, k, k)
    finish(ID, o, join([g, l]), rim(), table(fine=4200), cab, [('G205 QIZ', True, seat(o, .355, True, 0), 0), ('G205 QIZ', False, seat(o, .34, False), 0)], spec=SPEC, tyre=TYRE, fixed=[fx, strip(simplify(fx, 160))])
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
