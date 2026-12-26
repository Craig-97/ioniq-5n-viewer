"""Trees for close up: the same scans (Poly Haven: fir_tree_01, island_tree_02, tree_small_02, CC0) and the same places as the pictures of view/surface.js, cut down to sprays.
Every group of needles or leaves becomes one card with a picture of a real spray of that scan; sun and sky light are stored at the corners.
trees.py match | make   -> assets/trees.glb, assets/trees.webp"""
import sys, os, json, numpy as np, cv2, trimesh; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/ready', H]
from lib.mesh import *; from lib import glb
S = '/tmp/claude-0/s/355479576542/scratchpad/'; R = os.environ.get('PH', S + 'ph/'); A = H + '/../../assets/'; SUN = nz(np.array([[-.58523, .48481, .64997]]))[0]; rng = np.random.default_rng(4)
def load(n, mesh=0):
    j = json.load(open(R + f'{n}/{n}.gltf')); b = open(R + f'{n}/' + j['buffers'][0]['uri'], 'rb').read(); o = []
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; return np.frombuffer(b, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for p in j['meshes'][mesh]['primitives']: V = acc(p['attributes']['POSITION']).astype(float); o.append((j['materials'][p['material']]['name'], V, acc(p['attributes']['NORMAL']).astype(float), acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(V), 2)), acc(p['indices']).reshape(-1, 3).astype(int)))
    return o
