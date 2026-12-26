"""Things that stand in the paddock and the car park besides cars: race lorry, awning, trailers, shelters, booths, furniture. Built from sizes (metres; x left, y up, z forward, origin on the ground), some from Poly Haven models.
python stands.py part <id>...  |  look out.jpg id,id level view..."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/ready', H]
from parked import *
WHITE, BLACK, GREY, DARK, STEEL, RUBBER = (.80, .81, .82), (.010, .010, .011), (.22, .23, .24), (.03, .031, .033), (.42, .43, .44), (.012, .012, .012)
mirror_x = glb.mirror
m_ = lambda C=GREY, P=0, M=0, R=.5, L=0: dict(C=C, P=P, M=M, R=R, L=L)
PAINT, GLASS, CHROME, ALU, PLAST = m_((.03,) * 3, 1, .1, .35), m_((.010, .012, .013), R=.04), m_((.62, .63, .65), M=1, R=.14), m_((.45, .46, .47), M=.8, R=.38), m_(DARK, R=.6)
def quads(Q, **k):
    """flat pieces: list of four corners each, counter-clockwise from the front"""
    Q = np.asarray(Q, float).reshape(-1, 4, 3); n = nz(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])); i = np.arange(len(Q))[:, None] * 4; return part(Q.reshape(-1, 3), np.vstack([i + [0, 1, 2], i + [0, 2, 3]]), np.repeat(n, 4, 0), **k)
def both(p): return p      # cloth: one skin, the shader lights whichever side is seen
def rbox(lo, hi, r=.02, rot=None, at=None, **k):
    """box with rounded edges"""
    lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float); r = min(r, (hi - lo).min() * .49); u = np.array([-1, -.7071, -1e-9, 1e-9, .7071, 1]); V, F, N = [], [], []; c, h = (lo + hi) / 2, (hi - lo) / 2 - r
    for a in range(3):
        for s in (-1, 1):
            b, d = (a + 1) % 3, (a + 2) % 3; g = [-1, -.42, .42, 1]; gx, gy = np.meshgrid(range(4), range(4), indexing='ij'); e = np.array([[-1, 1], [-1, 0], [1, 0], [1, 1]]); X = e[gx.ravel()]; Y = e[gy.ravel()]; n = np.zeros((16, 3)); n[:, a] = s; n[:, b] = X[:, 0] * X[:, 1]; n[:, d] = Y[:, 0] * Y[:, 1]; n = nz(n); core = np.zeros((16, 3)); core[:, a] = s * h[a]; core[:, b] = X[:, 0] * h[b]; core[:, d] = Y[:, 0] * h[d]
            i = np.array([[p * 4 + q, p * 4 + 4 + q, p * 4 + 5 + q, p * 4 + 1 + q] for p in range(3) for q in range(3)]); i = i if s > 0 else i[:, ::-1]; F += [np.vstack([i[:, [0, 1, 2]], i[:, [0, 2, 3]]]) + 16 * len(V)]; V.append(core + n * r); N.append(n)
    V, N = np.vstack(V) + c, np.vstack(N)
    if rot is not None: o = np.zeros(3) if at is None else np.asarray(at, float); V = (V - o) @ np.asarray(rot).T + o; N = N @ np.asarray(rot).T
    return part(V, np.vstack(F), N, **k)
def rod(a, b, r, n=8, r2=None, caps=True, **k):
    a, b = np.asarray(a, float), np.asarray(b, float); d = nz(b - a); x = nz(np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])); y = np.cross(d, x); t = np.arange(n) * 2 * np.pi / n; e = np.cos(t)[:, None] * x + np.sin(t)[:, None] * y; r2 = r if r2 is None else r2; i = np.arange(n); j = (i + 1) % n; o = [part(np.vstack([a + e * r, b + e * r2]), np.vstack([np.c_[i, i + n, j + n], np.c_[i, j + n, j]])[:, ::-1], np.vstack([e, e]), **k)]
    if caps:
        for c, rr, s in ((a, r, -1), (b, r2, 1)): f = np.c_[np.zeros(n, int), i + 1, j + 1]; o.append(part(np.vstack([c, c + e * rr]), f if s < 0 else f[:, ::-1], np.tile(d * s, (n + 1, 1)), **k))
    return join(o)
def lathe(P, n=32, at=(0, 0, 0)):
    """profile (x along the axle, radius, material) turned round x"""
    o = []; t = np.arange(n) * 2 * np.pi / n; i = np.arange(n); j = (i + 1) % n
    for (x0, r0, k), (x1, r1, _) in zip(P[:-1], P[1:]):
        if k is None: continue
        c = np.c_[np.zeros(n), np.cos(t), np.sin(t)]; V = np.vstack([c * r0 + [x0, 0, 0], c * r1 + [x1, 0, 0]]); nn = nz(np.array([[-(r1 - r0), (x1 - x0)]]))[0] * -1; N = c * -nn[1] + [-nn[0], 0, 0]; o.append(part(V + at, np.vstack([np.c_[i, j, j + n], np.c_[i, j + n, i + n]]), np.vstack([N, N]), **k))
    p = join(o); g = np.cross(p['V'][p['F'][:, 1]] - p['V'][p['F'][:, 0]], p['V'][p['F'][:, 2]] - p['V'][p['F'][:, 0]]); f = (g * p['N'][p['F']].mean(1)).sum(1) < 0; p['F'][f] = p['F'][f][:, ::-1]; return p
def wheel(z, r=.5, w=.31, side=1, x=1.24, rim=ALU, dish=.10, twin=False):
    """lorry wheel, outer face at x"""
    T = m_(RUBBER, R=.9); W = lambda x, r_, k: (x, r_, k); q = r * .575; P = [W(-w, r * .8, T), W(-w + .02, r * .97, T), W(-w + .05, r, T), W(-.05, r, T), W(-.02, r * .97, T), W(.0, r * .82, T), W(-.012, r * .62, T), W(-.02, q * 1.03, rim), W(-.012, q, rim), W(-.03, q * .93, rim)]
    if dish > 0: P += [W(-dish, q * .88, rim), W(-dish - .01, q * .60, rim), W(-dish + .015, q * .56, rim), W(-dish + .015, q * .40, STEELM), W(-dish + .07, q * .36, STEELM), W(-dish + .085, q * .28, STEELM), W(-dish + .085, .001, None)]
    p = lathe(P, 40); h = []
    for i in range(10): a = i * 2 * np.pi / 10; c = np.array([-dish - .003, np.cos(a) * q * .74, np.sin(a) * q * .74]); h.append(rod(c, c + [.004, 0, 0], .034, 10, **PLAST)); a += np.pi / 10; c = np.array([-dish + .01, np.cos(a) * q * .49, np.sin(a) * q * .49]); h.append(rod(c, c + [.03, 0, 0], .016, 6, **CHROME))
    p = join([p, *h, rod((-w, 0, 0), (-dish - .02, 0, 0), q * .9, 20, **PLAST)]); p = p if side > 0 else mirror_x(p); return glb.moved(p, (side * x, r, z))
STEELM = m_((.20, .20, .205), M=.7, R=.45)
def mirror2(o): return [*o, *[mirror_x(p) for p in o]]
def cut(p, planes):
    for a, v in planes: p = split_level(p, p['V'][:, a] - v)[0]
    return p
def tractor():
    zf = 8.02; o = []
    def f(p):       # the cab: a box with big rounded corners, bowed front, windscreen leaning back, sides drawn in a little towards the roof
        x, y, z = p.T; zz = zf - .16 * (x / 1.22) ** 2 - np.interp(y, [.9, 1.75, 2.1, 3.0, 3.45, 3.9], [.02, 0, .03, .30, .62, 1.25]); hw = 1.225 - .05 * np.clip(y - 2., 0, 9); d = smax(smax(np.abs(x) - hw, z - zz, .16), smax(5.80 - z, smax(y - np.interp(z, [5.8, 6.6, 8.], [3.92, 3.90, 3.72]), .93 - y, .02), .12), .14); return d
    V, N, F = mc(f, [-1.4, .8, 5.6], [1.4, 4.1, 8.3], .045); c = part(V, F, N, **PAINT); c = cut(c, [(0, 1.02), (0, -1.02), (1, 1.98), (1, 2.02), (1, 2.98), (1, 1.72), (1, 1.80), (1, 2.78), (2, 6.88), (2, 7.62), (0, .86), (0, -.86), (1, 1.02)]); q = c['V'][c['F']].mean(1); n = nz(np.cross(c['V'][c['F'][:, 1]] - c['V'][c['F'][:, 0]], c['V'][c['F'][:, 2]] - c['V'][c['F'][:, 0]]))
    scr = (n[:, 2] > .25) & (q[:, 1] > 1.98) & (q[:, 1] < 2.98) & (np.abs(q[:, 0]) < 1.02); win = (np.abs(n[:, 0]) > .7) & (q[:, 1] > 2.02) & (q[:, 1] < 2.78) & (q[:, 2] > 6.88) & (q[:, 2] < 7.62); gr = (n[:, 2] > .5) & (np.abs(q[:, 0]) < .86) & (q[:, 1] < 1.72) & (q[:, 1] > 1.02)
    for sel, k in ((scr | win, GLASS), (gr, m_(BLACK, R=.4))): a = take(c, sel); [a[i].__setitem__(slice(None), v) for i, v in k.items()]; o.append(a)
    o.append(take(c, ~(scr | win | gr))); Z = lambda x, y: float(zf - .16 * (x / 1.22) ** 2 - np.interp(y, [.9, 1.75, 2.1, 3.0, 3.45, 3.9], [.02, 0, .03, .30, .62, 1.25]))
    X = np.linspace(-.84, .84, 9)
    for y in (1.10, 1.23, 1.36, 1.49, 1.62): o += [rod((a, y, Z(a, y) + .012), (b, y, Z(b, y) + .012), .024, 6, caps=False, **(CHROME if y in (1.10, 1.62) else ALU)) for a, b in zip(X[:-1], X[1:])]
    o.append(rbox((-.09, 1.30, zf - .01), (.09, 1.42, zf + .045), .02, **CHROME))
    X = np.linspace(-1.05, 1.05, 11); o += [quads([[(a, 3.02, Z(a, 3.02) + .02), (b, 3.02, Z(b, 3.02) + .02), (b, 2.86, Z(b, 2.86) + .20), (a, 2.86, Z(a, 2.86) + .20)][::-1]], **m_((.02, .02, .022), R=.15)) for a, b in zip(X[:-1], X[1:])]; o[-10:] = [both(p) for p in o[-10:]]       # sun visor
    X = np.linspace(-.95, .95, 9); o += [rod((x0, 2.02, Z(x0, 2.02) + .02), (x0 + .62, 2.10, Z(x0 + .62, 2.1) + .018), .011, 5, **PLAST) for x0 in (-.80, -.12, .22)]      # wipers
    def b(p):       # bumper with the lamps' corners cut in
        x, y, z = p.T; zz = zf + .07 - .30 * (np.abs(x) / 1.24) ** 3; return smax(smax(np.abs(x) - 1.245, z - zz, .10), smax(7.18 - z, np.abs(y - .66) - .33, .03), .07)
    V, N, F = mc(b, [-1.35, .2, 7.0], [1.35, 1.1, 8.3], .04); c = part(V, F, N, **PAINT); c = cut(c, [(0, .72), (0, -.72), (1, .60), (1, .90), (1, .42), (0, .6), (0, -.6), (2, 7.60)]); q = c['V'][c['F']].mean(1); n = nz(smooth_(c['V'], c['F'])[c['F']].mean(1)); la = (np.abs(q[:, 0]) > .72) & (q[:, 1] > .60) & (q[:, 1] < .90) & (n[:, 2] > .2) & (q[:, 2] > 7.60); lo_ = (np.abs(q[:, 0]) < .6) & (q[:, 1] > .42) & (q[:, 1] < .60) & (n[:, 2] > .5) | (q[:, 1] < .42)
    for sel, k in ((la, m_((.10, .105, .11), R=.05, M=.2)), (lo_, m_(BLACK, R=.55)), (~(la | lo_), PAINT)): a = take(c, sel); [a[i].__setitem__(slice(None), v) for i, v in k.items()]; o.append(a)
    zb = lambda x: zf + .07 - .30 * (abs(x) / 1.24) ** 3; s = []
    for x in (.80, .93, 1.06): s.append(rod((x, .75, zb(x) - .05), (x, .75, zb(x) + .004), .052, 14, **m_((.75, .76, .78), M=.5, R=.08)))
    s.append(rbox((.74, .855, zb(.8) - .06), (1.10, .875, zb(1.0) + .0), .005, **m_((.85, .86, .9), R=.2))); s.append(rod((.42, .50, zb(.42) - .03), (.42, .50, zb(.42) + .012), .06, 14, **m_((.7, .71, .73), M=.4, R=.1)))
    # doors: seams, handle, steps, wheel arch
    xs = lambda y: 1.225 - .05 * max(y - 2., 0) + .0025
    seam = lambda y0, z0, y1, z1, w=.007: quads([[(xs(y0), y0 - (w if z0 != z1 and abs(y1 - y0) < .2 else 0), z0 + (w if abs(y1 - y0) >= .2 else 0)), (xs(y0), y0 - (w if z0 != z1 and abs(y1 - y0) < .2 else 0) if abs(y1 - y0) < .2 else y0, z1 - w if abs(y1 - y0) >= .2 else z1), (xs(y1), y1 + (w if abs(y1 - y0) < .2 else 0), z1 - (w if abs(y1 - y0) >= .2 else 0)), (xs(y1), y1 + (w if abs(y1 - y0) < .2 else 0), z0 + (w if abs(y1 - y0) >= .2 else 0))]], **m_(BLACK, R=.8))
    for a in ((1.0, 6.74, 2.92, 6.74), (1.0, 7.70, 2.92, 7.70), (2.92, 7.70, 2.92, 6.74), (1.0, 7.70, 1.0, 6.74)): s.append(both(seam(*a)))
    s += [rbox((1.20, 1.80, 6.80), (1.262, 1.845, 7.02), .015, **PLAST), rod((1.28, 1.35, 6.66), (1.25, 2.45, 6.66), .014, 8, **CHROME), rbox((1.10, .60, 6.0), (1.24, .98, 6.12), .02, **PLAST)]
    for y, d in ((.40, 0), (.72, .03)): s += [rbox((1.02 - d, y, 7.18), (1.24 - d, y + .05, 7.62), .012, **ALU), rbox((.98, y + .05, 7.16), (1.0, y + .30, 7.62), .005, **PLAST)]
    s += [quads([[(1.236, y, z0), (1.236, y, z1), (1.236, y + .035, z1), (1.236, y + .035, z0)][::-1]], **m_((.6, .3, .02), R=.3)) for y, z0, z1 in ((1.08, 6.25, 6.33), (1.08, 5.95, 6.03))]
    a = np.linspace(0, np.pi, 13); s += [quads([[(1.235, .5 + .60 * np.sin(u), 6.70 + .60 * np.cos(u)), (1.235, .5 + .60 * np.sin(v), 6.70 + .60 * np.cos(v)), (.90, .5 + .60 * np.sin(v), 6.70 + .60 * np.cos(v)), (.90, .5 + .60 * np.sin(u), 6.70 + .60 * np.cos(u))] for u, v in zip(a[:-1], a[1:])], **PLAST)]; s[-1] = both(s[-1])
    s += [quads([[(1.236, .5 + r0 * np.sin(u), 6.70 + r0 * np.cos(u)), (1.236, .5 + r1 * np.sin(u), 6.70 + r1 * np.cos(u)), (1.236, .5 + r1 * np.sin(v), 6.70 + r1 * np.cos(v)), (1.236, .5 + r0 * np.sin(v), 6.70 + r0 * np.cos(v))] for u, v in zip(a[:-1], a[1:]) for r0, r1 in ((.56, .66),)], **m_(DARK, R=.55))]; s[-1] = both(s[-1])
    # mirrors
    s += [rbox((1.33, 2.12, 7.66), (1.56, 2.62, 7.80), .05, **PLAST), rbox((1.35, 2.68, 7.67), (1.54, 2.88, 7.79), .04, **PLAST), quads([[(1.35, 2.15, 7.655), (1.54, 2.15, 7.655), (1.54, 2.59, 7.655), (1.35, 2.59, 7.655)][::-1]], **m_((.5, .55, .6), M=1, R=.04)), rod((1.18, 2.10, 7.72), (1.40, 2.16, 7.74), .022, 8, **PLAST), rod((1.17, 2.80, 7.70), (1.40, 2.80, 7.74), .022, 8, **PLAST)]
    # roof fairing wings behind the cab, tank, chassis, rear guards and lamps
    s += [rbox((1.16, 1.1, 5.40), (1.21, 3.72, 5.86), .02, **PAINT), rbox((.70, .42, 3.95), (1.20, .98, 5.75), .12, **ALU), *[rbox((.69, .41, z), (1.21, .99, z + .05), .12, **STEELM) for z in (4.25, 5.35)], rbox((.36, .72, 2.1), (.44, .98, 7.2), .01, **PLAST), rbox((1.215, .36, 3.9), (1.235, .98, 5.80), .008, **PAINT)]
    a = np.linspace(.12, np.pi - .12, 11); s += [both(quads([[(1.24, .5 + .57 * np.sin(u), 3.1 + .57 * np.cos(u)), (1.24, .5 + .57 * np.sin(v), 3.1 + .57 * np.cos(v)), (.62, .5 + .57 * np.sin(v), 3.1 + .57 * np.cos(v)), (.62, .5 + .57 * np.sin(u), 3.1 + .57 * np.cos(u))] for u, v in zip(a[:-1], a[1:])], **PLAST)), rbox((.72, .78, 2.22), (1.14, .92, 2.28), .012, **m_((.30, .010, .008), R=.15))]
    s += [wheel(6.70, .50, .32, dish=.03, x=1.225), wheel(3.1, .50, .60, dish=.16, x=1.245)]; o += mirror2(s)
    # roof lamps, horns, deflector
    o += [rod((x, 3.93, 7.02), (x, 3.93, 7.12), .075, 14, **CHROME) for x in (-.6, -.2, .2, .6)] + [rod((x, 3.93, 7.12), (x, 3.93, 7.125), .066, 14, **m_((.7, .71, .73), M=.3, R=.08)) for x in (-.6, -.2, .2, .6)] + [rod((-.8, 3.86, 7.05), (.8, 3.86, 7.05), .025, 8, **CHROME)]
    o += [rbox((-.55, .95, 5.0), (.55, 1.0, 5.75), .01, **ALU), rbox((-1.16, 1.05, 5.55), (1.16, 3.2, 5.80), .05, **m_(DARK, R=.7)), strip(plate('SN23 RCE', False, (0, .51, zf + .085)))]
    return o
def trailer_(style):
    z0, z1, w, y0, y1 = -8.5, 5.1, 1.275, 1.02, 4.0; o = []; b = rbox((-w, y0, z0), (w, y1, z1), .045, **m_(WHITE, R=.28)); s = 1 / (z1 - z0)
    # livery: the sheet is cut along curves; paint takes the team's colour
    T = lambda V: (V[:, 2] - z0) * s
    side = quads([[(w + .004, y0 + .04, z1 - .04), (w + .004, y0 + .04, z0 + .04), (w + .004, y1 - .05, z0 + .04), (w + .004, y1 - .05, z1 - .04)]], **m_(WHITE, R=.28)); side['F'] = side['F']
    for _ in range(6): side['V'], side['F'], (side['N'],) = split_edges(side['V'], side['F'], np.stack([np.linalg.norm(side['V'][side['F'][:, i]] - side['V'][side['F'][:, (i + 1) % 3]], axis=1) for i in range(3)], 1) > .5, [side['N']])
    n = len(side['V']); side = part(side['V'], side['F'], np.tile([1., 0, 0], (n, 1)), **m_(WHITE, R=.28)); G = dict(a=lambda V: V[:, 1] - (1.45 + 2.35 * np.clip(T(V) - .12, 0, 1) ** 1.6), a2=lambda V: V[:, 1] - (1.75 + 2.5 * np.clip(T(V) - .10, 0, 1) ** 1.6), b=lambda V: V[:, 1] - (2.2 + 1.2 * T(V)), b2=lambda V: V[:, 1] - (2.36 + 1.2 * T(V)))
    g0, g1 = (G['a'], G['a2']) if style != 'b' else (G['b'], G['b2']); side = split_level(side, g0(side['V']))[0]; side = split_level(side, g1(side['V']))[0]; q = side['V'][side['F']].mean(1); u, v = g0(q), g1(q); lowr = u < 0; band = (u >= 0) & (v < 0)
    if style == 'c': lowr = np.ones(len(q), bool); band = band * False
    for sel, k in ((lowr, PAINT), (band, m_((.45, .46, .47), M=.4, R=.3)), (~(lowr | band), m_(WHITE, R=.28))): a = take(side, sel); [a[i].__setitem__(slice(None), x) for i, x in k.items()]; o += [a, mirror_x(a)] if len(a['F']) else []
    o.append(b); S = []; X = w + .0075; sm = m_((.02, .02, .021), R=.8)
    vs = lambda z, a, b_: S.append(quads([[(X, a, z + .006), (X, a, z - .006), (X, b_, z - .006), (X, b_, z + .006)]], **sm)); hs = lambda y, a, b_: S.append(quads([[(X, y - .006, a), (X, y - .006, b_), (X, y + .006, b_), (X, y + .006, a)]] if a > b_ else [[(X, y - .006, b_), (X, y - .006, a), (X, y + .006, a), (X, y + .006, b_)]], **sm))
    for z in np.linspace(z0, z1, 7)[1:-1]: vs(z, y0 + .02, y1 - .05)
    hs(2.52, z1 - .05, z0 + .05)
    # personnel door with window and steps, belly lockers
    for z in (3.75, 2.92): vs(z, 1.06, 3.15)
    hs(3.15, 3.75, 2.92); S += [rbox((X - .01, 2.3, 3.10), (X + .01, 2.85, 3.57), .06, **GLASS), rbox((X, 1.95, 2.98), (X + .04, 2.0, 3.14), .012, **CHROME), *[rbox((w - .05, .25 + i * .27, 3.0), (w + .30 - i * .08, .29 + i * .27, 3.68), .01, **ALU) for i in range(3)], rod((w + .30, .27, 2.98), (w + .04, 1.9, 2.98), .014, 8, **ALU), rod((w + .30, .27, 3.70), (w + .04, 1.9, 3.70), .014, 8, **ALU)]
    lk = [(2.05, 1.0), (.95, -.1), (-.15, -1.2), (-1.25, -2.2)]; S.append(rbox((1.0, .40, -2.25), (w - .005, 1.02, 2.10), .02, **m_(GREY if style == 'b' else (.09, .092, .095), R=.45)))
    for a, b_ in lk: X = w; vs(a, .44, .99); vs(b_, .44, .99); hs(.44, a, b_); S += [rbox((w - .004, .62, (a + b_) / 2 - .07), (w + .012, .72, (a + b_) / 2 + .07), .01, **PLAST), rbox((w - .003, .64, (a + b_) / 2 - .05), (w + .022, .665, (a + b_) / 2 + .05), .006, **CHROME)]
    S.append(rbox((1.0, .40, -7.9), (w - .005, 1.02, -6.15), .02, **m_((.09, .092, .095), R=.45)))
    for z in np.arange(-7.8, 5., 1.6): S += [rbox((w - .002, 1.045, z), (w + .014, 1.075, z + .10), .006, **m_((.62, .24, .02), R=.2))]
    S += [quads([[(w + .006, 1.09, a + .14), (w + .006, 1.09, a), (w + .006, 1.12, a), (w + .006, 1.12, a + .14)]], **m_((.75, .6, .08), R=.3)) for a in np.arange(-8.4, 4.9, .30)]
    for z in (-2.95, -4.25, -5.55): S += [wheel(z, .50, .385, dish=.05, x=1.25)]; a = np.linspace(.25, np.pi - .25, 9); S.append(both(quads([[(1.26, .5 + .56 * np.sin(p), z + .56 * np.cos(p)), (1.26, .5 + .56 * np.sin(q_), z + .56 * np.cos(q_)), (.84, .5 + .56 * np.sin(q_), z + .56 * np.cos(q_)), (.84, .5 + .56 * np.sin(p), z + .56 * np.cos(p))] for p, q_ in zip(a[:-1], a[1:])], **PLAST)))
    S += [rod((.95, .06, 2.45), (.95, 1.02, 2.45), .055, 8, **PLAST), rbox((.83, .02, 2.33), (1.07, .06, 2.57), .01, **PLAST), rbox((.55, .78, -8.3), (.65, 1.03, 4.6), .01, **PLAST), rbox((.86, .30, -6.32), (1.25, .75, -6.31), .004, **PLAST)]
    # rear: tail lift in two leaves, frame, lamps, bumper
    Zr = z0 - .012; r = lambda xa, xb, ya, yb, k, d=.0: quads([[(xa, ya, Zr - d), (xb, ya, Zr - d), (xb, yb, Zr - d), (xa, yb, Zr - d)][::-1]], **k)
    S += [rbox((w - .07, 1.0, z0 - .03), (w, y1, z0 + .02), .012, **ALU), rbox((.06, 1.10, z0 - .035), (w - .09, 2.46, z0), .012, **m_((.32, .33, .34), M=.6, R=.4)), rbox((.06, 2.50, z0 - .03), (w - .09, 3.90, z0), .012, **m_(WHITE, R=.3)), rbox((w - .20, 1.02, z0 - .05), (w - .12, 3.95, z0 - .02), .01, **ALU)]
    S += [rbox((.05, y, z0 - .042), (w - .10, y + .03, z0 - .03), .004, **ALU) for y in (1.4, 1.75, 2.1)]; S += [rbox((.62, .72, z0 - .02), (1.22, .92, z0 + .10), .03, **PLAST), *[rod((x, .82, z0 - .02), (x, .82, z0 - .035), .068, 16, **k) for x, k in ((.76, m_((.32, .01, .008), R=.12)), (.92, m_((.55, .16, .02), R=.14)), (1.08, m_((.32, .01, .008), R=.12)))], rbox((w - .14, 3.86, z0 - .03), (w - .04, 3.93, z0 - .015), .01, **m_((.32, .01, .008), R=.12))]
    S += [quads([[(a, .60, z0 - .021), (a + .14, .60, z0 - .021), (a + .14, .66, z0 - .021), (a, .66, z0 - .021)][::-1]], **m_((.45, .02, .015) if i % 2 else (.8, .8, .8), R=.3)) for i, a in enumerate(np.arange(.10, 1.1, .14))]
    o += mirror2(S); o += [rbox((-1.25, .52, z0 - .015), (1.25, .69, z0 + .06), .02, **ALU), rbox((-w, y1 - .02, z0), (w, y1 + .015, z1), .02, **m_((.62, .63, .64), R=.5)), rbox((-.9, .85, 3.0), (.9, 1.02, 4.9), .02, **PLAST), strip(plate('SN23 RCE', True, (0, .82, z0 - .03)))]
    o += [rbox((-1.0, 2.2, z1), (1.0, 3.6, z1 + .30), .06, **m_(WHITE, R=.35)), *[rod((x, 1.5, z1 + .05), (x * 2.2, 1.35, 5.55), .02, 6, **m_(c, R=.5)) for x, c in ((-.15, (.4, .02, .02)), (0, BLACK), (.15, (.02, .1, .4)))]]
    return o
def lorry(style): return join([strip(p) for p in tractor() + trailer_(style)])
def outward(p, sel, c):
    """single sheets chosen by sel (one value per triangle) face away from c"""
    F = p['F']; g = np.cross(p['V'][F[:, 1]] - p['V'][F[:, 0]], p['V'][F[:, 2]] - p['V'][F[:, 0]]); f = sel & ((g * (p['V'][F].mean(1) - c)).sum(1) < 0); p['N'][np.unique(F[f])] *= -1; p['F'][f] = F[f][:, ::-1]; return p
def cloth(K, nu, nv, sag=.06, **k):
    """sheet between four corners that hangs a little; seen from both sides"""
    K = np.asarray(K, float); u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); u, v = u.ravel()[:, None], v.ravel()[:, None]; V = (K[0] * (1 - u) + K[1] * u) * (1 - v) + (K[3] * (1 - u) + K[2] * u) * v; V[:, 1] -= (sag * 16 * u * (1 - u) * v * (1 - v))[:, 0]; i = np.array([a * (nv + 1) + b for a in range(nu) for b in range(nv)]); n = nv + 1; F = np.vstack([np.c_[i, i + n, i + n + 1], np.c_[i, i + n + 1, i + 1]]); return both(part(V, F, **k))
def awning():
    """beside a lorry: x from the trailer's side (0) out to 5.6 m, z along it, 10 m"""
    o = []; W, D, y0, y1 = 10., 5.6, 3.5, 2.65; h = lambda x: y0 + (y1 - y0) * x / D; f = m_((.70, .71, .72), R=.75); Z = np.linspace(-5, 5, 5)
    for a, b in zip(Z[:-1], Z[1:]): o.append(cloth([(0, y0, b), (D, y1, b), (D, y1, a), (0, y0, a)], 8, 6, .05, **f)); o.append(both(quads([[(D + .012, y1 - .42, b), (D + .012, y1 - .42, a), (D + .012, y1 + .01, a), (D + .012, y1 + .01, b)]], **PAINT)))
    for z in Z: o += [rod((0, y0 - .05, z), (D, y1 - .04, z), .03, 8, **ALU), rod((D - .03, -.35, z), (D - .03, y1 - .03, z), .035, 8, **ALU), rbox((D - .16, -.02, z - .13), (D + .10, .02, z + .13), .008, **m_(BLACK, R=.7)), rbox((D - .12, .02, z - .10), (D + .06, .14, z + .10), .02, **m_((.25, .02, .02), R=.6))]
    o += [rod((D - .03, y1 - .04, -5), (D - .03, y1 - .04, 5), .03, 8, **ALU), rod((.02, y0 - .05, -5), (.02, y0 - .05, 5), .03, 8, **ALU), rod((2.8, h(2.8) - .06, -5), (2.8, h(2.8) - .06, 5), .022, 8, **ALU)]
    for z in (-5., 5.):         # end walls with clear windows
        for a, b in ((0, 1.87), (1.87, 3.73), (3.73, 5.6)):
            o += [both(quads([[(a, -.3, z), (b, -.3, z), (b, 1.0, z), (a, 1.0, z)]], **f)), both(quads([[(a, 2.0, z), (b, 2.0, z), (b, h(b) - .03, z), (a, h(a) - .03, z)]], **f)), both(quads([[(a, 1.0, z), (a + .22, 1.0, z), (a + .22, 2.0, z), (a, 2.0, z)], [(b - .22, 1.0, z), (b, 1.0, z), (b, 2.0, z), (b - .22, 2.0, z)]], **f)), both(quads([[(a + .22, 1.0, z), (b - .22, 1.0, z), (b - .22, 2.0, z), (a + .22, 2.0, z)]], **m_((.16, .18, .19), R=.06)))]
        o.append(both(quads([[(0, 0, z), (5.6, 0, z), (5.6, .12, z), (0, .12, z)]], **m_(DARK, R=.8))))
    for s, zz in (((-5., -2.5), 0), ((2.5, 5.), 0)): a, b = s; o += [cloth([(D, -.3, b), (D, -.3, a), (D, y1, a), (D, y1, b)], 6, 4, 0, **f)]
    F = [rbox((.15, -.01, -4.9), (D - .12, .012, 4.9), .004, **m_((.055, .057, .06), R=.55))]; F += [quads([[(x, .0135, -4.9), (x, .0135, 4.9), (x + .012, .0135, 4.9), (x + .012, .0135, -4.9)]], **m_((.02, .02, .02), R=.7)) for x in np.arange(.65, 5.4, .5)] + [quads([[(.15, .0136, z), (.15, .0136, z + .012), (D - .12, .0136, z + .012), (D - .12, .0136, z)]], **m_((.02, .02, .02), R=.7)) for z in np.arange(-4.4, 4.9, .5)]; o += F
    # benches and tyres along the trailer, a jack and stands
    for z, c in ((-4.2, PAINT), (-3.45, PAINT), (-2.7, PAINT), (3.4, PAINT)):
        o += [rbox((.20, .10, z - .34), (.75, .96, z + .34), .015, **c), rbox((.18, .96, z - .36), (.77, .99, z + .36), .008, **ALU)] + [rbox((.75, y, z - .30), (.765, y + .10, z + .30), .006, **m_((.06, .06, .065), R=.4)) for y in (.16, .29, .42, .55, .68, .81)] + [rod((x, .0, z + s), (x, .10, z + s), .045, 8, **PLAST) for x in (.27, .68) for s in (-.27, .27)]
    for i, (z, n) in enumerate(((-1.6, 4), (-.9, 4), (-.2, 3))): o += [glb.moved(lathe([(0, .19, STEELM), (0, .24, m_(RUBBER, R=.9)), (.01, .305, m_(RUBBER, R=.9)), (.03, .32, m_(RUBBER, R=.85)), (.19, .32, m_(RUBBER, R=.9)), (.215, .305, m_(RUBBER, R=.9)), (.22, .24, m_(RUBBER, R=.9)), (.21, .19, STEELM), (.15, .17, STEELM), (.14, .001, None)], 28), (-.0, 0, 0), np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])) for _ in range(1)]; t = o.pop(); o += [glb.moved(t, (.55, .235 * j + .01, z)) for j in range(n)]
    p = join([strip(q) for q in o]); p = outward(p, (np.abs(np.abs(p['V'][p['F']][:, :, 2]) - 5) < 1e-4).all(1) | (np.abs(p['V'][p['F']][:, :, 0] - D) < 1e-4).all(1), np.array([2.8, 1.5, 0])); p['L'][(p['V'][:, 0] < D - .15) & (np.abs(p['V'][:, 2]) < 4.95) & (p['N'][:, 1] < .999) | (p['V'][:, 1] < 1.2) & (p['V'][:, 0] < 5.3) & (np.abs(p['V'][:, 2]) < 4.97)] = 1.; p['L'][(p['V'][:, 1] > 2.6) & (p['N'][:, 1] > .5)] = 0; return p
