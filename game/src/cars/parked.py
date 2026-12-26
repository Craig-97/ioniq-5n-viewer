"""Cars and vans that stand in the car park and the paddock: each one mesh (dark glass, wheels and all) in four levels of detail.
python parked.py part <id>...   prepares each car (needs the source models), python parked.py pack   writes assets/parked_hi.glb and parked_lo.glb"""
import sys, os, json, pickle, re
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/ready', H]
from common import *
from lib import wheels
from plate import plate; from plates_new import find, T as T_; from lib.build import place
OUT = '/tmp/claude-0/s/355479576542/scratchpad/parked/'; AST = H + '/../../assets/'
K = {  # look of a kind of surface: colour (None keeps the source's), paint, metal, rough, lamp
 'paint': (None, 1, .1, .4, 0), 'glass': ((.010, .012, .013), 0, 0, .04, 0), 'red': ((.30, .010, .008), 0, 0, .12, .4), 'amber': ((.55, .16, .02), 0, 0, .15, .8), 'lamp': ((.42, .43, .45), 0, .75, .12, 0), 'chrome': ((.62, .63, .65), 0, 1, .14, 0), 'rim': ((.42, .43, .45), 0, .8, .32, 0),
 'dark': ((.012, .012, .013), 0, 0, .6, 0), 'black': ((.008, .008, .009), 0, 0, .25, 0), 'tyre': ((.011, .011, .012), 0, 0, .88, 0), 'keep': (None, 0, 0, .5, 0), 'steel': ((.10, .10, .10), 0, .5, .5, 0)}
NAMES = [('pneu|tire|tyre|rubber', 'tyre'), ('vidro|glass|window|vitre', 'glass'), ('cromado|chrome', 'chrome'), ('brake|freio', 'steel'), ('rearlights_white|front_lamps|headlight', 'lamp'), ('brakelights|vermelhos', 'red'), ('blinker|orange|laranja', 'amber'), ('plast|black|preto|panel|inter|leather|sits|void', 'dark')]
def lum(c): return c @ np.array([.21, .72, .07])
# len: metres over the bumpers; mats: name (start of it) or number -> kind; drop: materials left out; plate: (height front, height rear); paint kinds can also be picked by colour
CFG = {
 'citroen-c3': dict(len=3.941, mats={'Carro_Pintura': 'paint', 'Carro_Roda': 'rim', 'Carro_Refletor': 'keep', 'FrontColor': 'dark'}, y=(.47, .80)),
 'kia-sportage': dict(len=4.515, mats={'mirror': 'chrome', '#': 'auto'}, y=(.53, .52)),
 'mercedes-sprinter': dict(len=5.91, cut=True, mats={'Carrosserie': 'white', 'Vitre': 'glass'}, y=(.50, .72)),
 'peugeot-3008': dict(len=4.447, mats={'CarPaint': 'paint', 'rims_black': 'steel', 'wheel.001': 'tyre', 'Material.007': 'glass', 'Material.012': 'glass', 'Metal_Bling': 'chrome', 'Material.lar': 'red', 'Material.021': 'red'}, y=(.43, .85)),
 'renault-duster': dict(len=4.315, mats={'varnish': 'paint', 'metal_dark': 'steel', 'metal': 'rim', 'glass': 'glass'}, y=(.52, .86)),
 'hyundai-tucson': dict(len=4.475, mats={'varnish': 'paint', 'metal_dark': 'steel', 'metal': 'rim', 'brakes': 'steel'}, y=(.45, .60)),
 'volvo-v40': dict(len=4.369, mats={'Carro_Pintura': 'paint', 'Carro_Roda': 'rim', 'Carro_Vidros_Vermelhos': 'red', 'Carro_Refletor': 'keep', 'Carro_Logo': 'chrome', 'FrontColor': 'dark'}, y=(.42, .58)),
 'vw-amarok': dict(len=5.254, mats={'phong5': 'colour', 'phong15': 'lamp', 'mirror': 'chrome', 'EXT_GLASS': 'red', 'plate': 'none', 'standardSurface1': 'steel', 'phong18': 'keep', 'phong19': 'keep', 'dorr_R': 'colour'}, y=(.62, .70)),
 'vw-polo': dict(len=3.970, mats={'primary': 'paint', 'glass': 'glass', 'wheel.4': 'tyre', 'wheel.3': 'rim', 'chassis.13': 'red', 'chassis.8': 'chrome', 'chassis.10': 'chrome'}, y=(.44, .55), ly=.97, flip=1),
 'vw-up': dict(len=3.540, mats={'BodyPaint': 'paint', 'Color_001': 'paint', 'wheel': 'rim', 'white': 'lamp', 'plate': 'none', 'Mirror': 'chrome', 'Color_A01': 'red', 'material_10': 'red', 'GrayMetal': 'chrome', '13__': 'chrome'}, y=(.45, .42)),
 'ford-escort': dict(len=4.060, mats={'material': 'colour', 'GLASS_red': 'red', 'GLASS_orange': 'amber', 'GLASS_shader_headlight': 'lamp', 'XR3_wheel': 'rim', 'XR3_metal': 'rim', 'ezo_plate': 'none', 'XR3_lett': 'keep'}, y=(.42, .62)),
 'ford-focus': dict(len=4.481, mats={'primary': 'paint', 'wheel.1': 'rim', 'Salon.0': 'chrome', 'right_front_light': 'ends', 'zad': 'ends', 'material': 'ends', 'Material.001': 'none', 'black.0': 'dark'}, y=(.42, .78), flip=1),
 'renault-captur': dict(len=4.239, mats={'auto_13': 'black', 'vehicle_generic': 'paint', 'Translucent_Glass_Dark': 'red', 'Translucent_Glass_Gray': 'glass', 'Mirror_01': 'rim', 'qx60': 'chrome'}, y=(.45, .60), flip=1),
}
OWN = ['bmwe36m3', 'bmwe46m3', 'bmwm2', 'bmwm3e30', 'civicek9', 'cliors182', 'fiestast8', 'fiestazetecs', 'golfgti75', 'gryaris', 'gt3', 'meganers250', 'minicooper', 'peugeot205gti']
def kind(c, nm, i, al):
    if '#' in c['mats'] and not nm.startswith('mirror'): return 'glass' if al < .75 else 'auto'
    for k in sorted(c['mats'], key=lambda k: -len(str(k))):
        if (isinstance(k, int) and k == i) or (isinstance(k, str) and nm.startswith(k)): return c['mats'][k]
    for r, k in NAMES:
        if re.search(r, nm, re.I): return k
    return 'glass' if al < .75 else 'keep'
