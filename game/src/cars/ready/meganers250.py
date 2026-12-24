"""Renault Megane RS 250 Cup, from "2010 Renault Megane RS 250 Cup" by Ddiaz Design, CC BY-NC-SA 4.0"""
from build import *
ID = 'meganers250'; SRC = 'renault-megane'
SPEC = dict(length=4.299, width=1.848, height=1.435, wheelbase=2.636, trackF=1.590, trackR=1.546, radiusF=.3236, radiusR=.3236, disc=(.170, .028, -.03)); TYRE = (.3236, .228, .2415)
FIT, K = fitter(SPEC, .009734, -.016559, .01827, -.02448, .0188, 0, .01421)
REDL = (.32, .008, .010); W = (.6, .6, .6)
I = {0: PAINT, 1: DROP, 2: ('b', None, 0, .8, 0), 3: ('f', (.5, .5, .5), .9, .2, 0), 4: ('b', None, 0, .45, 0), 5: DROP, 6: ('f', (.52, .52, .53), .95, .16, 0), 7: MIRROR, 8: GLOSS, 9: LENS, 10: WIN, 11: ('b', None, .3, .2, 0), 12: ('b', None, .3, .15, 0), 13: ('b', REDL, 0, .08, 0), 14: LENS} | {i: DROP for i in range(15, 27)}
def tweak(p):
    i, V = p['i'], p['V']; c = V[p['F']].mean(1); x = np.abs(c[:, 0]); y, z = c[:, 1], c[:, 2]
    if i == 4: p = take(p, y < 1.44 if False else ~((x < .06) & (y > 1.395) & (z < -.6))); C = p['C']; b = C.max(1) > .35; p['C'] = np.where(b[:, None], C, np.clip(C * .7, .004, .02)); p['R'][:] = np.where(b, .2, .42); return [p]
    if i == 2: p['C'] = np.clip(p['C'] * .6, .004, .016); return [p]
    if i == 11:
        pr = (z > 1.85) & (y > .6) & (x > .575) & (x < .655); low = (z > 1.85) & (y < .5); br = y > 1.3; rep = (x > .98); r = take(p, ~(pr | low | br | rep)); r['C'] = np.clip(r['C'], .02, .5)
        return [tint(take(p, pr), W, .1, 0, .2), tint(take(p, low), W, .2, 0, .2), tint(take(p, br), REDL, .15, 0, .6), tint(take(p, rep), (.45, .16, .02), .15, 0, .8), r]
    if i == 12:
        a = (z > 0) | (x > .98) | (z > -1.75) & (y < .97); o = take(p, z > 1.5); q = take(p, (z < 0) & (y < .97) & (x < .6)); u = take(p, (z < 0) & (y < .97) & (x > .6)); return [tint(o, (.42, .40, .36), .2, .2, .8), tint(q, (.5, .5, .5), .2, 0, 1.), tint(u, (.42, .22, .06), .2, 0, .8), tint(take(p, x > .98), (.45, .16, .02), .15, 0, .8)]
    if i == 13:
        t = take(p, y > .5); a, b = hot(t, np.abs(t['V'][:, 0]), .63); return [tint(a, REDL, .08, 0, .4), tint(b, REDL, .08, 0, .6), take(p, y < .5)]
def parts(): return simple(SRC, dict(fit=FIT, scale=K, refine=dict(MEGANE_plast=dict(tol=.25, small=.004, k=1))), I=I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE)
def rim():
    p = join([strip(q) for q in wheel_of(SRC, [18], 17, .2420, 100, refine=dict(MEGANE_rin=dict(tol=.2, small=.004, where=lambda c: np.hypot(c[:, 1], c[:, 2]) < .04)))]); r = np.hypot(p['V'][:, 1], p['V'][:, 2]); h = (r < .032) & (p['C'].max(1) > .25); p['C'] = np.where(h[:, None], (.5, .5, .5), (.028, .028, .030)); p['M'][:] = np.where(h, .9, .3); p['R'][:] = .32
    return join([rim_only(p), barrel(.240, -.10, .085, C=(.02, .02, .021), M=.2)])
def main():
    o, t, g, l = saved(ID); it = np.round(t['U'][t['F'][:, 0], 0] * 1000); cab = join([std(hip=(.42, -.16), x=.36, wheel=(.84, .36), dash_=(.97, .48), half=.70, rear=(.52, -.92), helmet=(.75, .52, .02), stripe=(.02, .02, .02), suit=(.05, .05, .055)), lean(take(t, it == 0)), tub(.72, .32, -1.55, 1.05, .97)])
    k = wheels.caliper(.166, 0, -.01, w=.08, span=1.15, col=(.45, .012, .010), R=.3, n=260); fx = at_hubs(SPEC, k, wheels.caliper(.150, 180, -.01, w=.06, span=.8, col=(.45, .012, .010), R=.3, n=200))
    finish(ID, o, join([g, l]), rim(), table(), cab, [('SQ10 QIZ', True, seat(o, .66, True, 0), 0), ('SQ10 QIZ', False, seat(o, .505, False), 0)], spec=SPEC, tyre=TYRE, fixed=[fx, strip(simplify(fx, 200))])
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
