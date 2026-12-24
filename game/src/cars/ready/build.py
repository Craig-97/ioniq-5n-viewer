"""The steps every ready-made car goes through once its materials are sorted: what is seen stays, cabin and driver, thinning, baked shade, two levels of detail, file."""
from common import *
from lib import cabin, wheels
import json, pickle
def grow(p, s, area=2e-5, rounds=2):
    """small triangles beside a visible one stay too"""
    V, F = p['V'], p['F']; ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2; s = s.copy()
    for _ in range(rounds): k = np.zeros(len(V), bool); k[F[s].ravel()] = True; s |= (ar < area) & (k[F].sum(1) > 1)
    return s
def mirror_x(p): return glb.mirror(p)
def split_seen(body, glass, tyres, inner_low=.35, res=.0045, n=120):
    """body -> (seen from outside with closed windows, seen only through the glass)"""
    j = join([body, glass, tyres]); nb, ng = len(body['F']), len(glass['F']); V, F = j['V'], j['F']; out = seen(V, F, n, res, -.18)[:nb]; ri = np.arange(nb + ng, len(F)); keep = np.r_[np.arange(nb), ri]
    thr = seen(V, F[keep], n, .006, -.05)[:nb] & ~out; out = grow(body, out); thr = grow(body, thr & ~out, 1e-4) & ~out; c = body['V'][body['F']].mean(1); g0, g1 = glass['V'].min(0), glass['V'].max(0)
    thr &= (c[:, 1] > inner_low) & (c[:, 2] > g0[2] - .1) & (c[:, 2] < g1[2] + .15); return take(body, out), take(body, thr)
def debevel(p, r=.045, n=160000, corner=.35):
    """for the far version: every corner takes the direction of the large surface it belongs to, so that rounded panel edges and gap walls do not smear over the panel once they are thinned away"""
    from scipy.spatial import cKDTree
    V, F = p['V'], p['F']; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); a = np.linalg.norm(g, axis=1); rng = np.random.default_rng(1); k = rng.choice(len(F), n, p=a / a.sum()); u, v = rng.random((2, n)); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]; f = F[k]; Q = V[f[:, 0]] + (V[f[:, 1]] - V[f[:, 0]]) * u[:, None] + (V[f[:, 2]] - V[f[:, 0]]) * v[:, None]; w = np.stack([1 - u - v, u, v], 1); M = nz(np.einsum('ij,ijk->ik', w, p['N'][f]))
    d, i = cKDTree(Q).query(V, k=48, distance_upper_bound=r); ok = np.isfinite(d); i[~ok] = 0; W = ok * np.exp(-(d / (.6 * r)) ** 2, where=ok, out=np.zeros_like(d)); N = p['N'].copy()
    for t in (corner, .55, .7): c = np.einsum('ijk,ik->ij', M[i], N); s = np.einsum('ij,ijk->ik', W * (c > t), M[i]); l = np.linalg.norm(s, axis=1); N = np.where(l[:, None] > 1e-6, s / np.maximum(l, 1e-9)[:, None], N)
    r = dict(p); r['N'] = N; return r
def soften(p, tol):
    """fine ribs and facets become one smooth surface"""
    q = strip(p); q['N'] = glb.smooth(q['V'], q['F']); return weld(q, tol, -1.)
def far_only(p, share=.12, res=.008):
    """what fills enough of the picture from a distance: insides of gaps, grille depths and the like go"""
    j = p; s = seen(j['V'], j['F'], 90, res, share=share); f = j['F'][:, 0]; s |= (j['L'][f] > .05) | (j['M'][f] > .7) | (j['A'][f] < -.5); a = np.linalg.norm(np.cross(j['V'][j['F'][:, 1]] - j['V'][j['F'][:, 0]], j['V'][j['F'][:, 2]] - j['V'][j['F'][:, 0]]), axis=1); print('    kept', s.sum(), 'of', len(s)); return take(p, s)
def hot(p, v, thr):
    """cut a lamp glass along v = thr (one value per corner): (bright cells, dark frame)"""
    q, d = split_level(p, v - thr); m = d[q['F']].sum(1) > 0; return take(q, m), take(q, ~m)