def source(id, show=None):
    c = CFG[id]; s = Src(OBD + id + '.glb'); nm = [m.get('name') or '?' for m in s.j['materials']]
    q = [i for i in s.items if kind(c, nm[i['mat']], i['mat'], 1) != 'none' and np.ptp(i['V'], 0).max() > 0]; A = np.vstack([i['V'] for i in q]); lo, hi = np.percentile(A, .02, 0), np.percentile(A, 99.98, 0); d = hi - lo; k = c['len'] / d.max(); m = (lo + hi) / 2; flip = c.get('flip', False)
    def fit(V, i):
        Q = (V - m) * k; Q[:, 1] = (V[:, 1] - lo[1]) * k
        if d[0] > d[2]: Q = np.c_[-Q[:, 2], Q[:, 1], Q[:, 0]]
        return np.c_[-Q[:, 0], Q[:, 1], -Q[:, 2]] if flip else Q
    tex = dict(tol=.10, small=.02, rounds=5); P = load(id, dict(fit=fit, refine={n: tex for n in nm if not re.search('inter|int_|engine|dorr|chassis.17|Salon', n, re.I)})); o = []; I = {n: i for i, n in enumerate(nm)}
    for p in P:
        if d[0] > d[2]: p['N'] = np.c_[-p['N'][:, 2], p['N'][:, 1], p['N'][:, 0]]
        if flip: p['N'] = p['N'] * [-1, 1, -1]
        mi = s.items[p['i']]['mat']; w = kind(c, nm[mi], mi, np.median(p['al'])); n = len(p['V'])
        if w == 'none': continue
        if w == 'auto':      # materials with names that say nothing: light grey is paint, red is a lamp
            q0 = p['C'][0]; w = 'red' if q0[0] > .5 and q0[1] < .2 else 'paint' if .86 < q0[0] < .9 or .60 < q0[0] < .62 or .76 < q0[0] < .78 or q0[0] > .98 else 'rim' if q0[0] > .4 else 'dark'
        if w == 'ends':
            f = p['V'][:, 2] < 0; [p[k].__setitem__(slice(None), v) for k, v in (('P', 0), ('M', 0), ('R', .12))]; p['L'][:] = np.where(f, .4, 0); p['C'][:] = np.where(f[:, None], K['red'][0], np.clip(p['C'], .05, .5))
        elif w in ('white', 'colour'):    # painted where the picture shows the body colour
            L = p['C']; mx, mn = L.max(1), L.min(1); on = (mx > .35) & (mx - mn < .25 * mx) if w == 'white' else (mx - mn > .45 * mx) & (mx > .05); p['P'] = on.astype(float); p['M'][:] = 0; p['R'][:] = np.where(on, .4, .5); p['L'][:] = 0
        else:
            C, a, M, R, l = K[w]; p['C'] = p['C'] if C is None else np.tile(np.array(C, float), (n, 1)); p['P'][:] = a; p['M'][:] = M; p['R'][:] = R; p['L'][:] = l
        if w == 'glass':     # clear covers: over the tail lamps red, over the head lamps bright
            V = p['V']; r = (V[:, 2] < -c['len'] / 2 + .62) & (np.abs(V[:, 0]) > .42) & (V[:, 1] < c.get('ly', 1.04)); f = (V[:, 2] > c['len'] / 2 - .95) & (V[:, 1] < .96) & (np.abs(V[:, 0]) > .3)
            p['C'][r] = K['red'][0]; p['L'][r] = .4; p['C'][f] = (.16, .17, .18); p['M'][f] = .3; p['R'][f] = .08
        p['U'][:] = 0; o.append(strip(p))
    b = join(o); keep = (np.abs(b['V'][:, 2]) < c['len'] / 2 + .05)[b['F']].all(1) & (b['V'][b['F']][:, :, 1] > -.05).all(1); return take(b, keep), c['len']
