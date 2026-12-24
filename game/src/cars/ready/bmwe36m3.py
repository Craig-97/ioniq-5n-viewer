"""BMW M3 (E36), from Martin Trafas' model, CC BY 4.0; without its stand"""
from build import *
ID = 'bmwe36m3'; SRC = 'e36m3'
SPEC = dict(length=4.433, width=1.710, height=1.335, wheelbase=2.700, trackF=1.422, trackR=1.444, radiusF=.310, radiusR=.310, disc=(.158, .026, -.02)); TYRE = (.310, .225, .2159)
FIT, K = fitter(SPEC, 7.4265, -6.4735, 11.481, -11.54, 8.95, .961, 7.721)
SPEC.update(disc=(.150, .026, -.025)); REDL = (.34, .010, .008); W = (.60, .60, .60)
I = {0: LENS, 1: ('b', W, .1, .1, .2), 2: ('f', None, 0, .2, 0), 3: MIRROR, 4: DROP, 5: DROP, 6: DROP, 7: ('b', REDL, 0, .1, 0), 8: ('b', (.009, .009, .0095), 0, .7, 0), 9: PAINT, 10: ('b', (.32, .32, .325), .59, .2, 0), 11: DROP, 12: DROP, 13: ('b', (.010, .010, .0105), 0, .5, 0), 14: BLK, 15: WIN, 16: DROP}
def tweak(p):
    i, V = p['i'], p['V']; c = V[p['F']].mean(1); x = np.abs(c[:, 0]); y, z = c[:, 1], c[:, 2]
    if i == 0: a = take(p, x > .6455); a = tint(a, (.50, .17, .02), .08, 0, .8); a['P'][:] = 3; q = take(p, x <= .6455); q['P'][:] = 2; return [a, q]
    if i == 2: return [take(p, (x < .045) & ((y > .87) | (z > 1.8)))]
    if i == 7:
        a, q = take(p, y > .7795), take(p, y <= .7795); m = y[y <= .7795] > .7245; b, q = take(q, m), take(q, ~m); q = fine(q, .05); r, q = slab(q, np.abs(q['V'][:, 0]), .3, .47); return [tint(a, (.50, .19, .03), .1, 0, .8), tint(b, REDL, .08, 0, .6), tint(r, W, .1, 0, 1.), tint(q, REDL, .08, 0, .6)]
    if i == 9: m = (y > .94) & (z < -2.09) & (x < .6); q = strip(take(p, m)); T = trimesh.Trimesh(q['V'], q['F']); T.fix_normals(); T.invert(); T = T.subdivide(); h = part(np.asarray(T.vertices), np.asarray(T.faces), glb.smooth(np.asarray(T.vertices), np.asarray(T.faces)), C=(.4, .4, .4), P=1., R=.4); h['U'] = np.tile([i / 1000, 0.], (len(h['V']), 1)); return [take(p, ~m), h | {k: p[k] for k in p if k not in h}]
def parts(): return simple(SRC, dict(fit=FIT, scale=K, refine=dict(LicencePlate=dict(tol=.2, small=.003, k=1, where=lambda c: (np.abs(c[:, 0]) < .045) & ((c[:, 1] > .87) | (c[:, 2] > 1.8))))), I=I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE)
def rim():
    """the source's front left wheel leans in; put upright by the tyre's own axis"""
    S = Src(OBD + SRC + '.glb'); sel = lambda V: (V[:, 0] > 0) & (V[:, 2] > 0); T = S.items[4]['V']; T = T[sel(T)]; c = (T.max(0) + T.min(0)) / 2
    for _ in range(3): _, v = np.linalg.eigh(np.cov((T - T.mean(0)).T)); a = v[:, np.argmax(np.abs(v[0]))] * np.sign(v[0, np.argmax(np.abs(v[0]))])
    u = nz(np.cross([0, 0, 1.], a)[None])[0]; B = np.stack([a, u, np.cross(a, u)]); q = join([strip(p) for p in load(SRC, dict(fit=lambda V, i: V, drop=[i for i in range(17) if i != 12]))]); q = take(q, (q['V'][q['F']][..., [0, 2]] > 0).all((1, 2))); V = (q['V'] - T.mean(0)) @ B.T; r = np.hypot(V[:, 1], V[:, 2]).max(); k = .2154 / r; print('camber', np.degrees(np.arccos(a[0])).round(1), 'rim r', r * .1942, 'x', V[:, 0].min() * .1942, V[:, 0].max() * .1942)
    q['V'] = V * k; q['N'] = q['N'] @ B.T; e = q['V'][np.hypot(q['V'][:, 1], q['V'][:, 2]) > .2, 0].max(); q['V'][:, 0] = .100 + (q['V'][:, 0] - e) * .6; q['N'] = nz(q['N'] / [.6, 1, 1]); tint(q, (.50, .50, .51), .22, .9); q = rim_only(q); R = np.hypot(q['V'][:, 1], q['V'][:, 2]); a, b = hot(q, .131 - R, 0); m = np.hypot(a['V'][:, 1], a['V'][:, 2]) < .03
    global CAP; CAP = a['V'][m, 0].max() if m.any() else .05; print('cap', CAP); return join([tint(a, (.105, .105, .11), .32, .8), b])
def main():
    o, t, g, l = saved(ID); it = np.round(t['U'][t['F'][:, 0], 0] * 1000); t = lean(take(t, it != 8)); cab = join([std(hip=(.355, -.20), x=.36, wheel=(.76, .28), dash_=(.845, .38), half=.66, rear=(.50, -.98), helmet=(.75, .75, .73), stripe=(.05, .10, .45), seats=(.02, .02, .021)), t, tub(.68, .28, -1.75, .76, .78)])
    k = wheels.caliper(.145, 0, -.035, w=.075, span=.95, col=(.15, .15, .155), R=.45, n=220); fx = at_hubs(SPEC, k, k)
    w = rim(); finish(ID, o, join([g, l]), w, table(fine=1500), cab, [('L36 QIZ', True, seat(o, .745, True, 0), 0), ('L36 QIZ', False, seat(o, .40, False), 0)], spec=SPEC, tyre=TYRE, fixed=[fx, strip(simplify(fx, 160))], hub=rings(lambda n: roundel(CAP + .001, .030, n=n)), tess=(lambda c: (c[:, 2] < -2.05) & (np.abs(c[:, 0]) < .40) & (c[:, 1] > .70), .05, .72))
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
