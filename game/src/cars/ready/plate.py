"""UK number plates as geometry: 520 x 111 mm, letters 79 x 50 mm with 14 mm strokes."""
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union
from lib.mesh import part, join, nz
def arc(cx, cy, rx, ry, a, b, n=9): t = np.radians(np.linspace(a, b, n)); return [(cx + rx * np.cos(x), cy + ry * np.sin(x)) for x in t]
# middle lines in a box 36 x 65, y up; strokes are cut off by the 50 x 79 cell
_ = 14; G = {
 'A': [[(-4, -22), (18, 72), (40, -22)], [(6, 19), (30, 19)]], 'B': [[(22, 33), (0, 33), (0, 65), (20, 65), *arc(20, 49.5, 14, 15.5, 90, -90), (22, 33), *arc(21, 16.5, 15, 16.5, 90, -90), (0, 0), (0, 65)]],
 'C': [arc(18, 46, 18, 19, 15, 180) + arc(18, 19, 18, 19, 180, 345)], 'E': [[(43, 0), (0, 0), (0, 65), (43, 65)], [(0, 33), (36, 33)]], 'F': [[(0, -7), (0, 65), (43, 65)], [(0, 32), (35, 32)]], 'G': [arc(18, 46, 18, 19, 15, 180) + arc(18, 19, 18, 19, 180, 360) + [(36, 30), (18, 30)]],
 'H': [[(0, -7), (0, 72)], [(36, -7), (36, 72)], [(0, 33), (36, 33)]], 'I': [[(18, -7), (18, 72)]], 'J': [[(36, 72)] + arc(18, 18, 18, 18, 0, -180)], 'K': [[(0, -7), (0, 72)], [(43, 78), (4, 27)], [(12, 37), (43, -14)]], 'L': [[(0, 72), (0, 0), (43, 0)]],
 'T': [[(18, -7), (18, 65)], [(-7, 65), (43, 65)]], 'U': [[(0, 72), (0, 18)] + arc(18, 18, 18, 18, 180, 360) + [(36, 72)]], 'D': [[(0, 0), (0, 65), (14, 65), *arc(14, 43, 22, 22, 90, 0), *arc(14, 22, 22, 22, 0, -90), (0, 0), (0, 10)]], 'Y': [[(-6, 88), (18, 32), (42, 88)], [(18, 36), (18, -7)]], 'O': [arc(18, 46, 18, 19, 0, 180) + arc(18, 19, 18, 19, 180, 360) + [(36, 46)]],
 'M': [[(0, -7), (0, 72)], [(36, -7), (36, 72)], [(-1, 72), (18, 30), (37, 72)]], 'N': [[(0, -7), (0, 72)], [(36, -7), (36, 72)], [(-2, 74), (38, -9)]], 'P': [[(0, -7), (0, 65), (20, 65), *arc(20, 47, 16, 18, 90, -90), (0, 29)]], 'Q': [arc(18, 46, 18, 19, 0, 180) + arc(18, 19, 18, 19, 180, 360) + [(36, 46)], [(20, 18), (42, -8)]],
 'R': [[(0, -7), (0, 65), (20, 65), *arc(20, 48, 16, 17, 90, -90), (0, 31)], [(18, 31), (39, -12)]], 'S': [arc(18, 48.5, 17, 16.5, 20, 270) + arc(18, 16, 18, 16, 90, -160)], 'V': [[(-6, 90), (18, 4), (42, 90)]], 'W': [[(-3, 80), (7, 4), (18, 56), (29, 4), (39, 80)]], 'X': [[(-7, 86), (43, -21)], [(43, 86), (-7, -21)]], 'Z': [[(-7, 65), (34, 65), (2, 0), (43, 0)]],
 '0': [arc(18, 46, 18, 19, 0, 180) + arc(18, 19, 18, 19, 180, 360) + [(36, 46)]], '1': [[(20, -7), (20, 65), (8, 58)]], '2': [arc(18, 47, 18, 18, 165, -20) + [(1, 0), (43, 0)]], '3': [arc(17, 48.5, 17, 16.5, 150, -90) + arc(17, 16, 19, 16, 90, -155)], '4': [[(27, -7), (27, 68), (0, 17), (43, 17)]], '6': [arc(18, 20, 18, 20, 0, 360, 17) + [], [(1, 20), (24, 76)]],
 '7': [[(-7, 65), (36, 65), (10, -10)]], '8': [arc(18, 49, 16, 16, 0, 360, 15), arc(18, 16.5, 18, 16.5, 0, 360, 15)], '9': [arc(18, 45, 18, 20, 0, 360, 17), [(35, 45), (12, -12)]], '5': [[(38, 65), (4, 65), (2, 34)] + arc(17, 20, 19, 20, 110, -150)]}
def letters(text):
    x = 0; o = []
    for c in text:
        if c == ' ': x += 22; continue
        s = unary_union([LineString(l).buffer(7, cap_style='flat', join_style='mitre', mitre_limit=4) for l in G[c]]).intersection(sbox(-7, -7, 43, 72)); o.append(shapely.affinity.translate(s, x + 7, 0)); x += 61
    return unary_union(o), x - 11
def tri(poly): g = shapely.constrained_delaunay_triangles(poly).geoms; return np.array([np.array(t.exterior.coords)[:3] for t in g])
def plate(text, rear, at, tilt=0., w=520, far=False):
    """at = middle of the plate's face; tilt = degrees it leans back from upright"""
    P, wide = letters(text); h = 111; s = min(1, (w - 28) / wide); sg = -1 if rear else 1; o = []
    back = shapely.geometry.box(-w / 2 + 6, -h / 2 + 6, w / 2 - 6, h / 2 - 6).buffer(6, quad_segs=3); col = (.76, .50, .012) if rear else (.78, .79, .77)
    def flat(p, z, C, R): t = tri(p); V = np.c_[t.reshape(-1, 2) * 1e-3, np.full(len(t) * 3, z)]; F = np.arange(len(V)).reshape(-1, 3); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2]; F[n < 0] = F[n < 0][:, ::-1]; return part(V, F, np.tile([0, 0, 1.], (len(V), 1)), C=C, R=R)
    o.append(flat(back, 0, col, .3)); L = shapely.affinity.translate(shapely.affinity.scale(P, s, 1, origin=(0, 0)), -wide * s / 2, -32.5); L = L.simplify(1.5 if far else .35); o.append(flat(L, .0015, (.006, .006, .007), .35))
    e = np.array(back.exterior.coords) * 1e-3; a, b = e[:-1], e[1:]; n = len(a); V = np.vstack([np.c_[a, np.zeros(n)], np.c_[b, np.zeros(n)], np.c_[b, np.full(n, -.006)], np.c_[a, np.full(n, -.006)]]); i = np.arange(n); N = nz(np.cross(np.c_[b - a, np.zeros(n)], [0, 0, 1.])); N = N * np.sign((N[:, :2] * (a + b)).sum(1))[:, None]; o.append(part(V, np.vstack([np.c_[i, i + n, i + 2 * n], np.c_[i, i + 2 * n, i + 3 * n]]), np.vstack([N] * 4), C=(.02, .02, .02), R=.5))
    p = join(o); t = np.radians(tilt); c, k = np.cos(t), np.sin(t); T = np.array([[1, 0, 0], [0, c, k], [0, -k, c]]); T = np.array([[1, 0, 0], [0, c, -k], [0, k, c]]).T; V, N = p['V'] @ T.T, p['N'] @ T.T
    if rear: V, N = V * [-1, 1, -1], N * [-1, 1, -1]
    p['V'], p['N'] = V + np.asarray(at, float), N; return p
