"""BMW M3 (E30), from "[FREE] BMW M3 E30" by Martin Trafas, CC BY 4.0"""
from build import *
ID = 'bmwm3e30'
KZ = 2.562 / 2.5911; KY = 1.370 / 1.351; KX = 1.680 / 1.700; ZF, ZR = 1.3502, -1.2409
def fit(V, i):
    z = V[:, 2]; k = (4.345 - 2.562) / (4.362 - 2.5911); q = np.where(z > ZF, 1.281 + (z - ZF) * k, np.where(z < ZR, -1.281 + (z - ZR) * k, (z - (ZF + ZR) / 2) * KZ)); return np.c_[V[:, 0] * KX, V[:, 1] * KY, q]
CFG = dict(fit=fit, scale=np.array([KX, KY, KZ]), refine=dict(BMW_E30_M3_EMBLEMS=dict(tol=.16, small=.0022, k=3), BMW_E30_M3_LENS=dict(tol=.12, small=.005, k=15)))
def parts():
    body, glass, lens = [], [], []
    for p in load('bmw-m3', CFG):
        m, i = p['m'].replace('BMW_E30_M3_', ''), p['i']
        if i >= 10: continue
        V = p['V']; f = lambda a: a[p['F']].mean(1)
        if m == 'WINDOWS': p['C'][:] = (.06, .075, .07); p['A'][:] = .42; p['R'][:] = .02; glass.append(p); continue
        if m == 'PAINT': p['P'][:] = 1; p['C'][:] = (.4, .01, .01); p['M'][:] = 0; p['R'][:] = .4
        elif m == 'PLASTIC': p['C'][:] = (.013, .013, .0135); p['R'][:] = .5; p['M'][:] = 0
        elif m == 'CHROME': p['C'][:] = (.5, .5, .51); p['R'][:] = .16
        elif m == 'BLACKOUT': p['C'][:] = (.006, .006, .006); p['M'][:] = 0; p['R'][:] = .8
        elif m == 'SIDE_MIRROR': p['C'][:] = (.72, .75, .78); p['R'][:] = .03
        elif m == 'EMBLEMS': p['A'][:] = -1; p['M'][:] = np.where(np.ptp(p['C'], axis=1) > .1, 0, .6) * (p['C'].max(1) > .1); p['R'][:] = .25
        elif m == 'TAILLIGHT_REFLECTOR': p = take(p, f(V[:, 2] > 9) > 0) if False else p; p['C'][:] = (.25, .25, .26); p['M'][:] = .9; p['R'][:] = .25; p = take(p, f(V[:, 2]) > 0)
        elif m == 'HEADLIGHT_REFLECTOR': r = np.minimum.reduce([np.hypot(np.abs(V[:, 0]) - c, V[:, 1] - .612) for c in (.42, .59)]); p['C'][:] = (.62, .63, .64); p['M'][:] = .95; p['R'][:] = .18
        elif m == 'LENS':
            head = (f(V[:, 2]) > 1.7) & (f(V[:, 1]) > .53); q = take(p, head); q['C'][:] = (.07, .07, .07); q['A'][:] = .42; q['R'][:] = .02; lens.append(q); p = take(p, ~head); c = np.sqrt(p['C']); amb = (c[:, 1] > .3 * c[:, 0]) & (c[:, 2] < .3 * c[:, 0]) | (p['V'][:, 2] > 0); wh = c[:, 2] > .5 * c[:, 0]; v = c.max(1); L = np.where(amb, .8, np.where(wh, 1., np.where(p['V'][:, 1] > .62, .4, .6)))
            p['L'] = L; p['C'] = np.where(amb[:, None], [.50, .15, .012], np.where(wh[:, None], [.5, .5, .5], [.34, .012, .01])) * (.35 + .75 * v[:, None]); p['M'][:] = 0; p['R'][:] = .1; p, q = hot(p, np.where(p['V'][:, 2] > 0, 1, v), .5); q['C'] *= .35; q['L'][:] = 0; p = join([p, q])
        body.append(p)
    return [join([strip(p) for p in q]) for q in (body, glass, lens)]
SPEC = dict(wheelbase=2.562, trackF=1.412, trackR=1.424, radiusF=.3033, radiusR=.3033, disc=(.140, .025, -.03))
TYRE = (.3033, .205, .1935)
def split():
    b, g, l = parts(); ty = put(wheels.tyre(*TYRE, 40, 0), SPEC); g = take(g, seen(g['V'], g['F'], 100, .005, -.1)); o, t = split_seen(b, g, ty); print(len(b['F']), 'outside', len(o['F']), 'through', len(t['F']), 'glass', len(g['F'])); pickle.dump((o, t, g, l), open(TMP + ID + '.pkl', 'wb'))
def rim():
    p = [q for q in load('bmw-m3', dict(fit=lambda V, i: V, refine=dict(BMW_E30_M3_RIM=dict(tol=.2, small=.003, k=5, where=lambda c: np.hypot(c[:, 1] - .3107, c[:, 2] + 1.2409) < .034)))) if q['i'] == 20][0]
    p['V'] = (p['V'] - [.7095, .3107, -1.2409]) * [.86, .918, .918]; c = p['C']; r = np.hypot(p['V'][:, 1], p['V'][:, 2]); hub = (r < .031) & (p['V'][:, 0] > .02); p['M'][:] = np.where(hub, 0, .85); p['R'][:] = np.where(hub, .3, .34); p['C'] = np.where(hub[:, None], c, np.clip(c * 1.9, .1, .6)); return rim_only(strip(p))
def main():
    o, t, g, l = pickle.load(open(TMP + ID + '.pkl', 'rb')); t = take(t, t['V'][t['F']].mean(1)[:, 2] < 1.); cab = join([glb.mirror(t), cabin.driver(-.315, (.41, -.17), wheel=(.80, .27), helmet=(.75, .02, .02), stripe=(.8, .8, .8)), tub(.70, .30, -1.70, .85, .86)])
    k = wheels.caliper(.150, 0, -.01, w=.07, col=(.20, .20, .205), R=.45, n=240); fx = at_hubs(SPEC, k, k)
    T = [[(FINE, 3200, .003, 0, .8, .03, .004), (LAMP, 1500, .002, .0002, .8, .004, .004), (PAINTED, 12300, .03, .0002, .8, .02, .004), (REST, 8000, .004, .0002, .7, .01, .004)],
         [(FINE, 180, .002, .002, .5, .02, .03), (LAMP, 260, .002, .002, .5, .01, .02), (PAINTED, 3200, .03, .003, .8, .01, .03), (REST, 1800, .002, .002, .4, .006, .03)]]
    finish(ID, o, join([g, l]), rim(), T, cab, [('E186 QZI', True, (0, .570, -2.206), -4), ('E186 QZI', False, (0, .432, 2.062), 0)], spec=SPEC, tyre=TYRE, fixed=[fx, strip(simplify(fx, 160))])
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC); look_(ID, SPEC, only=['far'])