def cartrailer():
    o = []; S = []; G = m_((.36, .37, .38), M=.75, R=.45)
    for s in (0,): S += [rbox((.50, .46, -2.2), (.94, .50, 2.2), .008, **G), rbox((.96, .40, -2.25), (1.0, .56, 2.25), .008, **G), rbox((.46, .40, -2.25), (.49, .54, 2.25), .006, **G)] + [rod((.50, .507, z), (.94, .507, z), .009, 5, **G) for z in np.arange(-2.1, 2.2, .14)]
    S += [rbox((.52, .20, -3.25), (.92, .235, -2.22), .008, rot=rotx(-.24), at=(0, .46, -2.25), **G), wheel(-.42, .28, .165, x=1.23, dish=.02), wheel(.30, .28, .165, x=1.23, dish=.02)]
    a = np.linspace(.1, np.pi - .1, 9); arc_ = lambda c: [(c + .36 * np.cos(t), .30 + .36 * np.sin(t)) for t in a]; L_ = arc_(.30) + arc_(-.42); L_ = [p for i, p in enumerate(L_) if not (8 <= i < 9 and False)]; S.append(both(quads([[(1.25, y0, z0), (1.25, y1, z1), (1.03, y1, z1), (1.03, y0, z0)] for (z0, y0), (z1, y1) in zip(L_[:-1], L_[1:])], **G)))
    S += [rod((.80, .44, 2.2), (.06, .44, 3.35), .04, 8, **G), rbox((.70, .30, -2.32), (1.0, .42, -2.26), .015, **PLAST), rbox((.72, .32, -2.335), (.84, .40, -2.32), .006, **m_((.32, .01, .008), R=.15)), rbox((.86, .32, -2.335), (.97, .40, -2.32), .006, **m_((.55, .16, .02), R=.15))]
    o = mirror2(S) + [rbox((-.95, .34, z - .04), (.95, .42, z + .04), .01, **G) for z in (-2.1, -1.2, -.05, 1.1, 2.1)] + [rod((0, .44, 3.3), (0, .44, 3.7), .035, 8, **G), rbox((-.06, .40, 3.62), (.06, .52, 3.78), .02, **STEELM), rod((.10, .08, 3.35), (.10, .75, 3.35), .03, 8, **ALU), rod((.10, .10, 3.35), (.14, .10, 3.35), .10, 14, **m_(RUBBER, R=.9)), rbox((-.18, .52, 1.75), (.18, .80, 2.15), .02, **m_((.35, .02, .02), R=.4)), strip(plate('SF17 KNH', True, (0, .36, -2.33)))]
    return join([strip(p) for p in o])
