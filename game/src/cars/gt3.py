"""Porsche 911 GT3, type 992. python gt3.py [quick | zoom]"""
import sys
from lib.kit import *; from lib import wheels as W; from lib.form import *; from lib import cabin as CB; from gryaris import slab
K = Kit('gt3', ('mask', 'drlamp', 'drl', 'mark', 'mark_l', 'lipf', 'brk', 'diff', 'bar')); WB = K.wb; SP = K.SP
BOT = np.array(((-2.4, .24), (-2.0, .20), (-1.6, .14), (1.6, .115), (2.3, .115)))
def dent(p):
    """the bonnet falls away into the two air outlets"""
    x, z = np.abs(p[:, 0]), p[:, 2]; t = np.clip((z - 1.50) / .52, 0, 1); a = .125 + .015 * (1 - t); b = .375 + .05 * (1 - t); zf = 2.045 - .12 * (x - .11); return .023 * t ** 1.6 * sm((x - a + .012) / .024) * sm((b + .012 - x) / .024) * sm((zf - z) / .06) * (p[:, 1] > .45)
def shape(c, p):
    y, z = p[:, 1], p[:, 2]; F = flare(c, WB / 2, -WB / 2, .34, .36); s, t, f, r = basic(c, p, F); low = smax(smax(s, t, np.interp(z, [-2., .3, 1.2, 1.9], [.10, .07, .14, .14])), smax(f, r, .001), .05); a, b = cabin(c, p, False, 2.5); cab = smax(smax(a, b, .09), .74 - y, .05); cab = smax(cab, -(z + 2.12), .05); return smax(smin(low, cab, .06), np.interp(z, BOT[:, 0], BOT[:, 1]) - y, .015) + dent(p)
sk = K.form(shape); f = sk.f; XW = ([-1.9, -1.568, -1.187, -.86], [.448, .459, .480, .473])
DARK = (.020, .021, .023)
def spokes(R):
    e = np.radians(17.); q = [(.030, .017, .0095), (.118, .0165, .0085), (R * np.cos(e) * .62, R * np.sin(e) * .50, .0082), (R * np.cos(e), R * np.sin(e), .0088)]; C = np.array([(a, b) for a, b, _ in q]); w = np.array([a for *_, a in q]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; P = np.vstack([C + N * w[:, None], (C - N * w[:, None])[::-1]]); return [P, W.mirrored(P), np.array([(.112, -.022), (.146, -.030), (.146, .030), (.112, .022)])]
def rimmed(lod, R, w, rim, x, disc):
    n = (72, 32)[lod]; p = [W.tyre(R, w, rim, n, 1 - lod), W.face(W.sector(spokes(rim + .002), 5, .1), lambda r: x + .018 * np.clip(r / rim, 0, 1) ** 2 - .012 * np.exp(-(r / .07) ** 2), .02, rim + .002, .058, h=(.0045, .012)[lod], bevel=(.005, .004)[lod], bevd=.005, depth=(.042, .03)[lod], fold=5, col=DARK, n=(3100, 640)[lod], M=.5, R=.30), W.barrel(rim + .004, x + .022, -.12, (64, 28)[lod], col=DARK), W.disc(disc, .034, .0, (44, 14)[lod])]
    if lod == 0: p += [W.cap_(x - .004, .046, 32, col=(.012, .012, .013), M=.4, h=.020), W.bolts(.034, 10, x + .012, .1, s=.005, h=.004, col=(.05, .05, .05))]
    return join(p)
def wheel(lod): return rimmed(lod, SP['radiusF'], .255, .254, .085, .204)
def wheelr(lod): return rimmed(lod, SP['radiusR'], .315, .2667, .105, .195)
def prism(poly, x0, th, m, holes=(), xf=None):
    """upright plate: outline (z, y), thickness th about x0; xf(z, y) adds to x"""
    import mapbox_earcut as ec; R = [np.asarray(q, float) for q in (poly, *holes)]; V = np.vstack(R); F = ec.triangulate_float64(V, np.cumsum([len(q) for q in R]).astype(np.uint32)).reshape(-1, 3).astype(int); X = x0 + (xf(V[:, 0], V[:, 1]) if xf else np.zeros(len(V))); o = []; P = lambda s: np.c_[X + s * th / 2, V[:, 1], V[:, 0]]
    for s in (1, -1): o.append(orient(part(P(s), F, np.tile([s, 0, 0.], (len(V), 1)), **mat(m))))
    k = 0
    for q in R:
        n = len(q); i = k + np.arange(n); j = k + (np.arange(n) + 1) % n; k += n; A, B = P(1), P(-1); d = V[j] - V[i]; ar = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]); nn = np.c_[np.zeros(n), -d[:, 0], d[:, 1]] * np.sign(ar) * (1 if q is R[0] else -1); nn = nz(nn); t = np.arange(n); o.append(orient(part(np.vstack([A[i], A[j], B[j], B[i]]), np.vstack([np.c_[t, t + n, t + 2 * n], np.c_[t, t + 2 * n, t + 3 * n]]), np.vstack([nn] * 4), **mat(m))))
    return join(o)