def lod(b, table, far=0):
    """table: list of (yes/no per corner, triangles, wn, weld, corner, wc, err)"""
    o = []
    for sel, n, wn, wd, co, wc, err in table:
        x, b = groups(b, sel(b))
        if not len(x['F']) or not n: continue
        n0 = len(x['F'])
        if x['P'].mean() > .5:
            x = weld(debevel(x) if far else x, wd, co); y = simplify(x, n, wn=wn, wc=wc, err=err, wa=.004) if len(x['F']) > n else x
        else:       # every item of the source by itself, all with the same error, as large as the budget asks for
            it = np.round(x['U'][x['F'][:, 0], 0] * 1000).astype(int); q = [weld(take(x, it == i), wd, co) if wd else tidy(take(x, it == i), corner=co) for i in np.unique(it)]; q = [drop_small(a, far) for a in q] if far else q; q = [a for a in q if len(a['F'])]; lo, hi = .00003, err; y = join(q) if q else x
            if len(y['F']) > n:
                f = lambda e: join([strip(z) for z in (simplify(a, 1, wn=wn, wc=wc, err=e, wa=.001) for a in q) if len(z['F'])]); y = f(hi)
                if len(y['F']) < n:
                    for _ in range(8):
                        m = (lo * hi) ** .5; z = f(m)
                        if len(z['F']) <= n: hi, y = m, z
                        else: lo = m
                y['err'] = hi
        print('   ', n0, '->', len(y['F']), 'of', n, 'error mm', round(y.get('err', 0) * 1000, 1)); y = strip(y); o.append(y if y['P'].mean() > .5 else tidy(y, corner=.5))
    return join(o)
METAL = lambda p: (p['M'] > .6) & (p['P'] < .5); PAINTED = lambda p: p['P'] > .5; LAMP = lambda p: p['L'] > .05; REST = lambda p: np.ones(len(p['V']), bool); FINE = lambda p: p['A'] < -.5   # FINE: marked with A = -1 on the way
def rim_only(p, keep=lambda V: True, res=.0025): return take(p, seen(p['V'], p['F'], 110, res, -1.) & (p['V'][p['F']].mean(1)[:, 0] > -.09))
def bake_wheel(p):
    """shade that turns with the wheel: baked standing free, averaged round the axle"""
    occ = trimesh.Trimesh(p['V'], p['F'], process=False); bake(p, occ, 72, dist=.25, ground=False, floor=.05); r = np.hypot(p['V'][:, 1], p['V'][:, 2]); return p
def put(w, spec, wr=None):
    b = []
    for p, z, t, r in ((w, spec['wheelbase'] / 2, spec['trackF'], spec['radiusF']), (wr or w, -spec['wheelbase'] / 2, spec['trackR'], spec['radiusR'])): b += [glb.moved(p, (t / 2, r, z)), glb.moved(glb.mirror(p), (-t / 2, r, z))]
    return join(b)
