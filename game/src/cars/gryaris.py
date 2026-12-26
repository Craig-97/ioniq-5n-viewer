"""Toyota GR Yaris, 2024 on. python gryaris.py [quick | zoom]"""
import sys
from lib.kit import *; from lib import wheels as W; from lib.form import *; from lib import cabin as CB
K = Kit('gryaris', ('mask', 'gtop', 'gmid', 'fogin', 'duct', 'fin1', 'fin2', 'blade0', 'blade1', 'blade2', 'blade3', 'lamp_drl', 'lamp_fin', 'lamp_finb', 'lamp_r1', 'lamp_r2', 'lamp_r3', 'lamp_l1', 'lamp_l2', 'lamp_l3', 'slit', 'tail', 'tail_cell', 'tail_ind', 'tail_rev', 'tail_brk', 'bar_u', 'bar_l', 'diff')); WB = K.wb; SP = K.SP
A = dict(under=2.5, k=(.05, .045, .06), bottom=((-2.2, .27), (-1.6, .27), (-1.0, .255), (1.0, .215), (2.2, .17)))
def side(c): h = hips(c, WB / 2, -WB / 2, y0=(.70, .64), y1=(.74, .76), reach=((.55, 1.0), (.62, 1.05))); return lambda z, y: h(z, y) + c('tl') * bell((z + 1.56) / .22) * bell((y - .945) / .085)
LINES = [('front', (16, 30, 35, 41, 47, 53, 59, 66, 74), (.562, .565, .566, .575, .590, .613, .645, .675, .70), .011, .015, -1, .085, (12, 9)),      # traced from photographs: the ridge under the lamps, foot of the doors, waist, tailgate, bonnet
    ('side', (-.60, -.17, .34, .67, .88), (.372, .330, .312, .285, .272), .012, .012, 1, .09, (.22, .14)),
    ('side', (-.93, -.60, -.15, .37, .85, 1.12), (.868, .842, .789, .749, .738, .74), .002, .006, -1, .12, (.55, .35)),
    ('rear', (-1, 12, 24, 32, 41, 50), (.772, .770, .765, .761, .768, .79), .007, .008, 1, .06, (0, 12)),
    ('top', (.95, 1.23, 1.49, 1.72, 1.95), (.50, .515, .53, .52, .47), .004, .006, 1, .07, (.25, .2))]
sk0 = K.form(lambda c, p: hatch(c, p, WB, .315, .36, side=side(c), **A)); sk = K.form(lambda c, p: hatch(c, p, WB, .315, .36, side=side(c), **A) - press(p, LINES)); f = sk.f; ROOFX = ([-1.3, -1.18, -.9, -.3, .1, .4], [.47, .485, .53, .565, .575, .57])
def wheel(lod):
    n = (84, 36)[lod]; R, rim = SP['radiusF'], .2286; dark = (.018, .019, .021)
    sp = [[(.03, -.018), (.075, -.016), (.11, -.0105), (.17, -.0062), (.2345, -.0030), (.2345, .0030), (.17, .0062), (.11, .0105), (.075, .016), (.03, .018)]]
    fa = W.face(W.sector(sp, 10, .15), lambda r: .070 + .022 * np.clip(r / .235, 0, 1) ** 2 - .016 * np.exp(-(r / .055) ** 2), .02, .2345, .064, h=(.0045, .012)[lod], bevel=(.0055, .004)[lod], bevd=.006, depth=(.045, .03)[lod], fold=10, col=dark, n=(3800, 700)[lod], M=.4, R=.28)
    p = [W.tyre(R, .225, rim, n, 1 - lod), fa, W.barrel(.236, .100, -.09, (64, 28)[lod], col=dark)]
    if lod == 0: p += [W.disc(.178, .028, .0, 44), W.bolts(.050, 5, .062, .5), W.cap_(.068, .028, 20, col=(.03, .03, .032), M=.5)]
    else: p += [W.disc(.178, .028, .0, 14)]
    return join(p)
def slab(poly, y0, y1, r=.006):
    """a plate with that outline seen from above, (x, z) points; y0, y1 may lean along x"""
    P = np.asarray(poly, float); L = curve(P, True, step=.02) if False else P
    from matplotlib.path import Path; from lib.cut import dist
    def g(p): Q = p[:, [0, 2]]; d = dist(Q, L, True); d = np.where(Path(np.vstack([L, L[:1]])).contains_points(Q), -d, d); h = np.abs(p[:, 1] - (y0 + y1) / 2) - (y1 - y0) / 2; return smax(d, h, r)
    return g, np.r_[L[:, 0].min(), y0, L[:, 1].min()] - .02, np.r_[L[:, 0].max(), y1, L[:, 1].max()] + .02
