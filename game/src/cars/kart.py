"""A rental kart of the kind Knockhill runs (Sodi GT5 with a Honda GX270), with the game's own race-suited driver sitting in it.  python kart.py [quick]
Measurements: length, width, wheelbase and tyre sizes as makers of rental karts give them (about 2.0 x 1.4 m, 1.07 m, 10x4.50-5 and 11x7.10-5); all shapes are drawn by eye from pictures of such karts, not measured."""
import sys, os, io, json, struct, numpy as np, trimesh
from PIL import Image
from lib.mesh import *
from lib.glb import part, join, moved, mirror, write, load
from lib.wheels import lathe
from kart_print import uv
HERE = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(HERE, '../../assets/')
BLK = (.012, .012, .013); STEEL = (.30, .30, .31); ALU = (.42, .42, .43)
def tube(pts, r, C=BLK, n=10, M=.0, R=.45, close=False):
    """round bar along points, rounded at the bends"""
    P = np.asarray(pts, float); Q = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; d = min(.06, np.linalg.norm(a - b) * .45, np.linalg.norm(c - b) * .45); p0, p2 = b + nz(a - b) * d, b + nz(c - b) * d; Q += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p2 for t in np.linspace(0, 1, 6)]
    Q.append(P[-1]); Q = np.array(Q); T = nz(np.gradient(Q, axis=0)); u = np.array([0, 1., 0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0]); V = []; N = []; a = np.arange(n) * 2 * np.pi / n
    for q, t in zip(Q, T): u = nz(u - (u @ t) * t); w = np.cross(t, u); m = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; V.append(q + m * r); N.append(m)
    F = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(Q) - 1) for k in range(n)] + [[i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(Q) - 1) for k in range(n)]; m0 = len(Q) * n; V += [Q[:1], Q[-1:]]; N += [-T[:1], T[-1:]]
    F += [[m0, (k + 1) % n, k] for k in range(n)] + [[m0 + 1, m0 - n + k, m0 - n + (k + 1) % n] for k in range(n)]; V, N, F = np.vstack(V), np.vstack(N), np.array(F); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if np.einsum('ij,ij->', g, N[F].sum(1)) < 0: F = F[:, ::-1]
    return part(V, F, N, C=C, M=M, R=R)
def blob(f, lo, hi, h, n, C=BLK, wn=.004, **k): V, N, F = mc(f, lo, hi, h); return simplify(part(V, F, N, C=C, **k), target=n, wn=wn)
def disc_(c, axis, r, w, C, n=32, M=0., R=.5):
    p = lathe([(w / 2, 0), (w / 2, r - .004), (w / 2 - .004, r), (-w / 2 + .004, r), (-w / 2, r - .004), (-w / 2, 0)], n, C, M=M, R=R); a = nz(np.asarray(axis, float)); u = nz(np.cross(a, [0, 1, 0]) if abs(a[1]) < .9 else np.cross(a, [1, 0, 0])); B = np.stack([a, u, np.cross(a, u)], 1); return moved(p, c, B)
