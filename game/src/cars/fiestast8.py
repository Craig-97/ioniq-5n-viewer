"""Ford Fiesta ST, Mk 8, three doors (2018 on). python fiestast8.py [quick]"""
import sys, json, os
from lib.build import *; from lib import photo, wheels as W; from lib.form import *; from lib import cabin as CB
H = os.path.dirname(os.path.abspath(__file__)); D = H + '/measured/fiestast8/'; WB = 2.493; SP = json.load(open(H + '/data/fiestast8.json'))
FM = json.load(open(D + 'form.json'))
# creases, from two photographs through their cameras (they agree within about a centimetre): shoulder, foot of the doors, cheeks beside the grille, ledge and lower edge of the rear bumper
LINES = [('side', (-1.62, -1.45, -1.27, -1.04, -.78, -.49, -.08, .25, .47, .73, .95, 1.15), (.955, .947, .936, .925, .907, .874, .845, .810, .788, .760, .741, .728), .006, .010, -1, .11, (.12, .55)),
    ('side', (-.95, -.76, -.44, -.10, .30, .70, .97), (.560, .500, .440, .420, .412, .408, .405), .010, .007, 1, .085, (.45, .22)),
    ('front', (18, 24, 35, 44, 52.7, 59, 72), (.470, .476, .496, .520, .549, .599, .66), .006, .010, -1, .075, (12, 14)),
    ('rear', (-1, 8, 23, 33, 40, 48, 56, 64, 74), (.667, .667, .664, .664, .682, .710, .722, .705, .68), .006, .003, 1, .05, (0, 14)),
    ('rear', (24, 35, 45, 53, 63, 72), (.590, .596, .607, .617, .583, .55), .006, .009, -1, .06, (10, 12))]
def shape(c, p): return hatch(c, p, WB, .305, .345, spoiler=(.095, .052), k=(.06, .07, .07)) - press(p, LINES)
shape0 = lambda c, p: hatch(c, p, WB, .305, .345, k=(.06, .07, .07))
sk = Form({n: ((k, v) if k is not None else v[0]) for n, (k, v) in FM.items()}, shape); f = sk.f; sk0 = Form({n: ((k, v) if k is not None else v[0]) for n, (k, v) in FM.items()}, shape0)
SHARP = ('lower', 'blade', 'tail_clear')
def wheel(lod):
    n = (84, 36)[lod]; R, rim = SP['radiusF'], .2286; grey = (.05, .052, .056); cut_ = (.62, .62, .64)
    # five broad arms, each split into a lopsided Y: one leg runs on to the rim, the other is swept by about 40 degrees (measured in two photographs); lighter machined legs, dark hub
    sp = [[(0, -.037), (.08, -.034), (.130, -.024), (.152, .002), (.130, .032), (.08, .037), (0, .037)], [(.112, -.024), (.231, -.050), (.236, -.016), (.158, .010)], [(.112, .014), (.166, .166), (.198, .150), (.154, -.006)]]
    fa = W.face(W.sector(sp, 5, .3), lambda r: .066 + .020 * np.clip(r / .235, 0, 1) ** 2 - .012 * np.exp(-(r / .05) ** 2), .02, .236, .066, h=(.0042, .012)[lod], bevel=(.0045, .003)[lod], bevd=.004, depth=(.05, .03)[lod], fold=5, cut_=(.0038, .0035)[lod], cutcol=(.42, .42, .43), col=(.060, .062, .066), n=(6800, 620)[lod])
    k = sm((np.hypot(fa['V'][:, 1], fa['V'][:, 2]) - .085) / .055)[:, None]; fa['C'] = fa['C'] * k + np.minimum(fa['C'], .060) * (1 - k)
    p = [W.tyre(R, .205, rim, n, 1 - lod), moved(fa, (0, 0, 0)), W.barrel(.236, .094, -.09, (64, 28)[lod], col=grey)]
    if lod == 0: p += [W.disc(.139, .024, .0, 40), W.bolts(.054, 4, .058, .7), W.cap_(.066, .028, 20, col=(.012, .012, .013))]
    else: p += [W.disc(.139, .024, .0, 14)]
    return join(p)
