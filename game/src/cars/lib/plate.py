"""UK number plates as geometry: 520 x 111 mm, letters 79 x 50 mm with 14 mm strokes."""
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union
from .mesh import part, join, nz
def arc(cx, cy, rx, ry, a, b, n=19): t = np.radians(np.linspace(a, b, n)); return [(cx + rx * np.cos(x), cy + ry * np.sin(x)) for x in t]
# middle lines in a box 36 x 65, y up; strokes are cut off by the 50 x 79 cell
_ = 14; G = {
 'A': [[(-4, -22), (18, 72), (40, -22)], [(6, 19), (30, 19)]], 'B': [[(0, -7), (0, 72)], [(0, 65), (19, 65), *arc(19, 49.5, 14, 16, 90, -90), (0, 33.5)], [(0, 33.5), (20, 33.5), *arc(20, 16.75, 16, 16.75, 90, -90), (0, 0)]],
 'C': [arc(18, 46, 18, 19, 15, 180) + arc(18, 19, 18, 19, 180, 345)], 'E': [[(43, 0), (0, 0), (0, 65), (43, 65)], [(0, 33), (36, 33)]], 'F': [[(0, -7), (0, 65), (43, 65)], [(0, 32), (35, 32)]], 'G': [arc(18, 46, 18, 19, 15, 180) + arc(18, 19, 18, 19, 180, 360) + [(36, 30), (18, 30)]],
 'H': [[(0, -7), (0, 72)], [(36, -7), (36, 72)], [(0, 33), (36, 33)]], 'I': [[(18, -7), (18, 72)]], 'J': [[(36, 72)] + arc(18, 18, 18, 18, 0, -180)], 'K': [[(0, -7), (0, 72)], [(43, 78), (4, 27)], [(17, 36), (43, -10)]], 'L': [[(0, 72), (0, 0), (43, 0)]],
 'T': [[(18, -7), (18, 65)], [(-7, 65), (43, 65)]], 'U': [[(0, 72), (0, 18)] + arc(18, 18, 18, 18, 180, 360) + [(36, 72)]], 'D': [[(0, 0), (0, 65), (14, 65), *arc(14, 43, 22, 22, 90, 0), *arc(14, 22, 22, 22, 0, -90), (0, 0), (0, 10)]], 'Y': [[(-6, 88), (18, 32), (42, 88)], [(18, 36), (18, -7)]], 'O': [arc(18, 46, 18, 19, 0, 180) + arc(18, 19, 18, 19, 180, 360) + [(36, 46)]],
 'M': [[(0, -7), (0, 72)], [(36, -7), (36, 72)], [(-1, 72), (18, 30), (37, 72)]], 'N': [[(0, -7), (0, 72)], [(36, -7), (36, 72)], [(-2, 74), (38, -9)]], 'P': [[(0, -7), (0, 65), (20, 65), *arc(20, 47, 16, 18, 90, -90), (0, 29)]], 'Q': [arc(18, 46, 18, 19, 0, 180) + arc(18, 19, 18, 19, 180, 360) + [(36, 46)], [(20, 18), (42, -8)]],
 'R': [[(0, -7), (0, 65), (20, 65), *arc(20, 48, 16, 17, 90, -90), (0, 31)], [(18, 31), (39, -12)]], 'S': [arc(18, 48.5, 17, 16.5, 20, 270) + arc(18, 16, 18, 16, 90, -160)], 'V': [[(-6, 90), (18, 4), (42, 90)]], 'W': [[(-2, 80), (6.5, -9)], [(38, 80), (29.5, -9)], [(6, -4), (18, 50), (30, -4)]], 'X': [[(-7, 86), (43, -21)], [(43, 86), (-7, -21)]], 'Z': [[(-7, 65), (34, 65), (2, 0), (43, 0)]],
 '0': [arc(18, 46, 18, 19, 0, 180) + arc(18, 19, 18, 19, 180, 360) + [(36, 46)]], '1': [[(20, -7), (20, 65), (8, 58)]], '2': [arc(18, 47, 18, 18, 165, -20) + [(1, 0), (43, 0)]], '3': [arc(17, 48.5, 17, 16.5, 150, -90) + [(9, 32)], [(9, 32)] + arc(17, 16, 19, 16, 90, -155)], '4': [[(27, -7), (27, 68), (0, 17), (43, 17)]], '6': [arc(18, 20, 18, 20, 0, 360, 37) , [(1, 20), (24, 76)]],
 '7': [[(-7, 65), (36, 65), (10, -10)]], '8': [arc(18, 49, 16, 16, 0, 360, 33), arc(18, 16.5, 18, 16.5, 0, 360, 33)], '9': [arc(18, 45, 18, 20, 0, 360, 37), [(35, 45), (12, -12)]], '5': [[(38, 65), (4, 65), (2, 34)] + arc(17, 20, 19, 20, 110, -150)]}
