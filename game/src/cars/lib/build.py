"""From a smooth skin to a finished car: outlines are cut out of the skin, sunk, painted, glazed; wheels, cabin, underbody and mirrors are added; two levels of detail are written.
Everything is made for the left half (x > 0) and mirrored; `one` adds parts that exist once."""
import numpy as np, trimesh, json, os
from . import cabin, wheels, glb
from .mesh import *
from .glb import part, join, mirror, moved, smooth
from .cut import Shape, slit, cut, paint, push, flange, edges, VIEW, curve
PAINT = dict(C=(.5, .5, .5), P=1., M=0., R=.35, L=0.)
def m_(c, R=.5, M=0., L=0., P=0.): return dict(C=(c, c, c) if np.ndim(c) == 0 else c, P=P, M=M, R=R, L=L)
MAT = dict(paint=PAINT, gloss=m_(.0045, .06), black=m_(.0105, .6), soft=m_(.013, .75), void=m_(.004, .8), satin=m_(.35, .38, .95), chrome=m_(.62, .08, 1.), dark=m_(.03, .4, .6), red=m_((.35, .008, .006), .3), white=m_(.75, .5), drl=m_(.8, .3, 0, .2), proj=m_(.05, .06, .2, .2), bowl=m_(.10, .25, .8), black_lamp=m_(.008, .25),
           tail=m_((.42, .008, .006), .2, 0, .4), brake=m_((.45, .01, .008), .25, 0, .6), ind=m_((.75, .30, .04), .3, 0, .8), rev=m_(.65, .25, 0, 1.), tailred=m_((.20, .004, .004), .12), mirror=m_((.72, .75, .78), .03, 1.), plate_y=m_((.72, .50, .03), .4), plate_w=m_(.72, .4), pipe=m_(.45, .2, 1.), carbon=m_(.012, .25))
def mat(m): return MAT[m] if isinstance(m, str) else m
def uniq(I):
    """(first index, inverse) of equal rows of whole numbers, by one hashed key"""
    k = (I.astype(np.uint64) * np.array([0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9], np.uint64)[:I.shape[1]]).sum(1); _, a, b = np.unique(k ^ (k >> np.uint64(29)), return_index=True, return_inverse=True); return a, b.ravel()
def fine(p, shape, h=.006, reach=1.):
    """smaller triangles along an outline"""
    for hh in (.012, h):
        d = np.abs(shape(p['V']) if callable(shape) else shape.d(p['V'], p['N']))[p['F']].min(1); m = d < reach * hh * 1.6
        if m.any(): p = refine(p, hh, 3, m)
    return p
def refine(p, h, rounds=9, only=None):
    """split long edges in the middle until none is longer than h; only: a yes/no per face"""
    if only is not None: V, F = p['V'], p['F']; cc = np.zeros(len(V), bool); cc[F[only].ravel()] = True
    else: cc = np.ones(len(p['V']), bool)
    for _ in range(rounds):
        V, F = p['V'], p['F']; w = uniq(np.round(V * 1e6).astype(np.int64))[1]; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); cw = np.zeros(w.max() + 1, bool); np.logical_or.at(cw, w.ravel(), cc); cc = cw[w.ravel()]; l = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) * (cc[e[:, 0]] & cc[e[:, 1]])
        if l.max() <= h: break
        u_, i = uniq(np.sort(e, 1)); k = np.sort(e, 1)[u_]; long = np.linalg.norm(V[k[:, 0]] - V[k[:, 1]], axis=1) * (cc[k[:, 0]] & cc[k[:, 1]]) > h; nid = np.full(len(k), -1); nid[long] = len(V) + np.arange(long.sum()); r = {q: np.concatenate([p[q], (p[q][k[long, 0]] + p[q][k[long, 1]]) / 2]) for q in p if q != 'F'}; r['N'] = nz(r['N']); cc = np.r_[cc, np.ones(long.sum(), bool)]; m = nid[i].reshape(3, -1).T; out = []
        a, b, c = F.T; ab, bc, ca = m.T; n = (m >= 0).sum(1); s = n == 0; out.append(F[s]); s = n == 3; out += [np.c_[a, ab, ca][s], np.c_[ab, b, bc][s], np.c_[ca, bc, c][s], np.c_[ab, bc, ca][s]]
        for a, b, c, ab, bc, ca in ((a, b, c, ab, bc, ca), (b, c, a, bc, ca, ab), (c, a, b, ca, ab, bc)):
            s = (n == 1) & (ab >= 0); out += [np.c_[a, ab, c][s], np.c_[ab, b, c][s]]; s = (n == 2) & (ca < 0); out += [np.c_[ab, b, bc][s], np.c_[a, ab, c][s], np.c_[ab, bc, c][s]]
        r['F'] = np.concatenate(out); p = r
    return p
