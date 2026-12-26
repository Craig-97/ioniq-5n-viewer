"""Volkswagen Golf GTI, Mk 7.5, five doors (2017 on). python golfgti75.py [quick | zoom]"""
import sys
from lib.kit import *; from lib import wheels as W; from lib.form import *; from lib import cabin as CB
K = Kit('golfgti75', ('hblack', 'lower', 'fogframe', 'fogin', 'skirt', 'diff', 'lip', 'fin', 'badge', 'lamp_drl', 'lamp_drl2', 'lamp_red', 'lamp_red2', 'tail_ring', 'tail_in', 'tail_brk', 'grille', 'gstrip', 'gred', 'gband', 'blade1', 'blade2')); WB = K.wb; SP = K.SP
A = dict(k=(.05, .045, .06), bottom=((-2.3, .30), (-1.85, .27), (-1.4, .18), (1.5, .17), (2.2, .175)))
# creases, traced in two photographs: line under the door handles, foot of the doors, ledge under the tailgate, cheeks under the headlamps, edges of the bonnet
LINES = [('side', (-1.72, -1.45, -1.15, -.61, -.20, .40, .90, 1.30), (.862, .858, .850, .824, .803, .782, .768, .760), .004, .011, -1, .10, (.10, .40)),
    ('side', (-.98, -.60, 0, .60, .98), (.352, .338, .330, .334, .345), .008, .007, 1, .08, (.25, .22)),
    ('rear', (-1, 12, 21, 28, 34, 42, 50, 66), (.622, .612, .606, .625, .678, .703, .698, .68), .007, .004, 1, .05, (0, 14)),
    ('front', (14, 23, 29, 43, 50, 60, 68), (.546, .548, .551, .570, .574, .60, .63), .005, .008, -1, .07, (9, 12)),
    ('top', (.95, 1.23, 1.49, 1.72, 1.91, 2.06), (.49, .50, .527, .537, .515, .46), .004, .005, 1, .07, (.25, .18))]
sk = K.form(lambda c, p: hatch(c, p, WB, .315, .36, spoiler=(.09, .04), **A) - press(p, LINES)); f = sk.f; sk0 = K.form(lambda c, p: hatch(c, p, WB, .315, .36, **A))
def wheel(lod):
    n = (84, 36)[lod]; R, rim = SP['radiusF'], .2286; dark = (.022, .023, .025)
    bl = [(.03, -.024), (.07, -.021), (.12, -.017), (.18, -.016), (.234, -.016), (.234, .100), (.205, .083), (.16, .054), (.11, .030), (.07, .018), (.03, .022)]; bk = [(.05, .010), (.12, .020), (.17, .044), (.234, .092), (.234, .122), (.17, .084), (.11, .050), (.05, .030)]
    F = lambda P, d, **k: W.face(W.sector([P], 5, .15), lambda r: d + .020 * np.clip(r / .235, 0, 1) ** 2 - .010 * np.exp(-(r / .05) ** 2), .02, .234, .058, h=(.0045, .012)[lod], bevel=(.003, .003)[lod], bevd=.0025, fold=5, **k)
    p = [W.tyre(R, .225, rim, n, 1 - lod), F(bl, .074, depth=(.045, .03)[lod], cut_=.0022, cutcol=(.60, .60, .62), col=dark, n=(3600, 420)[lod]), W.barrel(.236, .105, -.09, (64, 28)[lod], col=dark)]
    if lod == 0: p += [F(bk, .050, depth=.03, col=dark, n=1500), W.disc(.156, .025, .0, 40), W.bolts(.056, 5, .064, .5), W.cap_(.072, .032, 20, col=(.35, .35, .36), M=.8)]
    else: p += [W.disc(.156, .025, .0, 14)]
    return join(p)