def boxtrailer():
    S = [wheel(-.42, .30, .185, x=1.13, dish=.02), wheel(.32, .30, .185, x=1.13, dish=.02), rbox((.80, .30, -2.46), (1.03, .46, -2.40), .015, **PLAST), rbox((.82, .33, -2.475), (.92, .43, -2.46), .006, **m_((.32, .01, .008), R=.15)), rbox((.93, .33, -2.475), (1.02, .43, -2.46), .006, **m_((.55, .16, .02), R=.15)), rod((.7, .44, 2.3), (.05, .44, 3.5), .04, 8, **STEELM)]
    a = np.linspace(.05, np.pi - .05, 9); L_ = [(c + .38 * np.cos(t), .30 + .38 * np.sin(t)) for c in (.32, -.42) for t in a]; S.append(both(quads([[(1.15, y0, z0), (1.15, y1, z1), (.95, y1, z1), (.95, y0, z0)] for (z0, y0), (z1, y1) in zip(L_[:-1], L_[1:])], **PLAST)))
    S += [rbox((1.035, .5, z - .006), (1.041, 2.55, z + .006), .002, **m_((.35, .36, .37), R=.6)) for z in (-1.4, -.4, .6, 1.6)] + [rbox((1.036, 1.35, -2.35), (1.043, 1.75, 2.3), .002, **PAINT), rbox((1.02, .44, -2.4), (1.05, .52, 2.4), .01, **ALU), rbox((1.02, 2.56, -2.4), (1.05, 2.62, 2.4), .01, **ALU), rod((.92, .7, -2.43), (.92, 2.5, -2.43), .014, 6, **CHROME)]
    def f(p): x, y, z = p.T; return smax(box(p, (0, 1.54, 0), (1.04, 1.06, 2.42), .06), z - (2.42 - .55 * np.clip(y - 1.3, 0, 9) ** 1.6 * .55), .08)
    V, N, F = mc(f, [-1.2, .3, -2.6], [1.2, 2.8, 2.6], .06); o = [part(V, F, N, **m_(WHITE, R=.32)), rbox((-.95, .55, -2.44), (.95, 2.48, -2.415), .01, **m_((.6, .61, .62), R=.4)), *mirror2(S), rod((0, .44, 3.4), (0, .44, 3.75), .035, 8, **STEELM), rod((.1, .06, 3.3), (.1, .8, 3.3), .03, 8, **ALU), rod((.1, .1, 3.3), (.14, .1, 3.3), .10, 14, **m_(RUBBER, R=.9)), strip(plate('SK71 BHO', True, (0, .58, -2.45)))]; return join([strip(p) for p in o])