def letters(text):
    x = 0; o = []
    for c in text:
        if c == ' ': x += 22; continue
        s = unary_union([LineString(list(l) + list(l[1:3]) if np.hypot(l[0][0] - l[-1][0], l[0][1] - l[-1][1]) < .01 else l).buffer(7, cap_style='flat', join_style='mitre', mitre_limit=4) for l in G[c]]).intersection(sbox(-7, -7, 43, 72)); o.append(shapely.affinity.translate(s, x + 7, 0)); x += 61
    return unary_union(o), x - 11
def tri(poly): g = shapely.constrained_delaunay_triangles(poly).geoms; return np.array([np.array(t.exterior.coords)[:3] for t in g])
def small(text, size):
    """small print in a plain narrow type, middle of its foot at the origin (mm)"""
    import os, matplotlib; from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    P = [Polygon(q[:-1]) for q in TextPath((0, 0), text, size=size, prop=FontProperties(fname=os.path.join(matplotlib.get_data_path(), 'fonts/ttf/DejaVuSans-Bold.ttf'))).to_polygons() if len(q) > 3]; P = [q.buffer(0) for q in P]; o = None
    for q in sorted(P, key=lambda q: -q.area): o = q if o is None else o.symmetric_difference(q)
    o = shapely.affinity.scale(o, .82, 1, origin=(0, 0)); x0, _, x1, _ = o.bounds; return shapely.affinity.translate(o, -(x0 + x1) / 2, 0).simplify(size * .025)
BLACK, BLUE, RED_, WHITE_ = (.0050, .0050, .0055), (.008, .030, .150), (.42, .010, .018), (.80, .80, .80)
def flag(x, y, w, h):
    """the Union Flag as flat pieces [(shape, colour)], middle at x, y"""
    B = sbox(-w / 2, -h / 2, w / 2, h / 2); bar = lambda a, b, t: LineString([a, b]).buffer(t / 2, cap_style='flat'); c, d = (w * .6, h * .6), (-w * .6, h * .6); m = lambda p: (-p[0], -p[1])
    wx = unary_union([bar(c, m(c), h * .20), bar(d, m(d), h * .20), sbox(-w, -h * .167, w, h * .167), sbox(-h * .167, -h, h * .167, h)]).intersection(B); cross = unary_union([sbox(-w, -h * .1, w, h * .1), sbox(-h * .1, -h, h * .1, h)]).intersection(B); rx = unary_union([bar(c, m(c), h * .067), bar(d, m(d), h * .067)]).intersection(B).difference(sbox(-w, -h * .167, w, h * .167)).difference(sbox(-h * .167, -h, h * .167, h))
    return [(shapely.affinity.translate(q, x, y), C) for q, C in ((wx.difference(cross).difference(rx), WHITE_), (unary_union([cross, rx]), RED_))]