def mirrored(P): return [(a, -b) for a, b in P][::-1]
def make():
    C = {k: photo.cam(v) for k, v in json.load(open(D + 'cams.json'))['cams'].items()}; T = {n: (ph, P) for ph, P, n in photo.lines(D + 'lines.txt')}
    def S(n, closed=True, zone=None, **k): ph, P = T[n]; return Shape(C[ph], P, closed=closed, mirror=True, zone=zone, smooth=n not in SHARP, **k)
    front = lambda p: p[:, 2] > .9; cab_ = lambda p: (p[:, 1] > .8); rear = lambda p: p[:, 2] < -1.2; hz = WB / 2
    c = Car(f, (0, .10, -2.1), (1., 1.52, 2.25), float(os.environ.get('GRID', .010)))
    for z in (hz, -hz): arch(c, .318, z, .362 if z > 0 else .356, m='paint')
    # front
    # panel gaps first, so that lamps and openings cut through them
    c.gap(S('bonnetf', False, front)); c.gap(S('bonnets', False, front)); c.gap(S('bumperf', False, front), .0015); c.gap(S('doorf', False, lambda p: p[:, 1] > .30)); c.gap(S('doorr', False)); c.gap(S('sill', False), .0012, .004)
    c.gap(S('hatchgap', False, rear), .0028); c.gap(S('rwing', False, rear), .0015); c.gap(S('rlow', False, rear), .0015)
    # glass
    i = c.sink(S('dlo', zone=cab_), .003, m_(.009, .3), 'black', again=True)
    for n, o in (('pane_f', .22), ('pane_r', .78), ('pane_q', .22)): i = c.out(S(n, zone=cab_)); c.glaze(i, o, .003)
    i = c.out(S('screen', zone=lambda p: (p[:, 1] > .8) & (p[:, 2] > -.1))); c.half.append(flange(i, lambda V: np.tile([0, -.006, -.004], (len(V), 1)), keep=lambda V: V[:, 0] > .004, **mat('black'))); c.glaze(i, .16, .003); 
    gz = lambda p: (p[:, 2] < -1.45) & (f(p + [0, .10, 0]) > -.09)
    c.mat(S('fin', zone=rear), 'gloss'); i = c.out(S('hatchgl', zone=lambda p: (p[:, 2] < -1.45) & (sk0.f(p) < .006))); c.glaze(i, .80, .002)
    # front
    i = c.sink(S('grille', zone=front), .045, 'void', 'gloss'); c.grid(i, .012, lambda V: hexgrid(V[:, 1], V[:, 0] / 1.8, .038, .0021), m_(.02, .22), .010, .014)
    c.mat(S('blade', zone=front), m_(.16, .4, .3))
    i = c.sink(S('lower', zone=front), .05, 'void', 'gloss'); c.grid(i, .014, lambda V: hexgrid(V[:, 1] + .01, V[:, 0] / 1.8, .038, .0021), m_(.02, .22), .010, .014)
    c.mat(S('fogframe', zone=front), m_(.035, .28)); i = c.sink(S('fogin', zone=front), .035, 'black', 'gloss', again=True); c.mat(S('fog', zone=front), m_(.34, .14, .9))
    c.lamp(S('lamp', zone=front), .022, [(S('lamp_drl'), 'drl', 0), (S('lamp_cup'), m_(.72, .10, 1.), 0), (S('lamp_refl'), m_(.72, .12, 1.), 0), (S('lamp_ind'), m_((.55, .40, .24), .15, .7, .8), 0), (S('lamp_proj'), 'proj', .013), (S('lamp_ring'), 'chrome', .009)], bowl=m_(.055, .22, .7))
    # tail
    c.lamp(S('tail', zone=rear), .010, [(S('tail_ring'), 'tail', 0), (S('tail_clear'), m_(.38, .2, .3, 1.), 0)], bowl='brake', lens=.10); c.sink(S('refl', zone=rear), .003, 'tailred', 'black')
    c.mat(S('diff', zone=rear), 'black'); c.sink(S('under', zone=rear), .09, 'void', None)
    c.mat(lambda V: np.where((V[:, 2] < -1.40) & (V[:, 1] > 1.15), np.maximum((ny(V) + .3) * .03, .005 - sk0.f(V)), .5), 'gloss')      # underside of the spoiler
    c.mat(lambda V: V[:, 1] - np.interp(V[:, 2], [-2.2, -1.3, 1.4, 2.1], [.215, .165, .145, .175]), 'black')
    # fittings
    wing_mirror(c, (.868, .985, .60), (.104, .078, .068), (.745, .895, .66), low=.36); handle(c, (-.215, .862), .175, tilt=-.04)
    wiper(c, [(.56, 1.000), (.0, .985)], (.50, .968), 'front'); wiper(c, [(-.03, 1.0), (-.60, 1.02)], (-.08, .965), 'front')
    P, n = c.on((0, .435), 'front', .012); c.number('TD18 FST', False, P, n); P, n = c.on((0, .845), 'rear', .008); c.number('TD18 FST', True, P, n)
    P, n = c.on((0, .693), 'front', .002); n = np.array([0, .35, .94]); oval(c, P, n, .118, .046, letters='Ford'); P, n = c.on((0, .990), 'rear', .001); oval(c, P, n, .118, .046, letters='Ford')
    P, n = c.on((.375, .56), 'front', .004); c.add(place(text('ST', .036, 'red'), P, n), None, True); P, n = c.on((-.46, .79), 'rear', .003); c.add(place(text('ST', .036, 'red'), P, n), None, True)
    ys = np.arange(1.26, 1.37, .004); zz = [c.on((0, y), 'rear')[0][2] for y in ys]; P, n = c.on((0, ys[int(np.argmin(zz))] - .004), 'rear'); c.solid(lambda p: box(p, P, (.15, .010, .006), .004), P - .17, P + .17, .005, 'brake', 80, True)
    P = c.on((-1.10, 0), 'top')[0]; c.solid(lambda p: np.minimum(ell(p, P, (.024, .034, .05)), cap(p, P + [0, .03, -.01], P + [0, .20, -.11], .003, .002)), P - [.04, .02, .16], P + [.04, .24, .08], .0035, 'black', 200, True)
    for x in (-.235, -.325): pipe(c, (x, .245, -1.955), .038)
    rod(c, [(-.02, 1.13), (-.33, 1.115)], .008, 'black', 'rear', .014); rod(c, [(-.03, 1.10), (-.18, 1.125)], .011, 'black', 'rear', .018)
    return c, C, T, S