def shelter_():
    """pop-up shelter 6 x 4.5 m"""
    o = []; W, D, h, t = 3., 2.25, 2.2, 3.25; K = [(-W, D), (W, D), (W, -D), (-W, -D)]
    for (x0, z0), (x1, z1) in zip(K, K[1:] + K[:1]):
        n = 10; u = np.linspace(0, 1, n + 1); L = [np.array([x0 + (x1 - x0) * a, h, z0 + (z1 - z0) * a]) for a in u]; T_ = np.array([0, t, 0])
        for a, b in zip(L[:-1], L[1:]): m0, m1 = a * .5 + T_ * .5 - [0, .10, 0], b * .5 + T_ * .5 - [0, .10, 0]; o += [both(quads([[a, b, m1, m0]], **PAINT)), both(quads([[m0, m1, T_, T_]], **PAINT)), both(quads([[a - [0, .30 + .03 * np.sin(a[0] * 9 + a[2] * 9), 0], b - [0, .30 + .03 * np.sin(b[0] * 9 + b[2] * 9), 0], b, a]], **PAINT))]
        o += [rod((x0, -.3, z0), (x0, h, z0), .028, 6, **ALU), rod((x0, h - .1, z0), (x1, h - .1, z1), .016, 6, **ALU), rbox((x0 - .14, 0, z0 - .14), (x0 + .14, .12, z0 + .14), .03, **PLAST)]; k = 3
        for i in range(k): a, b = np.array([x0, 0, z0]) + np.array([x1 - x0, 0, z1 - z0]) * i / k, np.array([x0, 0, z0]) + np.array([x1 - x0, 0, z1 - z0]) * (i + 1) / k; o += [rod(a + [0, h - .1, 0], b + [0, h - .55, 0], .011, 5, **ALU), rod(a + [0, h - .55, 0], b + [0, h - .1, 0], .011, 5, **ALU)]
    o += [cloth([(-W, .02, -D), (W, .02, -D), (W, h, -D), (-W, h, -D)], 8, 4, 0, **PAINT)]
    for x in (-1.6, .4): o += [rbox((x, .70, -1.9), (x + 1.8, .74, -1.2), .01, **m_((.62, .60, .56), R=.5))] + [rod((x + a, 0, z), (x + a, .70, z), .014, 6, **ALU) for a in (.1, 1.7) for z in (-1.8, -1.3)]
    p = join([strip(q) for q in o]); p = outward(p, (np.abs(p['V'][p['F']][:, :, 2] + D) < 1e-3).all(1), np.array([0, 1.5, 0])); p['L'][(p['V'][:, 1] < 2.0) & (np.abs(p['V'][:, 0]) < 2.9) & (np.abs(p['V'][:, 2]) < 2.2)] = 1.; return p
