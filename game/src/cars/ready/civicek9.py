"""Honda Civic Type R (EK9), from "Honda Civic Type R -98 (Free Asset)" by tiedtke, CC BY 4.0"""
from build import *
ID = 'civicek9'; SRC = 'honda-civic'
SPEC = dict(length=4.180, width=1.695, height=1.360, wheelbase=2.620, trackF=1.480, trackR=1.480, radiusF=.298, radiusR=.298, disc=(.141, .023, -.025)); TYRE = (.298, .198, .1935)
FIT, K = fitter(SPEC, 1.2406, -1.237, 2.056, -1.878, 1.692, .002, 1.279, xc=-.0067)
REDL = (.36, .010, .008)
I = {0: BLK, 1: ('f', (.45, .45, .46), .9, .22, 0), 2: ('p', None, 0, .4, 0), 3: WIN, 4: ('b', REDL, 0, .1, .4), 5: ('b', (.50, .51, .52), .85, .2, 0)} | {i: DROP for i in range(6, 14)}
def tweak(p):
    i, V = p['i'], p['V']; c = V[p['F']].mean(1)
    if i == 2: q = take(p, p['C'][p['F']].min((1, 2)) > .6); q['C'][:] = .5; return [q]
    if i == 3:
        f, r = c[:, 2] > 1.6, (c[:, 2] < -1.8) & (c[:, 1] < .8); a, b, d = take(p, f), take(p, r), take(p, ~f & ~r); tint(a, (.07, .075, .08), .02); a['P'][:] = 2; b['V'] = b['V'] + b['N'] * .003; tint(b, (.5, .5, .5), .12, 0, 1.); b['P'][:] = 3; return [a, b, d]
    if i == 4:
        p = outward(p, lambda c: np.c_[np.sign(c[:, 0]) * np.where(c[:, 2] > 0, 1, .3), c[:, 0] * 0, np.where(c[:, 2] > 0, 0, -1)]); s = c[:, 2] > 0; side, q = take(p, s), take(p, ~s); a, q = slab(q, q['V'][:, 1], .824, 2); tint(a, (.42, .13, .11), .08, 0, .8); b, q = slab(q, q['V'][:, 1], .800, .824); tint(b, (.12, .006, .005)); d, q = slab(q, q['V'][:, 1], .715, .800); tint(d, REDL, .1, 0, .6); return [tint(side, (.45, .16, .02), .1, 0, .8), a, b, d, q]
    if i == 5:
        r = take(p, c[:, 2] > 0); a, b = hot(r, .032 - np.hypot(np.abs(r['V'][:, 0]) - .505, r['V'][:, 1] - .578), 0); return [tint(a, (.75, .75, .74), .2, 0, .2), b]
def parts(): return simple(SRC, dict(fit=FIT, scale=K), I=I, tweak=tweak)
def inside(o, lo, hi): it = np.round(o['U'][o['F'][:, 0], 0] * 1000); c = o['V'][o['F']].mean(1); return take(o, ~((it == 0) & (c > lo).all(1) & (c < hi).all(1)))
def split(): prepare(ID, parts(), SPEC, TYRE)
def rim():
    p = [q for q in load(SRC, dict(fit=lambda V, i: (V - [.7135, .291, -1.2365]) * [1, .1955 / .208, .1955 / .208])) if q['i'] == 10][0]; p = tint(strip(p), (.68, .68, .64), .3)
    return join([front_pieces(rim_only(p), .022), barrel(.194, -.09, .080, C=(.55, .55, .52), M=0)])
def main():
    o, t, g, l = saved(ID); o = inside(o, (-.50, .45, -1.25), (.50, 1.24, .72)); o = inside(o, (-.72, .80, .87), (-.50, .90, .96)); o = inside(o, (.50, .80, .87), (.72, .90, .96)); it = np.round(t['U'][t['F'][:, 0], 0] * 1000); c = t['V'][t['F']].mean(1); t = lean(take(t, it != 0)); cab = join([std(hip=(.40, -.16), x=.36, wheel=(.77, .34), dash_=(.88, .46), half=.64, rear=(.46, -.92), helmet=(.85, .85, .83), stripe=(.6, .02, .02), seats=(.13, .008, .008)), t, tub(.68, .28, -1.65, .95, .85)])
    k = wheels.caliper(.140, 0, -.01, w=.07, span=.9, col=(.14, .14, .145), R=.45, n=220); fx = at_hubs(SPEC, k, k)
    finish(ID, o, join([g, l]), rim(), table(), cab, [('S198 QIZ', True, seat(o, .765, True, 4), 4), ('S198 QIZ', False, seat(o, .408, False), 0)], spec=SPEC, tyre=TYRE, fixed=[fx, strip(simplify(fx, 160))])
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
