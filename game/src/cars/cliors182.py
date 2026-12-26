"""Renault Clio Renaultsport 182 Cup, 2005. python cliors182.py [quick | zoom]"""
import sys
from lib.kit import *; from lib import wheels as W; from lib.form import *; from lib import cabin as CB
from lib.cut import dist
K = Kit('cliors182', ('fogin', 'recess', 'rstrip', 'tail_cell', 'badge')); WB = K.wb; SP = K.SP
BOT = np.array(((-1.95, .262), (-1.5, .258), (-.9, .222), (.9, .186), (1.4, .174), (2.1, .168)))
def shape(c, p):
    """one convex shell: the sides turn into the cabin sides, the tail into the rear window; only bonnet and windscreen meet in a hollow"""
    fl = flare(c, WB / 2, -WB / 2, .292, .335); h = hips(c, WB / 2, -WB / 2, y0=(.70, .64), y1=(.72, .72), reach=((.50, .95), (.52, .95)))
    s, t, f, r = basic(c, p, lambda z, y: fl(z, y) + h(z, y)); a, b, w = cabin(c, p, True); y, z = p[:, 1], p[:, 2]
    top = np.where(z < .25, b, smin(t, b, .03)); q = smax(smax(smax(s, a, .045), top, .06), smax(f, smax(r, w, .04), .001), .05); return smax(q, np.interp(z, BOT[:, 0], BOT[:, 1]) - y, .015)
LINES = [('side', (-.95, -.55, 0, .50, .92), (.330, .318, .305, .296, .292), .008, .009, 1, .08, (.2, .2)),      # foot of the doors, waist under the windows, the two folds of the bonnet, edge of the rear bumper
    ('side', (-1.60, -1.2, -.6, 0, .55, 1.0), (.800, .812, .806, .786, .768, .760), .003, .008, -1, .10, (.3, .35)),
    ('top', (.92, 1.15, 1.40, 1.62, 1.80), (.47, .44, .39, .33, .27), .005, .006, 1, .08, (.22, .14))]
sk0 = K.form(shape); sk = K.form(lambda c, p: shape(c, p) - press(p, LINES)); f = sk.f
GREY = (.120, .123, .130)
def wheel(lod):
    """16 inch, eight flat spokes, round middle with a ring of small bolts"""
    R, rim = SP['radiusF'], .2032; n = (84, 36)[lod]
    sp = [[(.06, -.036), (.080, -.0315), (.095, -.0275), (.12, -.0265), (.2115, -.0285), (.2115, .0285), (.12, .0265), (.095, .0275), (.080, .0315), (.06, .036)]]
    fa = W.face(W.sector(sp, 8, .10), lambda r: .072 - .006 * np.clip((r - .09) / .12, 0, 1) ** 2 - .004 * np.exp(-(r / .06) ** 2), .003, .2115, .074, h=(.0045, .012)[lod], bevel=(.004, .004)[lod], bevd=.004, depth=(.040, .03)[lod], fold=8, col=GREY, n=(4200, 700)[lod], M=.6, R=.34)
    p = [W.tyre(R, .195, rim, n, 1 - lod), fa, W.barrel(.213, .092, -.085, (64, 28)[lod], col=(.05, .052, .055))]
    if lod == 0:
        a = np.linspace(0, 2 * np.pi, 49); p.append(tube(np.c_[np.full(49, .0705), np.cos(a) * .0755, np.sin(a) * .0755], .0016, 4, **mat('void'))); p += [W.disc(.140, .024, .0, 44), W.bolts(.0755, 8, .0665, .05)]
        d = np.array([[0, .0205], [.0125, .006], [.0125, -.007], [0, -.0205], [-.0125, -.007], [-.0125, .006]]); L = lambda k: np.c_[np.full(6, .072), d[:, 1] * k, d[:, 0] * k]; V = np.vstack([L(1.), L(.45)]); V[6:, 0] += -.001; i = np.arange(6); j = (i + 1) % 6; p.append(orient(part(V, np.vstack([np.c_[i, j, i + 6], np.c_[j, j + 6, i + 6]]), np.tile([1., 0, 0], (12, 1)), **mat('chrome'))))
    else: p += [W.disc(.140, .024, .0, 14)]
    return join(p)