def booth():
    """pay booth: dark grey cabin with a sliding window, door, sill, lamp and roof with a drip edge; the window looks to +z"""
    o = [rbox((-1.1, .0, -1.0), (1.1, .12, 1.0), .01, **PLAST)]; R_ = m_((.028, .031, .034), R=.42); c = rbox((-1.08, .12, -.98), (1.08, 2.38, .98), .03, **R_); o.append(c)
    for x in np.arange(-1.0, 1.01, .20): o += [rbox((x - .012, .14, s * .98 - .008), (x + .012, 2.36, s * .98 + .008), .004, **R_) for s in (-1, 1)]
    for z in np.arange(-.9, .91, .20): o += [rbox((s * 1.08 - .008, .14, z - .012), (s * 1.08 + .008, 2.36, z + .012), .004, **R_) for s in (-1, 1)]
    w = m_(WHITE, R=.35)
    def win(x0, x1, y0, y1, f): return [f(rbox((x0 - .05, y0 - .05, 0), (x1 + .05, y0, .035), .008, **w)), f(rbox((x0 - .05, y1, 0), (x1 + .05, y1 + .05, .035), .008, **w)), f(rbox((x0 - .05, y0, 0), (x0, y1, .035), .008, **w)), f(rbox((x1, y0, 0), (x1 + .05, y1, .035), .008, **w)), f(rbox(((x0 + x1) / 2 - .02, y0, 0), ((x0 + x1) / 2 + .02, y1, .03), .008, **w)), f(quads([[(x0, y0, .012), (x1, y0, .012), (x1, y1, .012), (x0, y1, .012)]], **GLASS))]
    o += win(-.80, .80, 1.05, 1.95, lambda p: glb.moved(p, (0, 0, .985))); o += win(-.55, .55, 1.1, 1.9, lambda p: glb.moved(p, (1.085, 0, 0), roty(np.pi / 2))); o += win(-.55, .55, 1.1, 1.9, lambda p: glb.moved(p, (-1.085, 0, 0), roty(-np.pi / 2)))
    o += [rbox((-.95, .96, .98), (.95, 1.0, 1.26), .01, **ALU), rbox((-.42, .14, -1.01), (.42, 2.12, -.985), .01, **w), rbox((.28, 1.05, -1.05), (.36, 1.09, -1.0), .01, **CHROME), rbox((-1.28, 2.38, -1.20), (1.28, 2.50, 1.38), .025, **w), rbox((-1.30, 2.36, -1.22), (1.30, 2.40, 1.40), .01, **ALU), rbox((-.18, 2.30, 1.12), (.18, 2.37, 1.26), .02, **m_((.8, .8, .75), R=.3)), rbox((-.75, 2.06, 1.0), (.75, 2.28, 1.02), .01, **m_((.75, .75, .72), R=.4))]
    return join([strip(p) for p in o])
