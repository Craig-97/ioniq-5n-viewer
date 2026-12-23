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
def split_seen(body, glass, tyres, inner_low=.35, res=.0045, n=170):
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
def far_only(p):
    """what fills enough of the picture from a distance: insides of gaps, grille depths and the like go"""
    j = p; s = seen(j['V'], j['F'], 90, .008, share=.12); f = j['F'][:, 0]; s |= (j['L'][f] > .05) | (j['A'][f] < -.5); a = np.linalg.norm(np.cross(j['V'][j['F'][:, 1]] - j['V'][j['F'][:, 0]], j['V'][j['F'][:, 2]] - j['V'][j['F'][:, 0]]), axis=1); print('    for far', s.sum(), 'of', len(s)); return take(p, s)
def hot(p, v, thr):
    """cut a lamp glass along v = thr (one value per corner): (bright cells, dark frame)"""
    q, d = split_level(p, v - thr); m = d[q['F']].sum(1) > 0; return take(q, m), take(q, ~m)
def lod(b, table, far=0):
    """table: list of (yes/no per corner, triangles, wn, weld, corner, wc, err)"""
    o = []
    for sel, n, wn, wd, co, wc, err in table:
        x, b = groups(b, sel(b))
        if not len(x['F']): continue
        n0 = len(x['F']); x = debevel(x) if far and x['P'].mean() > .5 else x; x = weld(x, wd, co) if wd else tidy(x, corner=co)
        if far: x = drop_small(x, far)
        y = simplify(x, n, wn=wn, wc=wc, err=err, wa=.004) if len(x['F']) > n else x
        
        if len(y['F']) > 1.35 * n and far:
            y = simplify(debevel(weld(x, wd * 2.5, co)), n, wn=wn, wc=wc, err=err * 1.5, wa=.002)
            if len(y['F']) > 1.6 * n: print('    rough'); y = sloppy(x, n)
        print('   ', n0, '->', len(y['F']), 'of', n, 'error mm', round(y.get('err', 0) * 1000, 1)); o.append({k: v for k, v in y.items() if k != 'err'})
    return join(o)
PAINTED = lambda p: p['P'] > .5; LAMP = lambda p: p['L'] > .05; REST = lambda p: np.ones(len(p['V']), bool); FINE = lambda p: p['A'] < -.5   # FINE: marked with A = -1 on the way
def rim_only(p, keep=lambda V: True, res=.0025): return take(p, seen(p['V'], p['F'], 110, res, -1.) & (p['V'][p['F']].mean(1)[:, 0] > -.09))
def bake_wheel(p):
    """shade that turns with the wheel: baked standing free, averaged round the axle"""
    occ = trimesh.Trimesh(p['V'], p['F'], process=False); bake(p, occ, 72, dist=.25, ground=False, floor=.05); r = np.hypot(p['V'][:, 1], p['V'][:, 2]); return p
def put(w, spec, wr=None):
    b = []
    for p, z, t, r in ((w, spec['wheelbase'] / 2, spec['trackF'], spec['radiusF']), (wr or w, -spec['wheelbase'] / 2, spec['trackR'], spec['radiusR'])): b += [glb.moved(p, (t / 2, r, z)), glb.moved(glb.mirror(p), (-t / 2, r, z))]
    return join(b)
def finish(id, body, glass, wheel, table, cab, plates, wheelr=None, spec=None, glass_n=(900, 260), cab_n=(5200, 900), wheel_n=(4800, 520), wheel_wn=.0025, tyre=None, fixed=None, extra=None):
    """body: outside parts joined; wheel: (rim part with hub at the origin); tyre (r, w, rim); cab: joined cabin; plates [(text, rear, at, tilt)]"""
    t0 = __import__('time').time(); out = {}; P = [join([plate_(*q, far=f) for q in plates]) for f in (False, True)]
    for k in (0, 1):
        print(id, 'level', k); body = far_only(body) if k else body; b = lod(body, table[k], (0, .05)[k]); b = join([b, P[k]] + ([strip(fixed[k])] if fixed else [])); c = simplify(cab, cab_n[k], wn=.008, wc=.02); g = simplify(glass, glass_n[k], wn=.03, wc=.02) if len(glass['F']) > glass_n[k] else tidy(glass)
        w = simplify(weld(wheel, (.0003, .0012)[k], (.85, .5)[k]), wheel_n[k], wn=wheel_wn, wc=.004, err=.03); w = sloppy(wheel, wheel_n[k]) if len(w['F']) > wheel_n[k] * 1.4 else w; ty = wheels.tyre(*tyre, (72, 36)[k], 1 - k)
        d = wheels.disc(*spec['disc'], n=(44, 20)[k]); w = join([w, d]); w = bake_wheel(w) if k == 0 else w
        if k: w['A'][:] = np.where(w['V'][:, 0] < -.02, .4, .85)
        w = join([w, ty]); w = {q: v for q, v in w.items() if q != 'err'}
        # shade of the finished thing by the finished thing
        full = join([b, c, g, put(w, spec)]); occ = trimesh.Trimesh(full['V'], full['F'], process=False); b = bake(b, occ, 96 if k == 0 else 48, floor=.04); b['A'] = np.clip(.42 + .58 * b['A'], 0, 1) if k else b['A']; no = join([b, c, g]); c = bake(c, trimesh.Trimesh(no['V'], no['F'], process=False), 64, floor=.06)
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