def relief(c, sh, h, w, fineness=.0045):
    """raise (h > 0) or lower the skin inside an outline, with a soft edge w metres wide that lies inside it"""
    p = fine(c.skin, sh, fineness, 3.6); b = lambda V, N: h * sm(np.clip(-sh.d(V, N) / w, 0, 1)); V, N = p['V'], p['N']; near = sh.d(V, N) < .02; a = b(V, N); m = np.where(near)[0]
    if len(m):
        n = N[m]; t = nz(np.cross(n, [0., .37, 1.])); u = np.cross(n, t); e = 1.5e-3; g = [(b(V[m] + s * e, n) - b(V[m] - s * e, n)) / (2 * e) for s in (t, u)]; p['N'] = N.copy(); p['N'][m] = nz(n - t * g[0][:, None] - u * g[1][:, None])
    p['V'] = V + N * a[:, None]; c.skin = p
def diamond(c, P, n, h):
    """the maker's rhombus: a folded chrome band around an opening"""
    o = np.array([[0, 1.], [.62, .34], [.62, -.34], [0, -1.], [-.62, -.34], [-.62, .34]]) * h / 2; q = np.array([[-.08, .50], [.24, .14], [.24, -.30], [.08, -.50], [-.24, -.14], [-.24, .30]]) * h / 2; k = np.arange(6); j = (k + 1) % 6; r = []
    for A, B, za, zb in ((o * 1.02, o, 0, .010), (o, q, .010, .013), (q, q, .013, .004)):
        for i in range(6): V = np.array([[*A[i], za], [*A[j[i]], za], [*B[j[i]], zb], [*B[i], zb]]); V += np.array([0, 0, 0]); g = np.cross(V[1] - V[0], V[2] - V[1]) + np.cross(V[2] - V[0], V[3] - V[0]); g = nz(g[None])[0]; g = -g if g[2] < -1e-9 or (abs(g[2]) < 1e-9 and g[:2] @ (V[:, :2].mean(0)) * (1 if za == 0 else -1) < 0) else g; r.append(orient(part(V, [(0, 1, 2), (0, 2, 3)], np.tile(g, (4, 1)), **mat('chrome'))))
    r.append(orient(part(np.c_[q, np.full(6, .004)], [(0, i, i + 1) for i in range(1, 5)], np.tile([0, 0, 1.], (6, 1)), **m_(.02, .3)))); c.add(place(join(r), P, n), None, True)