def ph(name, h=None, k=1., n=9000, tol=.10, small=.012, tint=None):
    """a Poly Haven model with its picture worked into the corners"""
    import json as J; d = '/tmp/claude-0/s/355479576542/scratchpad/ph/' + name + '/'; j = J.load(open(d + name + '.gltf')); b = open(d + j['buffers'][0]['uri'], 'rb').read(); s = Src.__new__(Src); s.j, s.b, s.items, s._im = j, b, [], {}
    for r in j['scenes'][j.get('scene', 0)]['nodes']: s.go(r, np.eye(4), '')
    o = []
    for q in s.items:
        m = j['materials'][q['mat']]; pb = m['pbrMetallicRoughness']; t = pb['baseColorTexture']['index']; im = cv2.imread(d + os.path.normpath(j['images'][j['textures'][t]['source']]['uri'])).astype(np.float32)[:, :, ::-1] / 255; im = np.dstack([im, np.ones(im.shape[:2], np.float32)]).astype(np.float32); V, F, N, uv, c = refine(q['V'] * k, q['F'], nz(q['N']), q['uv'], im, tol=tol, small=small, rounds=5); C = lin(c[:, :3]); o.append(part(V, F, N, C=np.clip(C, 0, 1), R=.65))
    p = join(o); p['V'] = p['V'] * ([.8, 1, .62] if 'picnic' in name else 1); p['V'] -= [np.mean([p['V'][:, 0].min(), p['V'][:, 0].max()]), p['V'][:, 1].min(), np.mean([p['V'][:, 2].min(), p['V'][:, 2].max()])]; return p