def make():
    S = K.S; front = lambda p: p[:, 2] > .9; cab_ = lambda p: (p[:, 1] > .85) & (p[:, 0] > .3); rear = lambda p: p[:, 2] < -1.2; back = lambda p: (p[:, 2] < -1.08) & (sk0.f(p) < .02); hz = WB / 2
    c = Car(f, (0, .10, -2.05), (1., 1.52, 2.25), .010)
    for z in (hz, -hz): arch(c, .325, z, .358, m='paint')
    for n in ('bonnetf', 'bonnets', 'bumperf'): c.gap(S(n, False, front))
    for n in ('doorf', 'doorr', 'sill1', 'sill2'): c.gap(S(n, False, lambda p: p[:, 0] > .5), .0022 if n[0] == 'd' else .0014)
    c.gap(S('cowl', False), .0012); c.gap(S('bumperr', False, rear), .0015); c.gap(S('rwing', False, rear), .0022); c.gap(S('seam', False, back), .0026); c.gap(S('seamg', False, back), .0026)
    # roof and glass
    clip = lambda n: Clip(S(n, zone=back), lambda p: sk0.f(p) - .003)
    c.sink(S('dlo', zone=cab_), .003, m_(.009, .3), 'black', again=True)
    for n, o in (('pane_f', .22), ('pane_r', .78)): i = c.out(S(n, zone=cab_)); c.glaze(i, o, .003)
    c.mat(S('cowlb', zone=lambda p: p[:, 1] > .85), 'black')
    i = c.out(S('screen', zone=lambda p: (p[:, 1] > .85) & (p[:, 2] > -.1))); c.half.append(flange(i, lambda V: np.tile([0, -.006, -.004], (len(V), 1)), keep=lambda V: V[:, 0] > .004, **mat('black'))); c.glaze(i, .16, .003)
    c.mat(lambda V: np.where(V[:, 1] > 1.2, np.maximum(np.maximum(np.abs(V[:, 0]) - np.interp(V[:, 2], *ROOFX), -1.185 - .05 * (1 - (V[:, 0] / .5) ** 2) - V[:, 2]), .5 - 4 * nz(grad(f, V))[:, 1] / 4), .5), m_(.011, .22))
    c.mat(clip('hblack'), 'gloss'); c.mat(Clip(S('sblack', zone=rear), lambda p: sk0.f(p) - .003), 'gloss'); i = c.out(clip('hatchgl')); c.glaze(i, .80, .002)
    # front
    c.mat(S('mask', zone=front), 'gloss')
    c.sink(S('slit', zone=front), .018, 'void', 'gloss')
    c.mat(S('lamp_finb', zone=front), 'gloss'); c.mat(S('lamp_fin', zone=front), m_(.45, .12, .9))
    i = c.sink(S('gtop', zone=front), .04, 'void', 'gloss'); c.grid(i, .012, lambda V: np.abs((V[:, 1] + 10) % .026 - .013) - .0055, m_(.012, .3), .010, .014)
    i = c.sink(S('gmid', zone=front), .045, 'void', 'gloss'); c.grid(i, .010, lambda V: hexgrid(V[:, 1] + .01, V[:, 0] / 1.5, .030, .0030), m_(.014, .3), .010, .014)
    c.sink(S('fogin', zone=front), .045, 'void', 'black')
    for n in ('blade1', 'blade2', 'blade3', 'blade0'): strip(c, S(n, False, front), (.006, .010)[n == 'blade0'], 'black', -.4)
    c.sink(S('duct', zone=front), .030, 'void', 'paint')
    for n in ('fin1', 'fin2'): strip(c, S(n, False, front), .007, 'paint', -.1)
    mir = m_(.42, .15, .9); c.lamp(S('lamp', zone=front), .020, [(S('lamp_r1'), mir, 0), (S('lamp_r2'), mir, 0), (S('lamp_r3'), mir, 0), (S('lamp_l1'), 'drl', 0), (S('lamp_l2'), 'drl', 0), (S('lamp_l3'), 'drl', 0), (S('lamp_drl'), 'drl', 0)], bowl=m_(.022, .25, .5))
    q = slab([(.45, 2.085), (.60, 2.055), (.74, 1.955), (.84, 1.80), (.885, 1.65), (.80, 1.62), (.62, 1.80), (.40, 1.93)], .188, .214); c.solid(*q, .005, 'paint', 420)
    q = slab([(0, 2.115), (.25, 2.108), (.46, 2.075), (.46, 1.85), (0, 1.9)], .175, .200); c.solid(*q, .008, 'black', 160)
    # tail
    amb = m_((.16, .05, .012), .15, 0, .8)
    c.lamp(S('tail', zone=rear), .009, [(S('tail_brk'), 'brake', 0), (S('tail_cell'), m_(.006, .12), 0), (S('tail_ind'), amb, 0), (S('tail_rev'), m_(.10, .15, .3, 1.), 0)], bowl=mat('tail'), lens=.12)
    for n in ('bar_u', 'bar_l'): c.sink(S(n, zone=back), .002, 'tail', 'black_lamp')
    c.sink(S('refl', zone=rear), .004, 'tailred', 'black'); c.mat(S('diff', zone=rear), 'gloss'); c.mat(lambda V: np.where(V[:, 2] < -1.2, V[:, 1] - .337, .5), 'black')
    c.mat(lambda V: V[:, 1] - np.interp(V[:, 2], [-1.2, -1., 1.0, 1.5], [.262, .262, .222, .20]), 'black')
    # fittings
    wing_mirror(c, (.925, 1.045, .60), (.098, .072, .070), (.80, .965, .66), low=.22, m='gloss')
    handle(c, (-.255, .888), .21, h=.026, tilt=-.02)
    wiper(c, [(1.005, .55), (1.075, .0)], (1.12, .46)); wiper(c, [(1.075, -.05), (1.01, -.55)], (1.14, -.10))
    P, n = c.on((0, .50), 'front', .020); c.number('GR24 TRK', False, P, np.array([0, .06, .998])); P, n = c.on((0, .885), 'rear', .008); c.number('GR24 TRK', True, P, n)
    P, n = c.on((0, .725), 'front', .016); toyota(c, P, nz(np.array([0, .22, .97])), .062)
    P = c.on((-1.04, 0), 'top')[0]; c.solid(lambda p: smax(smax(ell(p, P + [0, -.012, .02], (.026, .062, .105)), P[2] - .055 - p[:, 2] - .25 * (p[:, 1] - P[1]), .006), (np.abs(p[:, 0]) - .011 - .012 * np.exp(-(p[:, 1] - P[1]) / .015)), .006), P - [.04, .02, .10], P + [.04, .08, .15], .004, 'gloss', 260, True)
    spoiler(c)
    pipe(c, (.500, .305, -1.868), .052, one=False)
    return c