def hexgrid(a, b, s, w):
    """distance-like value: below zero on the webs (half width w) of a honeycomb with cell size s"""
    q = np.stack([a, b], 1); o = np.array([s, s * 3 ** .5]); u = (q + o / 2) % o - o / 2; v = q % o - o / 2; g = np.where((np.linalg.norm(u, axis=1) < np.linalg.norm(v, axis=1))[:, None], u, v); g = np.abs(g); return s / 2 - np.maximum(g[:, 0], g[:, 0] * .5 + g[:, 1] * 3 ** .5 / 2) - w
class Car:
    def __init__(s, f, lo, hi, h=.016, paint_=PAINT):
        import hashlib, tempfile; G = np.random.default_rng(1).uniform([0, 0, -2.2], [1, 1.5, 2.2], (400, 3)); q = os.path.join(tempfile.gettempdir(), 'carskin_' + hashlib.md5(np.round(f(G), 7).tobytes() + repr((lo, hi, h)).encode()).hexdigest() + '.npz')
        if os.path.exists(q): V, N, F = [np.load(q)[k] for k in 'VNF']
        else: V, N, F = mc(f, (0., lo[1], lo[2]), (hi[0], hi[1], hi[2]), h, newton=4); np.savez(q, V=V, N=N, F=F)
        s.f = f; s.h = h; p = part(V, F, N); keep = p['V'][F].mean(1)[:, 0] > 1e-4; V[:, 0] = np.where(V[:, 0] < h * .3, np.maximum(V[:, 0], 0), V[:, 0]); s.skin = paint(p, **paint_); s.plates = []; s.grids = []; s.half = []; s.glass = []; s.one = []; s.oneglass = []; s.names = {}
    def mat(s, shape, m, grow=0.):
        i, o = cut(fine(s.skin, shape), shape, grow)
        if len(i['F']): s.skin = join([paint(i, **mat(m)), o])
        return i
    def out(s, shape, grow=0.): i, s.skin = cut(fine(s.skin, shape), shape, grow); return i
    def sink(s, shape, depth, m=None, wall='black', grow=0., again=False, keep=None):
        i = s.out(shape, grow)
        if not len(i['F']): print('empty shape'); return i
        q = push(i, depth, mat(wall) if wall else None, keep=keep or (lambda V: V[:, 0] > .004)); n = len(i['V'])
        if m: q = paint(q, **mat(m), m=slice(0, n))
        if again: s.skin = join([s.skin, q])
        else: s.half.append(q)
        return i
    def gap(s, shape, w=.0022, depth=.009):
        i, s.skin = slit(s.skin, shape, w)
        if not len(i['F']): print('empty gap'); return
        for P, N in s.trace(shape):       # a dark ribbon behind the slit
            t = nz(np.gradient(P, axis=0)); u = np.cross(N, t) * (w + .005); V = np.vstack([P - N * .006 + u, P - N * .006 - u]); n = len(P); k = np.arange(n - 1); s.half.append(orient(part(V, np.vstack([np.c_[k, k + 1, k + n], np.c_[k + 1, k + n + 1, k + n]]), np.vstack([N, N]), **mat('void'))))
    def trace(s, sh, tol=.0012, step=.012):
        """an open line as points on the skin (positions and normals), in unbroken runs"""
        L = sh.L; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = 160; T = np.linspace(0, l[-1], n); Q = np.c_[np.interp(T, l, L[:, 0]), np.interp(T, l, L[:, 1])]
        if isinstance(sh.view, str): a, b, o_, g = VIEW[sh.view]; O = np.zeros((n, 3)); O[:, a], O[:, b] = Q.T; O[:, o_] = 3 * g; D = np.zeros((n, 3)); D[:, o_] = -g; t0, t1 = 0, 3
        else:
            from .rt import rays; O, D = rays(sh.view, Q); c = np.linalg.norm(O[0] - [0, .6, 0]); t0, t1 = c - 3, c + 3
            if sh.mir: O, D = O * [-1, 1, 1], D * [-1, 1, 1]
        t = np.linspace(t0, t1, 420); f = s.f((O[:, None] + D[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(n, -1) < 0; ok = f.any(1); j = f.argmax(1); hi = t[j]; lo = hi - (t[1] - t[0])
        for _ in range(16): m = (lo + hi) / 2; q = s.f(O + D * m[:, None]) < 0; hi = np.where(q, m, hi); lo = np.where(q, lo, m)
        P = O + D * hi[:, None]; N = nz(grad(s.f, P)); ok &= np.einsum('ij,ij->i', N, -D) > .02; ok &= P[:, 0] > -.002
        if sh.zone: ok &= sh.zone(P)
        ok[1:] &= np.linalg.norm(np.diff(P, axis=0), axis=1) < .12; out = []
        def rdp(i, k):
            if k - i < 2: return [i]
            a, b = P[i], P[k]; d = nz((b - a)[None])[0]; e = P[i + 1:k] - a; r = np.linalg.norm(e - (e @ d)[:, None] * d, axis=1); m = r.argmax(); return [i] if r[m] < tol else rdp(i, i + 1 + m) + rdp(i + 1 + m, k)
        for run in np.split(np.arange(n), np.where(np.diff(ok.astype(int)) != 0)[0] + 1):
            if ok[run[0]] and len(run) > 2: k = rdp(run[0], run[-1]) + [run[-1]]; out.append((P[k], N[k]))
        return out
    def glaze(s, i, opacity, depth=.0, one=False, C=(.004, .006, .005)): (s.oneglass if one else s.glass).append(paint(moved_in(i, depth), C=C, P=0, M=0, R=.03, L=0, A=opacity))
    def grid(s, i, depth, fn, m='gloss', h=.012, thick=.012):
        """bars in front of an opening: fn(V) < 0 where there is material"""
        p = refine(moved_in(i, depth), h); q, d = split_level(p, fn(p['V'])); q = take(q, d[q['F']].sum(1) < 0); s.grids.append(push(q, 0., None, **mat(m))); b = push(moved_in(q, 0), thick, None); e = flange(q, lambda V: -np.tile([0, 0, np.sign(q['N'][:, 2].mean()) * thick], (len(V), 1)), keep=lambda V: V[:, 0] > .004, **mat('void')) if thick else None
        if e is not None: s.grids.append(e)
    def lamp(s, shape, depth, inner=(), bowl='black_lamp', lens=.12, wall='black_lamp', grow=0., gapw=.0018):
        i = s.out(shape, grow); s.glaze(i, lens, .001); q = push(i, depth, mat(wall), keep=lambda V: V[:, 0] > .004); n = len(i['V']); q = paint(q, **mat(bowl), m=slice(0, n)); q = refine(q, .02)
        for sh, m, lift in inner:
            a, q2 = cut(fine(q, sh, .005), sh)
            if not len(a['F']): print('empty lamp part', m); continue
            q = q2 if lift else join([paint(a, **mat(m)), q2])
            if lift: s.half.append(push(moved_in(a, 0) if lift == 0 else moved_in(a, -lift), 0., None, **mat(m))); s.half.append(flange(moved_in(a, -lift), -nz(a['N'].mean(0)) * lift, **mat('black_lamp')))
        s.half.append(q); return i
    def add(s, p, m=None, one=False): p = paint(p, **mat(m)) if m else p; (s.one if one else s.half).append(p); return p
    def number(s, text, rear, P, n, **k): s.plates.append([place(plate(text, rear, far=q, **k), P, n) for q in (False, True)])      # number plate at P facing n, never thinned
    def solid(s, f, lo, hi, h, m, n=400, one=False, wn=.008):
        V, N, F = mc(f, lo, hi, h); p = simplify(part(V, F, N, R=.4), target=n, wn=wn, wc=.01); p = paint(p, **mat(m)); return s.add(p, None, one)
    def on(s, uv, view, lift=.0):
        """point of the skin under a position given in side/top/front/rear view -> (point, normal)"""
        a, b, o, g = VIEW[view]; P = np.zeros((1, 3)); P[0, a], P[0, b] = uv; t = np.linspace(2.6, 0, 1500); Q = np.repeat(P, len(t), 0); Q[:, o] = g * t; f = s.f(Q); k = np.argmax(f < 0); lo, hi = t[k - 1], t[k]
        for _ in range(30): m = (lo + hi) / 2; q = P.copy(); q[0, o] = g * m; lo, hi = (lo, m) if s.f(q)[0] < 0 else (m, hi)
        q = P.copy(); q[0, o] = g * hi; n = nz(grad(s.f, q))[0]; return q[0] + n * lift, n
def moved_in(p, d): r = {k: v.copy() for k, v in p.items() if hasattr(v, 'copy')}; r['V'] = r['V'] - r['N'] * np.reshape(d, (-1, 1) if np.ndim(d) else ()); return r
def arch(car, yc, zc, r, flat=0., lip=.022, x0=.52, liner=True, m=None):
    """wheel opening: cut, returned edge, dark well"""
    from scipy.interpolate import interp1d
    fn = lambda V: np.where(V[:, 0] > x0 - .04, np.hypot(V[:, 1] - yc, (V[:, 2] - zc) * (1 - flat * (V[:, 1] < yc))) - r, .5); i, o = cut(car.skin, fn); car.skin = o; a = lambda V: np.abs(np.hypot(V[:, 1] - yc, V[:, 2] - zc) - r) < .004; xr = lambda V: np.c_[-np.full(len(V), lip * 1.6), (V[:, 1] - yc) / r * .004, (V[:, 2] - zc) / r * .004]
    car.half.append(two(flange(o, xr, keep=lambda V: a(V) & (V[:, 0] > x0), **mat(m or 'paint'))))
    q = car.half[-1]; n = q['N'] * 1; c_ = np.c_[0 * q['V'][:, 0], yc - q['V'][:, 1], zc - q['V'][:, 2]]; car.half[-1] = take(q, np.einsum('ij,ij->i', n[q['F']].mean(1), c_[q['F']].mean(1)) > 0); t = np.radians(np.linspace(-32, 212, 34)); R = r + .018; P = np.c_[np.zeros(34), yc + np.sin(t) * R, zc + np.cos(t) * R]; xs = [i['V'][:, 0].max() - .012 if len(i['V']) else .88, x0]; V = np.vstack([P + [x, 0, 0] for x in xs]); N = np.vstack([np.c_[np.zeros(34), -np.sin(t), -np.cos(t)]] * 2); k = np.arange(33); F = np.vstack([np.c_[k, k + 1, k + 34], np.c_[k + 1, k + 35, k + 34]])
    if liner:
        # the outer edge follows the skin
        for j in range(34):
            ys, zs = V[j, 1], V[j, 2]; w = np.linspace(.99, .55, 60); f = car.f(np.c_[w, np.full(60, ys), np.full(60, zs)]); u = np.where(f < 0)[0]; V[j, 0] = w[u[0]] - .024 if len(u) else .70
        p = part(V, F, N, **mat('soft')); p = orient(p); car.half.append(p); c = np.array([[x0, yc, zc]]); W = np.vstack([c, P + [x0, 0, 0]]); car.half.append(orient(part(W, np.c_[np.zeros(33, int), k + 1, k + 2], np.tile([1., 0, 0], (35, 1)), **mat('soft'))))
def wing_mirror(c, at, size=(.105, .072, .062), foot=None, low=.30, ind=True, m='paint', back=.35):
    """door mirror: at = middle, size = half sizes (x, y, z), foot = where the stalk meets the door, low = share of the height that is black"""
    at = np.asarray(at, float); S = np.asarray(size, float); foot = np.asarray(foot if foot is not None else at + [-.13, -.10, .03], float); r = min(S[1:]) * .85
    def g(p):
        q = p - at; q = q - np.c_[0 * q[:, 0], -.10 * q[:, 0], -.22 * q[:, 0]]; d = box(q, (0, 0, 0), S, r * .8); d = smax(d, ell(q, (0, 0, -S[2] * .55), S * [1.25, 1.18, 1.62]), .02); return smax(d, -S[2] * .92 - q[:, 2], .006)
    st = lambda p: cap(p, foot, at + [-S[0] * .45, -S[1] * .55, .0], .030, .022); lo, hi = np.minimum(at - S, foot) - .05, np.maximum(at + S, foot) + .05
    V, N, F = mc(g, lo, hi, .006); p = part(V, F, N, **mat(m)); q = V - at; z = q[:, 2] + .22 * q[:, 0]; y = q[:, 1] + .10 * q[:, 0]; a, b = cut(p, lambda V_: (V_ - at)[:, 1] + .10 * (V_ - at)[:, 0] + S[1] * (1 - 2 * low)); a = paint(a, **mat('gloss' if False else 'black')); o = [b, a]; p = join(o)
    gl, rest = cut(p, lambda V_: np.maximum((V_ - at)[:, 2] - .0 * V_[:, 0] + .22 * (V_ - at)[:, 0] + S[2] * .90, np.maximum(np.abs((V_ - at)[:, 0]) - S[0] * .86, np.abs((V_ - at)[:, 1] + .1 * (V_ - at)[:, 0]) - S[1] * .80))); o = [paint(gl, **mat('mirror')), rest]
    if ind: i, k = cut(o[1], lambda V_: np.maximum(np.abs((V_ - at)[:, 1] + .10 * (V_ - at)[:, 0] + S[1] * (1 - 2 * low) + .006) - .006, np.maximum(.25 * S[0] - (V_ - at)[:, 0], -.5 * S[2] - (V_ - at)[:, 2]))); o[1] = join([paint(i, **mat('ind')), k])
    p = simplify(join(o), target=900, wn=.012, wc=.02); c.half.append(p); c.solid(st, lo, hi, .007, 'black', 120)
def rod(c, pts, r, m='black', view='top', lift=.012, n=6, one=True, k=14):
    """a bar that follows the skin, pts in that view"""
    P = np.asarray(pts, float); t = np.linspace(0, len(P) - 1, k); P = np.stack([np.interp(t, np.arange(len(P)), P[:, j]) for j in (0, 1)], 1); Q = np.array([c.on(q, view, lift)[0] for q in P]); return c.add(tube(Q, r, n, **mat(m)), None, one)
def wiper(c, pts, foot, view='top'):
    """blade along pts (z, x) on the glass, arm from foot"""
    rod(c, pts, .0065, 'black', view, .010); a = np.asarray(pts, float); m = a[0] + (a[-1] - a[0]) * .52; rod(c, [foot, m], .0075, 'black', view, .024, k=6)
def handle(c, zy, l=.17, h=.022, depth=.022, m='paint', out=.020, cup=True, tilt=0.):
    """door handle bar with a sunk cup behind it, at (z, y)"""
    P, n = c.on(zy, 'side'); t = np.array([0, np.sin(tilt), np.cos(tilt)]); t = nz((t - n * (t @ n))[None])[0]; u = np.cross(n, t); R = np.stack([n, u, t], 1)
    if cup: a = np.linspace(0, 2 * np.pi, 24, endpoint=False); e = np.c_[np.cos(a) * l * .50, np.sin(a) * h * 1.4]; sh = Shape('side', np.c_[zy[0] + e[:, 0] * np.cos(tilt) - e[:, 1] * np.sin(tilt), zy[1] + e[:, 0] * np.sin(tilt) + e[:, 1] * np.cos(tilt)], zone=lambda V: V[:, 0] > .4); i = c.out(sh); b = np.clip(-sh.d(refine(i, .012)['V'], refine(i, .012)['N']) / (h * 1.5), 0, 1); i = refine(i, .012); V = i['V'] - i['N'] * (depth * np.sin(b * np.pi / 2))[:, None]; i = part(V, i['F'], **mat(m)); i = orient(i) if (i['N'][:, 0].mean() > 0) else i; c.half.append(i)
    c.solid(lambda p: smax(box((p - P) @ R, (out * .55, 0, 0), (.011, h * .5, l / 2), .009), -box((p - P) @ R, (-.012, 0, 0), (.014, h, l * .38), .008), .004), P - l * .62, P + l * .62, .0045, m, 260)
def oval(c, P, n, w, h, face_=(.012, .03, .12), rim='chrome', letters=None):
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False); ring = lambda s, z: np.c_[np.cos(a) * w / 2 * s, np.sin(a) * h / 2 * s, np.full(28, z)]; k = np.arange(28); L = [ring(1., 0.), ring(.99, .006), ring(.88, .0068), ring(.86, .0045)]; o = []
    for i in range(3): V = np.vstack([L[i], L[i + 1]]); F = np.vstack([np.c_[k, (k + 1) % 28, k + 28], np.c_[(k + 1) % 28, (k + 1) % 28 + 28, k + 28]]); o.append(orient_out(part(V, F, None, **mat(rim))))
    o.append(orient(part(np.vstack([L[3], [[0, 0, .0062]]]), np.c_[k, (k + 1) % 28, np.full(28, 28)], np.tile([0, 0, 1.], (29, 1)), **m_(face_, .15))))
    if letters: o.append(moved(text(letters, h * .42, 'chrome'), (0, 0, .0072)))
    c.add(place(join(o), P, n), None, True)
def orient_out(p):
    g = np.cross(p['V'][p['F'][:, 1]] - p['V'][p['F'][:, 0]], p['V'][p['F'][:, 2]] - p['V'][p['F'][:, 0]]); m = p['V'][p['F']].mean(1); b = (g * (m + [0, 0, 1e-3])).sum(1) < 0; p['F'][b] = p['F'][b][:, ::-1]; p['N'] = smooth(p['V'], p['F']); return p
def pipe(c, P, r, l=.12, one=True, squash=1., m='pipe'):
    """exhaust end pointing backwards"""
    p = wheels.lathe([(0, r * .90), (.006, r), (-l * .1, r * 1.0), (-l, r)], 28, (.45, .45, .46), M=1., R=.2); q = wheels.lathe([(0, r * .90), (-l, r * .86)], 28, (.02, .02, .02), R=.6, flip=True); e = two(wheels.lathe([(-l * .3, 0), (-l * .3, r * .98)], 28, (.004, .004, .004), R=.9)); p = join([p, q, e]); R = np.array([[0, 1., 0], [0, 0, 1], [-1, 0, 0]]); s = R; p = moved(p, (0, 0, 0), np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]])); p['V'][:, 1] *= squash; c.add(moved(p, P), None, one)