# parts of buildings: one metre wide and high, stretched to size where they are used (props.py); z = out of the wall
def fitting(kind, l):
    GLASS = m_((.44, .48, .51), M=1, R=.05)
    bx = (lambda a, b, **k: rbox(a, b, .008, **k)) if l == 0 else (lambda a, b, **k: slab(a, b, **k)); w = m_(WHITE, R=.35); dk = m_((.055, .057, .06), R=.4); f = dk if kind.startswith('wind') else w; o = []
    pane = lambda a, b, z, **k: quads([[(a[0], a[1], z), (b[0], a[1], z), (b[0], b[1], z), (a[0], b[1], z)]], **k)
    if kind[:3] == 'win' or kind == 'glaz':
        t = .055 if kind != 'glaz' else .07; o += [bx((-.5, 1 - t, 0), (.5, 1, .055), **f), bx((-.5, 0, 0), (.5, t, .055), **f), bx((-.5, t, 0), (-.5 + t, 1 - t, .055), **f), bx((.5 - t, t, 0), (.5, 1 - t, .055), **f), pane((-.5 + t, t), (.5 - t, 1 - t), .012, **GLASS)]
        if l < 2: o.append(bx((-.53, -.035, 0), (.53, .004, .105), **f))
        if kind[:4] == 'winw': o.append(bx((-.025, t, 0), (.025, 1 - t, .045), **f))
        if kind[-1] == 'b': o += [pane((-.5 + t, .58), (-.03, 1 - t), .0135, **m_((.42, .41, .38), R=.5)), pane((.03, .58), (.5 - t, 1 - t), .0135, **m_((.42, .41, .38), R=.5))] if kind[:4] == 'winw' else [pane((-.5 + t, .5), (.5 - t, 1 - t), .0135, **m_((.42, .41, .38), R=.5))]
        if l == 0: o += [bx((.06, t, .012), (.44, t + .028, .03), **f), bx((.06, 1 - t - .028, .012), (.44, 1 - t, .03), **f), bx((.05, .42, .03), (.07, .54, .05), **PLAST)] if kind[:4] == 'winw' else []
    elif kind == 'door':
        o += [bx((-.5, 0, 0), (-.45, 1, .07), **w), bx((.45, 0, 0), (.5, 1, .07), **w), bx((-.45, .97, 0), (.45, 1, .07), **w), bx((-.45, .77, 0), (.45, .80, .06), **w), pane((-.45, .80), (.45, .97), .014, **GLASS), bx((-.45, .0, 0), (.20, .77, .04), **PAINT), pane((-.34, .42), (.09, .71), .042, **GLASS), bx((.20, 0, 0), (.23, .77, .06), **w), pane((.23, .0), (.45, .77), .014, **GLASS), bx((-.55, -.02, 0), (.55, .012, .55), **m_((.30, .30, .29), R=.9))]
        if l < 2: o += [bx((.10, .34, .04), (.13, .46, .085), **CHROME), bx((-.42, .03, .04), (.17, .10, .046), **ALU), bx((-.10, 1.03, 0), (.10, 1.09, .13), **m_((.75, .75, .70), R=.3))]
    elif kind == 'steeldoor':
        o += [bx((-.5, 0, 0), (-.44, 1, .06), **ALU), bx((.44, 0, 0), (.5, 1, .06), **ALU), bx((-.44, .97, 0), (.44, 1, .06), **ALU), bx((-.44, .01, 0), (.44, .97, .035), **PAINT)]
        if l < 2: o += [bx((.30, .46, .035), (.40, .485, .09), **CHROME), bx((-.40, .03, .035), (.40, .13, .040), **ALU), bx((-.16, 1.05, 0), (.16, 1.11, .13), **m_((.75, .75, .70), R=.3)), bx((-.12, .66, .035), (.12, .76, .039), **m_((.55, .40, .02), R=.4))]
    elif kind == 'roller':
        o += [bx((-.5, 0, 0), (-.465, 1, .10), **ALU), bx((.465, 0, 0), (.5, 1, .10), **ALU), bx((-.52, .93, 0), (.52, 1.03, .26), **ALU)]; n = 26 if l == 0 else 13 if l == 1 else 1
        for i in range(n): a, b = .93 * i / n, .93 * (i + 1) / n; o += [quads([[(-.465, a, .05), (.465, a, .05), (.465, b, .025), (-.465, b, .025)], [(-.465, b, .025), (.465, b, .025), (.465, b, .05), (-.465, b, .05)]], **PAINT)] if n > 1 else [pane((-.465, 0), (.465, .93), .045, **PAINT)]
        o.append(bx((-.465, 0, .02), (.465, .035, .075), **PLAST))
    return join([strip(p) for p in o])