def spoiler(c):
    """roof spoiler: carries the roof line on beyond the rear window"""
    k = sk; tip = lambda x: -1.482 + .42 * x * x; T = lambda x, z: 1.357 - (k('rcr', -1.2)) * x * x * .80 - k('rdr', -1.2) * x ** 4 * 1.6 + .004 + (z + 1.2) * .030; side_ = lambda y, z: k('G', -1.2) - k('tum', -1.2) * (y - .9) - .25 * (y - .9) ** 2 - .008
    def g(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; t = T(x, z); u = t - .058 + .012 * sm((x - .30) / .25) - .30 * soft(z - tip(x) - .03, .02); d = smax(y - t, u - y, .012); d = smax(d, tip(x) - z + .30 * (t - y), .010); d = smax(d, x - side_(y, z), .02); return smax(d, z + 1.20, .003)
    c.solid(g, (-.62, 1.12, -1.52), (.62, 1.42, -1.17), .0065, 'paint', 1500, True, wn=.02)
    q = c.solid(lambda p: smax(smax(np.abs(p[:, 1] - 1.324) - .0145, np.abs(p[:, 0]) - .150, .010), np.abs(p[:, 2] + 1.482 - .42 * p[:, 0] ** 2 - .30 * (1.352 - p[:, 1])) - .004, .003), (-.18, 1.29, -1.50), (.18, 1.36, -1.45), .004, 'brake', 160, True)
def make():
    S = K.S; front = lambda p: p[:, 2] > .8; cab_ = lambda p: (p[:, 1] > .80) & (p[:, 0] > .3); rear = lambda p: p[:, 2] < -1.15; back = lambda p: p[:, 2] < -1.15; sd = lambda p: p[:, 0] > .5; hz = WB / 2
    c = Car(f, (0, .10, -2.0), (.92, 1.5, 2.1), .010)
    relief(c, S('sideb', zone=sd), .015, .016); relief(c, S('rledge', zone=rear), .010, .022); relief(c, S('recess', zone=rear), -.014, .014); relief(c, S('fogr', zone=front), -.013, .020, .010); relief(c, S('slotw', zone=front), -.009, .013, .008)
    for z in (hz, -hz): n_ = len(c.half); arch(c, .305, z, .330, m='paint'); [q['V'].__setitem__((slice(None), 1), np.maximum(q['V'][:, 1], np.interp(q['V'][:, 2], BOT[:, 0], BOT[:, 1]) + .004)) for q in c.half[n_:]]
    for n in ('bonnetf', 'bonnetl', 'bonnets', 'bumperf'): c.gap(S(n, False, front))
    c.gap(S('wingt', False, front), .0014)
    for n in ('doorf', 'doorr', 'flap', 'hatchb'): c.skin = fine(c.skin, S(n, False, lambda p: (p[:, 0] > .5) | (p[:, 2] < -1.15)), .007, 1.5)
    for n in ('doorf', 'doorr'): c.gap(S(n, False, sd), .0022)
    for n in ('sill1', 'sill2'): c.gap(S(n, False, sd), .0012)
    c.gap(S('stripj', False, sd), .0022); c.gap(S('flap', False, sd), .0018); c.gap(S('bumperr', False, rear), .0015); c.gap(S('hatchs', False, back), .0024); c.gap(S('hatchb', False, back), .0030)
    c.gap(S('cowl', False), .0014)
    # glass
    c.sink(S('dlo', zone=cab_), .003, m_(.009, .3), 'black', again=True); i = c.out(S('pane_f', zone=cab_)); c.glaze(i, .22, .003)
    c.sink(S('qw', zone=cab_), .002, 'gloss', 'black', again=True); i = c.out(S('pane_r', zone=cab_)); c.glaze(i, .45, .002)
    c.mat(S('cowlb', zone=lambda p: p[:, 1] > .80), 'black')
    i = c.out(S('screen', zone=lambda p: (p[:, 1] > .80) & (p[:, 2] > -.1))); c.half.append(flange(i, lambda V: np.tile([0, -.006, -.004], (len(V), 1)), keep=lambda V: V[:, 0] > .004, **mat('black'))); c.glaze(i, .16, .003)
    i = c.out(S('hatchgl', zone=back)); c.half.append(flange(i, lambda V: np.tile([0, -.002, .008], (len(V), 1)), keep=lambda V: V[:, 0] > .004, **mat('black'))); c.glaze(i, .55, .002)
    # front
    i = c.sink(S('gtop', zone=front), .040, 'void', 'black'); c.grid(i, .010, lambda V: np.minimum(np.abs((V[:, 0] + .012) % .0335 - .01675) - .0030, np.abs((V[:, 1] + 10.004) % .040 - .020) - .0034), m_(.020, .45), .008, .014)
    c.sink(S('slot', zone=front), .020, 'void', 'paint')
    i = c.sink(S('gmid', zone=front), .040, 'void', 'paint'); c.grid(i, .012, lambda V: np.minimum(np.abs((V[:, 0] + .0) % .028 - .014) - .0026, np.abs((V[:, 1] + 10) % .021 - .0105) - .0034), m_(.013, .5), .008, .010)
    c.sink(S('fogin', zone=front), .010, 'black', 'black', again=True); c.lamp(S('fogl', zone=front), .010, [], bowl=m_(.45, .15, .9), wall='gloss', lens=.18)
    grey = m_((.085, .085, .083), .30, .5); mir = m_(.55, .12, .9)
    c.lamp(S('lamp', zone=front), .014, [(S('lamp_ind'), m_(.50, .25, .9, .8), 0), (S('lamp_amb'), m_((.42, .10, .04), .3, .2, .8), 0), (S('lamp_pod'), m_(.05, .2, .8), 0), (S('lamp_hi'), mir, 0), (S('lamp_hd'), m_(.05, .2, .8), 0), (S('lamp_ring'), m_(.45, .12, 1.), 0), (S('lamp_ball'), m_(.10, .04, .8, .2), 0)], bowl=grey)
    c.sink(S('sind', zone=sd), .0015, m_(.55, .25, .1, .8), 'black')
    # tail
    c.lamp(S('tail', zone=rear), .010, [(S('tail_brk'), m_((.32, .006, .005), .25, 0, .6), 0), (S('tail_low'), m_((.16, .003, .003), .12), 0), (S('tail_rev'), m_(.30, .2, .5, 1.), 0), (S('tail_cell'), m_(.75, .2, .2), 0)], bowl=m_((.24, .004, .004), .2, 0, .4), lens=.10)
    c.sink(S('rstrip', zone=rear), .004, 'black', 'black'); c.mat(S('badge', zone=sd), 'satin')
    c.mat(lambda V: V[:, 1] - np.interp(V[:, 2], [-1.6, -1., 1.0, 1.5], [.264, .232, .193, .180]), 'black')
    c.sink(lambda V: np.where(V[:, 2] < -1.6, np.hypot(V[:, 0] - .174, V[:, 1] - .292) - .058, .5), .05, 'void', 'paint')
    # fittings
    wing_mirror(c, (.868, .945, .640), (.090, .062, .066), (.755, .895, .70), low=-.6, ind=False)
    handle(c, (-.205, .748), .155, h=.030, tilt=0.)
    wiper(c, [(.965, .34), (.945, .04), (.940, -.10)], (1.055, .44)); wiper(c, [(.945, -.12), (.965, -.40), (.985, -.52)], (1.075, .00)); rod(c, [(.02, .932), (-.20, .930), (-.41, .922)], .0075, 'black', 'rear', .014); P = c.on((.02, .932), 'rear')[0]; c.solid(lambda p, P=P: ell(p, P, (.034, .026, .022)), P - .05, P + .05, .005, 'black', 90, True)
    P, n = c.on((0, .395), 'front', .018); c.number('TR05 ACK', False, P, np.array([0, .04, .999])); P, n = c.on((0, .702), 'rear', .004); c.number('TR05 ACK', True, P, n, w=.50)
    P, n = c.on((0, .575), 'front', .004); diamond(c, P, nz(np.array([0, .30, .95])), .125); P, n = c.on((0, .861), 'rear', .004); diamond(c, P, n, .088)
    P, n = c.on((-.437, .712), 'rear', .0025); c.letters = []; L = c.letters.append; L(c.add(place(squeeze(text('Clio', .030, m_(.40, .4, .6)), .095), P, n), None, True))
    P, n = c.on((.437, .722), 'rear', .0025); L(c.add(place(squeeze(text('RENAULT', .020, m_(.40, .4, .6)), .115), P, n), None, True)); P, n = c.on((.418, .693), 'rear', .0025); L(c.add(place(squeeze(text('sport', .024, m_(.40, .4, .6)), .075), P, n), None, True))
    for x in (.245, -.245): P, n = c.on((1.206, x), 'top', .004); c.solid(lambda p, P=P: ell(p, P, (.010, .006, .014)), P - .02, P + .02, .003, 'black', 40, True)
    c.solid(lambda p: ell(p, (.597, .534, 1.880), (.022, .015, .030)), (.56, .51, 1.84), (.63, .56, 1.92), .004, 'black', 90)
    spoiler(c)
    b = np.array([0, 1.383, -1.125]); c.solid(lambda p: ell(p, b, (.018, .016, .034)), b - .05, b + .05, .005, 'black', 100, True); c.add(tube([b + [0, .008, .0], b + [0, .066, -.046]], .0035, 5, **mat('black')), None, True)
    pipe(c, (.174, .292, -1.835), .041, one=False); return c
def CAB(q=1.): return CB.make(hip=(.40, -.12), x=.34, wheel=(.80, .38), dash_=(.90, .60), half=.62, rear=(.46, -.80), rearw=.48, q=q, top=.77, trim=(.03, .03, .032), seats=(.016, .016, .018))
if __name__ == '__main__':
    c = make(); w = (.022, .19, .58)
    if 'zoom' in sys.argv: K.show(c, CAB(), wheel, ['b3', 'a3', 'a2'], 1., {0: (300, 560, 1300, 1160), 1: (200, 260, 1200, 1060), 2: (1100, 540, 1900, 1040)}, w)
    elif 'quick' in sys.argv: K.show(c, CAB(), wheel, ['a1', 'a2', 'a3', 'b1', 'b3'], paint_=w)
    else:
        for k, z in (('F', WB / 2), ('R', -WB / 2)): c.half.append(moved(W.caliper(.140 if k == 'F' else .125, 20 if k == 'F' else 170, .0, col=(.05, .05, .05)), (SP['track' + k] / 2, SP['radius' + k], z)))
        finish(c, ROOT + '/../../assets/cars/cliors182.glb', CAB(1.4), [wheel(0), wheel(1)], spec=SP, cabn=(5000, 900), keep=c.letters, pw=(.026, .035))