def plate(text, rear, at=(0, 0, 0), tilt=0., w=520, far=False, band=None, dealer='KNOCKHILL MOTOR CO', turn=None):
    """A plate as it is made: clear acrylic with the letters behind it, a thin black border, the maker's small print and, on newer cars (band), the blue UK end. at = middle of its face; tilt = degrees it leans back from upright.
    turn False: always facing +z (for placing it afterwards), else rear plates are turned round here. far: fewer corners, no small print"""
    P, wide = letters(text); h = 111; band = text[2:4].isdigit() and 21 <= int(text[2:4]) % 50 <= 26 if band is None else band; b = 42 if band else 0; s = min(1, (w - b - 24) / wide); o = []; mid = b / 2; q = 3 if far else 8
    rr = lambda i, r: sbox(-w / 2 + i + r, -h / 2 + i + r, w / 2 - i - r, h / 2 - i - r).buffer(r, quad_segs=q); back = rr(0, 6); col = (.78, .47, .006) if rear else (.80, .81, .79)
    def flat(p, z, C, R=.09): t = tri(p); V = np.c_[t.reshape(-1, 2) * 1e-3, np.full(len(t) * 3, z)]; F = np.arange(len(V)).reshape(-1, 3); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2]; F[n < 0] = F[n < 0][:, ::-1]; o.append(part(V, F, np.tile([0, 0, 1.], (len(V), 1)), C=C, R=R))
    lift = -30.5 if not far else -32.5; L = shapely.affinity.translate(shapely.affinity.scale(P, s, 1, origin=(0, 0)), -wide * s / 2 + mid, lift).simplify(1.2 if far else .11); ink = [L]
    if not far: ink += [rr(3.2, 4).difference(rr(4.6, 3)), shapely.affinity.translate(small(dealer, 6.2), mid, -h / 2 + 7.6), shapely.affinity.translate(small('BS AU 145e', 3.6), w / 2 - 34, -h / 2 + 7.6)]
    K = unary_union(ink); face = back.difference(K); left = sbox(-w / 2 + 4.6, -h / 2 + 4.6, -w / 2 + b, h / 2 - 4.6).intersection(rr(4.6, 3)) if band else None      # cut out of each other, in one plane: nothing lies on anything, so nothing can flicker
    if band:
        x = -w / 2 + b / 2 + 2; F_ = flag(x, 15, 30, 18); U = shapely.affinity.translate(small('UK', 21), x, -30); used = unary_union([U] + [f for f, _ in F_]); face = face.difference(left); flat(left.difference(used), 0, BLUE); flat(U, 0, WHITE_); [flat(f, 0, C) for f, C in F_]
    flat(face, 0, col); flat(K, 0, BLACK)
    e = np.array(back.exterior.coords) * 1e-3; a, b_ = e[:-1], e[1:]; n = len(a); V = np.vstack([np.c_[a, np.zeros(n)], np.c_[b_, np.zeros(n)], np.c_[b_, np.full(n, -.006)], np.c_[a, np.full(n, -.006)]]); i = np.arange(n); N = nz(np.cross(np.c_[b_ - a, np.zeros(n)], [0, 0, 1.])); N = N * np.sign((N[:, :2] * (a + b_)).sum(1))[:, None]; o.append(part(V, np.vstack([np.c_[i, i + n, i + 2 * n], np.c_[i, i + 2 * n, i + 3 * n]]), np.vstack([N] * 4), C=(.02, .02, .02), R=.3))
    p = join(o); t = np.radians(tilt); c, k = np.cos(t), np.sin(t); T = np.array([[1, 0, 0], [0, c, -k], [0, k, c]]).T; V, N = p['V'] @ T.T, p['N'] @ T.T
    if rear and turn is not False: V, N = V * [-1, 1, -1], N * [-1, 1, -1]
    g = np.cross(V[p['F'][:, 1]] - V[p['F'][:, 0]], V[p['F'][:, 2]] - V[p['F'][:, 0]]); f = np.einsum('ij,ij->i', g, N[p['F']].sum(1)) < 0; p['F'][f] = p['F'][f][:, ::-1]
    p['V'], p['N'] = V + np.asarray(at, float), N; return p
