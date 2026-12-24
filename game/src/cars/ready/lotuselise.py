"""Lotus Elise (series 1), from "LOTUS ÉLISE" by sa3d, CC BY 4.0; without its city, driver and roof, cockpit mirrored to right-hand drive"""
from build import *
ID = 'lotuselise'; SRC = 'elise'
SPEC = dict(length=3.726, width=1.701, height=1.202, wheelbase=2.300, trackF=1.440, trackR=1.453, radiusF=.299, radiusR=.299, disc=(.141, .022, -.02)); TYRE = (.299, .195, .2032)
_F, K = fitter(SPEC, 1.7285, -1.7855, 2.849, -2.854, 2.648, -.014, 1.782)
FIT = lambda V, i=0: _F(V * [-1, 1, -1]); K = K * [-1, 1, -1]   # it stands the wrong way round
REDL = (.36, .010, .008); AMB = (.50, .15, .010); D = DROP; INNER = ('b', (.075, .077, .08), .3, .5, 0); BOWL = ('b', (.50, .51, .52), .59, .12, 0)
I = {0: ('b', (.007, .007, .0075), 0, .8, 0), 1: ('b', REDL, 0, .1, .6), 2: PAINT, 3: INNER, 16: ('b', (.012, .012, .0125), 0, .5, 0), 17: BOWL, 18: WIN, 19: ('b', AMB, 0, .1, .8), 20: PAINT, 21: ('f', None, 0, .2, 0), 22: ('b', (.26, .008, .007), 0, .06, .4), 23: ('b', AMB, 0, .06, .8), 24: ('b', REDL, 0, .06, .6), 25: LENS, 26: D, 27: D, 29: INNER, 35: INNER, 30: BLK, 36: BLK, 31: PAINT, 37: PAINT, 32: MIRROR, 38: MIRROR, 34: BLK, 40: BLK, 41: BLK, 42: WIN, 43: MIRROR, 47: BLK, 48: ('b', (.013, .013, .0135), 0, .7, 0), 59: ('b', (.013, .013, .0135), 0, .7, 0), 50: ('b', (.05, .05, .052), .3, .4, 0), 52: ('b', (.012, .012, .0125), 0, .6, 0)}
I = {i: I.get(i, D) for i in range(62)}
N = {0: 3500, 2: 17000, 3: 1600, 16: 9500, 20: 8000, 17: 2400, 41: 1100, 48: 4200, 59: 1300, 50: 500, 52: 600, 30: 900, 36: 900, 29: 700, 35: 700, 31: 1600, 37: 1600, 34: 150, 40: 150, 42: 420, 18: 36, 19: 120, 22: 200, 23: 200, 24: 200, 1: 160, 32: 60, 38: 60, 43: 60}
def tweak(p):
    i = p['i']; c = p['V'][p['F']].mean(1)
    if i == 16: p = take(p, ~((np.abs(c[:, 0]) < .30) & ((c[:, 1] > .63) & (c[:, 1] < .77) & (c[:, 2] < -1.7) | (c[:, 1] < .25) & (c[:, 2] > 1.78))))
    if i in (47, 48, 50, 52, 59): p = glb.mirror(p) | {k: p[k] for k in p if k not in 'VFNCPMRLAU'}
    if i == 17:
        o = []; q = pre(p, N[i])
        for x, y, r in ((.619, .5915, .022), (.393, .506, .017)):
            m = lambda p: np.where(p['V'][:, 2] > 1, r - np.hypot(np.abs(p['V'][:, 0]) - x, p['V'][:, 1] - y), -1); a, q = hot(q, m(q), 0); o.append(tint(a, (.62, .63, .64), .1, 0, .2))
        return o + [q]
    return [pre(p, N[i], wn=.03 if p['P'].max() > .5 else .01)] if i in N else [p]