def spoiler(c):
    """roof spoiler: carries the roof on past the rear window, with a fin down each side"""
    k = sk; tip = lambda x: -1.565 + .42 * x * x; side_ = lambda y, z: k('G', -1.2) - k('tum', -1.2) * (y - .9) - .25 * (y - .9) ** 2 - .30 * soft(-1.22 - z, .04) + .003
    T = lambda x, z: k('roof', -1.17) - k('rcr', -1.17) * x * x - k('rdr', -1.17) * x ** 4 + .008 + (z + 1.17) * .235
    def g(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; t = T(x, z); u = t - .026 - .42 * soft(z - tip(x) - .02, .02) - .15 * sm((x - .45) / .07) * sm((z + 1.50) / .12); d = smax(y - t, u - y, .008); d = smax(d, tip(x) - z - .3 * (t - y), .008); d = smax(d, x - side_(y, z), .02); return smax(d, z + 1.19, .003)
    q = c.solid(g, (-.62, 1.12, -1.60), (.62, 1.42, -1.16), .0065, 'paint', 1500, True, wn=.02); m = q['N'][:, 1] < -.25; b = mat('gloss'); q['C'][m] = b['C']; q['P'][m] = 0; q['R'][m] = b['R']
def toyota(c, P, n, r):
    """round dark badge with the three ovals"""
    a = np.linspace(0, 2 * np.pi, 33); k = lambda x, y, z: np.c_[x, y, np.full(len(x), z)]; C, Z = np.cos(a), np.sin(a); D = np.r_[[[0, 0, .002]], k(C * r, Z * r * .95, .002)]; o = [orient(part(D, np.c_[np.zeros(32, int), np.arange(1, 33), np.arange(2, 34)], np.tile([0, 0, 1.], (34, 1)), **m_(.010, .15)))]
    for w, h, y in ((.80, .54, 0), (.24, .52, 0), (.50, .20, .30)): o.append(tube(k(C * r * w, Z * r * h + y * r, .005), r * .055, 5, **m_(.5, .15, 1.)))
    o.append(tube(k(C * r, Z * r * .95, .004), r * .06, 5, **mat('gloss'))); c.add(place(join(o), P, n), None, True)
def CAB(q=1.): return CB.make(hip=(.46, -.12), x=.36, wheel=(.82, .40), dash_=(.94, .62), half=.68, rear=(.50, -.85), rearw=.52, q=q, top=.80, trim=(.03, .03, .032), seats=(.016, .016, .017))
if __name__ == '__main__':
    c = make(); w = (.78, .78, .79)
    if 'zoom' in sys.argv: K.show(c, CAB(), wheel, ['VL', 'HR', 'RR'], 1., {0: (180, 380, 1180, 1180), 1: (40, 200, 1040, 1000), 2: (900, 340, 1900, 1060)}, w)
    elif 'quick' in sys.argv: K.show(c, CAB(), wheel, ['VR', 'HR', 'HH'], paint_=w)
    else:
        for k, z in (('F', WB / 2), ('R', -WB / 2)): c.half.append(moved(W.caliper(.178 if k == 'F' else .15, 20 if k == 'F' else 170, .0, col=(.45, .008, .008)), (SP['track' + k] / 2, SP['radius' + k], z)))
        finish(c, ROOT + '/../../assets/cars/gryaris.glb', CAB(1.4), [wheel(0), wheel(1)], spec=SP)
