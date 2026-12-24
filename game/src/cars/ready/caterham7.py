"""Caterham Seven, from "1980 Caterham Super Seven" by the_86_guy, CC BY 4.0"""
from build import *
ID = 'caterham7'; SRC = 'caterham'
SPEC = dict(length=3.100, width=1.575, height=1.015, wheelbase=2.230, trackF=1.27, trackR=1.32, radiusF=.283, radiusR=.283, disc=(.114, .012, -.02)); TYRE = (.283, .185, .1785)
FIT, K = fitter(SPEC, .747, -.8685, 1.054, -1.209, 1.120, 0, .735)
SPEC.update(trackF=1.288, trackR=1.290); REDL = (.36, .010, .008); AMB = (.50, .15, .010)
I = {0: PAINT, 1: ('b', (.014, .014, .0145), 0, .8, 0), 2: BLK, 3: ('b', (.50, .50, .51), .55, .36, 0), 4: ('b', None, 0, .12, .8), 5: ('b', None, .3, .10, .2), 6: ('b', (.012, .012, .0125), 0, .3, 0), 7: ('b', REDL, 0, .1, .6), 8: ('b', AMB, 0, .1, .8), 9: ('b', REDL, 0, .1, 0), 10: ('b', (.55, .56, .56), 0, .1, 1.), 11: ('b', (.013, .013, .0135), 0, .6, 0), 12: ('b', (.27, .265, .26), .6, .22, 0), 13: ('f', None, 0, .3, 0), 14: ('b', (.006, .006, .0065), 0, .8, 0), 15: WIN, 16: MIRROR, 17: DROP, 18: BLK, 19: DROP, 20: DROP, 21: ('b', (.02, .02, .021), .3, .25, 0), 22: ('f', None, 0, .3, 0), 23: DROP, 24: ('b', (.014, .014, .014), 0, .6, 0), 25: BLK, 26: ('b', (.014, .014, .014), 0, .5, 0), 27: SILVER, 28: DROP, 29: DROP, 30: DROP, 31: DROP, 47: SILVER, 55: SILVER, 48: PAINT, 54: PAINT, 46: DROP, 53: DROP} | {i: DROP for i in [*range(32, 46), 49, 50, 51, 52, *range(56, 66)]}
N = {1: 5200, 2: 8000, 3: 5200, 4: 420, 6: 1500, 11: 5000, 12: 2600, 13: 260, 15: 700, 24: 700, 25: 500, 47: 500, 55: 500, 18: 700, 48: 2400, 54: 2400}
def tweak(p):
    i = p['i']
    if i == 5:
        p = pre(p, 700); V = p['V']; r = np.hypot(np.abs(V[:, 0]) - .3825, V[:, 1] - .658); a, b = hot(p, .030 - r, 0); q, b = hot(b, .056 - np.hypot(np.abs(b['V'][:, 0]) - .3825, b['V'][:, 1] - .658), 0); return [tint(a, (.45, .46, .47), .06, 0, .2), tint(q, (.62, .63, .65), .12, .9), tint(b, (.30, .31, .32), .2, .9)]
    if i == 3: return [pre(p, N[i], wn=.15)]
    if i == 4: p['C'] = np.clip(p['C'] * [.8, .5, .3], .01, .6)
    return [pre(p, N[i])] if i in N else [p]
def parts(): return simple(SRC, dict(fit=FIT, scale=K), I=I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE, low=.05)
def rim():
    p = join([strip(q) for q in wheel_of(SRC, [32], 35, .1785, 1.39, sx=.9)]); tint(p, (.50, .50, .51), .3, .85); b = wheels.bolts(.050, 4, .062, s=.010, h=.012); p = rim_only(p); c = p['V'][p['F']].mean(1); p = take(p, ~((c[:, 0] < .02) & (np.hypot(c[:, 1], c[:, 2]) > .14))); f = wheel_front(p); b['V'][:, 0] += f - .064
    return join([front_pieces(p, -.2), barrel(.178, -.09, .06, C=(.42, .42, .43)), strip(b)])
def wheel_front(p): r = np.hypot(p['V'][:, 1], p['V'][:, 2]); return p['V'][(r > .044) & (r < .056), 0].max()
def main():
    o, t, g, l = saved(ID); b, h = pilot(-.282, (.175, -.70), (.63, -.22), back=.42, helmet=(.85, .85, .83), stripe=(.02, .10, .35), suit=(.30, .015, .012), floor=.15); cab = join([b, strip(t)]); k = wheels.caliper(.112, np.pi, -.01, w=.055, span=.8, col=(.14, .14, .145), R=.45, n=220); fx = at_hubs(SPEC, k, k); s = [join([spring((x * .335, .388, 1.112), (x * .525, .243, 1.112), .021, .0042, 8 if n else 3, n=5 if n else 3, k=9 if n else 5, C=(.42, .012, .010), R=.3) for x in (-1, 1)]) for n in (1, 0)]
    finish(ID, o, g, rim(), table(paint=13500, rest=9800, lamp=1900, fine=600, far=(3000, 2600)), cab, [('SQ58 QIZ', True, seat(o, .43, True, 0), 0), ('SQ58 QIZ', False, (0, .222, 1.534), 0)], spec=SPEC, tyre=TYRE, fixed=[join([fx, s[0], h[0]]), join([strip(simplify(fx, 160)), s[1], h[1]])], cab_n=(3000, 800), glass_n=(700, 160), tess=(lambda c: (c[:, 2] < -1.49) & (np.abs(c[:, 0]) < .47) & (c[:, 1] < .66), .055))
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
