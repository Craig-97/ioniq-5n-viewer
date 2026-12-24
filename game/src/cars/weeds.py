"""Weeds that grow where the mower cannot reach: scans from Poly Haven (nettle_plant, dandelion_01, weed_plant_02, CC0), thinned out.
weeds.py -> assets/weeds.bin, assets/weeds.webp (four pictures side by side, cut-out in the alpha; the fourth, blades of long grass, is drawn here)"""
import sys, os, json, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
from lib.mesh import *; from trees import load, R, A
# scan, mesh, how much bigger than scanned, triangles, picture
LIST = [('nettle_plant', 4, 3.7, 950, 0), ('nettle_plant', 5, 3.5, 1050, 0), ('nettle_plant', 0, 3.6, 750, 0), ('dandelion_01', 0, 1.25, 1100, 1), ('dandelion_01', 2, 1.3, 500, 1), ('weed_plant_02', 0, 1.9, 650, 2), ('grass', 0, 1, 0, 3)]
pic = []
for n in ('nettle_plant', 'dandelion_01', 'weed_plant_02'):
    c = cv2.imread(R + f'{n}/textures/{n}_diff_1k.jpg').astype(np.float32); a = cv2.imread(R + f'{n}/alpha.png', 0).astype(np.float32) / 255; w = c * a[..., None]; o = c.copy(); done = a > .6          # colour runs on past the edge of the leaf
    for s in (2, 6, 20, 60): k = cv2.GaussianBlur(w, (0, 0), s); q = cv2.GaussianBlur(a, (0, 0), s); m = ~done & (q > .05); o[m] = (k / np.maximum(q, 1e-3)[..., None])[m]; done |= m
    pic.append(np.dstack([o, a * 255])); print(n, 'alpha', a.mean().round(2), 'mean', (w.sum((0, 1)) / a.sum()).round(0)[::-1])
# long grass: each sixteenth of the width is one blade, from its foot (below) to its tip; the last four are seed heads
rng = np.random.default_rng(3); y = np.linspace(1, 0, 1024)[:, None]; g = np.zeros((1024, 1024, 4), np.float32); g[..., 3] = 255
for i in range(16):
    dead = i % 5 == 3 or i > 11; a_, b_ = (np.array([112, 102, 58.]), np.array([158, 140, 88.])) if dead else (np.array([50, 72, 24.]) * rng.uniform(.9, 1.15), np.array([92, 112, 42.]) * rng.uniform(.9, 1.12)); q = a_ + (b_ - a_) * y ** 1.3; x = np.linspace(-1, 1, 64)[None]; rib = 1 - .16 * np.exp(-(x / .12) ** 2) + .06 * np.sin(x * 26) + cv2.GaussianBlur(rng.normal(0, .5, (1024, 64)), (0, 0), sigmaX=1, sigmaY=30) ; g[:, i * 64:i * 64 + 64, :3] = (q[:, None] * rib[..., None])[..., ::-1]
pic.append(g)
cv2.imwrite(A + 'weeds.webp', np.hstack([cv2.resize(p, (512, 512), interpolation=cv2.INTER_AREA) for p in pic]).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 84])
blob, head = bytearray(), []
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return [o, int(a.size)]
def quads(L):
    V, N, T, F = [], [], [], []
    for v, n, t, f in L: F.append(np.asarray(f) + sum(map(len, V))); V.append(v); N.append(n); T.append(t)
    return np.vstack(V), np.vstack(N), np.vstack(T), np.vstack(F)
def tuft(blades=64):
    """a clump of long grass, 1 m to the tip of the longest blade; the instance's size is its height"""
    L = []
    for i in range(blades):
        a = rng.uniform(0, 6.283); d = np.array([np.cos(a), 0, np.sin(a)]); s = np.array([-d[2], 0, d[0]]); r0 = .75 * rng.uniform(0, 1) ** .8; h = rng.uniform(.45, 1.); lean = rng.uniform(.2, .95) * h; w = rng.uniform(.007, .013); k = rng.integers(16); seed = k > 11; h = min(1., h * 1.25) if seed else h; lean = lean * .45 if seed else lean; V, T, N = [], [], []
        for j, t in enumerate((0, .4, .75, 1.)):
            c = d * (r0 + lean * t ** 2) + np.array([0, h * (t - .22 * lean / h * t ** 3), 0]); e = w * ((1.0, .9, .62, .0)[j] if not seed else (.45, .4, 1.15, .2)[j]); n = nz(np.array([d + np.array([0, .9 + t, 0])]))[0]
            for q in (-1, 1): V.append(c + s * q * e); T.append(((k + .5 + q * .42) / 16, 1 - .97 * t)); N.append(n)
        L.append((np.array(V), np.array(N), np.array(T), [(j * 2 + x, j * 2 + y_, j * 2 + z) for j in range(3) for x, y_, z in ((0, 1, 2), (2, 1, 3))]))
    return quads(L)
