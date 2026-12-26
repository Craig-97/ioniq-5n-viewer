"""What every measured car shares: its curves, cameras and traced lines, and the comparison with photographs."""
import json, os, numpy as np
from .build import *; from . import photo, rt
from .form import Form
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.environ.get('CARS_WORK', '/tmp/claude-0/s/355479576542/scratchpad/cars')
class Kit:
    """k = Kit('id', sharp=(...)): k.SP data entry, k.form(shape) fitted body, k.S('name') traced outline as a Shape (sharp names keep their corners)"""
    def __init__(k, id, sharp=()):
        k.id = id; k.D = f'{ROOT}/measured/{id}/'; k.SP = json.load(open(f'{ROOT}/data/{id}.json')); k.sharp = sharp; k.C = {n: photo.cam(v) for n, v in json.load(open(k.D + 'cams.json'))['cams'].items()}; k.T = {n: (ph, P) for ph, P, n in photo.lines(k.D + 'lines.txt')}; k.FM = json.load(open(k.D + 'form.json')); k.wb = k.SP['wheelbase']
    def form(k, shape): return Form({n: ((a, v) if a is not None else v[0]) for n, (a, v) in k.FM.items()}, shape)
    def S(k, n, closed=True, zone=None, **a): ph, P = k.T[n]; return Shape(k.C[ph], P, closed=closed, mirror=k.right(ph), zone=zone, smooth=n not in k.sharp, **a)
    def right(k, ph): c = k.C[ph]; return float((-np.asarray(c['R']).T @ np.asarray(c['t']))[0]) < 0
    def show(k, c, cab, wheel, views, s=.5, crops=None, paint_=(.018, .12, .27), out=None, folder=None, wheelr=None, aa=2):
        """photographs beside the model from the same place. crops {index: (x0, y0, x1, y1)}"""
        import cv2; h = join([c.skin] + c.half + c.grids); g = join(c.glass); o = [h, mirror(h), cab] + c.one + [q[0] for q in c.plates]; w = [wheel(0), (wheelr or wheel)(0)]
        for j, (e, z) in enumerate((('F', k.wb / 2), ('R', -k.wb / 2))): q = moved(w[j], (k.SP['track' + e] / 2, k.SP['radius' + e], z)); o += [q, mirror(q)]
        sc = rt.Scene(o, paint_, [g, mirror(g)] + c.oneglass); ims = []
        for j, v in enumerate(views):
            cam = k.C[v]; x0, y0, x1, y1 = (crops or {}).get(j, (0, 0, cam['w'], cam['h'])); cam = dict(cam, f=cam['f'] * s, c=((cam['c'][0] - x0) * s, (cam['c'][1] - y0) * s), w=int((x1 - x0) * s), h=int((y1 - y0) * s)); a = cv2.resize(cv2.imread(f'{WORK}/ref/{folder or k.id}/{v}.jpg')[y0:y1, x0:x1], (cam['w'], cam['h']), interpolation=cv2.INTER_AREA); ims.append(np.hstack([a, rt.render(sc, cam, aa)]))
        w = max(i.shape[1] for i in ims); cv2.imwrite(out or f'{WORK}/c.png', np.vstack([np.pad(i, ((0, 0), (0, w - i.shape[1]), (0, 0))) for i in ims]))
class Clip:
    """an outline that also ends where g(V) rises above zero: a clean edge along another surface"""
    def __init__(k, sh, g): k.sh, k.g = sh, g
    def d(k, p, n): return np.maximum(k.sh.d(p, n), np.clip(k.g(p), -.5, .5))
def mirrored(P): return [(a, -b) for a, b in P][::-1]
def strip(c, sh, r, m, lift=.4, zone=None, n=5, both=True):
    """a bar along an open traced line, lying on the skin; tapers at its ends"""
    for P, N in c.trace(sh, tol=.0008):
        l = np.linspace(0, 1, len(P)); k = np.clip(np.minimum(l, 1 - l) * 8 + .35, 0, 1) if both is True else np.ones(len(P)); c.half.append(tube(P + N * r * lift, r * k, n, **mat(m)))
