"""GLB reading and writing. A part is a dict of per-corner arrays: V (n,3) m, N (n,3), F (m,3), C (n,3) linear base colour,
A (n,) ambient occlusion, P paint mask, M metalness, R roughness, L lamp code, and optional U (n,2)."""
import json, struct
import numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
KEYS = ('C', 'A', 'P', 'M', 'R', 'L')

def read(path):
    """[(node name, material name, {attribute: array}, faces, 3x4 matrix)]"""
    d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = NC[a['type']]; t = np.dtype(CT[a['componentType']]); st = v.get('byteStride', k * t.itemsize)
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); r = np.lib.stride_tricks.as_strided(np.frombuffer(b, 'u1', offset=o)[: (a['count'] - 1) * st + k * t.itemsize], (a['count'], k * t.itemsize), (st, 1)).copy().view(t)
        r = r.reshape(a['count'], k)
        return np.maximum(r / np.iinfo(t).max, -1.) if a.get('normalized') else r
    out = []
    def go(i, M):
        nd = j['nodes'][i]; m = np.eye(4); m[:3, :3] = np.diag(nd.get('scale', [1, 1, 1])); m[:3, 3] = nd.get('translation', [0, 0, 0]); M = M @ m
        if 'mesh' in nd:
            for p in j['meshes'][nd['mesh']]['primitives']:
                out.append((nd.get('name'), j['materials'][p['material']]['name'] if 'material' in p else None, {k: acc(v) for k, v in p['attributes'].items()}, acc(p['indices']).reshape(-1, 3).astype(np.int64), M))
        for c in nd.get('children', []): go(c, M)
    for r in j['scenes'][0]['nodes']: go(r, np.eye(4))
    return out

def part(V, F, N=None, C=(.5, .5, .5), P=0., M=0., R=.5, L=0., A=1., U=None):
    V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F, np.int64).reshape(-1, 3); n = len(V); f = lambda x: np.broadcast_to(np.asarray(x, float), (n,)).copy()
    if N is None: N = smooth(V, F)
    return dict(V=V, F=F, N=np.asarray(N, float), C=np.broadcast_to(np.asarray(C, float), (n, 3)).copy(), P=f(P), M=f(M), R=f(R), L=f(L), A=f(A), U=np.zeros((n, 2)) if U is None else np.asarray(U, float))

def smooth(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]

def join(ps):
    ps = [p for p in ps if len(p['F'])]; o = np.cumsum([0] + [len(p['V']) for p in ps])
    r = {k: np.concatenate([p[k] for p in ps]) for k in ('V', 'N', 'U') + KEYS}; r['F'] = np.concatenate([p['F'] + a for p, a in zip(ps, o)]); return r

def mirror(p):
    r = {k: v.copy() for k, v in p.items() if hasattr(v, 'copy')}; r['V'][:, 0] *= -1; r['N'][:, 0] *= -1; r['F'] = r['F'][:, ::-1]; return r

def moved(p, t=(0, 0, 0), R=None):
    r = {k: v.copy() for k, v in p.items() if hasattr(v, 'copy')}
    if R is not None: r['V'] = r['V'] @ np.asarray(R).T; r['N'] = r['N'] @ np.asarray(R).T
    r['V'] = r['V'] + np.asarray(t, float); return r

