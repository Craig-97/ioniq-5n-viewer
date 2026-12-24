"""Mini Cooper S (Mk I), from "Mini Cooper S" by kowalski_30, CC BY 4.0; right-hand drive as in the source"""
from build import *
ID = 'minicooper'; SRC = 'mini'
SPEC = dict(length=3.055, width=1.410, height=1.346, wheelbase=2.032, trackF=1.230, trackR=1.200, radiusF=.254, radiusR=.254, disc=(.095, .012, -.02)); TYRE = (.254, .150, .136)
FIT, K = fitter(SPEC, 2.813, -2.6615, 4.105, -4.030, 4.030, -2.067, 1.552)
D = DROP; STEEL = ('b', (.30, .30, .305), .5, .4, 0); DARK = ('b', (.012, .012, .0125), 0, .8, 0); ROOF = ('b', (.66, .66, .63), 0, .35, 0)
I = {i: D for i in range(62)} | {i: WIN for i in range(4)} | {i: CHROME for i in (4, 5, 6, 8, 9, 18, 19, 20, 22, 33, 35, 37, 39, 42, 52)} | {7: ('b', None, 0, .08, .2), 10: ('b', (.50, .16, .015), 0, .1, .8), 11: ('b', (.36, .010, .008), 0, .1, .6), 12: PAINT, 13: PAINT, 14: ROOF, 15: DARK, 16: DARK, 17: DARK, 21: PAINT, 34: BLK, 36: MIRROR, 41: ('b', (.50, .16, .015), 0, .1, .8)}
FAR = {4, 5, 6, 8, 20, 9, 33, 37, 39, 42, 52}; SEEN = {}     # chrome that is made anew for the far level: thin tubes do not survive thinning
def tweak(p):
    i, V = p['i'], p['V']
    if i in (0, 1, 2, 3, 4, 5, 8): SEEN[i] = strip(p)
    if I[i] is CHROME and i not in FAR: p['M'][:] = .97
    if i == 7: c = p['C'].mean(1, keepdims=True); p['C'][:] = np.clip(.10 + 1.5 * c, .10, .75) * [.97, 1, 1.02]; return [p]
    if i == 11: a, b = hot(p, V[:, 1], np.percentile(V[:, 1], 50)); a['L'][:] = .4; return [a, b]
def parts(): return simple(SRC, dict(fit=FIT, scale=K), I=I, tweak=tweak)
def far_chrome():
    """bumpers, grille, window frames and lamp rings from a few straight tubes along the source's own lines"""
    o = []; T = lambda P, r, n=4: o.append(bar(P, r, 0, n, C=(.55, .55, .56), M=1., R=.16, k=0))
    for i, s in ((4, 1), (5, -1)):
        V = SEEN[i]['V']; m = V[np.abs(V[:, 0]) < .1]; y0, r = (m[:, 1].max() + m[:, 1].min()) / 2, np.ptp(m[:, 1]) / 2; P = []; print('    bumper', y0.round(3), r.round(3), 'overriders', np.percentile(np.abs(V[V[:, 1] < y0 - r - .01][:, 0]), [0, 50, 100]).round(3))
        ov = np.percentile(np.abs(V[V[:, 1] < y0 - r - .01][:, 0]), [0, 100]).mean(); q = V[np.abs(V[:, 1] - y0) < r + .004]
        for x in (0, .2, .32, .50, .59, .645): k = q[np.abs(np.abs(q[:, 0]) - x) < .035]; P.append((x, y0, s * np.percentile(s * k[:, 2], 90) - s * r * .8))
        T([(-a, b, c) for a, b, c in P[:0:-1]] + P, r, 5); zf = s * (s * V[:, 2]).max()
        for k in (-1, 1): T([(k * ov, V[:, 1].min(), zf - s * .035), (k * ov, V[:, 1].min() + .02, zf - s * .018), (k * ov, V[:, 1].max() - .02, zf - s * .018), (k * ov, V[:, 1].max(), zf - s * .035)], .019, 5); T([(k * ov, V[:, 1].max() - .02, P[2][2]), (k * .59, V[:, 1].max() - .02, P[4][2]), (k * .645, V[:, 1].max() - .02, P[5][2]), (k * .645, y0, P[5][2])], .005, 3)
    V = SEEN[8]['V']; y1 = V[:, 1].max(); w = lambda y: np.abs(V[np.abs(V[:, 1] - y) < .012][:, 0]).max(); zz = lambda x, y: (lambda q: q[:, 2].max())(V[np.argsort((np.abs(V[:, 0]) - x) ** 2 + (V[:, 1] - y) ** 2)[:30]])
    A = [(w(y), y) for y in (.40, .44, .48, .52, .555)] + [(w(.585) , .585), (.26, .612), (.12, y1 - .010), (0, y1 - .008)]; A = [(x, y, zz(x, y) - .010) for x, y in A]; T(A + [(-x, y, z) for x, y, z in A[-2::-1]], .011, 5)
    for y in np.linspace(.385, .585, 7): x = np.interp(y, [a[1] for a in A], [a[0] for a in A]); T([(k * x, y, zz(abs(k) * x, y) - .006) for k in (-1, -.5, 0, .5, 1)], .0058, 4)
    for i in range(4):
        p = SEEN[i]; c = components(p['V'], p['F']); v = p['V'][p['F']]
        for s in (0,) if i in (0, 2) else (-1, 1):
            q = v[(np.sign(v[..., 0].mean(1)) == s) | (s == 0)].reshape(-1, 3)
            for h in ((q,) if i != 1 else (q,)): m = (h.max(0) + h.min(0)) / 2; a = h - m; ax = (2, 1) if s else (0, 1); e = np.ptp(h, 0); t = np.arctan2(a[:, ax[1]] / e[ax[1]], a[:, ax[0]] / e[ax[0]]); r = np.hypot(a[:, ax[1]] / e[ax[1]], a[:, ax[0]] / e[ax[0]]); K = 20; Q = [h[np.flatnonzero(np.abs((t - b + np.pi) % (2 * np.pi) - np.pi) < np.pi / K)[lambda_max(r, t, b, K)]] for b in np.linspace(-np.pi, np.pi, K, endpoint=False)]; T(Q + [Q[0]], .0065, 3)
    for k in (-1, 1): p = wheels.lathe([(.026, .092), (.038, .100), (.030, .107), (-.02, .108)], 18, (.55, .55, .56), M=1., R=.16); B = np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]]); p['V'] = p['V'] @ B.T + [k * .480, .6345, 1.390]; p['N'] = p['N'] @ B.T; o.append(p)
    return join([strip(q) for q in o])