def finish(id, body, glass, wheel, table, cab, plates, wheelr=None, spec=None, glass_n=(900, 260), cab_n=(5200, 900), wheel_n=(4800, 850), wheel_wn=.03, tyre=None, fixed=None, hub=None, tess=None, rim_far=None):
    """tess (which face centres, edge length): flat panels there get more corners, so that the baked shade of lamps on them stays small. body: outside parts joined; wheel: (rim part with hub at the origin); tyre (r, w, rim); cab: joined cabin; plates [(text, rear, at, tilt)]"""
    t0 = __import__('time').time(); out = {}; body = strip(body); glass = strip(glass); glass['U'] = glass['U'] * 0; cab['U'] = cab['U'] * 0; P = [join([plate_(*q, far=f) for q in plates]) for f in (False, True)]
    for k in (0, 1):
        print(id, 'level', k); body = far_only(body, .12, .008) if k else far_only(body, .08, .005); b = lod(body, table[k], (0, .05)[k]); body = b; b['U'] = b['U'] * 0; b = join([b_ for m in [tess[0](b['V'][b['F']].mean(1)) & (b['P'][b['F'][:, 0]] > .5)] for b_ in (strip(take(b, ~m)), strip(fine(take(b, m), tess[1])))]) if tess and k == 0 else b; b = join([b] + ([strip(fixed[k])] if fixed else [])); nb = len(b['F']); b = join([b, P[k]]); own = lambda p: take(p, np.arange(len(p['F'])) < nb); c = simplify(cab, cab_n[k], wn=.008, wc=.02); g = simplify(glass, glass_n[k], wn=.03, wc=.02) if len(glass['F']) > glass_n[k] else tidy(glass)
        if k == 0: w = simplify(weld(wheel, .0002, .8), wheel_n[k], wn=wheel_wn, wc=.02, err=.03); w = sloppy(wheel, wheel_n[k]) if len(w['F']) > wheel_n[k] * 1.4 else w
        else: r = np.hypot(wheel['V'][:, 1], wheel['V'][:, 2]).max(); w = flat_rim(wheel) if rim_far is None else strip(rim_far); w = join([w, barrel(r - .001, -.09, wheel['V'][:, 0].max() - .015, C=wheel['C'].mean(0) * .5, n=18)]); print('    far rim', len(w['F']))
        ty = wheels.tyre(*tyre, (72, 36)[k], 1 - k)
        d = wheels.disc(*spec['disc'], n=(44, 20)[k]); w = tidy(join([strip(w), d] + ([hub[k]] if hub else [])), corner=.55); w = bake_wheel(w) if k == 0 else w
        if k: w['A'][:] = np.where(w['V'][:, 0] < -.02, .4, .85)
        w = join([w, ty]); w = {q: v for q, v in w.items() if q != 'err'}
        # shade of the finished thing by the finished thing, without the plates, whose edges would darken whole panels behind them
        full = join([own(b), c, g, put(w, spec)]); occ = trimesh.Trimesh(full['V'], full['F'], process=False); b = bake(b, occ, 96 if k == 0 else 48, floor=.04); b['A'] = np.clip(.42 + .58 * b['A'], 0, 1) if k else b['A']; h = (tess[0](b['V']) & (b['P'] > .5)) if tess and len(tess) > 2 else np.zeros(len(b['V']), bool); b['A'][h] = np.maximum(b['A'][h], tess[2] if h.any() else 0); no = join([own(b), c, g]); c = bake(c, trimesh.Trimesh(no['V'], no['F'], process=False), 64, floor=.06)
        out[f'body{k}'] = join([b, c]); out[f'glass{k}'] = g; out[f'wheel{k}_l'] = w
    f = HERE + '/../../../assets/cars/' + id + '.glb'; print(round(__import__('time').time() - t0), 's', glb.write(f, out), os.path.getsize(f) // 1024, 'kB'); return out
def plate_(text, rear, at, tilt, far=False): from plate import plate; return plate(text, rear, at, tilt, far=far)
def comps(p, size=.15):
    c = components(p['V'], p['F'])
    for k in np.unique(c): q = take(p, c == k); d = np.ptp(q['V'], 0); np.linalg.norm(d) > size and print(k, len(q['F']), q['V'].min(0).round(2), q['V'].max(0).round(2), 'C', q['C'].mean(0).round(3))
def tub(half, y, z0, z1, top, C=(.006, .006, .0065)):
    """dark floor and sides under the windows, so that nothing shows through to the road"""
    V = np.array([[-half, y, z0], [half, y, z0], [half, y, z1], [-half, y, z1], [-half, top, z0], [half, top, z0], [half, top, z1], [-half, top, z1]], float); q = [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]; c = V.mean(0) + [0, .5, 0]; o = []
    for f in q:
        a = V[list(f)]; n = np.cross(a[1] - a[0], a[2] - a[0]); n /= np.linalg.norm(n); s = n @ (c - a[0]) > 0; o.append(part(a, [[0, 1, 2], [0, 2, 3]] if s else [[0, 2, 1], [0, 3, 2]], np.tile(n if s else -n, (4, 1)), C=C, R=.95, A=.5))
    return join(o)
def look_(id, spec, tag='', only=None):
    """check pictures: near and far level, dark and light paint, and what a following driver sees"""
    n = glb.load(HERE + '/../../../assets/cars/' + id + '.glb'); D = os.environ.get('SHOT', TMP); follow = ((0, 1.2, -spec.get('length', 4.2) / 2 - 4), (0, .7, 0), 44)
    for name, lod_, paint, pm, vs in (('near_light', 0, (.62, .62, .60), 0., ['fq', 'rq', 'side', follow]), ('near_dark', 0, (.010, .012, .03), .3, ['fq', 'rq', 'side', follow]), ('far', 1, (.35, .01, .01), 0., ['fq', 'rq', 'side', follow])):
        if only and name not in only: continue
        b, g = rt.assemble(n, spec, lod_); sheet(D + f'{id}_{name}{tag}.jpg', b, g, paint, vs, size=(900, 540), pm=pm)
def distant(id, spec, d=24, paint=(.35, .01, .01)):
    """both levels as the game shows them at the distance where they change, 1080 lines high; left near, right far"""
    n = glb.load(HERE + '/../../../assets/cars/' + id + '.glb'); r = []
    for l in (0, 1): b, g = rt.assemble(n, spec, l); sheet(TMP + '_d%d.png' % l, b, g, paint, [((d * .5, 1.6, d * .86), (0, .6, 0), 14), ((d * .5, 1.6, -d * .86), (0, .6, 0), 14), ((d, 1.5, 0), (0, .6, 0), 14)], size=(460, 260), cols=1, ss=3)
    a = np.hstack([cv2.imread(TMP + '_d%d.png' % l) for l in (0, 1)]); cv2.imwrite(TMP + id + '_distance.png', cv2.resize(a, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC))
def close(id, spec, out, views, lod_=0, paint=(.35, .01, .01), size=(900, 560)): n = glb.load(HERE + '/../../../assets/cars/' + id + '.glb'); b, g = rt.assemble(n, spec, lod_); sheet(TMP + out, b, g, paint, views, size=size)
def at_hubs(spec, front, rear):
    """things that stand still behind the wheels (callipers), made for the left side with the hub at the origin"""
    o = []
    for p, z, t, r in ((front, spec['wheelbase'] / 2, spec['trackF'], spec['radiusF']), (rear, -spec['wheelbase'] / 2, spec['trackR'], spec['radiusR'])): p = strip(p); o += [glb.moved(p, (t / 2, r, z)), glb.moved(glb.mirror(p), (-t / 2, r, z))]
    return join(o)
def fitter(spec, zf, zr, z1, z0, wide, y0, y1, xc=0., flip=False):
    """source numbers (axles, front and rear end, body width, ground, roof) -> the function that puts the model on the real car's size, and its scales. The stretch between the axles and the overhangs may differ by a per cent"""
    wb = spec['wheelbase']; kz = wb / (zf - zr); ko = (spec['length'] - wb) / ((z1 - zf) + (zr - z0)); kx = spec['width'] / wide; ky = spec['height'] / (y1 - y0); print('scales x %.4f y %.4f z %.4f overhangs %.4f' % (kx, ky, kz, ko))
    def fit(V, i=0): z = V[:, 2]; q = np.where(z > zf, wb / 2 + (z - zf) * ko, np.where(z < zr, -wb / 2 + (z - zr) * ko, (z - (zf + zr) / 2) * kz)); return np.c_[(V[:, 0] - xc) * kx, (V[:, 1] - y0) * ky, q]
    return fit, np.array([kx, ky, kz])
BLK = ('b', (.012, .012, .0125), 0, .5, 0); GLOSS = ('b', (.006, .006, .0065), 0, .12, 0); CHROME = ('b', (.55, .55, .56), 1, .14, 0); DROP = ('x',); PAINT = ('p', (.4, .4, .4), 0, .4, 0); WIN = ('g', (.06, .075, .07), 0, .02, 0); LENS = ('l', (.07, .07, .07), 0, .02, 0); MIRROR = ('b', (.72, .75, .78), 1, .03, 0); SILVER = ('b', (.55, .56, .57), .95, .22, 0)
def simple(src, cfg, M={}, I={}, default=None, tweak=None):
    """materials by table: name or item number -> (kind, colour or None, metalness, roughness, lamp). kinds: p paint, b body, f fine detail, g window, l lamp glass, x gone"""
    o = dict(b=[], g=[], l=[]); names = [m.get('name') for m in Src(OBD + src + '.glb').j['materials']]; s = Src(OBD + src + '.glb'); cfg = dict(cfg); cfg['drop'] = set(cfg.get('drop', ())) | {i for i, q in enumerate(s.items) if I.get(i, M.get(names[q['mat']] if q['mat'] >= 0 else None, default or BLK))[0] == 'x'}
    for p in load(src, cfg):
        t = I.get(p['i'], M.get(p['m'], default or BLK)); k = t[0]
        if t[1] is not None: p['C'][:] = t[1]
        if len(t) > 2 and t[2] is not None: p['M'][:] = t[2]
        if len(t) > 3 and t[3] is not None: p['R'][:] = t[3]
        p['L'][:] = t[4] if len(t) > 4 else 0; p['P'][:] = k == 'p'
        if k == 'f': p['A'][:] = -1
        if k in 'gl': p['A'][:] = .42
        p['U'] = np.zeros((len(p['V']), 2)); p['U'][:, 0] = p['i'] / 1000
        for q in (tweak(p) or [p]) if tweak else [p]:
            if not len(q['F']): continue
            z = {2: 'l', 3: 'b'}.get(q['P'].max(), 'b' if k in 'pbf' else k); w = q['P'].max() > 1.5
            if w: q['P'][:] = 0; q['A'][:] = .42 if z == 'l' else np.minimum(q['A'], 1)
            o[z].append(strip(q))
    return [join(x) if x else part(np.zeros((3, 3)), [[0, 1, 2]]) for x in (o['b'], o['g'], o['l'])]
def prepare(id, parts, spec, tyre, low=.35, two=True):
    """step 1: what is seen, kept in a file"""
    b, g, l = parts; ty = put(wheels.tyre(*tyre, 40, 0), spec); g = take(g, seen(g['V'], g['F'], 100, .005, -.1)); o, t = split_seen(b, g, ty, low); print(len(b['F']), 'outside', len(o['F']), 'through', len(t['F']), 'glass', len(g['F']), 'lens', len(l['F']))
    c = o['V'][o['P'] > .5]; print('body', c.min(0).round(3), c.max(0).round(3)); pickle.dump((o, t, g, l), open(TMP + id + '.pkl', 'wb'))
def saved(id): return pickle.load(open(TMP + id + '.pkl', 'rb'))
def table(paint=14500, rest=7000, lamp=1500, fine=2000, far=(3200, 1800)):
    return [[(FINE, fine, .003, 0, .8, .03, .01), (LAMP, lamp, .002, .0002, .8, .004, .01), (PAINTED, paint, .25, .0002, .8, .02, .01), (METAL, 1300, .01, .0003, .7, .01, .006), (REST, rest, .003, .0004, .55, .01, .016)],
            [(FINE, 260, .002, .0006, .5, .02, .03), (LAMP, 480, .002, .0004, .5, .01, .02), (PAINTED, far[0], .12, .0006, .8, .01, .04), (METAL, 420, .01, .0006, .5, .01, .02), (REST, far[1], .002, .0006, .4, .006, .05)]]
def pipe(x, y, z, r, l=.16, n=28, tilt=0., C=(.55, .55, .56), wall=.003):
    """tail pipe that opens backwards at z"""
    p = wheels.lathe([(-l, r), (-.004, r), (0, r - .0015), (-.004, r - wall), (-l * .7, r - wall)], n, C, M=1., R=.16, sharp=50, flip=True); q = wheels.lathe([(-l * .69, r - wall), (-l * .7, 0)], n, (.01, .01, .01), R=.8, flip=True); p = join([p, q]); t = np.radians(tilt); B = np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]); V = p['V'] @ B.T; N = p['N'] @ B.T; p['V'] = V + [x, y, z]; p['N'] = N; return p