def rounded(P, r, n=4):
    """polygon with round corners"""
    P = np.asarray(P, float); o = []
    for a, b, c in zip(np.roll(P, 1, 0), P, np.roll(P, -1, 0)): u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(r, lu * .45, lv * .45); s, e = b + u / lu * k, b + v / lv * k; t = np.linspace(0, 1, n)[:, None]; o.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    return np.vstack(o)
def loft(S, m):
    """skin through closed sections of equal length"""
    S = np.asarray(S, float); a, n = S.shape[:2]; V = S.reshape(-1, 3); F = []
    for i in range(a - 1): j = np.arange(n); k = (j + 1) % n; F += [np.c_[i * n + j, i * n + k, i * n + n + j], np.c_[i * n + k, i * n + n + k, i * n + n + j]]
    F = np.vstack(F); p = part(V, F, None, **mat(m)); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); mid = S.mean(1); out = np.einsum('ij,ij->', g, V[F].mean(1) - np.repeat(mid[:-1], 2 * n, 0).reshape(-1, 3)[:len(F)])
    if out < 0: F = F[:, ::-1]; p = part(V, F, None, **mat(m))
    return p
def wing(c):
    t = np.linspace(0, 1, 10) ** 1.4; th = .055 * (1.48 * np.sqrt(t) - .63 * t - 1.76 * t ** 2 + 1.42 * t ** 3 - .51 * t ** 4); cam = -.035 * 4 * t * (1 - t) * .8; up, lo = np.c_[t, cam + th], np.c_[t, cam - th]; Q = np.vstack([up, lo[1:-1][::-1]]); S = []
    for x in np.linspace(-.632, .632, 15): e = abs(x) / .632; zl, zt = -1.775 - .03 * e * e, -2.105 + .035 * e ** 3; yl, yt = 1.040 + .012 * e * e, 1.083 + .010 * e * e; ch = np.array([zt - zl, yt - yl]); u = np.array([-ch[1], ch[0]]) * -1; S.append(np.c_[np.full(len(Q), x), yl + Q[:, 0] * ch[1] + Q[:, 1] * u[1], zl + Q[:, 0] * ch[0] + Q[:, 1] * u[0]])
    c.add(loft(S, 'paint'), None, True)
    E = rounded([(-1.725, .943), (-1.79, 1.092), (-2.085, 1.114), (-2.075, 1.045), (-1.90, .930)], .018); c.half.append(prism(E, .660, .012, 'black', xf=lambda z, y: (z + 1.9) * .13))
    A = [(-1.655, .93), (-1.70, 1.02), (-1.755, 1.120), (-1.80, 1.146), (-2.02, 1.150), (-2.05, 1.125), (-2.045, 1.075), (-1.99, 1.075), (-1.97, 1.110), (-1.875, 1.112), (-1.81, 1.005), (-1.795, .85), (-1.655, .85)]; H = [(-1.725, .985), (-1.785, 1.105), (-1.835, 1.110), (-1.785, 1.02), (-1.765, .985)]
    c.half.append(prism(rounded(A, .02), .455, .013, 'black', holes=(rounded(H, .012),)))
def lip(c):
    """fixed tail spoiler: the deck carries on to a raised edge"""
    tip = lambda x: -2.205 + .30 * x * x + .9 * soft(x - .42, .03) ** 2; T = lambda x, z: .872 + .10 * soft(-1.95 - z, .03) - .55 * soft(x - .44, .04) ** 2 - .004
    def g(p): x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; t = T(x, z); d = smax(y - t, t - .022 - .30 * soft(z - tip(x), .01) - y, .008); d = smax(d, tip(x) - z, .010); d = smax(d, x - .60, .02); return smax(d, z + 1.90, .003)
    c.solid(g, (-.70, .70, -2.24), (.70, .94, -1.86), .0065, 'paint', 1000, True, wn=.02)