def lamp(o, x, y, r, sink, C, M, L, bulb=0, n=28):
    """round lamp that fills its hole: the front of a ball that sits as deep as the paint round it says"""
    c = o['V'][o['F']].mean(1); q = np.hypot(c[:, 0] - x, c[:, 1] - y); m = (o['P'][o['F'][:, 0]] > .5) & (q > r) & (q < r + .025) & (c[:, 2] > 1.4); N = nz(o['N'][o['F'][m]].mean(1).mean(0)[None])[0]; P = c[m]; z = P[:, 2] + ((P[:, :2] - [x, y]) @ N[:2]) / N[2]; H = np.array([x, y, np.median(z)])
    a = np.linspace(0, 1.25, 9); R = r * 1.45; pr = lambda a0, a1, k: [(R * np.cos(t), R * np.sin(t)) for t in np.linspace(a1, a0, k)]; b = [wheels.lathe(pr(bulb, 1.3, 9), n, C, M=M, R=.08, L=L if not bulb else 0, sharp=80, flip=True)] + ([wheels.lathe(pr(0, bulb, 4), n, (.62, .63, .64), R=.08, L=.2, sharp=80, flip=True)] if bulb else []); b = join([strip(z) for z in b]); u = nz(np.cross([0, 1., 0], N)[None])[0]; B = np.stack([N, np.cross(N, u), u], 1); B = B if np.linalg.det(B) > 0 else B * [1, 1, -1]
    return glb.moved(b, H - N * (sink + R * np.cos(np.arcsin(1 / 1.45))), B)
def parts(): return simple(SRC, dict(fit=FIT, scale=K, refine=dict([('CAR.ecusson', dict(tol=.2, small=.003))])), I=I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE, low=.15)
def rim():
    P = wheel_of(SRC, [7, 9], 8, .2025, .6545, refine=dict([('CAR.logo', dict(tol=.25, small=.004))])); a, b = P if P[0]['i'] == 7 else P[::-1]; a = tint(strip(a), (.50, .50, .51), .3, .85); a = rim_only(a); a = take(a, a['V'][a['F']].mean(1)[:, 0] > .09); b = strip(b); a['V'] = a['V'] - [.045, 0, 0]; b['V'] = b['V'] - [.045, 0, 0]; b['M'][:] = 0; b['R'][:] = .25; b['C'] = np.clip(b['C'], .01, .6)
    return join([a, rim_only(b), barrel(.2025, -.09, .06, C=(.42, .42, .43))])
def main():
    o, t, g, l = saved(ID); b, h = pilot(-.282, (.325, -.02), (.70, .40), back=.40, helmet=(.62, .50, .02), stripe=(.02, .02, .02), suit=(.02, .025, .035)); cab = join([b, strip(t)]); k = wheels.caliper(.138, 0, -.01, w=.065, span=.9, col=(.14, .14, .145), R=.45, n=220); fx = at_hubs(SPEC, k, k); s = join([slate([(-.55, .165, -1.55), (.55, .165, -1.55), (.55, .165, 1.62), (-.55, .165, 1.62)]), slate([(-.56, .20, 1.02), (.56, .20, 1.02), (.56, .70, 1.02), (-.56, .70, 1.02)])] + [slate([(x, .17, z - .34), (x, .17, z + .34), (x, .66, z + .34), (x, .66, z - .34)]) for x in (-.56, .56) for z in (-1.15, 1.15)])
    Z = [join([lamp(o, x * a, y, r, d, C, M, L, u, n) for x in (-1, 1) for a, y, r, d, C, M, L, u in ((.619, .597, .054, .011, (.50, .51, .52), .59, 0, .30), (.393, .515, .040, .006, AMB, 0, .8, 0))]) for n in (28, 10)]
    finish(ID, o, join([g, l]), rim(), table(paint=14500, rest=10500, fine=500, far=(3200, 2400)), cab, [('P111 QIZ', True, seat(o, .700, True, 0, sink=-.008), 0), ('P111 QIZ', False, seat(o, .215, False), 0)], spec=SPEC, tyre=TYRE, fixed=[join([fx, s, h[0], Z[0]]), join([strip(simplify(fx, 160)), s, h[1], Z[1]])], cab_n=(3000, 800))
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