def write(path, nodes, extras=None):
    """nodes: {name: part}. One mesh, one primitive each; the node only carries a uniform scale (positions are signed 16 bit)."""
    b = bytearray(); bv, ac, me, nd = [], [], [], []
    def view(a, target, stride=None):
        while len(b) % 4: b.append(0)
        v = dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes, target=target)
        if stride: v['byteStride'] = stride
        b.extend(a.tobytes()); bv.append(v); return len(bv) - 1
    for name, p in nodes.items():
        V, F = p['V'], p['F']; s = float(np.abs(V).max()) * 1.0001; q = np.round(V / s * 32767).astype(np.int16)
        N = np.round(p['N'] / np.maximum(np.linalg.norm(p['N'], axis=1), 1e-9)[:, None] * 127).astype(np.int8); u8 = lambda x: np.round(np.clip(x, 0, 1) * 255).astype(np.uint8)
        c = u8(np.c_[np.sqrt(np.clip(p['C'], 0, 1)), p['A']]); m = u8(np.c_[p['P'], p['M'], p['R'], p['L']]); uv = np.round(np.clip(p['U'], 0, 1) * 65535).astype(np.uint16) if np.any(p['U']) else None
        rec = np.c_[q.view(np.uint16), np.zeros(len(V), np.uint16), N.view(np.uint8)[:, 0].astype(np.uint16) | N.view(np.uint8)[:, 1].astype(np.uint16) << 8, N.view(np.uint8)[:, 2], c[:, 0].astype(np.uint16) | c[:, 1].astype(np.uint16) << 8, c[:, 2].astype(np.uint16) | c[:, 3].astype(np.uint16) << 8,
                    m[:, 0].astype(np.uint16) | m[:, 1].astype(np.uint16) << 8, m[:, 2].astype(np.uint16) | m[:, 3].astype(np.uint16) << 8, *([uv] if uv is not None else [])].astype('<u2')
        rec, inv = np.unique(rec, axis=0, return_inverse=True); F = inv.ravel()[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        import meshoptimizer as mo
        I = np.ascontiguousarray(F.ravel(), np.uint32); dst = np.zeros_like(I); mo.optimize_vertex_cache(dst, I, len(I), len(rec)); I = dst
        order = np.full(len(rec), -1, np.int64); _, first = np.unique(I, return_index=True); used = I[np.sort(first)]; order[used] = np.arange(len(used)); rec = rec[used]; I = order[I]
        st = rec.shape[1] * 2; w = view(rec, 34962, st); a = {}
        def add(k, off, ct, ty, **x): ac.append(dict(bufferView=w, byteOffset=off, componentType=ct, count=len(rec), type=ty, **x)); a[k] = len(ac) - 1
        qq = rec[:, :3].copy().view('<i2'); add('POSITION', 0, 5122, 'VEC3', normalized=True, min=[int(x) for x in qq.min(0)], max=[int(x) for x in qq.max(0)])
        add('NORMAL', 8, 5120, 'VEC3', normalized=True); add('COLOR_0', 12, 5121, 'VEC4', normalized=True); add('_MAT', 16, 5121, 'VEC4', normalized=True)
        if uv is not None: add('TEXCOORD_0', 20, 5123, 'VEC2', normalized=True)
        sh = len(rec) < 65536; ac.append(dict(bufferView=view(I.astype('<u2' if sh else '<u4'), 34963), componentType=5123 if sh else 5125, count=len(I), type='SCALAR'))
        me.append(dict(name=name, primitives=[dict(attributes=a, indices=len(ac) - 1, material=1 if name.startswith('glass') else 0)])); nd.append(dict(name=name, mesh=len(me) - 1, scale=[s] * 3))
    while len(b) % 4: b.append(0)
    mats = [dict(name='car', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.5)), dict(name='glass', alphaMode='BLEND', pbrMetallicRoughness=dict(baseColorFactor=[.02, .025, .025, .35], metallicFactor=0, roughnessFactor=.03))]
    j = dict(asset=dict(version='2.0', generator='game/src/cars'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(nd))))], nodes=nd, meshes=me, materials=mats, accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(b))])
    s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(b)) + struct.pack('<I4s', len(s), b'JSON') + s + struct.pack('<I4s', len(b), b'BIN\0') + bytes(b)); return {k: len(p['F']) for k, p in nodes.items()}

def load(path):
    """our own files back as {node: part}"""
    out = {}
    for name, _, a, F, M in read(path):
        c, m = a['COLOR_0'], a['_MAT']; V = a['POSITION'] @ M[:3, :3].T + M[:3, 3]
        out[name] = dict(V=V, N=a['NORMAL'].astype(float), F=F, C=c[:, :3] ** 2, A=c[:, 3], P=m[:, 0], M=m[:, 1], R=m[:, 2], L=m[:, 3], U=a.get('TEXCOORD_0', np.zeros((len(V), 2))))
    return out