def pipes(P): return [join([pipe(*q, n=k) for q in P]) for k in (28, 10)]
def two_tone(p, thr=.3, bright=(.5, .5, .51), dark=(.012, .012, .013), Rb=.25, Rd=.35, Mb=.9, Md=.1, soft=0):
    """rim with polished faces: cut exactly along the edge of the picture's bright faces; soft = drop loose bright bits below so many triangles"""
    p = strip(p); a, b = hot(p, p['C'].max(1), thr); o = []
    for q, C, R, M in ((a, bright, Rb, Mb), (b, dark, Rd, Md)):
        if len(q['F']): q['C'] = np.tile(np.array(C, float), (len(q['V']), 1)); q['R'][:] = R; q['M'][:] = M; o.append(q)
    return join(o)
def front_pieces(p, x, rmax=9):
    """only the pieces of a wheel that lie wholly outside x (not the source's own brake, hub and tyre)"""
    c = components(p['V'], p['F']); n = c.max() + 1; f = p['V'][p['F']]; lo = np.full(n, 9.); hi = np.zeros(n); np.minimum.at(lo, c, f[..., 0].min(1)); np.maximum.at(hi, c, np.hypot(f[..., 1], f[..., 2]).max(1)); return take(p, (lo[c] > x) & (hi[c] < rmax))