def crest(c, P, n):
    """the shield on the bonnet: gold edge, two gold quarters, two striped red and black, a small gold shield in the middle, the name across the top"""
    from shapely.geometry import Polygon, box as B; from shapely.ops import unary_union; from lib.plate import tri
    out = lambda k: Polygon(curve(np.array([(-.5, .55), (0, .62), (.5, .55), (.46, -.08), (.26, -.42), (0, -.62), (-.26, -.42), (-.46, -.08)]) * k * [.052, .062], True, step=.002)); gold = m_((.52, .33, .09), .25, .8); red = m_((.30, .012, .010), .25); blk = m_(.006, .2); q = out(.88); top = B(-1, .0195, 1, 1); mid = out(.36); o = []; g = [out(1.).difference(q), q.intersection(top)]; r = []; k = []
    body = q.difference(top); g += [body.intersection(B(-1, .0, 0, 1)), body.intersection(B(0, -1, 1, 0))]
    for h in (body.intersection(B(0, 0, 1, 1)), body.intersection(B(-1, -1, 0, 0))):
        for t in np.arange(-.04, .04, .0072): r.append(h.intersection(B(-1, t, 1, t + .0036))); k.append(h.intersection(B(-1, t + .0036, 1, t + .0072)))
    ring = out(.42).difference(mid); g = unary_union(g).difference(out(.42)).union(mid); r = unary_union(r).difference(out(.42)); k = unary_union(k).difference(out(.42)).union(ring)
    for s_, m in ((g, gold), (r, red), (k, blk)):
        t = tri(s_ if hasattr(s_, 'geoms') else s_); V = np.c_[t.reshape(-1, 2), np.full(len(t) * 3, .0015)]; F = np.arange(len(V)).reshape(-1, 3); w = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2] < 0; F[w] = F[w][:, ::-1]; o.append(part(V, F, np.tile([0, 0, 1.], (len(V), 1)), **m))
    c.plates.append([place(join(o), P, n), place(join(o), P, n)])