def ny(V): return nz(grad(f, V))[:, 1]
def CAB(q=1.): return CB.make(hip=(.46, -.16), x=.35, wheel=(.80, .34), dash_=(.93, .52), half=.66, rear=(.50, -.92), rearw=.50, q=q, top=.80, trim=(.03, .03, .032), seats=(.014, .014, .015))
def show(c, C, out, views, s=.5, crops=None, paint_=(.018, .12, .27)):
    import cv2; from lib import rt; h = join([c.skin] + c.half + c.grids); g = join(c.glass); w = wheel(0); o = [h, mirror(h), CAB()] + c.one
    for k, z, t in (('F', WB / 2, SP['trackF']), ('R', -WB / 2, SP['trackR'])): q = moved(w, (t / 2, SP['radius' + k], z)); o += [q, mirror(q)]
    sc = rt.Scene(o, paint_, [g, mirror(g)] + c.oneglass); ims = []
    for j, v in enumerate(views):
        cam = C[v]; x0, y0, x1, y1 = (crops or {}).get(j, (0, 0, cam['w'], cam['h'])); cam = dict(cam, c=(cam['c'][0] - x0, cam['c'][1] - y0), w=x1 - x0, h=y1 - y0); cam = dict(cam, f=cam['f'] * s, c=(cam['c'][0] * s, cam['c'][1] * s), w=int(cam['w'] * s), h=int(cam['h'] * s)); a = cv2.resize(cv2.imread(f'/tmp/claude-0/s/355479576542/scratchpad/cars/ref/fiesta/{v}.jpg')[y0:y1, x0:x1], (cam['w'], cam['h']), interpolation=cv2.INTER_AREA); ims.append(np.hstack([a, rt.render(sc, cam, 2)]))
    m = min(i.shape[0] for i in ims); cv2.imwrite(out, np.vstack([i[:m] for i in ims]))
if __name__ == '__main__':
    c, C, T, S = make()
    if 'zoom' in sys.argv: show(c, C, '/tmp/claude-0/s/355479576542/scratchpad/cars/c.png', ['F1', 'F1', 'R1', 'R1'], 1., {0: (860, 360, 1860, 960), 1: (60, 80, 1060, 680), 2: (60, 100, 1060, 700), 3: (60, 500, 1060, 1100)})
    elif 'quick' in sys.argv: show(c, C, '/tmp/claude-0/s/355479576542/scratchpad/cars/c.png', ['F1', 'R1'])
    else:
        for k, z, t in (('F', WB / 2, SP['trackF']), ('R', -WB / 2, SP['trackR'])): c.half.append(moved(W.caliper(.139, 12 if k == 'F' else 170, .0, col=(.42, .008, .008)), (t / 2, SP['radius' + k], z)))
        finish(c, H + '/../../assets/cars/fiestast8.glb', CAB(1.4), [wheel(0), wheel(1)], spec=SP, warp=lambda z: z - .05 * sm((z - 1.62) / .55))