def uncover(p, L):
    """without the clear covers over the lamps: glass is solid and dark on a parked car, and would hide them"""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; V, F = p['V'], p['F']
    if not len(F): return p
    w = np.unique(np.round(V * 2e3).astype(int), axis=0, return_inverse=True)[1].ravel(); n = w.max() + 1; f = w[F]; l = cc(sp.coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)))[1][f[:, 0]]; M = V[F].mean(1); keep = np.ones(len(F), bool)
    for k in np.unique(l): m = l == k; c = np.abs(M[m]).mean(0); keep[m] = not (c[1] < .97 and c[2] > L / 2 - 1.1 and c[0] > .3)
    return take(p, keep)
def own(id):
    d = json.load(open(H + '/data/' + id + '.json')); n = glb.load(AST + 'cars/' + id + '.glb'); b, g = rt.assemble(n, d, 0); o = [strip(p) for p in b]
    for p in g: p = uncover(strip(p), d['length']); p['C'][:] = K['glass'][0]; p['P'][:] = 0; p['M'][:] = 0; p['R'][:] = .04; p['L'][:] = 0; o.append(p)
    return join(o), d['length']
def reds(b): return (b['C'][:, 0] > .2) & (b['C'][:, 1] < .5 * b['C'][:, 0]) & (b['P'] < .5)
def cut(b, L):
    """tail lamps that are only a picture on the body: cut out along their edge, one red, so that thinning cannot smear them"""
    from scipy.spatial import cKDTree; V = b['V']; r = reds(b) & (V[:, 2] < -L / 2 + .6) & (np.abs(V[:, 0]) > .55); f = r[b['F']].sum(1) > 1; x, y = take(b, f), take(b, ~f)
    x['C'][:] = K['red'][0]; x['P'][:] = 0; x['R'][:] = K['red'][3]; q = reds(y) & (y['V'][:, 2] < -L / 2 + .6); t = cKDTree(y['V'][~q]); i = t.query(y['V'][q])[1]
    for k in ('C', 'P', 'R'): y[k][q] = y[k][~q][i]
    return join([strip(x), strip(y)])