def orient(p):
    V, F = p['V'], p['F']; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); b = np.einsum('ij,ij->i', g, p['N'][F].sum(1)) < 0; p['F'] = F.copy(); p['F'][b] = F[b][:, ::-1]; return p
def two(p): q = {k: v.copy() for k, v in p.items()}; q['F'] = q['F'][:, ::-1]; q['N'] = -q['N']; return join([orient(p), q])
def tube(pts, r, n=8, **m):
    """round bar along a line of points"""
    P = np.asarray(pts, float); T = nz(np.gradient(P, axis=0)); u = nz(np.cross(T, [0, 1, .01])); v = np.cross(T, u); a = np.linspace(0, 2 * np.pi, n, endpoint=False); N = (u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None]); r = np.broadcast_to(np.asarray(r, float), (len(P),)); V = P[:, None] + N * r[:, None, None]; F = []
    for i in range(len(P) - 1):
        for j in range(n): k = (j + 1) % n; F += [(i * n + j, i * n + k, i * n + n + j), (i * n + k, i * n + n + k, i * n + n + j)]
    V, N = V.reshape(-1, 3), N.reshape(-1, 3); o = [orient(part(V, F, N, **m))]
    for i, s in ((0, -1), (len(P) - 1, 1)): c = np.vstack([P[i], V[i * n:i * n + n]]); o.append(orient(part(c, [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)], np.tile(T[i] * s, (n + 1, 1)), **m)))
    return join(o)