def make():
    S = K.S; front = lambda p: p[:, 2] > .9; cab_ = lambda p: p[:, 1] > .85; rear = lambda p: p[:, 2] < -1.2; hz = WB / 2
    c = Car(f, (0, .10, -2.25), (1., 1.52, 2.30), .010)
    for z in (hz, -hz): arch(c, .325, z, .358, m='paint')
    c.gap(S('bonnets', False, front)); c.gap(S('bumperf', False, front), .0015); c.gap(S('doorf', False)); c.gap(Shape('side', [(-.262, .995), (-.273, .87), (-.277, .70), (-.268, .52), (-.240, .37), (-.212, .283)], closed=False, zone=lambda p: p[:, 0] > .5)); c.gap(S('doorr', False)); c.gap(S('cowl', False), .0012); c.gap(S('fuel', True), .0012)
    c.gap(S('gap1', False, rear), .0026); c.gap(S('gap2', False, rear), .0026); c.gap(S('rwing', False, rear), .0015)
    # glass
    c.sink(S('dlo', zone=cab_), .003, m_(.009, .3), 'black', again=True)
    for n, o in (('pane_f', .22), ('pane_r', .78), ('pane_q', .78), ('pane_t', .22)): i = c.out(S(n, zone=cab_)); c.glaze(i, o, .003)
    i = c.out(S('screen', zone=lambda p: (p[:, 1] > .85) & (p[:, 2] > -.1))); c.half.append(flange(i, lambda V: np.tile([0, -.006, -.004], (len(V), 1)), keep=lambda V: V[:, 0] > .004, **mat('black'))); c.glaze(i, .16, .003)
    c.mat(S('hblack', zone=lambda p: (p[:, 2] < -1.40) & (sk0.f(p) < .006)), 'gloss'); c.mat(S('fin', zone=rear), 'gloss'); i = c.out(S('hatchgl', zone=lambda p: (p[:, 2] < -1.45) & (sk0.f(p) < .006))); c.glaze(i, .80, .002)
    # front
    i = c.sink(S('grille', zone=front), .035, 'void', 'gloss'); c.grid(i, .010, lambda V: hexgrid(V[:, 1], V[:, 0] / 1.5, .026, .0016), m_(.012, .3), .010, .014)
    i = c.sink(S('lower', zone=front), .05, 'void', 'gloss'); c.grid(i, .012, lambda V: hexgrid(V[:, 1] + .01, V[:, 0] / 1.5, .033, .0019), m_(.012, .3), .010, .014)
    c.sink(S('fogframe', zone=front), .007, 'black', 'black'); c.sink(S('fogin', zone=front), .03, 'black', 'black', again=True); c.mat(S('split', zone=front), 'black'); c.mat(S('lip', zone=front), 'black')
    for n in ('blade1', 'blade2'): strip(c, S(n, False, front), .0075, 'black', .7)
    c.mat(S('gband', zone=front), m_(.012, .15)); strip(c, S('gred', False, front), .0032, m_((.50, .012, .012), .3), .5, both=False); strip(c, S('gstrip', False, front), .0045, m_((.60, .60, .62), .2, .5), .5, both=False)
    red = m_((.45, .01, .01), .3); c.lamp(S('lamp', zone=front), .020, [(S('lamp_r1'), m_(.42, .15, .9), 0), (S('lamp_r2'), m_(.42, .15, .9), 0), (S('lamp_m1'), m_(.30, .08, .8), 0), (S('lamp_m2'), m_(.30, .08, .8), 0), (S('lamp_red'), red, 0), (S('lamp_red2'), red, 0), (S('lamp_drl'), 'drl', 0), (S('lamp_drl2'), 'drl', 0)], bowl=m_(.13, .26, .45), lens=.08)
    c.gap(Shape('front', curve(np.array([(.455, .535), (.535, .540), (.530, .590), (.460, .585)]), True, step=.004), zone=front), .0013)      # cover of the towing eye, parking sensors
    for x, y in ((.36, .508), (.66, .560)): c.gap(Shape('front', [(x + .0115 * np.cos(t), y + .0115 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 21)[:-1]], zone=front), .0010)
    # sills and tail
    c.mat(S('skirt'), 'black')
    c.lamp(S('tail', zone=rear), .010, [(S('tail_ring'), 'tail', 0), (S('tail_in'), 'tail', 0), (S('tail_brk'), 'brake', 0), (S('tail_clear'), m_(.25, .2, .3, 1.), 0)], bowl=m_((.13, .006, .008), .2), lens=.18); c.sink(S('refl', zone=rear), .003, 'tailred', 'black')
    c.mat(S('diff', zone=rear), 'black')
    c.mat(lambda V: np.where((V[:, 2] < -1.45) & (V[:, 1] > 1.15), np.maximum((nz(grad(f, V))[:, 1] + .3) * .03, .005 - sk0.f(V)), .5), 'gloss')
    c.mat(lambda V: V[:, 1] - np.interp(V[:, 2], [-2.3, -1.6, -1.4, 1.5, 2.2], [.20, .20, .200, .188, .19]) - np.where(V[:, 2] < -1.6, .16 * sm((.72 - V[:, 0]) / .25), 0), 'black')
    # fittings
    wing_mirror(c, (.905, 1.015, .69), (.104, .076, .070), (.79, .925, .73), low=.24)
    handle(c, (-.10, .862), .20, h=.026, tilt=-.03); handle(c, (-1.02, .892), .20, h=.026, tilt=-.03)
    wiper(c, [(.925, .60), (.970, .0)], (1.0, .50)); wiper(c, [(.970, -.03), (.93, -.60)], (1.0, -.08))
    P, n = c.on((0, .478), 'front', .012); c.number('TD67 GTI', False, P, n); P, n = c.on((0, .535), 'rear', .008); c.number('TD67 GTI', True, P, n)
    P, n = c.on((0, .648), 'front', .004); vw(c, P, np.array([0, .16, .98]), .072); P, n = c.on((0, .893), 'rear', .002); vw(c, P, n, .055)
    P, n = c.on((-.335, .664), 'front', .004); c.add(place(text('GTI', .036, m_(.62, .35, .25)), P, n), None, True); P, n = c.on((.53, .80), 'rear', .003); c.add(place(text('GTI', .026, 'chrome'), P, n), None, True)
    c.half.append(bar(S('badge'), .004, 'chrome'))
    ys = np.arange(1.30, 1.42, .004); zz = [c.on((0, y), 'rear')[0][2] for y in ys]; P, n = c.on((0, ys[int(np.argmin(zz))] - .006), 'rear'); c.solid(lambda p: box(p, P, (.16, .008, .006), .004), P - .18, P + .18, .005, 'brake', 80, True)
    P = c.on((-1.33, 0), 'top')[0]; c.solid(lambda p: np.minimum(ell(p, P, (.022, .030, .05)), cap(p, P + [0, .02, -.01], P + [0, .055, -.05], .005, .003)), P - [.04, .02, .16], P + [.04, .09, .08], .0035, 'black', 200, True)
    pipe(c, (.555, .285, -2.045), .050, one=False)
    rod(c, [(-.10, 1.075), (.24, 1.06)], .010, 'black', 'rear', .016); rod(c, [(-.10, 1.075), (.0, 1.085)], .015, 'black', 'rear', .02)
    return c