def heads(V, F, T):
    """a dandelion's petals are thousands of slivers: each flower becomes a shallow cup with the picture of one"""
    c = T[F].mean(1); on = (c[:, 0] > .5) & (c[:, 1] > .24) & (c[:, 1] < .38); P = V[F[on]].mean(1); out = []
    while len(P) > 200:
        o = P[np.argmax(P[:, 1])]; m = np.linalg.norm(P - o, axis=1) < .035
        for _ in range(4): o = P[m].mean(0); m = np.linalg.norm(P - o, axis=1) < .034
        Q = P[m]; r = np.percentile(np.linalg.norm(Q - Q.mean(0), axis=1), 97); P = P[~(np.linalg.norm(P - o, axis=1) < .05)]
        if len(Q) < 150: continue
        u, s_, vt = np.linalg.svd(Q - Q.mean(0), full_matrices=False); n = vt[2] * np.sign(vt[2][1]); n = nz(np.array([n + [0, .8, 0]]))[0]; a = nz(np.cross(n, [0, 0, 1.])[None])[0]; b = np.cross(n, a); r = max(r, .016) * 1.15; an = np.arange(8) * np.pi / 4; uc = np.array([.685, .13]) if len(out) % 2 else np.array([.908, .125]); ur = .098
        Vv = np.vstack([Q.mean(0) - n * r * .05, Q.mean(0) + n * r * .22 + r * (np.cos(an)[:, None] * a + np.sin(an)[:, None] * b)]); Tt = np.vstack([uc, uc + ur * np.c_[np.cos(an), np.sin(an)]]); Nn = nz(np.vstack([n, n - .3 * (np.cos(an)[:, None] * a + np.sin(an)[:, None] * b)])); out.append((Vv, Nn, Tt, [(0, 1 + i, 1 + (i + 1) % 8) for i in range(8)]))
    return ~on, out
for n, m, k, tri, t in LIST:
    if n == 'grass':
        V, N, T, F = tuft(); head.append(dict(pos=put(np.round(V * 20000).astype('<i2')), uv=put(np.c_[(T[:, 0] + t) / 4, T[:, 1]].astype('<f4')), nor=put(np.round(np.c_[N, np.zeros(len(N))] * 127).astype('i1')), idx=put(F.astype('<u2')), h=1., r=1.)); print('grass', len(F)); continue
    _, V, N, T, F = load(n, m)[0][:5]; F = np.asarray(F).reshape(-1, 3).astype(np.int64); V = V.astype(float); keep, fl = heads(V, F, T) if n[:3] == 'dan' else (np.ones(len(F), bool), []); F = F[keep]; print('flowers', len(fl)); fl = [(v * k, a, b, c) for v, a, b, c in fl]; V = V * k; ctr = (V.min(0) + V.max(0)) / 2; V = V - [ctr[0], V[:, 1].min() if V[:, 1].min() > 0 else 0, ctr[2]]; fl = [(v - [ctr[0], 0, ctr[2]], a, b, c) for v, a, b, c in fl]; T = T % 1.0001
    q = part(V, F, N); q['U'] = T.astype(float); q['C'] = np.c_[T, np.zeros(len(T))] ** 2; s = simplify(q, tri, wn=.004, wc=.35, flags=4); V, N, T, F = s['V'], s['N'], s['U'], s['F']; h = V[:, 1].max(); r = float(np.hypot(V[:, 0], V[:, 2]).max())
    if len(F) > tri * 1.3: s = simplify(q, tri, wn=.002, wc=.05, flags=36); V, N, T, F = s['V'], s['N'], s['U'], s['F']
    if fl: V, N, T, F = quads([(V, N, T, F), *fl]); h = V[:, 1].max()
    head.append(dict(pos=put(np.round(V * 20000).astype('<i2')), uv=put(np.c_[(T[:, 0] + t) / 4, T[:, 1]].astype('<f4')), nor=put(np.round(np.c_[N, np.zeros(len(N))] * 127).astype('i1')), idx=put(F.astype('<u2')), h=round(float(h), 3), r=round(r, 3))); print(n, m, len(F), 'high', h.round(2), 'wide', round(r * 2, 2), 'err', round(s['err'], 4))
j = json.dumps(head, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); open(A + 'weeds.bin', 'wb').write(np.uint32(len(j)).tobytes() + j + bytes(blob)); print('bytes', 4 + len(j) + len(blob), os.path.getsize(A + 'weeds.webp'))