def person(shift):
    """the driver of assets/driver.glb, hands on a straight wheel, colours read off his pictures"""
    b = open(AS + 'driver.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; X = j['extras']
    def view(i): v = j['bufferViews'][i]; o = v.get('byteOffset', 0); return B[o:o + v['byteLength']]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype({5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]); k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; st = v.get('byteStride', k * t.itemsize); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        r = np.lib.stride_tricks.as_strided(np.frombuffer(B, 'u1', offset=o)[:(a['count'] - 1) * st + k * t.itemsize], (a['count'], k * t.itemsize), (st, 1)).copy().view(t).reshape(a['count'], k); return np.maximum(r / np.iinfo(t).max, -1.) if a.get('normalized') else r
    pic = {k: np.asarray(Image.open(io.BytesIO(view(i))).convert('RGB')).astype(float) / 255 for k, i in X['pictures'].items()}; out = {}
    for nd in j['nodes']:
        if 'mesh' not in nd or nd['name'].startswith('belt'): continue
        p = j['meshes'][nd['mesh']]['primitives'][0]; A = p['attributes']; inv = acc(j['skins'][nd['skin']]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); J = j['skins'][nd['skin']]['joints']; M = np.stack([j_world(j, q) for q in J]) @ inv; jt, w = acc(A['JOINTS_0']).astype(int), acc(A['WEIGHTS_0']).astype(float); w /= w.sum(1, keepdims=True); S = np.einsum('nk,nkab->nab', w, M[jt])
        V = np.einsum('nab,nb->na', S, np.c_[acc(A['POSITION']), np.ones(len(jt))])[:, :3]; N = nz(np.einsum('nab,nb->na', S[:, :3, :3], acc(A['NORMAL']).astype(float))); uv = acc(A['TEXCOORD_0']); im = pic['suit_c' if j['materials'][p['material']]['name'] == 'suit' else 'kit_c']; h, wd = im.shape[:2]; c = im[np.clip((uv[:, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * wd).astype(int), 0, wd - 1)] ** 2.2
        out[nd['name']] = part(V + shift, acc(p['indices']).reshape(-1, 3).astype(np.int64), N, C=c, R=.85 if nd['name'] == 'suit' else .5)
    return out
def j_world(j, i):
    if not hasattr(j_world, 'up'): j_world.up = {c: k for k, n in enumerate(j['nodes']) for c in n.get('children', [])}
    n = j['nodes'][i]; m = np.eye(4); x, y, z, w = n.get('rotation', [0, 0, 0, 1]); s = n.get('scale', [1, 1, 1]); m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * s; m[:3, 3] = n.get('translation', [0, 0, 0]); return j_world(j, j_world.up[i]) @ m if i in j_world.up else m
SH = np.array([0, -.095, -.395]); WH = np.array([0, .716, .645]) + SH                       # how far the figure is moved out of the car, and where its hands then hold the wheel
def chassis():
    o = []; Y = .055
    for s in (-1, 1):
        o += [tube([(s * .16, Y, .76), (s * .30, Y, .58), (s * .30, Y, .30), (s * .27, Y, -.10), (s * .27, Y, -.72)], .016, STEEL, M=.5), tube([(s * .30, Y, .42), (s * .60, Y + .03, .36), (s * .60, Y + .03, -.30), (s * .28, Y, -.36)], .012, BLK)]
        o += [tube([(s * .30, Y + .02, .535), (s * .50, .125, .535)], .013, STEEL, M=.5), disc_((s * .505, .127, .535), (1, 0, 0), .022, .07, ALU, 16, .8, .35), tube([(s * .50, .11, .49), (s * .05, .13, .50)], .007, ALU, 8, M=.8, R=.3)]
        o += [tube([(s * .10, Y + .02, .60), (s * .10, .20, .69), (s * .16, .22, .70)], .009, ALU, 8, M=.8, R=.35)]                                       # pedals
    o += [tube([(-.16, Y, .76), (.16, Y, .76)], .016, STEEL, M=.5), tube([(-.30, Y, .30), (.30, Y, .30)], .014, STEEL, M=.5), tube([(-.27, Y, -.66), (.27, Y, -.66)], .014, STEEL, M=.5), tube([(-.62, .14, -.535), (.62, .14, -.535)], .020, STEEL, 14, M=.7, R=.3)]
    o += [disc_((.17, .14, -.535), (1, 0, 0), .095, .008, STEEL, 40, .9, .3), blob(lambda p: box(p, (.17, .205, -.50), (.035, .04, .05), .01), (.10, .13, -.58), (.24, .28, -.42), .008, 200, (.35, .03, .02), M=.2, R=.4), disc_((-.30, .14, -.535), (1, 0, 0), .10, .012, STEEL, 40, .8, .4)]
    o.append(blob(lambda p: box(p, (0, .036, .26), (.285, .005, .50), .004), (-.32, .02, -.28), (.32, .055, .80), .006, 260, ALU, M=.6, R=.5))                       # floor tray
    # seat shell of glass fibre
    hip = np.array([0, .06, -.36])
    def seat(p):
        q = p - hip; c = box(p, hip + [0, .02, .12], (.195, .05, .20), .05); bk = box(p, hip + [0, .27, -.10], (.20, .28, .05), .05, rotx(-.36)); w = np.minimum(cap(p, hip + [-.20, .05, .16], hip + [-.215, .30, -.10], .055, .05), cap(p, hip + [.20, .05, .16], hip + [.215, .30, -.10], .055, .05)); d = smin(smin(c, bk, .06), w, .06); inn = smin(box(p, hip + [0, .10, .14], (.165, .10, .24), .06), box(p, hip + [0, .30, -.055], (.17, .30, .05), .05, rotx(-.36)), .05); return smax(d, -inn, .012)
    o.append(blob(seat, (-.32, -.01, -.62), (.32, .62, .10), .013, 2600, (.016, .016, .018), R=.55))
    # Honda GX270 on the right behind the driver's hip, with tank, air box, cowl and silencer
    E = np.array([-.42, .09, -.33]); bx = lambda c, h, r, col, n=220, **k: blob(lambda p: box(p, E + c, h, r), E + np.array(c) - np.array(h) - .02, E + np.array(c) + np.array(h) + .02, .008, n, col, **k)
    o += [bx((0, .09, 0), (.095, .085, .12), .02, (.10, .10, .105), M=.5), bx((.0, .235, -.01), (.115, .055, .13), .03, (.55, .015, .012), R=.3), bx((-.10, .14, .02), (.03, .10, .10), .025, (.03, .03, .032), R=.5), bx((.01, .16, .15), (.07, .07, .035), .02, BLK), bx((0, .13, -.19), (.09, .055, .045), .025, STEEL, M=.6, R=.55), disc_(E + [0, .30, -.02], (0, 1, 0), .028, .02, BLK, 20)]
    for k in range(6): o.append(bx((0, .055 + k * .018, .12), (.085, .003, .03), .002, (.16, .16, .165), 40, M=.5))
    o.append(tube([E + [.0, .10, -.20], E + [.02, .06, -.32], E + [.06, .05, -.36]], .014, STEEL, 10, M=.6))
    # tank between the knees, with its cap and hoses
    o += [blob(lambda p: box(p, (0, .16, .30), (.075, .10, .095), .03), (-.12, .03, .16), (.12, .30, .44), .008, 420, (.028, .028, .029), R=.42), disc_((0, .268, .32), (0, 1, 0), .026, .018, (.10, .012, .010), 20), tube([(.05, .10, .22), (.20, .06, .10), (.24, .06, -.20), (-.20, .07, -.24)], .005, BLK, 8, R=.6)]
    # steering: column in its bearing, tie rods come from the frame above
    ax = AX_; hub = WH.copy(); o += [tube([hub + ax * -.03, np.array([0, .10, .56])], .010, STEEL, 12, M=.7, R=.35), tube([(-.12, .06, .40), (0, WH[1] - .12, WH[2] + .10), (.12, .06, .40)], .010, BLK, 12), disc_(hub + ax * -.115, ax, .019, .035, BLK, 20, 0, .5)]
    return join(o + steering())
AX_ = nz(np.array([0, np.sin(.40), -np.cos(.40)]))                                        # from the column to the driver
def rim_at(t, R_=.165): return np.cos(t) * R_, max(np.sin(t), -.80) * R_
def steering(near=True):
    """kart steering wheel: suede grip sewn on the inside, flat at the bottom; flat drilled spokes of black alloy, a bolted hub and its pad"""
    from shapely.geometry import Polygon, Point, LineString; from shapely.ops import unary_union
    ax, hub = AX_, WH; u = np.array([1., 0, 0]); w = np.cross(ax, u); w = w if w[1] > 0 else -w; at = lambda x, y, z: hub + np.multiply.outer(x, u) + np.multiply.outer(y, w) + np.multiply.outer(z, ax); o = []
    n, m = (144, 22) if near else (24, 6); t = np.linspace(0, 2 * np.pi, n * 4 + 1); q = np.array([rim_at(a) for a in t])
    for _ in range(26): k = np.vstack([q[-2], q, q[1]]); q = (k[:-2] + 2 * k[1:-1] + k[2:]) / 4                                     # the corners of the flat are rounded
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; g = np.linspace(0, s[-1], n + 1); P = np.stack([np.interp(g, s, q[:, i]) for i in (0, 1)], 1); T = np.gradient(P, axis=0); T[0] = T[-1] = P[1] - P[-2]; T = nz(T); O = np.stack([T[:, 1], -T[:, 0]], 1); an = np.arctan2(P[:, 1], P[:, 0]); V, N, U = [], [], []
    for i in range(n + 1):
        thumb = np.exp(-((abs(np.cos(an[i])) - .97) / .10) ** 2) * (1 if P[i, 1] > -.05 else 0); a_, b_ = .0142 + .0016 * thumb, .0158 + .0012 * thumb              # thicker where the hands hold it
        for j in range(m + 1):
            f = np.pi + j / m * 2 * np.pi; c_, s_ = np.cos(f), np.sin(f); V.append(at(P[i, 0] + O[i, 0] * c_ * a_, P[i, 1] + O[i, 1] * c_ * a_, s_ * b_)); N.append((O[i, 0] * u + O[i, 1] * w) * c_ + ax * s_); U.append(uv('grip', i / n, j / m))
    F = [[i * (m + 1) + j, (i + 1) * (m + 1) + j, i * (m + 1) + j + 1] for i in range(n) for j in range(m)] + [[(i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n) for j in range(m)]; o.append(wound(np.array(V), np.array(F), np.array(N), np.array(U).reshape(-1, 2), R=.95, C=(.01, .01, .01)))
    if not near: return o
    # spokes, cut out of one sheet
    arms = [];
    for a in (np.radians(8), np.radians(172), np.radians(270)):
        d_ = np.array([np.cos(a), np.sin(a)]); e = np.array(rim_at(a)); L = np.linalg.norm(e) - .006; p_ = np.array([-d_[1], d_[0]]); arm = Polygon([d_ * .015 + p_ * .032, d_ * L + p_ * .017, d_ * L - p_ * .017, d_ * .015 - p_ * .032]); holes = [Point(*(d_ * (L * k))).buffer(r, 16) for k, r in ((.50, .0085), (.67, .0070), (.82, .0058))]; arms.append(arm.difference(unary_union(holes)))
    sheet = unary_union([*arms, Point(0, 0).buffer(.043, 32)]).buffer(.006, 8).buffer(-.006, 8)
    def plate(poly, z0, z1, C, M, R):
        g = trimesh.creation.extrude_polygon(poly, z1 - z0); V = np.asarray(g.vertices); F = np.asarray(g.faces); V3 = at(V[:, 0], V[:, 1], V[:, 2] + z0); V3 = V3[F].reshape(-1, 3); F = np.arange(len(V3)).reshape(-1, 3); n = nz(np.cross(V3[F[:, 1]] - V3[F[:, 0]], V3[F[:, 2]] - V3[F[:, 0]])); c_ = V3.reshape(-1, 3, 3).mean(1); n = np.repeat(n, 3, 0); return part(V3, F, n, C=C, M=M, R=R)
    o += [plate(sheet, -.0035, .0005, (.030, .030, .032), .7, .34), disc_(hub + ax * -.012, ax, .030, .020, ALU, 28, .85, .3), disc_(hub + ax * .004, ax, .038, .007, (.018, .018, .019), 40, 0, .5)]
    a = np.linspace(0, 2 * np.pi, 41)[:-1]; r = .0365; V = np.vstack([at(0, 0, .0096)[None], at(np.cos(a) * r, np.sin(a) * r, np.full(40, .0081))]); o.append(wound(V, np.array([[0, i + 1, (i + 1) % 40 + 1] for i in range(40)]), np.tile(ax, (41, 1)), np.vstack([uv('hub', .5, .5)[None], uv('hub', .5 - .47 * np.cos(a), .5 - .47 * np.sin(a))]), R=.5))
    for a in np.arange(6) * np.pi / 3 + np.pi / 6: c_ = at(np.cos(a) * .0445 * .0 + np.cos(a) * .0415, np.sin(a) * .0415, .002); o += [disc_(c_, ax, .0042, .005, (.45, .45, .46), 12, .9, .3), disc_(c_ + ax * .0026, ax, .0021, .0004, (.01, .01, .01), 6)]
    return o
def wound(V, F, N, U, **k):
    """triangles turned so that they face the way the normals say"""
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); f = np.einsum('ij,ij->i', g, N[F].sum(1)) < 0; F = F.copy(); F[f] = F[f][:, ::-1]; return part(V, F, N, U=U, **k)
def sheet(P, cell, u, v, th=.004, out=None, back='black', **k):
    """a moulded panel from a grid of points [across, down], with print outside, bare plastic inside and a rounded edge all round. u, v: place in the print of every point"""
    a, b = P.shape[:2]; du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = nz(np.cross(du, dv)); mid = N[a // 2, b // 2]
    if np.dot(mid, out) < 0: N = -N
    V0 = P.reshape(-1, 3); N0 = N.reshape(-1, 3); q = np.arange(a * b).reshape(a, b); F = np.concatenate([np.stack([q[:-1, :-1], q[1:, :-1], q[:-1, 1:]], -1).reshape(-1, 3), np.stack([q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 3)]); uu, vv = np.broadcast_to(u, (a, b)), np.broadcast_to(v, (a, b)); size = np.ptp(V0, 0).max()
    r = [wound(V0, F, N0, uv(cell, uu, vv).reshape(-1, 2), **k), wound(V0 - N0 * th, F, -N0, uv(back, (uu * .9 + .05), (vv * .9 + .05)).reshape(-1, 2), C=BLK, R=.6)]
    ring = np.r_[q[:, 0], q[-1, 1:], q[::-1, -1][1:], q[0, ::-1][1:-1]]; n = len(ring); p0, m0 = V0[ring], N0[ring]; tang = nz(np.roll(p0, -1, 0) - np.roll(p0, 1, 0)); side = np.cross(tang, m0); c = V0.mean(0); side *= np.sign(np.einsum('ij,ij->i', side, p0 - c))[:, None]; E, M_, G = [], [], []
    for f in np.linspace(0, np.pi, 5): E.append(p0 - m0 * th / 2 + (m0 * np.cos(f) + side * np.sin(f)) * th / 2); M_.append(m0 * np.cos(f) + side * np.sin(f))
    for i in range(4):
        for j in range(n): j2 = (j + 1) % n; G += [[i * n + j, i * n + j2, i * n + n + j], [i * n + j2, i * n + n + j2, i * n + n + j]]
    r.append(wound(np.vstack(E), np.array(G), np.vstack(M_), np.zeros((5 * n, 2)), C=(.022, .022, .023), R=.5)); return join(r)
def path(pts, n, r=.05):
    """a plan line with rounded corners, n places evenly along it: points and distance gone (0..1)"""
    P = np.asarray(pts, float); Q = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; d = min(r * 1.6, np.linalg.norm(a - b) * .48, np.linalg.norm(c - b) * .48); p0, p2 = b + nz(a - b) * d, b + nz(c - b) * d; Q += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p2 for t in np.linspace(0, 1, 9)]
    Q = np.array(Q + [P[-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; g = np.linspace(0, s[-1], n); return np.stack([np.interp(g, s, Q[:, i]) for i in (0, 1)], 1), g / s[-1]
# the wall of a skirt from top to bottom: how far down (0..1) and how far out, metres. A lip rolled in at the top, a crease half way, tucked in below
WALL = np.array([(-.02, -.030), (.0, -.016), (.03, -.006), (.09, 0), (.30, .004), (.48, .007), (.52, .001), (.56, .001), (.80, -.004), (.92, -.010), (1., -.026)])
def skirt(plan, cell, n, lo, hi, out, turn=False, r=.05, us=(0, 1)):
    p, s = path(plan, n, r); t = np.gradient(p, axis=0); nrm = nz(np.stack([t[:, 1], -t[:, 0]], 1)); m = n // 2; nrm *= np.sign(nrm[m] @ np.asarray(out)[[0, 2]]); h = hi(p[:, 0], s) if callable(hi) else np.full(n, hi); l = lo(p[:, 0], s) if callable(lo) else np.full(n, lo); P = np.empty((n, len(WALL), 3))
    for j, (d, e) in enumerate(WALL): P[:, j, 0] = p[:, 0] + nrm[:, 0] * e; P[:, j, 2] = p[:, 1] + nrm[:, 1] * e; P[:, j, 1] = h - (h - l) * np.clip(d, 0, 1)
    P[:, 0, 1] -= .006; u = us[0] + (us[1] - us[0]) * s; return sheet(P, cell, (1 - u if turn else u)[:, None], np.clip(WALL[:, 0], .01, .99)[None], .0045, out, C=BLK, R=.55)
def plastics():
    """the skirts all round, the shield with the number, the cover of the left pod and that of the engine"""
    step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1)); o = []
    o.append(skirt([(-.525, .855), (-.30, .945), (0, .965), (.30, .945), (.525, .855)], 'front', 61, lambda x, s: .042 + .014 * (1 - step(np.abs(x), .20, .34)), lambda x, s: .222 + .034 * (1 - step(np.abs(x), .36, .47)), (0, 0, 1), r=.16))
    for s_ in (-1, 1):
        o.append(skirt([(s_ * .515, .862), (s_ * .655, .770), (s_ * .672, .60)], 'corner', 25, .044, lambda x, s: .205 - .02 * s, (s_ * .8, 0, .6), s_ < 0, .06)); o.append(skirt([(s_ * .60, .375), (s_ * .668, .315), (s_ * .672, -.60), (s_ * .662, -.80), (s_ * .55, -.945), (s_ * .50, -.950)], 'side', 73, .046, lambda x, s: .205 + .022 * step(s, .05, .3), (s_, 0, 0), s_ < 0, .07))
        # shelf on the frame that carries the skirt
        o += [tube([(s_ * .28, .055, z), (s_ * .60, .085, z), (s_ * .662, .12, z)], .009, BLK, 8, R=.5) for z in (.28, -.28)]
    o.append(skirt([(.52, -.955), (0, -.965), (-.52, -.955)], 'tail', 31, .050, lambda x, s: .218 + .020 * (1 - step(np.abs(x), .28, .42)), (0, 0, -1), r=.2)); o += [tube([(s_ * .27, .055, -.72), (s_ * .27, .12, -.94)], .012, STEEL, 10, M=.5) for s_ in (-1, 1)]; o += [tube([(s_ * .16, .055, .76), (s_ * .20, .12, .92)], .012, STEEL, 10, M=.5) for s_ in (-1, 1)]; o.append(tube([(-.40, .15, .855), (0, .16, .905), (.40, .15, .855)], .010, STEEL, 10, M=.6))
    # shield: a spine from the nose up to the front of the steering wheel, a flat face with sides folded back
    t = np.linspace(0, 1, 34); K = [(0, .700, .500), (.10, .688, .535), (.34, .600, .620), (.55, .480, .690), (.80, .300, .775), (1, .165, .840)]; k = np.array(K); cy, cz = np.interp(t, k[:, 0], k[:, 1]), np.interp(t, k[:, 0], k[:, 2])
    for _ in range(3): cy[1:-1] = (cy[:-2] + 2 * cy[1:-1] + cy[2:]) / 4; cz[1:-1] = (cz[:-2] + 2 * cz[1:-1] + cz[2:]) / 4
    hw = np.interp(t, [0, .05, .22, .42, .62, 1], [.098, .122, .138, .112, .082, .074]); dp = np.interp(t, [0, .15, .45, 1], [.050, .085, .080, .045]); T = nz(np.stack([0 * t, np.gradient(cy), np.gradient(cz)], 1)); Nn = nz(np.cross(np.array([1., 0, 0]), T)); Nn *= np.sign(Nn[:, 2:3]); a = np.r_[0, .06, .125, .165, .19, .215, .25, .35, .5]; a = np.r_[a, 1 - a[-2::-1]]; P = np.empty((len(a), len(t), 3))
    for i, q in enumerate(a):
        e = min(q, 1 - q); sg = -1 if q < .5 else 1; x = hw * np.interp(e, [0, .125, .165, .19, .215, .5], [1.13, 1.075, 1.045, 1.01, .955, 0]); z = dp * np.interp(e, [0, .165, .19, .215, .25, .5], [-1, -.16, -.045, -.01, 0, .014]); P[i] = np.stack([sg * x, cy, cz], 1) + Nn * z[:, None]
    o.append(sheet(P, 'shield', a[:, None], t[None], .004, (0, .5, 1), C=BLK, R=.32))
    # number panel, a slab of its own
    i0, i1 = 1, 13; c0, c1 = np.array([0, cy[i0], cz[i0]]), np.array([0, cy[i1], cz[i1]]); dn = c1 - c0; L = np.linalg.norm(dn); dn = dn / L; nn = nz(np.cross([1, 0, 0], dn)); nn *= np.sign(nn[2]); c0 = c0 + nn * .026; oct_ = np.array([(.13, .06), (.87, .06), (.965, .36), (.80, .94), (.20, .94), (.035, .36)]); hx = .125; pt = lambda q, z: c0 + np.multiply.outer((q[:, 0] - .5) * 2 * hx, [1., 0, 0]) + np.multiply.outer(q[:, 1] * L, dn) + nn * z
    V = np.vstack([pt(np.array([[.5, .5]]), .0), pt(oct_, 0)]); o.append(wound(V, np.array([[0, i + 1, (i + 1) % 6 + 1] for i in range(6)]), np.tile(nn, (7, 1)), np.vstack([uv('plate', .5, .5)[None], uv('plate', oct_[:, 0], oct_[:, 1])]), R=.34)); A_, B_ = pt(oct_, 0), pt(.5 + (oct_ - .5) * 1.012, -.007)
    for i in range(6): j = (i + 1) % 6; q = np.array([A_[i], A_[j], B_[j], B_[i]]); g = nz(np.cross(q[1] - q[0], q[2] - q[0])); g *= np.sign(g @ (q.mean(0) - V[0])); o.append(wound(q, np.array([[0, 1, 2], [0, 2, 3]]), np.tile(g, (4, 1)), np.zeros((4, 2)), C=(.02, .025, .05), R=.4))
    # behind the shield: its stay on the column
    o.append(tube([(-.06, cy[10], cz[10] - .05), (0, WH[1] - .10, WH[2] + .10), (.06, cy[10], cz[10] - .05)], .007, BLK, 8))
    # covers over the pods: facets, higher towards the seat. rows from the outer edge inwards
    def cover(sg, cell, zs, rows, turn, vs):
        n = len(zs); P = np.empty((n, len(rows), 3)); z = np.array([q[0] for q in zs]); 
        for j, (x, y, k_) in enumerate(rows): P[:, j, 0] = sg * (x + np.array([q[1] for q in zs]) * k_); P[:, j, 1] = y + np.array([q[2] for q in zs]) * k_; P[:, j, 2] = z
        u = (z.max() - z) / np.ptp(z); return sheet(P, cell, (1 - u if turn else u)[:, None], np.array(vs)[None], .004, (sg * .5, 1, 0), C=BLK, R=.34)
    dense = lambda Z: [tuple(np.array(a_) + (np.array(b_) - a_) * f) for a_, b_ in zip(Z[:-1], Z[1:]) for f in ((0, .5) if b_ is not Z[-1] else (0, .5, 1))]
    o.append(cover(1, 'pod', dense([(.35, .02, -.075), (.29, 0, -.035), (.12, 0, .0), (-.10, -.01, .055), (-.30, -.02, .085), (-.40, -.02, .06), (-.44, 0, .01)]), [(.645, .200, .1), (.640, .222, .25), (.622, .238, .5), (.545, .262, .9), (.470, .272, 1), (.440, .262, .95), (.425, .215, .6), (.420, .13, 0)], False, (1, .94, .86, .64, .34, .20, .10, 0)))
    o.append(cover(-1, 'cowl', dense([(.10, .0, -.13), (.04, 0, -.03), (-.06, 0, .0), (-.40, 0, .015), (-.50, 0, -.02), (-.56, .0, -.10)]), [(.330, .22, .3), (.335, .345, .8), (.350, .385, 1), (.380, .400, 1), (.505, .400, 1), (.560, .375, 1), (.585, .335, .9), (.600, .215, .2)], True, (.0, .10, .18, .25, .52, .60, .68, 1.)))
    o.append(blob(lambda p: box(p, (-.47, .455, -.46), (.075, .055, .085), .02), (-.56, .38, -.56), (-.38, .53, -.36), .007, 420, (.016, .016, .017), R=.42)); o.append(disc_((-.47, .515, -.46), (0, 1, 0), .028, .016, BLK, 24)); o.append(tube([(-.36, .30, -.60), (-.36, .46, -.62), (-.58, .46, -.62), (-.61, .22, -.60)], .010, BLK, 10, R=.4))
    p = join(o); return p
def wheel(r, w, near):
    """a slick of the hard kind rental karts wear, on a deep alloy rim"""
    rim = .064; n = 48 if near else 18; h = w / 2; prof = [(h * .80, rim + .004), (h * .98, rim + .012), (h * 1.03, r * .74), (h * 1.0, r * .88), (h * .93, r * .955), (h * .82, r * .985), (h * .55, r * .998), (0, r), (-h * .55, r * .998), (-h * .82, r * .985), (-h * .93, r * .955), (-h * 1.0, r * .88), (-h * 1.03, r * .74), (-h * .98, rim + .012)] if near else [(h * .85, rim), (h, r * .85), (h * .8, r), (-h * .8, r), (-h, r * .85), (-h * .85, rim)]
    q = np.array(prof); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s /= s[-1]; a = np.arange(n + 1) * 2 * np.pi / n; P = np.stack([np.stack([np.full(len(q), 0.) + q[:, 0], q[:, 1] * np.cos(b), q[:, 1] * np.sin(b)], 1) for b in a]); T = nz(np.gradient(q, axis=0)); nn = np.stack([T[:, 1], -T[:, 0]], 1); nn *= np.sign(nn[len(q) // 2, 1]) or 1; N = np.stack([np.stack([nn[:, 0], nn[:, 1] * np.cos(b), nn[:, 1] * np.sin(b)], 1) for b in a]); m = len(q); k = np.arange((n + 1) * m).reshape(n + 1, m); F = np.concatenate([np.stack([k[:-1, :-1], k[1:, :-1], k[:-1, 1:]], -1).reshape(-1, 3), np.stack([k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 3)])
    tri = np.abs((np.arange(n + 1) / n * 4) % 2 - 1); t = wound(P.reshape(-1, 3), F, N.reshape(-1, 3), uv('tyre', np.repeat(tri[:, None], m, 1), np.repeat(s[None], n + 1, 0)).reshape(-1, 2), C=(.012, .012, .012), R=.88)
    prof = [(h * .95, rim + .006), (h * .92, rim + .008), (h * .90, rim - .002), (h * .62, rim - .008), (h * .55, .046), (h * .30, .043), (h * .22, .026), (h * .74, .024), (h * .76, .021), (h * .76, 0)] if near else [(h * .92, rim), (h * .1, .045), (h * .5, .018), (h * .5, 0)]; r0 = lathe(prof, 40 if near else 12, ALU, M=.8, R=.32, sharp=30, flip=True); b = lathe([(-h * .2, .03), (-h * .2, rim - .012), (-h * .92, rim - .004), (-h * .95, rim + .006)], 40 if near else 12, (.16, .16, .16), M=.6, R=.45); o = [t, r0, b]
    if near: o += [disc_((h * .42, .035 * np.cos(a), .035 * np.sin(a)), (1, 0, 0), .006, .014, STEEL, 6, .85, .3) for a in np.arange(3) * 2 * np.pi / 3] + [disc_((h * .78, 0, 0), (1, 0, 0), .010, .012, STEEL, 6, .85, .3), disc_((h * .93, .053, 0), (1, 0, 0), .003, .02, BLK, 8)]
    return join(o)
def thin(p, n):
    """for far away: print kept, small parts gone"""
    return simplify(p, n, wn=.004, wc=.01)
def build():
    man = person(SH); print({k: (len(p['F']), p['V'].min(0).round(2).tolist(), p['V'].max(0).round(2).tolist()) for k, p in man.items()}, 'wheel at', WH.round(3))
    kart = join([chassis(), plastics()]); rider = join([simplify(man['suit'], 7000, wn=.01, wc=.03), simplify(man['head'], 3600, wn=.01, wc=.02), simplify(man['gloves'], 2600, wn=.006, wc=.02), simplify(man['boots'], 1100, wn=.01, wc=.02)]); all_ = join([kart, rider]); occ = trimesh.Trimesh(all_['V'], all_['F'], process=False); body0 = bake(all_, occ, n=64, dist=.8, two=True); print('near', len(body0['F']))
    far = join([thin(kart, 3000), simplify(man['suit'], 700, wn=.003, wc=.03), simplify(man['head'], 330, wn=.003, wc=.03), sloppy(man['gloves'], 120, .03), sloppy(man['boots'], 100, .03)]); 
    from scipy.spatial import cKDTree
    _, i = cKDTree(body0['V']).query(far['V']); far['A'] = body0['A'][i]; print('far', len(far['F'])); nul = lambda: part([[0, .1, 0], [0, .1, .001], [0, .101, 0]], [[0, 1, 2]], C=BLK)
    N = {'body0': body0, 'glass0': nul(), 'wheel0_l': wheel(.127, .115, 1), 'wheelr0_l': wheel(.140, .180, 1), 'body1': far, 'glass1': nul(), 'wheel1_l': wheel(.127, .115, 0), 'wheelr1_l': wheel(.140, .180, 0)}
    for k in N:
        if k.startswith('wheel') : N[k]['A'] = np.minimum(N[k]['A'], .9)
    # the kart alone, for one that stands empty in the pits: body0 and body1 without the driver
    print(write(AS + 'cars/kart.glb', N)); k0 = bake(kart, trimesh.Trimesh(kart['V'], kart['F'], process=False), n=64, dist=.8); k1 = thin(kart, 1700); _, i = cKDTree(k0['V']).query(k1['V']); k1['A'] = k0['A'][i]; print(write(AS + 'cars/kart_empty.glb', {**N, 'body0': k0, 'body1': k1}))
if __name__ == '__main__': build()