def lambda_max(r, t, b, K): return int(np.argmax(r[np.abs((t - b + np.pi) % (2 * np.pi) - np.pi) < np.pi / K]))
def split(): prepare(ID, parts(), SPEC, TYRE, low=.2); pickle.dump(far_chrome(), open(TMP + ID + '_far.pkl', 'wb'))
def rim():
    o = []
    for p in wheel_of(SRC, [45, 43], 44, .136, .36): q = strip(p); tint(q, (.55, .55, .56), .14, 1.) if p['i'] == 43 else tint(q, (.42, .42, .425), .4, .35); o.append(q)
    p = rim_only(join(o)); print('rim x', np.percentile(p['V'][:, 0], [0, 25, 50, 75, 100]).round(3)); return p
def main():
    o, t, g, l = saved(ID); cab = join([std(hip=(.36, -.06), x=.29, wheel=(.80, .37), dash_=(.80, .33), half=.50, rear=(.42, -.68), helmet=(.85, .84, .80), stripe=(.02, .16, .08), rearw=.44), lean(t), tub(.54, .24, -1.10, .74, .80)])
    k = wheels.caliper(.092, 0, -.01, w=.05, span=.9, col=(.14, .14, .145), R=.45, n=220); fx = at_hubs(SPEC, k, k); T = table(lamp=2600, paint=14500, rest=2600)
    T[0][3] = (METAL, 9000, .01, .0002, .7, .01, .006); T[1][3:4] = [(lambda p: p['M'] > .985, 0, 0, 0, 0, 0, 0), (METAL, 560, .008, .0005, .4, .01, .03)]; T[1][5] = (REST, 700, .002, .0006, .4, .006, .05); fc = pickle.load(open(TMP + ID + '_far.pkl', 'rb')); print('far chrome', len(fc['F']))
    finish(ID, o, join([g, l]), rim(), T, cab, [('QIZ 65C', True, seat(o, .655, True, 0), 0), ('QIZ 65C', False, seat(o, .31, False), 0)], spec=SPEC, tyre=TYRE, rim_far=join([wheels.lathe([(.082, .137), (.084, .131), (.052, .120), (.036, .106), (.050, .082), (.052, .060), (.038, .040), (.040, .022)], 22, (.42, .42, .425), M=.35, R=.4, flip=True), wheels.lathe([(.040, .022), (.058, .019), (.060, 0)], 6, (.55, .55, .56), M=1., R=.16, flip=True)]), fixed=[fx, join([strip(simplify(fx, 160)), fc])])
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