FONT = '/usr/share/fonts'
def text(s, size, m, thick=.0, font=None):
    """flat letters in the x-y plane (height `size`), facing +z"""
    import matplotlib; from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; import mapbox_earcut as ec
    from matplotlib.path import Path; P = [np.asarray(q)[:-1] for q in TextPath((0, 0), s, size=1, prop=FontProperties(fname=os.path.join(matplotlib.get_data_path(), 'fonts/ttf/DejaVuSans-Bold.ttf'))).to_polygons()]; H = np.vstack(P); h = H[:, 1].max(); P = [q / h * size for q in P]; out = []; area = [np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) for q in P]; big = [k for k, a in enumerate(area) if a * area[int(np.argmax(np.abs(area)))] > 0]; w = np.vstack(P)[:, 0]; c = (w.min() + w.max()) / 2
    for k in big:
        h_ = [P[j] for j in range(len(P)) if j not in big and Path(P[k]).contains_point(P[j].mean(0))]; V = np.vstack([P[k]] + h_); e = np.cumsum([len(P[k])] + [len(x) for x in h_]).astype(np.uint32); F = ec.triangulate_float64(V, e).reshape(-1, 3); out.append(orient(part(np.c_[V[:, 0] - c, V[:, 1] - size / 2, np.zeros(len(V))], F, np.tile([0, 0, 1.], (len(V), 1)), **mat(m))))
    return join(out)
