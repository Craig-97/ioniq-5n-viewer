"""Mazda MX-5 (NA), from "Mazda Miata" by Lexyc16, CC BY 4.0; mirrored, as the source is left-hand drive"""
from build import *
ID = 'mx5na'; SRC = 'mx5'
SPEC = dict(length=3.975, width=1.675, height=1.235, wheelbase=2.265, trackF=1.410, trackR=1.430, radiusF=.289, radiusR=.289, disc=(.118, .018, -.02)); TYRE = (.289, .188, .1905)
FIT, K = fitter(SPEC, 172.78, 17.583, 226.157, -40.045, 114.7, 44.83, 44.83 + 1.235 / .01475, xc=160.832)
REDL = (.36, .010, .008); AMB = (.50, .17, .015); CLR = (.55, .56, .56)
I = {0: PAINT, 1: ('b', (.014, .014, .0145), 0, .7, 0), 2: ('b', None, 0, .10, 0), 3: CHROME, 4: WIN, 5: WIN, 6: ('b', (.006, .006, .006), 0, .9, 0), 7: ('b', (.006, .006, .006), 0, .9, 0), 8: PAINT} | {i: DROP for i in range(9, 24)}
def oval(p, x, y, a, b): V = p['V']; return hot(p, 1 - ((np.abs(V[:, 0]) - x) / a) ** 2 - ((V[:, 1] - y) / b) ** 2, 0)
def tweak(p):
    i, V = p['i'], p['V']; c = V[p['F']].mean(1); x = np.abs(c[:, 0]); y, z = c[:, 1], c[:, 2]
    if i == 1: m = (x > .75) & (y > .78); return [glb.mirror(take(p, ~m)), take(p, m)]
    if i == 2:
        tail = (z < -1.6) & (x > .3) & (x < .7) & (y > .58); top = (z < -1.8) & (y > .74); nose = (z > 1.7); q = fine(take(p, tail), .012); a, q = oval(q, .600, .667, .062, .040); b, q = oval(q, .425, .663, .044, .040); q2, q = slab(q, np.abs(q['V'][:, 0]), .30, .515)
        f = take(p, nose); w, f = slab(f, np.abs(f['V'][:, 0]), .54, 1); return [tint(a, AMB, .1, 0, .8), tint(b, CLR, .1, 0, 1.), tint(q2, REDL, .08, 0, .6), tint(q, REDL, .08, 0, .6), tint(take(p, top), REDL, .1, 0, .6), tint(w, CLR, .08, 0, .2), tint(f, (.45, .12, .008), .08, 0, .8), tint(take(p, ~(tail | top | nose)), AMB, .1)]
def parts(): return simple(SRC, dict(fit=FIT, scale=K), I=I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE, low=.15)
def rim():
    p = join([strip(q) for q in wheel_of(SRC, [12], 13, .1905, .0146)]); p['C'][:] = (.20, .20, .205); p['M'][:] = .9; p['R'][:] = .32
    return join([front_pieces(rim_only(p), -.2), barrel(.190, -.09, .06, C=(.14, .14, .145))])
def main():
    o, t, g, l = saved(ID); b, h = pilot(-.39, (.385, -.44), (.727, .09), back=.42); cab = join([b, strip(t)])
    k = wheels.caliper(.115, 0, -.01, w=.06, span=.9, col=(.14, .14, .145), R=.45, n=220); fx = at_hubs(SPEC, k, k); tp = pipes([(-.42, .235, -1.97, .026)]); h = [join([y, slate([(-.50, .27, 1.66), (.50, .27, 1.66), (.50, .56, 1.60), (-.50, .56, 1.60)]), slate([(-.50, .225, -1.6), (.50, .225, -1.6), (.50, .225, 1.6), (-.50, .225, 1.6)]), hoop(.52, .70, 1.17, -.80, -.80, .0215, back=(.82, -1.12), n=n)]) for y, n in zip(h, (14, 6))]
    finish(ID, o, join([g, l]), rim(), table(), cab, [('J109 QIZ', True, seat(o, .625, True, 0), 0), ('J109 QIZ', False, seat(o, .43, False), 0)], spec=SPEC, tyre=TYRE, fixed=[join([fx, tp[0], h[0]]), join([strip(simplify(fx, 160)), tp[1], h[1]])], hub=None)
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
