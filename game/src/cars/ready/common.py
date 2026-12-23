"""From a source model to our parts: reading with textures baked into the corners, sorting out materials, scaling to the real car."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']
import numpy as np, cv2
from src import Src, lin, sample
from lib import glb, rt
from lib.mesh import *
OBD = '/tmp/claude-0/s/355479576542/scratchpad/obd/'; TMP = '/tmp/claude-0/s/355479576542/scratchpad/ready/'
def split_edges(V, F, mark, att):
    """cut every marked edge in half; mark = (m, 3) bool for the edges 01, 12, 20; the neighbour across a seam is cut as well. att: list of per-corner arrays"""
    _, w = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); e = np.stack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); k = np.sort(w[e], 2); K = k[..., 0].astype(np.int64) * (w.max() + 1) + k[..., 1]; mark = np.isin(K, np.unique(K[mark]))
    es = np.sort(e, 2); E = es[mark]; u, i = np.unique(E, axis=0, return_inverse=True); i = i.ravel(); n = len(V); M = np.full(mark.shape, -1); M[mark] = n + i; V2 = np.vstack([V, V[u].mean(1)]); att = [None if a is None else np.concatenate([a, a[u].mean(1)]) for a in att]; out = [F[~mark.any(1)]]; c = mark.sum(1)
    f = c == 3; a, b, d = M[f].T; x, y, z = F[f].T; out += [np.c_[x, a, d], np.c_[a, y, b], np.c_[d, b, z], np.c_[a, b, d]]
    for r in range(3):
        G, H = np.roll(F, -r, 1), np.roll(M, -r, 1); f = (c == 1) & (H[:, 0] >= 0); x, y, z = G[f].T; a = H[f, 0]; out += [np.c_[x, a, z], np.c_[a, y, z]]
        f = (c == 2) & (H[:, 2] < 0); x, y, z = G[f].T; a, b = H[f, 0], H[f, 1]; out += [np.c_[a, y, b], np.c_[x, a, b], np.c_[x, b, z]]
    return V2, np.vstack(out), att
def refine(V, F, N, uv, im, tol=.12, small=.004, rounds=7, k=3, where=None):
    """add corners until straight blending between them shows the picture. small = shortest edge in metres"""
    im = cv2.blur(im, (k, k)) if k > 1 else im
    for _ in range(rounds):
        L = np.stack([np.linalg.norm(V[F[:, i]] - V[F[:, (i + 1) % 3]], axis=1) for i in range(3)], 1); c = sample(im, uv)[F]; bad = np.zeros(len(F), bool)
        for w in ((.34, .33, .33), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.45, .1, .45), (.1, .45, .45), (.45, .45, .1)): w = np.array(w); bad |= np.abs(sample(im, np.einsum('i,nij->nj', w, uv[F])) - np.einsum('i,nij->nj', w, c)).max(1) > tol
        if where is not None: bad &= where(V[F].mean(1))
        m = bad[:, None] & (L > small) & (L > .6 * L.max(1, keepdims=True))
        if not m.any(): break
        V, F, (N, uv) = split_edges(V, F, m, [N, uv])
    return V, F, N, uv, sample(im, uv)
def load(name, cfg):
    """parts of the source in metres of the real car (see fit), each with p['m'] = material name and p['i'] = index of the item. cfg.mats(name) -> dict(kind, C, P, M, R, L, tex)"""
    s = Src(OBD + name + '.glb'); out = []
    for i, q in enumerate(s.items):
        if i in cfg.get('drop', ()): continue
        m = s.material(q['mat']); pb = m.get('pbrMetallicRoughness', {}); nm = m.get('name'); V = cfg['fit'](q['V'] * cfg.get('unit', 1), i); F, N, uv = q['F'], q['N'], q['uv']; bf = np.array(pb.get('baseColorFactor', [1, 1, 1, 1]), float); t = pb.get('baseColorTexture', {}).get('index'); o = dict(C=bf[:3], M=pb.get('metallicFactor', 1), R=pb.get('roughnessFactor', 1)); al = np.full(len(V), bf[3])
        if N is None: N = smooth_(V, F)
        else: N = nz(N / cfg.get('scale', np.ones(3)))
        if t is not None and uv is not None and cfg.get('tex', True):
            V, F, N, uv, c = refine(V, F, N, uv, s.image(t), **cfg.get('refine', {}).get(nm, dict(tol=9))); o['C'] = lin(c[:, :3]) * bf[:3]; al = c[:, 3] * bf[3]
        p = part(V, F, nz(N), **o); p['U'] = uv if uv is not None else np.zeros((len(V), 2)); p['m'] = nm; p['i'] = i; p['al'] = al; p['a'] = m.get('alphaMode'); out.append(p)
    return out
from lib.glb import smooth as smooth_
def rough_fit(k): return lambda V, i: V * k
def sheet(out, body, glass=(), paint=(.3, .02, .02), views=None, size=(900, 560), cols=2, pm=.0, ss=2, **k):
    sc = rt.Scene([strip(b) for b in body], paint, [strip(g) for g in glass], paintM=pm, **k); ims = []
    for v in views or ['fq', 'rq', 'side', 'follow']: e, a, f = rt.VIEWS[v] if isinstance(v, str) else v; ims.append(rt.render(sc, rt.camera(e, a, f, *size), ss))
    ims += [ims[0] * 0] * (-len(ims) % cols); cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]))
def strip(p): return {k: v for k, v in p.items() if k in ('V', 'N', 'F', 'U') + glb.KEYS}