def slab(a, b, **k):
    (x0, y0, z0), (x1, y1, z1) = a, b; return quads([[(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]], **k)
FITTINGS = ['winw', 'winwb', 'wind', 'windb', 'glaz', 'door', 'steeldoor', 'roller']
def fittings():
    for k in FITTINGS:
        r = []
        for l in range(3): p = fitting(k, l); occ = trimesh.Trimesh(p['V'], p['F'], process=False); back = trimesh.Trimesh([[-3, -3, 0], [3, -3, 0], [3, 3, 0], [-3, 3, 0]], [[0, 1, 2], [0, 2, 3]], process=False); r.append(bake(p, trimesh.util.concatenate([occ, back]), 64, dist=.5, ground=False, floor=.25)); r[-1]['A'] = np.clip(r[-1]['A'] * 1.25, 0, 1)
        pickle.dump(dict(L=.3, w=1., h=1., lods=r + [r[2]]), open(OUT + k + '.pkl', 'wb')); print(k, [len(x['F']) for x in r])
THINGS = {'lorry-a': lambda: lorry('a'), 'lorry-b': lambda: lorry('b'), 'lorry-c': lambda: lorry('c'), 'awning': awning, 'cartrailer': cartrailer, 'boxtrailer': boxtrailer, 'shelter': shelter_, 'booth': booth, 'picnic': lambda: ph('wooden_picnic_table'), 'generator': lambda: ph('portable_generator'), 'chest': lambda: ph('metal_tool_chest'), 'chair': lambda: ph('plastic_monobloc_chair_01'), }
BUDGET = {'lorry-a': (60000, 14000, 2600, 420), 'lorry-b': (60000, 14000, 2600, 420), 'lorry-c': (60000, 14000, 2600, 420), 'awning': (22000, 7000, 1400, 260), 'cartrailer': (16000, 5000, 900, 160), 'boxtrailer': (16000, 5000, 900, 160), 'shelter': (12000, 4500, 900, 160), 'booth': (12000, 3500, 700, 120)}
def thing(id):
    b = THINGS[id](); n = BUDGET.get(id, (8000, 2500, 500, 80)); occ = trimesh.Trimesh(b['V'], b['F'], process=False); r = []; f = id.startswith('lorry')
    hid = len(b['F']) > n[0] and not f; b = take(b, seen(b['V'], b['F'], 90, .02 if f else .006, -.2)) if f else b; b['V'], b['F'], att = split_long(b, 1.2 if f else .8)
    for k, a in att.items(): b[k] = a
    b = bake(b, occ, 64, dist=1.4, floor=.05)
    if id in ('awning', 'shelter'): k = (b['L'] < .5) & (b['R'] > .7) | (b['P'] > .5); b['A'][k] = np.maximum(b['A'][k], .72)      # cloth lets light through
    print(id, len(b['F']), end=' ')
    r.append(b if len(b['F']) < n[0] else thin(b, n[0], .0012, .03, .05)); r.append(thin(b, n[1], .008, .02, .05, .002))
    for k, e in ((n[2], .03), (n[3], .10)): r.append(thin(b, k, e, .012, .06, .008))
    pickle.dump(dict(L=float(np.ptp(b['V'][:, 2])), w=float(np.ptp(b['V'][:, 0])), h=float(b['V'][:, 1].max()), lods=r), open(OUT + id + '.pkl', 'wb')); print([len(x['F']) for x in r], np.ptp(b['V'], 0).round(2), flush=True)
def split_long(b, m):
    """long triangles are cut so that stored shade has corners to live in"""
    V, F = b['V'], b['F']; ks = ['N', 'C', 'P', 'M', 'R', 'L', 'A', 'U']; A = [b[k] for k in ks]
    for _ in range(5):
        L = np.stack([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 1); k = L > m
        if not k.any(): break
        V, F, A = split_edges(V, F, k, A)
    return V, F, dict(zip(ks, A))
def looks(ids, out, l, views, C=(.02, .09, .30)):
    ims = []
    for id in ids:
        d = pickle.load(open(OUT + id + '.pkl', 'rb')); x = dict(d['lods'][l]); x['L'] = x['L'] * 0; sc = rt.Scene([x], C, [], paintM=.2)
        for v in views: ims.append(rt.render(sc, rt.camera(*v, 720, 405), 1.5))
    ims += [ims[0] * 0] * (-len(ims) % 2); cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 2]) for i in range(0, len(ims), 2)]))
if __name__ == '__main__':
    if sys.argv[1] == 'fit': fittings()
    elif sys.argv[1] == 'part':
        for i in sys.argv[2:]: thing(i)
    else: looks(sys.argv[3].split(','), sys.argv[2], int(sys.argv[4]), [eval(v) for v in sys.argv[5:]])