def make():
    S = K.S; front = lambda p: p[:, 2] > .9; cab_ = lambda p: (p[:, 1] > .80) & (p[:, 0] > .3); rear = lambda p: p[:, 2] < -1.2; hz = WB / 2; top = lambda V: nz(grad(sk.f, V))[:, 1]
    c = Car(f, (0, .09, -2.45), (1., 1.32, 2.3), .010); xw = lambda V: np.abs(V[:, 0]) - np.interp(V[:, 2], *XW)
    arch(c, .345, hz - .010, .373, m='paint'); arch(c, .365, -hz - .010, .390, m='paint')
    for n in ('bonnetf', 'bonnets', 'bumperf'): c.gap(S(n, False, front))
    for n in ('doorf', 'doorr', 'sill'): c.gap(S(n, False, lambda p: p[:, 0] > .5), .0022 if n[0] == 'd' else .0014)
    c.gap(S('lid', False, rear)); c.gap(S('bumperr', False, rear), .0015)
    # glass
    c.sink(S('dlo', zone=cab_), .003, m_(.009, .3), 'black', again=True)
    for n, o in (('pane_f', .22), ('pane_r', .45)): i = c.out(S(n, zone=cab_)); c.glaze(i, o, .003)
    i = c.out(S('screen', zone=lambda p: (p[:, 1] > .78) & (p[:, 2] > -.2))); c.glaze(i, .16, .003)
    rz = lambda V: -.835 - .03 * (1 - (V[:, 0] / .47) ** 2)
    rw = lambda V: np.where(V[:, 1] > .8, np.maximum(smax(xw(V), V[:, 2] - rz(V), .07), -1.60 - V[:, 2]), .5); c.mat(lambda V: rw(V) - .001, 'gloss'); i = c.out(lambda V: rw(V) + .022); c.glaze(i, .62, .002)
    dk = lambda V: np.where(V[:, 1] > .8, np.maximum(np.maximum(xw(V), V[:, 2] + 1.600), -1.852 + .05 * (V[:, 0] / .45) ** 2 - V[:, 2] - .02), .5); c.sink(dk, .045, m_(.012, .55), 'black', keep=lambda V: V[:, 0] > -1)
    for x in (.10, .17, .24, .31, .38): c.half.append(tube([[x, .925, -1.61], [x * 1.01, .885, -1.72], [x * 1.02, .850, -1.84]], .006, 5, **mat('black')))
    # front
    c.lamp(S('drlamp', zone=front), .012, wall='black', inner=[(S('drl'), 'drl', 0)])
    c.mat(S('mask', zone=front), 'black'); c.mat(S('lipf', zone=front), 'black'); i = c.sink(S('grille', zone=front), .055, 'void', 'black'); c.grid(i, .030, lambda V: hexgrid(V[:, 1] + .01, V[:, 0] / 1.5, .024, .0016), m_(.020, .35), .010, .010)
    i = c.sink(S('nos', zone=lambda p: p[:, 2] > 1.7), .030, 'void', 'black'); c.grid(i, .014, lambda V: hexgrid(V[:, 2], V[:, 0] / 1.5, .013, .0010), m_(.020, .35), .006, .006)
    mir = m_(.35, .15, .9); c.lamp(S('lamp', zone=front), .030, wall='black', inner=[(S('lamp_in'), m_(.42, .22, .35), 0), (S('lamp_p'), m_(.05, .05, .3), -.006)] + [(S(f'lamp_d{k}'), 'drl', 0) for k in (1, 2, 3, 4)], bowl=m_(.20, .30, .25), lens=.06); strip(c, S('lamp_ring', False, front), .003, m_(.35, .2, .8), -2.)
    c.lamp(S('mark', zone=front), .006, wall='black', inner=[(S('mark_l'), m_((.45, .30, .20), .2, .3, .8), 0)])
    # tail
    c.lamp(S('tail', zone=rear), .012, wall='black', inner=[(S('bar'), m_((.22, .006, .005), .15, 0, .4), 0), (S('brk'), 'brake', 0), (S('ind'), m_((.20, .10, .06), .15, .3, .8), 0)], lens=.12)
    c.sink(S('refl', zone=rear), .004, 'tailred', 'black'); c.mat(S('mesh', zone=rear), 'black'); c.mat(S('diff', zone=rear), 'black')
    c.mat(lambda V: V[:, 1] - np.interp(V[:, 2], [-1.0, -.9, .6, .9], [.176, .176, .158, .15]) + 10 * (np.abs(V[:, 2]) > 1.0), 'black')
    # fittings
    q = slab([(0, 2.232), (.2, 2.220), (.42, 2.170), (.6, 2.080), (.73, 1.985), (.83, 1.865), (.888, 1.70), (.888, 1.585), (.70, 1.60), (0, 1.95)], .082, .112); c.solid(*q, .006, 'black', 520)
    q = slab([(.86, .80), (.905, .74), (.912, .2), (.900, -.4), (.905, -.86), (.80, -.86), (.80, .8)], .102, .132); c.solid(*q, .007, 'black', 260)
    q = slab([(0, -2.330), (.35, -2.302), (.60, -2.205), (.75, -2.03), (.825, -1.80), (.78, -1.70), (0, -2.0)], .195, .258, .02); c.solid(*q, .007, 'black', 420)
    for x in (.16, .30, .44): c.half.append(prism([(-2.31 + .3 * x * x, .205), (-1.95, .205), (-1.95, .150), (-2.22, .150)], x, .010, 'black'))
    wing_mirror(c, (.925, .905, .235), (.092, .062, .070), (.80, .835, .31), low=.30); handle(c, (-.42, .690), .20, h=.030, tilt=.03)
    wiper(c, [(.50, .60), (.645, .04)], (.70, .18)); wiper(c, [(.645, -.02), (.52, -.56)], (.70, -.40))
    P, n = c.on((0, .435), 'front', .024); c.number('GT73 TRK', False, P, np.array([0, .10, .995])); P, n = c.on((0, .50), 'rear', .024); c.number('GT73 TRK', True, P, n)
    P, n = c.on((0, .583), 'front', .006); crest(c, P, n)
    for s, w, y, m in (('PORSCHE', .034, .741, m_(.07, .2)), ('GT3', .036, .672, 'gloss')): P, n = c.on((0, y), 'rear', .003); c.add(place(text(s, w, m), P, n), None, True)
    for x in (-.062, .062): pipe(c, (x, .306, -2.335), .046)
    lip(c); wing(c); return c
def CAB(q=1.): return CB.make(hip=(.27, -.32), x=.36, wheel=(.74, .16), dash_=(.80, .50), half=.66, q=q, top=.80, trim=(.03, .03, .032), seats=(.014, .014, .015))
if __name__ == '__main__':
    c = make(); w = (.78, .78, .79)
    if 'zoom' in sys.argv: K.show(c, CAB(), wheel, ['A7256', 'yel', 'rr'], 1., {0: (20, 340, 1020, 860), 1: (150, 420, 1420, 1000), 2: (40, 60, 1340, 1300)}, w, wheelr=wheelr)
    elif 'quick' in sys.argv: K.show(c, CAB(), wheel, ['A7256', 'L', 'rr', 'HL'], paint_=w, wheelr=wheelr)
    else:
        for k, z in (('F', WB / 2), ('R', -WB / 2)): c.half.append(moved(W.caliper(.200 if k == 'F' else .19, 190 if k == 'F' else 20, .0, col=(.62, .36, .004)), (SP['track' + k] / 2, SP['radius' + k], z)))
        finish(c, ROOT + '/../../assets/cars/gt3.glb', CAB(1.4), [wheel(0), wheel(1)], wheelr=[wheelr(0), wheelr(1)], spec=SP)