def barrel(r, x0, x1, C=(.03, .03, .032), M=.6, R=.4, n=48):
    """the drum of a rim, seen from outside; x0 back, x1 front"""
    return wheels.lathe([(x1, r), (x1 - .012, r - .006), (x1 - .04, r - .012), (x0, r - .012)], n, C, M=M, R=R, sharp=50)
def seat(o, y, rear, tilt=0, w=.52, h=.111, x=0., sink=0., gap=.002):
    """where a plate at height y touches the car: (x, y, z). tilt as in plate()"""
    V, F = o['V'], o['F']; rng = np.random.default_rng(0); T = V[F]; c = T.mean(1); T = T[(np.abs(c[:, 0] - x) < w) & (np.abs(c[:, 1] - y) < .3) & ((c[:, 2] < 0) == rear)]; u = rng.random((60, len(T), 2)); m = u.sum(2) > 1; u[m] = 1 - u[m]; Q = (T[None, :, 0] + (T[:, 1] - T[:, 0])[None] * u[..., :1] + (T[:, 2] - T[:, 0])[None] * u[..., 1:]).reshape(-1, 3); Q = np.vstack([Q, T.reshape(-1, 3)]); Q = Q[(np.abs(Q[:, 0] - x) < w / 2) & (np.abs(Q[:, 1] - y) < h / 2)]
    s = -1 if rear else 1; z = (s * Q[:, 2] + np.tan(np.radians(tilt)) * (Q[:, 1] - y)).max(); print('    plate', 'rear' if rear else 'front', 'y', y, 'z', round(s * z, 3)); return (x, y, s * (z + gap - sink))