def thin(b, n, err, wn, wc, w=0):
    pa = (b['P'][b['F']].mean(1) > .5); o = []; a = len(b['F']); re_ = reds(b)[b['F']].all(1) if b.get('cut') else pa & False; b = {k: v for k, v in b.items() if k != 'cut'}
    if re_.any(): o.append(strip(simplify(take(b, re_), max(300, int(n * .04)), wn=wn, wc=wc, err=err, flags=0 | 4)))
    for sel, share in ((pa & ~re_, .5), (~pa & ~re_, .5)):
        x = take(b, sel); t = int(n * share)
        if not len(x['F']): continue
        x = weld(x, w, .5) if w else x
        for e in (err, err * 2, err * 4):
            y = simplify(x, t, wn=wn, wc=wc, err=e, flags=0 | 4)
            if len(y['F']) < t * 1.15: break
        if len(y['F']) > t * 1.3: y = sloppy(x, t, err * 2.5)
        o.append(strip(y))
    return join(o)
TXT = ['SF17 KNH', 'SN66 WXC', 'SY19 DLP', 'ST68 HGA', 'SG15 VRE', 'SL20 ZPM', 'SP64 TUN', 'SK71 BHO', 'SJ13 OYG', 'SM18 LRF', 'SV22 NAE', 'SC65 JKT', 'SR21 EWB']
def wrap(b, n, h=.032, off=.028):
    """far version: a closed skin around the car, coloured from what lies under it, then thinned"""
    from scipy.spatial import cKDTree; b = dict(b, C=b['C'].copy()); b['C'][b['P'] > .5] = .03
    m = trimesh.Trimesh(b['V'], b['F'], process=False); P, f = trimesh.sample.sample_surface_even(m, 90000, seed=1); w = trimesh.triangles.points_to_barycentric(b['V'][b['F'][f]], P); at_ = lambda k: np.einsum('ij,ij...->i...', w, b[k][b['F'][f]])
    X = np.percentile(np.abs(b['V'][:, 0]), 95) - .10; Z = b['V'][:, 2]; gx, gz = np.meshgrid(np.arange(-X, X, .02), np.arange(Z.min() + .16, Z.max() - .16, .02)); fl = np.c_[gx.ravel(), np.full(gx.size, .24), gz.ravel()]; dark = dict(C=np.full((len(fl), 3), .01), P=np.zeros(len(fl)), M=np.zeros(len(fl)), R=np.full(len(fl), .8), L=np.zeros(len(fl)), A=np.full(len(fl), .2))      # a floor, so that the skin has no inside
    P = np.vstack([P, fl]); T = cKDTree(P); at = lambda k: np.concatenate([at_(k), dark[k]])
    lo, hi = b['V'].min(0) - .1, b['V'].max(0) + .1; G = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]; g = np.stack(np.meshgrid(*G, indexing='ij'), -1); d = T.query(g.reshape(-1, 3), workers=1)[0].reshape(g.shape[:3])
    from scipy import ndimage as nd; out, _ = nd.label(d > .085); out = nd.binary_dilation(out == out[0, 0, 0], iterations=3) & (d > off); d = np.where(~out & (d > off), off - .02, d) - off      # what is shut in counts as solid
    from skimage.measure import marching_cubes; V, F, _, _ = marching_cubes(d, 0., spacing=(h, h, h)); V = V + lo; N = smooth_(V, F)
    if np.einsum('ij,ij->', N, V - V.mean(0)) < 0: F = F[:, ::-1]; N = -N
    V = V - N * off * .9; D, i = T.query(V, k=6); q = part(V, F, N); W = 1 / (D + .004); W /= W.sum(1, keepdims=True)
    for k in ('C', 'P', 'M', 'R', 'L', 'A'): q[k] = np.einsum('ij,ij...->i...', W, at(k)[i])
    q['P'] = np.round(q['P']); q['C'][q['P'] > .5] = .03; return strip(simplify(q, n, wn=.012, wc=.07, err=.2, flags=4))
