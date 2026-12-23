"""Reading a source glTF (node trees with full matrices, textures as pictures). The files are third-party data: they are only parsed here."""
import json, struct
import numpy as np
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def quat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
class Src:
    def __init__(s, path):
        d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; s.j = json.loads(d[20:20 + n]); s.b = d[28 + n:]; s.items = []; s._im = {}
        for r in s.j['scenes'][s.j.get('scene', 0)]['nodes']: s.go(r, np.eye(4), '')
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; k = NC[a['type']]; t = np.dtype(CT[a['componentType']]); st = v.get('byteStride', k * t.itemsize); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        r = np.lib.stride_tricks.as_strided(np.frombuffer(s.b, 'u1', offset=o)[: (a['count'] - 1) * st + k * t.itemsize], (a['count'], k * t.itemsize), (st, 1)).copy().view(t).reshape(a['count'], k)
        return np.maximum(r / np.iinfo(t).max, -1.) if a.get('normalized') else r
    def go(s, i, M, path):
        nd = s.j['nodes'][i]; m = np.eye(4)
        if 'matrix' in nd: m = np.array(nd['matrix'], float).reshape(4, 4).T
        else: m[:3, :3] = quat(nd.get('rotation', [0, 0, 0, 1])) * np.array(nd.get('scale', [1, 1, 1])); m[:3, 3] = nd.get('translation', [0, 0, 0])
        M = M @ m; path = path + '/' + nd.get('name', str(i))
        if 'mesh' in nd:
            for k, p in enumerate(s.j['meshes'][nd['mesh']]['primitives']):
                a = {q: s.acc(v) for q, v in p['attributes'].items()}; F = s.acc(p['indices']).reshape(-1, 3).astype(np.int64); V = a['POSITION'] @ M[:3, :3].T + M[:3, 3]; N = a['NORMAL'] @ np.linalg.inv(M[:3, :3]) if 'NORMAL' in a else None
                if np.linalg.det(M[:3, :3]) < 0: F = F[:, ::-1]
                s.items.append(dict(node=path, short=nd.get('name', ''), mesh=nd['mesh'], prim=k, mat=p.get('material', -1), V=V, N=None if N is None else N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None], F=F, uv=a.get('TEXCOORD_0'), M=M))
        for c in nd.get('children', []): s.go(c, M, path)
    def material(s, i): return s.j['materials'][i] if i >= 0 else {}
    def image(s, tex):
        """texture index -> picture, linear for colour, RGBA 0..1"""
        import cv2
        if tex not in s._im:
            im = s.j['images'][s.j['textures'][tex]['source']]; v = s.j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); a = cv2.imdecode(np.frombuffer(s.b[o:o + v['byteLength']], 'u1'), cv2.IMREAD_UNCHANGED)
            a = a[..., None].repeat(3, 2) if a.ndim == 2 else a; a = a.astype(np.float32) / 255; al = a[..., 3:] if a.shape[2] == 4 else np.ones_like(a[..., :1]); s._im[tex] = np.concatenate([a[..., 2::-1], al], 2)
        return s._im[tex]
def lin(x): x = np.asarray(x); return np.where(x < .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def sample(im, uv, k=1):
    """nearest picture value, averaged over k x k pixels"""
    import cv2
    a = cv2.blur(im, (k, k), borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REPLICATE) if k > 1 else im; h, w = a.shape[:2]; return a[np.floor((uv[:, 1] % 1) * h).astype(int) % h, np.floor((uv[:, 0] % 1) * w).astype(int) % w]