def vw(c, P, n, r):
    """round badge: rim, dark ground, V over W"""
    a = np.linspace(0, 2 * np.pi, 33); k = lambda q, z: np.c_[q[:, 0] * r, q[:, 1] * r, np.full(len(q), z)]; o = [tube(k(np.c_[np.cos(a), np.sin(a)] * .94, .004), r * .07, 5, **mat('chrome'))]
    D = np.vstack([[[0, 0]], np.c_[np.cos(a), np.sin(a)] * .94]); o.append(orient(part(k(D, .002), np.c_[np.zeros(32, int), np.arange(1, 33), np.arange(2, 34)], np.tile([0, 0, 1.], (34, 1)), **m_(.012, .2))))
    for q in ([(-.42, .80), (0, -.02), (.42, .80)], [(-.80, .40), (-.36, -.78), (0, .02), (.36, -.78), (.80, .40)]): o.append(flat(np.array(q), .17, r))
    c.add(place(join(o), P, n), None, True)
def flat(q, w, r):
    o = []
    for a, b in zip(q[:-1], q[1:]): d = (b - a) / np.linalg.norm(b - a); u = np.array([-d[1], d[0]]) * w / 2; V = np.array([a + u, a - u, b - u, b + u]) * r; o.append(orient(part(np.c_[V, np.full(4, .0065)], [(0, 1, 2), (0, 2, 3)], np.tile([0, 0, 1.], (4, 1)), **m_((.60, .60, .62), .2, .4))))
    return join(o)
def bar(sh, h, m):
    """a strip that stands h proud of the skin inside a traced outline, with its edge"""
    i, _ = cut(SKIN(), sh); i = moved_in(i, -h); i = paint(i, **mat(m)); return join([i, two(flange(i, lambda V: -h * 1.6 * nz(grad(f, V)), **mat(m)))])
def SKIN(q={}):
    if 'p' not in q: V, N, F = mc(f, (0, .10, .9), (1., 1.1, 2.30), .012, newton=2); q['p'] = part(V, F, N)
    return q['p']
def CAB(q=1.): return CB.make(hip=(.47, -.14), x=.37, wheel=(.83, .37), dash_=(.96, .60), half=.70, rear=(.50, -.95), rearw=.56, q=q, top=.80, trim=(.03, .03, .032), seats=(.016, .016, .017))
if __name__ == '__main__':
    c = make()
    if 'zoom' in sys.argv: K.show(c, CAB(), wheel, ['F1', 'F1', 'R1', 'R1'], 1., {0: (900, 440, 1900, 1040), 1: (40, 40, 1040, 640), 2: (40, 40, 1040, 640), 3: (40, 500, 1040, 1100)}, (.30, .006, .012))
    elif 'quick' in sys.argv: K.show(c, CAB(), wheel, ['F1', 'R1'], paint_=(.30, .006, .012))
    else:
        for k, z in (('F', WB / 2), ('R', -WB / 2)): c.half.append(moved(W.caliper(.156, 170 if k == 'F' else 170, .0, col=(.42, .008, .008)), (SP['track' + k] / 2, SP['radius' + k], z)))
        finish(c, ROOT + '/../../assets/cars/golfgti75.glb', CAB(1.4), [wheel(0), wheel(1)], spec=SP)