def shares(b, L, n, err, wn, wc, crude):
    """thinning part by part, so that spokes cannot use up what the windows and lamps need; crude: may merge what will not thin further (never glass)"""
    V, F = b['V'], b['F']; M = V[F].mean(1); X = np.abs(M); pa = b['P'][F].mean(1) > .5; gl = ~pa & (np.abs(b['C'][F].mean(1) - K['glass'][0]).max(1) < .001) & (np.abs(b['R'][F].mean(1) - .04) < .01); la = ~pa & ~gl & (X[:, 2] > L / 2 - .9) & (X[:, 0] > .3) & (X[:, 1] < 1) & (X[:, 1] > .5); wh = ~pa & ~gl & ~la & (X[:, 1] < .68) & (X[:, 0] > .5); o = []
    for m, k in ((pa, .34), (gl, .02), (la, .12), (wh, .34), (~pa & ~gl & ~la & ~wh, .18)):
        if not m.any(): continue
        x = take(b, m); t = max(60, int(n * k))
        for e in (err, err * 2, err * 4):
            y = simplify(x, t, wn=wn, wc=wc, err=e, flags=4)
            if len(y['F']) < t * 1.15 or m is gl: break
        if crude and m is not gl and len(y['F']) > t * 1.6: y = sloppy(x, t, err * 2.5)
        o.append(strip(y))
    return join(o)
AGE = {0: 'bmwe36m3 bmwm3e30 civicek9 peugeot205gti minicooper ford-escort', 1: 'bmwe46m3 cliors182 ford-focus citroen-c3', 2: 'meganers250 fiestazetecs vw-polo vw-up volvo-v40 mercedes-sprinter vw-amarok', 4: 'gryaris gt3 kia-sportage hyundai-tucson'}      # which group of plates (plates_sheet.py); the rest 3
def panel(id, rear, at, n, w=.52):
    """a number plate as one flat piece: the shader looks its picture up (lamp code .3 front, .42 rear; red and green = place in the picture, blue = group), so every car can have its own number"""
    g = next((k for k, v in AGE.items() if id in v.split()), 3); x, y = w / 2, .0555; q = [(-x, -y), (x, -y), (x, y), (-x, y)]; V = [(a, b, 0) for a, b in q]; p = part(np.array(V, float), np.array([[0, 1, 2], [0, 2, 3]]), np.tile([0, 0, 1.], (4, 1)), R=.09, L=.42 if rear else .3); p['C'] = np.array([(a > 0, b > 0, (g / 4) ** 2) for a, b in q], float)
    e = []      # its rim
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; m = np.array([b[1] - a[1], a[0] - b[0], 0.]); m /= np.linalg.norm(m); e.append(part(np.array([(*a, 0), (*a, -.006), (*b, -.006), (*b, 0)]), np.array([[0, 1, 2], [0, 2, 3]]), np.tile(m, (4, 1)), C=(.6, .36, .01) if rear else (.6, .6, .6), R=.2))
    return strip(place(join([p, *e]), np.asarray(at, float), np.asarray(n, float)))