def squeeze(p, w): l = np.ptp(p['V'][:, 0]); p['V'][:, 0] *= min(1, w / l); return p
def plate(letters, rear, w=.52, far=False): from .plate import plate as q; return q(letters, rear, w=w * 1000, far=far, turn=False)
def frame(P, n, up=(0, 1, 0)):
    """rotation that turns +z to n (and y roughly up)"""
    n = np.asarray(n, float) / np.linalg.norm(n); x = np.cross(up, n); x /= np.linalg.norm(x); return np.stack([x, np.cross(n, x), n], 1), np.asarray(P, float)
def place(p, P, n, up=(0, 1, 0)): R, t = frame(P, n, up); return moved(p, t, R)
def body_normals(nodes): return nodes
def crease(p, a=.6):
    """normals from the faces, kept apart where the surface bends sharply"""
    F = p['F']; r = {k: p[k][F.ravel()] for k in p if k != 'F' and hasattr(p[k], 'copy')}; V = r['V']; n = nz(np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3])); r['N'] = np.repeat(n, 3, 0); r['F'] = np.arange(len(V)).reshape(-1, 3); return tidy(r, corner=a)
def thin(p, k, big=False, pw=(.05, .035)):
    """thin one piece by what it is: paint by its reflections, dark parts by shape only. k = level"""
    P = p['P'] > .5; L = (p['L'] > .02) | (p['M'] > .85); dk = ~P & ~L & (p['C'].max(1) < .03); o = []; s = (1, 4)[k]
    for sel, err, wn in ((P, (.0009, .006)[k], pw[k]), (L & ~P, (.0005, .0064)[k], (.004, .001)[k]), (dk, (.0018, .014)[k], (.0025, .002)[k]), (~P & ~L & ~dk, (.0008, .0072)[k], (.005, .001)[k])):
        if not sel.any(): continue
        q, _ = groups(p, sel); mt = (q['R'] >= .5) | (k == 1 and not P.any()) if sel is dk else np.zeros(len(q['V']), bool)
        for r, flat in ((groups(q, mt)[0], True), (groups(q, mt)[1], False)):      # matt black: no seams from its normals, they are made again afterwards
            if not len(r['F']): continue
            if flat: r['N'][:] = [0, 1, 0]; n0 = len(r['F']); r = simplify(r, target=8, err=err, wn=0., wc=.01); r = sloppy(r, len(r['F']) // 4, .012) if k and len(r['F']) > 160 and len(r['F']) > .09 * n0 else r; r = crease(r)
            else: r = simplify(r, target=8, err=err, wn=wn, wc=.02)
            o.append(r)
    return join(o)
def finish(car, path, cab, wheel, wheelr=None, spec=None, warp=None, cabn=(6500, 900), log=True, keep=(), pw=(.05, .035)):
    """mirror, thin, shade, write. keep: single parts that stay whole at level 0 (small letters); pw: how closely thinned paint follows its normals (metres per unit), for each level"""
    if warp:
        for q in [car.skin] + car.half + car.grids + car.one + car.glass + car.oneglass + [v for u in car.plates for v in u]: q['V'][:, 2] = warp(q['V'][:, 2])
    if os.environ.get('DUMP'): import pickle; pickle.dump(dict(skin=car.skin, half=car.half, one=car.one, glass=car.glass, oneglass=car.oneglass, cab=cab), open(os.environ['DUMP'], 'wb'))
    h = [q for q in [car.skin] + car.half if len(q['F'])]; half = join(h); g = join(car.glass); gm = join([g, mirror(g)] + car.oneglass); nodes = {}
    def visible(p, k):       # inner faces go, after thinning: ragged edges could not be thinned any more
        w = join([p, mirror(p)] + car.one + [gm]); m = len(p['F']); see = np.zeros(len(w['F']), bool); see[-len(gm['F']):] = True; v = seen(w['V'], w['F'], see=see, n=(150, 90)[k], res=(.006, .009)[k]); return take(p, v[:m] | v[m:2 * m] | (p['P'][p['F']].min(1) > .5))
    for k in (0, 1):
        c = cab if len(cab['F']) < cabn[k] * 1.1 else simplify(cab, target=cabn[k], wn=.004, wc=.03); pk = visible(join([q for q in [thin(q, k, pw=pw) for q in h + (car.grids if k else [])] if len(q['F'])]), k); gr = join([simplify(q, target=8, err=.0003, wn=0., wc=.01) for q in car.grids]) if k == 0 and car.grids else None; one = [(q if any(q is x for x in keep) else thin(q, 0)) if k == 0 else simplify(q, target=8, err=.004, wn=.002, wc=.02) for q in car.one]; b = join([pk, mirror(pk)]); W = [trimesh.creation.cylinder(spec['radius' + e], .2, transform=trimesh.transformations.translation_matrix([x * (spec['track' + e] / 2 - .02), spec['radius' + e], z]) @ trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0])) for e, z in (('F', spec['wheelbase'] / 2), ('R', -spec['wheelbase'] / 2)) for x in (1, -1)]
        T = lambda *q: trimesh.util.concatenate([trimesh.Trimesh(x['V'], x['F'], process=False) for x in q] + W); u = groups(b, b['P'] > .5); bake(u[0], T(b, c), (110, 60)[k]); o1 = join(one); [bake(q, T(b, c, o1), (110, 60)[k]) for q in (u[1], o1, c)]; u[0]['A'] = np.clip(u[0]['A'], .25, 1); b = join([u[0], u[1], o1]); b = compare(join([half, mirror(half)] + car.one), backs(b, off=.012, n_max=900, above=.75), n=60) if k == 0 else b; b = join([b] + ([gr, mirror(gr)] if gr else []) + [q[k] for q in car.plates])
        nodes[f'body{k}'] = join([b, c]); nodes[f'glass{k}'] = simplify(gm, target=8, err=(.0012, .005)[k], wn=(.03, .01)[k], wc=.05); nodes[f'wheel{k}_l'] = wheel[k]
        if wheelr: nodes[f'wheelr{k}_l'] = wheelr[k]
        if log: print('level', k, 'paint', len(u[0]['F']), 'rest', len(u[1]['F']), 'single', len(o1['F']), 'cabin', len(c['F']), 'paint normals off', compare(join([half, mirror(half)]), u[0], n=30, repair=False) is None)
    n = glb.write(path, nodes); print(n, os.path.getsize(path) // 1000, 'kB'); return nodes