def roundel(x, r, C=((.02, .16, .5), (.75, .76, .77)), n=32):
    """blue and white badge in the middle of a wheel, black ring round it"""
    o = [wheels.lathe([(x + .001, r * .60), (x + .0012, r * .92), (x - .001, r), (x - .012, r)], n, (.012, .012, .013), M=0, R=.2, sharp=50)]
    for k in range(4): a = np.linspace(k, k + 1, max(n // 4, 2) + 1) * np.pi / 2; V = np.r_[[[x + .001, 0, 0]], np.c_[np.full(len(a), x + .001), np.cos(a) * r * .6, np.sin(a) * r * .6]]; F = [[0, i, i + 1] for i in range(1, len(a))]; o.append(part(V, F, np.tile([1., 0, 0], (len(V), 1)), C=C[k % 2], R=.25))
    return join([strip(q) for q in o])
def rings(f): return [f(32), f(12)]
def slab(p, v, lo, hi):
    """(what lies between lo and hi of the per-corner value v, the rest), cut exactly"""
    q = strip(p); q['U'] = np.c_[p['U'][:, 0], v]; a, d = split_level(q, q['U'][:, 1] - lo); m = d[a['F']].sum(1) > 0; x, r = take(a, m), [take(a, ~m)]
    if len(x['F']): a, d = split_level(x, hi - x['U'][:, 1]); m = d[a['F']].sum(1) > 0; x = take(a, m); r.append(take(a, ~m))
    r = [y for y in r if len(y['F'])]; r = join(r) if r else take(q, np.zeros(len(q['F']), bool))
    for y in (x, r): y['U'][:, 1] = 0
    return x, r
def tint(p, C, R=.12, M=0., L=0.): p['C'][:] = C; p['R'][:] = R; p['M'][:] = M; p['L'][:] = L; return p
def std(cab=None, **k):
    """cabin from solids with dark tub, for closed cars"""
    return cabin.make(**k)
def flat_rim(w, tol=.0035, small=2.5e-5, nx=.25, dark=.12):
    """rim for the far level: what one sees of it from the side, traced as flat shapes in their real depth. Clean spokes with few triangles"""
    import shapely; from shapely.ops import unary_union; from scipy.spatial import cKDTree; from plate import tri
    w = fine(w, .010); V, F = w['V'], w['F']; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n = nz(g); c = V[F].mean(1); m = trimesh.Trimesh(V, F, process=False); o = c + [.0015, 0, 0]; free = ~m.ray.intersects_any(o, np.tile([1., 0, 0], (len(o), 1))); s = (n[:, 0] > nx) & free; lum = w['C'][F].mean((1, 2)); out = []; r = np.hypot(c[:, 1], c[:, 2]).max()
    for k in ((lum <= dark), (lum > dark)):
        q = np.flatnonzero(s & k & (c[:, 0] > -.01))
        if not len(q): continue
        P = [shapely.Polygon(V[F[i]][:, 1:]).buffer(.0012, join_style='mitre') for i in q]; u = unary_union(P).buffer(-.0014, join_style='mitre').simplify(tol); u = [a for a in (u.geoms if hasattr(u, 'geoms') else [u]) if a.area > small]; u = [shapely.Polygon(a.exterior, [h for h in a.interiors if shapely.Polygon(h).area > small]) for a in u]
        idx = np.unique(F[q]); tr = cKDTree(V[idx][:, 1:]); fc = cKDTree(c[q][:, 1:])
        for a in u:
            t = tri(shapely.segmentize(a, .06)).reshape(-1, 2); d, i = tr.query(t, k=6); W = 1 / (d + .002); W /= W.sum(1, keepdims=True); i = idx[i]; x = np.median(V[i][..., 0], axis=1); N = np.einsum('ij,ijk->ik', W, w['N'][i]); N = nz(N * [1, .5, .5] + [.25, 0, 0]); G = np.arange(len(t)).reshape(-1, 3); Q = np.c_[x, t]; h = np.cross(Q[G[:, 1]] - Q[G[:, 0]], Q[G[:, 2]] - Q[G[:, 0]])[:, 0]; G[h < 0] = G[h < 0][:, ::-1]; p = part(Q, G, N); p['C'] = np.tile(np.median(w['C'][i[:, 0]], axis=0), (len(t), 1)); p['M'][:] = np.median(w['M'][i[:, 0]]); p['R'][:] = max(np.median(w['R'][i[:, 0]]), .3); out.append(strip(p))
    return tidy(join(out), corner=.6)
def lean(t, n=900):
    """what of the source's own inside stays (pillars, edges of the roof), thinned by itself so that seats and driver keep their share"""
    t = drop_small(strip(t), .06)
    if len(t['F']) <= n: return t
    y = simplify(weld(t, .001, .5), n, wn=.004, wc=.01, err=.03); y = sloppy(t, n) if len(y['F']) > 1.4 * n else y; return strip(y)
def outward(p, d):
    """faces turned so that they look the way d(centre) says"""
    V, F = p['V'], p['F']; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); b = (n * d(V[F].mean(1))).sum(1) < 0; q = split_corners(p); F = q['F'].copy(); F[b] = F[b][:, ::-1]; q['F'] = F; g = np.cross(q['V'][F[:, 1]] - q['V'][F[:, 0]], q['V'][F[:, 2]] - q['V'][F[:, 0]]); m = (np.einsum('ij,ikj->ik', g, q['N'][F]) < 0); v = F[m]; q['N'][v] *= -1; return q
def split_corners(p): i = p['F'].ravel(); return {k: (np.arange(len(i)).reshape(-1, 3) if k == 'F' else (v[i].copy() if isinstance(v, np.ndarray) and len(v) == len(p['V']) else v)) for k, v in p.items()}
def fine(p, h):
    """no edge longer than h"""
    p = strip(p); K = [k for k in p if k != 'F']
    for _ in range(8):
        V, F = p['V'], p['F']; L = np.stack([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 1); m = L > h
        if not m.any(): break
        V, F, a = split_edges(V, F, m, [p[k] for k in K if k != 'V']); p = dict(zip([k for k in K if k != 'V'], a), V=V, F=F)
    return p
def wheel_of(src, rims, tyre, rr, unit, sx=1., refine=None, **k):
    """parts of the source's left wheel with the hub at the origin, rim of radius rr (metres)"""
    s = Src(OBD + src + '.glb'); V = s.items[tyre]['V']; c = (V.max(0) + V.min(0)) / 2; r = max(np.hypot(*(s.items[i]['V'][:, 1:] - c[1:]).T).max() for i in rims); f = rr / r; print('wheel centre', c, 'tyre r', np.ptp(V[:, 1]) / 2 * unit, 'w', np.ptp(V[:, 0]) * unit, 'rim r', r * unit)
    return [p for p in load(src, dict(fit=lambda V, i: (V - c) * [unit * sx, f, f], refine=refine or {}, drop=[i for i in range(len(s.items)) if i not in rims], **k))]
def bar(P, r, bend=.08, n=12, C=(.012, .012, .0125), M=0., R=.3, k=6, closed=False):
    """round tube along straight lines, corners bent with radius `bend`; ends closed"""
    P = [np.array(p, float) for p in P]; Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = nz((a - b)[None])[0], nz((c - b)[None])[0]; w = np.arccos(np.clip(u @ v, -1, 1))
        if w > 3.1: Q.append(b); continue
        t = min(bend / np.tan(w / 2), .48 * np.linalg.norm(a - b), .48 * np.linalg.norm(c - b)); s = np.linspace(0, 1, k + 1)[:, None]; Q += list((1 - s) ** 2 * (b + u * t) + 2 * s * (1 - s) * b + s * s * (b + v * t))
    Q = np.array(Q + [P[-1]]); T = nz(np.gradient(Q, axis=0) if len(Q) > 2 else np.repeat((Q[1:] - Q[:1]), 2, 0)); a = np.linspace(0, 2 * np.pi, n, endpoint=False); u = np.cross(T[0], [0, 0, 1.] if abs(T[0, 2]) < .8 else [1., 0, 0]); V, N = [], []; rr = np.broadcast_to(r, len(Q))
    for q, t, x in zip(Q, T, rr): u = u - t * (u @ t); u /= np.linalg.norm(u); d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * np.cross(t, u); N.append(d); V.append(q + d * x)
    V, N = np.vstack(V), np.vstack(N); i = np.arange(len(Q) - 1)[:, None] * n; j = np.arange(n); m = (j + 1) % n; F = np.concatenate([np.stack([i + j, i + m, i + n + j], -1).reshape(-1, 3), np.stack([i + m, i + n + m, i + n + j], -1).reshape(-1, 3)]); o = [part(V, F, N, C=C, M=M, R=R)]
    for e, s in ((0, -1), (len(Q) - 1, 1)): f = np.array([[0, 1 + y, 1 + (y + 1) % n] for y in range(n)]); o.append(part(np.vstack([Q[e], V[e * n:e * n + n]]), f if s > 0 else f[:, ::-1], np.tile(T[e] * s, (n + 1, 1)), C=C, M=M, R=R))
    return join([strip(x) for x in o])
def hoop(x, y0, y1, z0, z1, r=.022, top=None, legs=True, back=None, n=12, **k):
    """roll-over bar: feet at (+-x, y0, z0), top y1 at z1; back = (y, z) of the feet of the two stays"""
    t = top or x * .82; o = [bar([(-x, y0, z0), (-x, y0 + (y1 - y0) * .55, z0 + (z1 - z0) * .55), (-t, y1, z1), (t, y1, z1), (x, y0 + (y1 - y0) * .55, z0 + (z1 - z0) * .55), (x, y0, z0)], r, .12, n, **k)]
    if back: o += [bar([(s * t * .92, y1 - .035, z1), (s * t * .95, *back)], r * .9, 0, n, **k) for s in (-1, 1)]
    return join(o)
def pilot(x, hip, wheel, helmet=(.75, .10, .02), stripe=(.8, .8, .78), suit=(.02, .02, .025), back=.36, head=0., k=1., n=2400, floor=-9):
    """driver for an open car, seen without glass: (body, [helmet near, helmet far]) with a visor whose edges are cut exactly"""
    b = cabin.driver(x, hip, back=back, wheel=wheel, suit=suit, n=n + 500, head=head); t = np.tan(back * .9); s = .74 + head; H = np.array([x, hip[0] + s, hip[1] + .13 - s * t]); m = np.linalg.norm((b['V'][b['F']].mean(1) - H) / [.15, .165, .18], axis=1) > 1; c = b['V'][b['F']]; m &= ~((c[..., 1].max(1) > H[1] - .20) & (np.hypot(c[..., 0] - H[0], c[..., 2] - H[2]).min(1) < .10)) & (c[..., 1].min(1) > floor); b = join([strip(take(b, m)), strip(bar([H + [0, -.34, -.06], H + [0, -.05, 0]], .058, n=16, C=suit, R=.85))]); K = 1.02 * k
    def f(q):
        p = q / K; d = smin(ell(p, [0, .015, -.005], (.128, .142, .152)), ell(p, [0, -.07, .06], (.092, .062, .10)), .05); d = smax(d, -(p[:, 1] + .125), .02); v = np.maximum(np.maximum(-.052 - p[:, 1], p[:, 1] - .056), .02 - p[:, 2] + .5 * np.maximum(p[:, 1], 0)); d = smax(d, -smax(-(d + .004), v, .004), .002)
        return smin(d, box(p, (0, .152, -.03), (.035, .006, .05), .006), .01)
    V, N, F = mc(lambda q: f(q) * K, (-.17 * K, -.16 * K, -.2 * K), (.17 * K, .2 * K, .21 * K), .0075 * K); p = part(V, F, N, C=helmet, R=.18); q = V / K; vis = np.minimum(np.minimum(q[:, 1] + .050, .054 - q[:, 1]), q[:, 2] - .022 - .5 * np.maximum(q[:, 1], 0)); a, r = hot(p, vis, 0); tint(a, (.004, .005, .008), .04); o = [a]
    e, r = hot(r, -.098 - r['V'][:, 1] / K, 0); tint(e, (.012, .012, .013), .6); o.append(e); s1, r = hot(r, .024 - np.abs(r['V'][:, 0] / K), 0); u, w = hot(s1, s1['V'][:, 1] / K - .054, 0) if len(s1['F']) else (s1, s1); tint(u, stripe, .18); o += [u, w, r]; o = [strip(z) for z in o if len(z['F'])]
    g = lambda c: join([strip(z) for z in (simplify(weld(y, .0005, .8), max(int(c * len(y['F']) / sum(len(i['F']) for i in o)), 12), wn=.01, wc=.02) for y in o)]); return b, [glb.moved(g(c), H) for c in (1900, 330)]
def slate(V, C=(.006, .006, .0065), R=.9, A=.3):
    """flat dark four-corner sheet, both sides"""
    V = np.array(V, float); n = np.cross(V[1] - V[0], V[2] - V[0]); n /= np.linalg.norm(n); return join([part(V, [[0, 1, 2], [0, 2, 3]], np.tile(n, (4, 1)), C=C, R=R, A=A), part(V, [[0, 2, 1], [0, 3, 2]], np.tile(-n, (4, 1)), C=C, R=R, A=A)])
def pre(p, n, wn=.01, wc=.01, err=.004):
    """a heavy piece of a source thinned by itself before the rest"""
    if len(p['F']) <= n: return p
    q = weld(strip(p), .0001, .8)
    return strip(simplify(q, n, wn=wn, wc=wc, err=err)) if len(q['F']) > n else p
def spring(a, b, r, w, turns, n=5, k=9, **m):
    """coil spring from a to b"""
    a, b = np.array(a, float), np.array(b, float); t = nz((b - a)[None])[0]; u = nz(np.cross(t, [0, 0, 1.])[None])[0]; v = np.cross(t, u); s = np.linspace(0, 1, int(turns * k) + 1); h = s * turns * 2 * np.pi; P = a + (b - a) * s[:, None] + r * (np.cos(h)[:, None] * u + np.sin(h)[:, None] * v); T = nz(np.gradient(P, axis=0)); R = nz(P - (a + (b - a) * s[:, None])); Q = np.cross(T, R); g = np.linspace(0, 2 * np.pi, n, endpoint=False)
    N = (np.cos(g)[None, :, None] * R[:, None] + np.sin(g)[None, :, None] * Q[:, None]); V = (P[:, None] + w * N).reshape(-1, 3); N = N.reshape(-1, 3); i = np.arange(len(P) - 1)[:, None] * n; j = np.arange(n); e = (j + 1) % n; F = np.concatenate([np.stack([i + j, i + e, i + n + j], -1).reshape(-1, 3), np.stack([i + e, i + n + e, i + n + j], -1).reshape(-1, 3)]); p = part(V, F, N, **m); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    b = (f * N[F].sum(1)).sum(1) < 0; p['F'] = F.copy(); p['F'][b] = F[b][:, ::-1]; return p
def patches(a, b, size):
    """a surface cut in two kinds: patches smaller than size go over to the other kind -> (a, b)"""
    o = [[], []]
    for k, p in enumerate((a, b)):
        if not len(p['F']): continue
        _, j = np.unique(np.round(p['V'] / .00005), axis=0, return_inverse=True); c = components(p['V'], j.ravel()[p['F']]); n = c.max() + 1; f = p['V'][p['F']]; lo = np.full((n, 3), 9.); hi = -lo; [np.minimum.at(lo, c, f[:, j]) for j in range(3)]; [np.maximum.at(hi, c, f[:, j]) for j in range(3)]; m = np.linalg.norm(hi - lo, axis=1)[c] < size
        o[k].append(take(p, ~m)); o[1 - k].append(take(p, m))
    return [join([strip(q) for q in x if len(q['F'])]) if any(len(q['F']) for q in x) else take(a, np.zeros(len(a['F']), bool)) for x in o]