def make(id):
    own_ = id in OWN; b, L = own(id) if own_ else source(id); c_ = not own_ and CFG[id].get('cut'); b = cut(b, L) if c_ else b; V = b['V']
    hits = []
    if own_:
        for rear in (False, True):
            h = find(b, rear)
            if h: b = take(b, ~h[0]); hits.append((rear, *h[1:]))
    V = b['V']; b = take(b, grow(b, seen(V, b['F'], 110, .007, -.12))); pl, pn = [[], []], []
    for rear, at, z, w in hits:
        pn.append(panel(id, rear, at + z * .0008, z, w))
        for f in (0, 1): pl[f].append(strip(place(plate(T_[id], rear, w=min(520, round(w * 1000)), far=bool(f), turn=False), at + z * .0008, z)))
    if not own_:
        c = CFG[id]; t = TXT[list(CFG).index(id)]; V = b['V']
        for rear in (0, 1):
            y = c['y'][rear]; s = -1 if rear else 1; m = (np.abs(V[:, 0]) < .2) & (np.abs(V[:, 1] - y) < .06); z = (V[m, 2] * s).max() * s if m.any() else s * L / 2
            for f in (0, 1): pl[f].append(strip(plate(t, bool(rear), (0, y, z + s * .012), 3, far=bool(f))))
            k = np.radians(3); pn.append(panel(id, rear, (0, y, z + s * .012), (0, np.sin(k), s * np.cos(k))))
    al = join([b, *pl[0]]); occ = trimesh.Trimesh(al['V'], al['F'], process=False); r = []
    full = None
    for l, (n, e, wn, wc, w) in enumerate(((25000, .0016, .035, .03, 0), (7000, .006, .03, .04, .002))):
        b_ = (shares(b, L, n, e, wn, wc, l) if own_ else thin(dict(b, cut=1) if c_ else b, n, e, wn, wc, w))
        b_['L'][:] = 0; r.append(bake(join([b_, *pn]), occ, 48, floor=.05)); full = full if l else bake(join([b_, *pl[0]]), occ, 48, floor=.05)
    for n in (1900, 300): r.append(wrap(full, n))
    for x in r[2:]: x['L'][:] = 0
    pickle.dump(dict(L=L, w=float(np.percentile(np.abs(b['V'][:, 0]), 99)) * 2, h=float(b['V'][:, 1].max()), lods=r), open(OUT + id + '.pkl', 'wb')); print(id, 'plates', len(pl[0]), len(b['F']), [len(x['F']) for x in r], np.ptp(b['V'], 0).round(2), flush=True)
def look(ids, out, l=0):
    ims = []
    for i, id in enumerate(ids):
        d = pickle.load(open(OUT + id + '.pkl', 'rb')); C = [(.30, .02, .02), (.02, .09, .30), (.5, .51, .52), (.05, .06, .065), (.62, .62, .60)][i % 5]; sc = rt.Scene([d['lods'][l]], C, [], paintM=.3)
        for v in ('fq', 'rq'): e, a, f = rt.VIEWS[v]; k = max(1, d['L'] / 4.4); im = rt.render(sc, rt.camera([x * k for x in e], [x * k for x in a], f, 480, 300), 1.5); cv2.putText(im, id, (8, 20), 0, .6, (0, 0, 255), 2); ims.append(im)
    ims += [ims[0] * 0] * (-len(ims) % 4); cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]))
def pack():
    hi, lo, info = {}, {}, {}
    for id in [*CFG, *OWN, 'lorry-a', 'lorry-b', 'lorry-c', 'awning', 'cartrailer', 'boxtrailer', 'shelter', 'booth', 'picnic', 'generator', 'chest', 'chair', 'winw', 'winwb', 'wind', 'windb', 'glaz', 'door', 'steeldoor', 'roller']:
        d = pickle.load(open(OUT + id + '.pkl', 'rb')); info[id] = dict(l=round(d['L'], 3), w=round(d['w'], 3), h=round(d['h'], 3))
        for l, x in enumerate(d['lods']): (hi if l < 2 else lo)[f'{id}~{l}'] = x
    print(sum(glb.write(AST + 'parked_hi.glb', hi).values()), sum(glb.write(AST + 'parked_lo.glb', lo).values()), os.path.getsize(AST + 'parked_hi.glb'), os.path.getsize(AST + 'parked_lo.glb')); json.dump(info, open(H + '/data_parked.json', 'w'))
if __name__ == '__main__':
    from ready.build import grow
    if sys.argv[1] == 'part':
        import traceback
        for i in sys.argv[2:]:
            try: make(i)
            except Exception: print(i); traceback.print_exc()
    elif sys.argv[1] == 'far':
        for i in sys.argv[2:]:
            d = pickle.load(open(OUT + i + '.pkl', 'rb')); d['lods'][2:] = [wrap(d['lods'][0], n) for n in (1900, 300)]
            for x in d['lods']: x['L'][:] = 0
            pickle.dump(d, open(OUT + i + '.pkl', 'wb'))
    elif sys.argv[1] == 'pack': pack()
    else: look(sys.argv[3].split(','), sys.argv[2], int(sys.argv[4]))