SRC = [('fir_tree_01', 0), ('fir_tree_01', 1), ('fir_tree_01', 2), ('island_tree_02', 0), ('tree_small_02', 0)]
LEAF = ('twig', 'leaves')
def turned(V, t): t = np.radians(t); c, s = np.cos(t), np.sin(t); return np.c_[V[:, 0] * c + V[:, 2] * s, V[:, 1], -V[:, 0] * s + V[:, 2] * c]          # about the upright axis, as Blender turns it
def match():
    a = cv2.imread(A + 'gl_treesky.jpg')[:, :, 2] / 255.; out = []
    for r, (n, m) in enumerate(SRC):
        if r < 4: out.append((0, .5) if r < 3 else (0, 1.25)); continue
        P = [p for p in load(n, m)]; V = np.vstack([p[1][p[4][::max(1, len(p[4]) // 120000)]].mean(1) for p in P]); allv = np.vstack([p[1] for p in P]); T = allv[:, 1].max(); best = None
        ref = [cv2.resize(a[r * 512:r * 512 + 512, i * 256:i * 256 + 256], (64, 64), interpolation=cv2.INTER_AREA) for i in range(8)]
        for turn in range(0, 360, 5):
            W = turned(allv[::7], turn); ctr = (W.min(0) + W.max(0)) / 2; U = turned(V, turn)
            for asp in ((.5,) if r < 3 else (1.2, 1.25, 1.3)):
                e = 0
                for i in (0, 2, 5):
                    b = np.radians(45 * i); x = (U[:, 0] - ctr[0]) * -np.cos(b) + (U[:, 2] - ctr[2]) * -np.sin(b); h, _, _ = np.histogram2d(1 - U[:, 1] / (1.02 * T), x / (asp * 1.02 * T) + .5, 64, [[0, 1], [0, 1]]); h = np.minimum(h / 6, 1); e += np.abs(cv2.GaussianBlur(h, (0, 0), 1) - cv2.GaussianBlur(ref[i], (0, 0), 1)).mean()
                if best is None or e < best[0]: best = (e, turn, asp)
        print(n, m, best, flush=True); out.append(best[1:])
    json.dump(out, open(S + 'tree_match.json', 'w'))
def comps(V, F):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; return cc(coo_matrix((np.ones(F.size), (F.ravel(), np.roll(F, 1, 1).ravel())), shape=(len(V), len(V))), directed=False)[1]
def clusters(C, k):
    from scipy.spatial import cKDTree; c = C[rng.choice(len(C), k, replace=False)]; s = C[rng.choice(len(C), min(len(C), 90000), replace=False)]
    for _ in range(8): i = cKDTree(c).query(s)[1]; n = np.bincount(i, minlength=k); c = np.where(n[:, None] > 0, np.stack([np.bincount(i, s[:, a], k) for a in range(3)], 1) / np.maximum(n, 1)[:, None], c)
    return cKDTree(c).query(C)[1]
def frame(P, base):
    """plane of a spray: u along it, away from the stem; v across"""
    c = P.mean(0); w, E = np.linalg.eigh(np.cov((P - c).T)); u, v, n = E[:, 2], E[:, 1], E[:, 0]; o = c - base; u = u if u @ o > 0 else -u; n = n if n[1] > 0 else -n; v = np.cross(n, u); q = (P - c) @ np.stack([u, v], 1); lo, hi = np.percentile(q, [1.5, 98.5], 0); return c, u, v, n, lo, hi
def shot(V, F, uv, tex, f, N=512):
    """picture of a real spray, seen square on"""
    c, u, v, n, lo, hi = f; ss = 2; g = (np.arange(N * ss) + .5) / (N * ss); X, Y = np.meshgrid(g, 1 - g); a = lo[0] + (hi[0] - lo[0]) * Y.ravel(); b = lo[1] + (hi[1] - lo[1]) * X.ravel(); O = c + a[:, None] * u + b[:, None] * v + n * 3; m = trimesh.Trimesh(V, F, process=False); t = RI(m).intersects_first(O, np.repeat(-n[None], len(O), 0)); h = t >= 0; A_, B_, C_ = (V[F[t[h]]][:, i] for i in range(3)); nn = np.cross(B_ - A_, C_ - A_); s = ((A_ - O[h]) * nn).sum(1) / (nn @ -n); p = O[h] - s[:, None] * n; w = np.stack([(np.cross(C_ - B_, p - B_) * nn).sum(1), (np.cross(A_ - C_, p - C_) * nn).sum(1), (np.cross(B_ - A_, p - A_) * nn).sum(1)], 1); w /= w.sum(1)[:, None]; q = (uv[F[t[h]]] * w[..., None]).sum(1); th = tex.shape[0]; im = np.zeros((len(O), 4)); im[h, :3] = tex[np.clip((q[:, 1] % 1 * th).astype(int), 0, th - 1), np.clip((q[:, 0] % 1 * th).astype(int), 0, th - 1)]; im[h, :3] *= (.72 + .28 * np.abs(nz(nn) @ nz(np.array([[.3, .9, .3]]) @ np.stack([u, v, n]))[0]))[:, None]; im[h, 3] = im[h, :3].sum(1) > .012; im[h, :3] *= im[h, 3:]
    im = im.reshape(N * ss, N * ss, 4); im = cv2.resize(im, (N, N), interpolation=cv2.INTER_AREA); al = im[..., 3:]; col = im[..., :3] / np.maximum(al, 1e-3)
    for sg in (2, 8, 40): k = cv2.GaussianBlur(im, (0, 0), sg); col = np.where(al > .15, col, k[..., :3] / np.maximum(k[..., 3:], 1e-4)) if sg == 2 else np.where((al > .15) | (kk > .02), col, k[..., :3] / np.maximum(k[..., 3:], 1e-4)); kk = k[..., 3:] if sg == 2 else np.maximum(kk, k[..., 3:])
    return np.dstack([col, al])
def light(P, L, w):
    """share of sun and of sky at points P through leaves at L (m2 each: w)"""
    lo = L.min(0) - .3; d = np.ptp(L, 0).max() / 72; G = np.zeros(np.ceil((L.max(0) + .3 - lo) / d).astype(int) + 1); np.add.at(G, tuple(((L - lo) / d).astype(int).T), w / d ** 2 * .5)
    def thru(D, m=60):
        t = np.zeros(len(P)); q = (P - lo) / d + D * .8
        for i in range(m): j = np.round(q).astype(int); k = ((j >= 0) & (j < G.shape)).all(1); t[k] += G[tuple(j[k].T)]; q = q + D
        return t
    sun = np.exp(-.55 * thru(SUN)); D = np.array([[np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e)] for e in (.25, .7, 1.2) for a in np.arange(6) * np.pi / 3 + e]); W = np.sin([.25] * 6 + [.7] * 6 + [1.2] * 6); sky = sum(x * np.exp(-.5 * thru(q)) for x, q in zip(W, D)) / W.sum(); return sun, sky
def make():
    M = json.load(open(S + 'tree_match.json')); cards = {}; tiles = []; out = {}; ref = cv2.imread(A + 'gl_treesun.jpg')[:, :, ::-1] / 255.; rs = cv2.imread(A + 'gl_treesky.jpg')[:, :, ::-1] / 255.
    for r, ((n, m), (turn, asp)) in enumerate(zip(SRC, M)):
        fir = r < 3; q = load(n, m); lf = [p for p in q if any(k in p[0] for k in LEAF)][0]; V, F, uv = lf[1], lf[4], lf[3]; l = comps(V, F); nc = l.max() + 1; C = np.stack([np.bincount(l, V[:, a], nc) for a in range(3)], 1) / np.bincount(l, minlength=nc)[:, None]; K = [5200, 3800, 2600, 10000, 9500][r]; g = clusters(C, K); gv = g[l]; o = np.argsort(gv, kind='stable'); b = np.searchsorted(gv[o], np.arange(K + 1)); tall = max(p[1][:, 1].max() for p in q); fr = []
        for i in range(K):
            P = V[o[b[i]:b[i + 1]]]; c = P.mean(0) if len(P) else 0
            fr.append(frame(P[:: max(1, len(P) // 400)], np.array([0, c[1] - (.6 if fir else 1.2), 0])) if len(P) > 60 else None)
        if n not in cards:          # four sprays of middling size and little depth stand for all
            t = cv2.imread(R + f'{n}/textures/{n}_{"twig" if fir else "leaves"}_diff_1k.jpg')[:, :, ::-1] / 255.; t = np.where(t <= .04045, t / 12.92, ((t + .055) / 1.055) ** 2.4); den = np.array([0 if f is None else len(V[o[b[i]:b[i + 1]]]) / np.prod(f[5] - f[4]) for i, f in enumerate(fr)]); ar = np.array([9 if f is None else abs((f[5] - f[4])[0] / (f[5] - f[4])[1] - 1.35) for f in fr]); ok = np.where((ar < .3) & (den > np.percentile(den, 88)))[0]; pick = rng.choice(ok, 4, replace=False); cards[n] = len(tiles)
            gf = gv[F[:, 0]]
            zoom = {'island_tree_02': 2.}.get(n, 1.); FC = V[F].mean(1)
            def wide(f):          # more of the crown on one picture: smaller leaves
                c, u, v, nn, lo, hi = f; m_, h_ = (lo + hi) / 2, (hi - lo) / 2 * zoom; q_ = (FC - c) @ np.stack([u, v, nn], 1); s_ = (np.abs(q_[:, :2] - m_) < h_ * .98).all(1) & (np.abs(q_[:, 2]) < h_.max() * .45); return F[s_], (c, u, v, nn, m_ - h_, m_ + h_)
            for i in pick: tiles.append(shot(V, F[gf == i], uv, t, fr[i]) if zoom == 1 else (lambda w: shot(V, w[0], uv, t, w[1]))(wide(fr[i]))); print(n, 'cover', tiles[-1][..., 3].mean().round(2), 'colour', (tiles[-1][..., :3] * tiles[-1][..., 3:]).sum((0, 1)) / tiles[-1][..., 3].sum(), flush=True)
        area = 1.; W, T, FF, X = [], [], [], []; t0 = cards[n]
        for i, f in enumerate(fr):
            if f is None: continue
            c, u, v, nn, lo, hi = f; grow = 1.3 if fir else 2.0 if n == 'island_tree_02' else 1.36; k = rng.integers(4); fl = rng.random() < .5; mid = (lo + hi) / 2; h_ = (hi - lo) / 2 * grow; j = len(W) * 4; bend = nn * -.10 * np.ptp([lo[0], hi[0]]); q4 = [(-1, -1), (-1, 1), (1, 1), (1, -1)]; W.append([c + u * (mid[0] + a * h_[0]) + v * (mid[1] + e * h_[1]) + (bend if a > 0 else 0) for a, e in q4]); xo, yo = (t0 + k) % 4 * .25, (t0 + k) // 4 / 3; T.append([(xo + .25 * (.5 + .496 * (-e if fl else e)), yo + (.5 - .496 * a) / 3) for a, e in q4]); FF += [[j, j + 1, j + 2], [j, j + 2, j + 3]]
        W, T = np.reshape(W, (-1, 3)), np.reshape(T, (-1, 2)); Ls = C[::max(1, len(C) // 200000)]; wt = np.full(len(Ls), (lf[1][F[:, 1]] - lf[1][F[:, 0]]).shape[0] and .5 * np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum() / len(Ls))
        wood = []
        for p in q:
            if any(k in p[0] for k in LEAF): continue
            V_, F_ = p[1], p[4]; big = 'trunk' in p[0]
            if 'branches' in p[0] and not fir: cl = comps(V_, F_); sz = np.bincount(cl); keep = sz[cl[F_[:, 0]]] > np.percentile(sz, 90); F_ = F_[keep]
            u_, i_ = np.unique(np.round(V_[F_.ravel()], 4), axis=0, return_inverse=True); F_ = i_.reshape(-1, 3); F_ = F_[(F_[:, 0] != F_[:, 1]) & (F_[:, 1] != F_[:, 2]) & (F_[:, 0] != F_[:, 2])]; t = trimesh.Trimesh(u_, F_, process=False); x = part(u_, F_, t.vertex_normals); y = simplify(x, {0: 1300, 1: 1500}[not big] if fir else (2200 if big else 2200), err=.5 if not big else .05, flags=4); wood.append(y); print('  wood', p[0], len(F_), '->', len(y['F']))
        w = join([p for p in wood]); w['V'], w['F'] = w['V'].astype(float), w['F']; P = np.vstack([W, w['V']]); P = turned(P, turn); Lt = turned(Ls, turn); allv = turned(np.vstack([p[1][::5] for p in q]), turn); ctr = (allv.min(0) + allv.max(0)) / 2; sun, sky = light(P, Lt, wt); nw = len(W); N_ = turned(w['N'], turn); ang = np.arctan2(N_[:, 2], N_[:, 0]) / (2 * np.pi); sun[nw:] *= np.clip(N_ @ SUN, 0, 1); uvw = np.c_[ang * 3 if fir else ang * 2, w['V'][:, 1] * .8]
        tile_ = np.concatenate(tiles[t0:t0 + 4]); alb = (tile_[..., :3] * tile_[..., 3:]).sum((0, 1)) / tile_[..., 3].sum(); a = rs[r * 512:r * 512 + 512, :, :1]; s_ = ref[r * 512:r * 512 + 512]; top = slice(0, 330); mean_sun = ((s_ ** 2 * 2) * a)[top].sum((0, 1)) / a[top].sum(); mean_sky = ((rs[r * 512:r * 512 + 512, :, 1:2] ** 2 * 1.2) * a)[top].sum() / a[top].sum(); gain = mean_sun / (alb * sun[:nw].mean() * 1.35); gsky = mean_sky / (alb @ [.2126, .7152, .0722] * sky[:nw].mean() * 1.25); print(n, r, 'cards', nw // 4, 'wood', len(w['F']), 'sun', sun[:nw].mean().round(2), 'sky', sky[:nw].mean().round(2), 'gain', gain.round(2), gsky.round(2), flush=True)
        X = np.c_[(P[:, 0] - ctr[0]) / (asp * 1.02 * tall), P[:, 1] / (1.02 * tall), (P[:, 2] - ctr[2]) / (asp * 1.02 * tall)]; out[f'tree~{r}'] = (X, np.vstack([np.array(FF), w['F'] + nw]), np.vstack([T, uvw]), np.c_[np.sqrt(sun), np.sqrt(sky), np.r_[np.zeros(nw), np.ones(len(P) - nw)]], [*(gain).round(4).tolist(), round(float(gsky), 4)])
    im = np.vstack([np.hstack(tiles[:4]), np.hstack(tiles[4:8]), np.hstack(tiles[8:12])]); im[..., :3] = np.sqrt(np.clip(im[..., :3], 0, 1)); cv2.imwrite(A + 'trees.webp', (np.clip(im, 0, 1)[..., [2, 1, 0, 3]] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 82]); cv2.imwrite(S + 'tiles.jpg', cv2.resize((np.clip(im[..., [2, 1, 0]] * im[..., 3:] + (1 - im[..., 3:]) * .8, 0, 1) * 255).astype(np.uint8), (1600, 1200)))
    blob = bytearray(); head = []
    def put(a):
        while len(blob) % 4: blob.append(0)
        o = len(blob); blob.extend(a.tobytes()); return [o, int(a.size)]
    for k, (X, F, T, L, g) in out.items(): head.append(dict(gain=g, pos=put(np.round(np.clip(X, -1.9, 1.9) * 16000).astype('<i2')), uv=put(T.astype('<f4')), lit=put(np.round(np.c_[np.clip(L, 0, 1), np.zeros(len(L))] * 255).astype('u1')), idx=put(F.astype('<u2')), n=len(X)))
    j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); open(A + 'trees.bin', 'wb').write(np.uint32(len(j)).tobytes() + j + bytes(blob)); print('bytes', 4 + len(j) + len(blob), os.path.getsize(A + 'trees.webp'), [len(o[1]) for o in out.values()])
if __name__ == '__main__': match() if sys.argv[1] == 'match' else make()
