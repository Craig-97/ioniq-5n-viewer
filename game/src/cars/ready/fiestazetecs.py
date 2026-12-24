"""Ford Fiesta Zetec S (Mk7), from "2009 Ford Fiesta Zetec S" by Ddiaz Design, CC BY-NC-SA 4.0"""
from build import *
ID = 'fiestazetecs'; SRC = 'ford-fiesta'
SPEC = dict(length=3.950, width=1.722, height=1.481, wheelbase=2.489, trackF=1.493, trackR=1.480, radiusF=.291, radiusR=.291, disc=(.139, .022, -.025)); TYRE = (.291, .195, .2065)
FIT, K = fitter(SPEC, .011353, -.013658, .01944, -.02035, .01714, 0, .01445)
REDL = (.32, .008, .010); W = (.6, .6, .6)
I = {0: ('b', None, 0, .8, 0), 1: ('b', None, 0, .08, 0), 2: ('b', (.008, .008, .008), 0, .8, 0), 3: ('b', None, .2, .2, 0), 4: ('b', (.008, .008, .008), 0, .8, 0), 5: ('f', (.52, .52, .53), .95, .16, 0), 6: WIN, 7: BLK, 8: ('b', None, 0, .42, 0), 9: BLK, 10: PAINT, 11: PAINT, 12: PAINT} | {i: DROP for i in range(13, 25)}
def tweak(p):
    i, V = p['i'], p['V']; c = V[p['F']].mean(1); x = np.abs(c[:, 0]); y, z = c[:, 1], c[:, 2]
    if i == 0: p['C'] = np.clip(p['C'] * .6, .004, .014); return [p]
    if i == 1:
        p = take(p, z < -1); C = p['C']; red = C[:, 0] > 2.2 * C[:, 1]; d = np.where(red, C[:, 0] - C[:, 2], 0); a, b = hot(p, C[:, 0] - 2. * C[:, 1], .02)
        a['C'] = np.clip(a['C'] * [.75, .4, .4], .004, .5); hi = a['V'][a['F']].mean(1)[:, 1] > 1.03; t, u = take(a, hi), take(a, ~hi); t['L'][:] = .4; u['L'][:] = .6; b['C'] = b['C'] * .6 + .05; m = np.abs(b['V'][b['F']].mean(1)[:, 0]) > .635; e, f = take(b, m), take(b, ~m); e['L'][:] = .8; f['L'][:] = 1.; return [t, u, e, f]
    if i == 3:
        tail = (z < -1.3) & (y > .84) & (y < 1.25); bulb = (z > 1.5) & (x > .47) & (y > .64) & (y < .79) & (z < 1.77); br = (y > 1.3); rep = (x > .97); low = (z < -1.5) & (y < .8); r = take(p, ~(tail | bulb | br | rep | low)); r['C'] = np.clip(np.repeat(r['C'].mean(1)[:, None], 3, 1), .02, .5)
        return [tint(take(p, bulb), W, .1, 0, .2), tint(take(p, br), REDL, .15, 0, .6), tint(take(p, rep), (.45, .16, .02), .15, 0, .8), tint(take(p, low), (.30, .008, .01), .12), r]
    if i == 6:
        h = z > 1.29; a = tint(take(p, h), (.07, .075, .08), .02); a['P'][:] = 2; return [a, take(p, ~h)]
    if i == 8:
        k = components(V, p['F']); bad = np.zeros(len(p['F']), bool)
        for j in np.unique(k): m = k == j; q = V[p['F'][m]].reshape(-1, 3); bad |= m & (np.ptp(q[:, 0]) > 1.1 and q[:, 1].min() > 1.0 and q[:, 2].max() < -1.3)
        p = take(p, ~bad); V = p['V']; c = V[p['F']].mean(1); x = np.abs(c[:, 0]); y, z = c[:, 1], c[:, 2]
        p = take(p, ~((x < .08) & (y > 1.38) & (z > -1.))); C = p['C']; col = np.ptp(C, axis=1) > .05; b = (C.max(1) > .3) & ~col; p['C'] = np.where(col[:, None], C, np.where(b[:, None], C * .7, np.clip(C * .45, .005, .016))); p['R'][:] = np.where(col | b, .15, .45); c = V[p['F']].mean(1); m = (np.abs(c[:, 0]) < .075) & (c[:, 1] > .6) & (c[:, 1] < .98); a = take(p, m); a['P'][:] = 3; a['A'][:] = -1; return [a, take(p, ~m)]
def parts(): return simple(SRC, dict(fit=FIT, scale=K, refine=dict(FIESTA_plat=dict(tol=.25, small=.003, k=1, where=lambda c: (np.abs(c[:, 0]) < .12) & (c[:, 1] > .6) & (c[:, 1] < 1.0)), FIESTA_luz2=dict(tol=.14, small=.006, k=3))), I=I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE)
def rim():
    p = join([strip(q) for q in wheel_of(SRC, [17], 19, .2070, 100, refine=dict(FIESTA_rin=dict(tol=.2, small=.0035, where=lambda c: np.hypot(c[:, 1], c[:, 2]) < .035)))]); C = p['C']; h = np.ptp(C, axis=1) > .08; hub = np.hypot(p['V'][:, 1], p['V'][:, 2]) < .030; p['C'] = np.where((h | hub)[:, None], C, np.clip(C * .75, .02, .52)); p['M'][:] = np.where(h, 0, .8); p['R'][:] = .34
    return join([rim_only(p), barrel(.205, -.09, .070, C=(.25, .25, .255))])
def main():
    o, t, g, l = saved(ID); it = np.round(t['U'][t['F'][:, 0], 0] * 1000); cab = join([std(hip=(.47, -.14), x=.35, wheel=(.87, .36), dash_=(.99, .48), half=.66, rear=(.54, -.86), helmet=(.03, .09, .40), stripe=(.8, .8, .8)), lean(take(t, it >= 5)), tub(.68, .32, -1.45, 1.05, .98)])
    k = wheels.caliper(.136, 0, -.01, w=.065, span=.95, col=(.15, .15, .155), R=.45, n=220); tp = pipes([(.40, .262, -1.80, .032)]); fx = at_hubs(SPEC, k, k)
    finish(ID, o, join([g, l]), rim(), table(fine=4600), cab, [('SQ09 QIZ', True, seat(o, .775, True, 0), 0), ('SQ09 QIZ', False, seat(o, .40, False), 0)], spec=SPEC, tyre=TYRE, fixed=[join([fx, tp[0]]), join([strip(simplify(fx, 160)), tp[1]])])
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
