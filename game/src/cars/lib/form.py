"""A car body from a few smooth design curves. Every surface is a sum of simple, wave-free terms whose sizes run along the car as cubic splines through a handful of knots,
so panels stay clean whatever the numbers are. `fit` moves the knot values so that the body meets measured points and the outlines in photographs."""
import numpy as np
from scipy.interpolate import CubicSpline
from .mesh import *
class Form:
    """curves {name: (knots, values)} or a number; shape(c, p) -> f, c(name, t) gives a curve's value. free: how freely each curve may move (times 40 mm)"""
    def __init__(s, curves, shape, free=None):
        s.k = {n: np.asarray(v[0], float) if isinstance(v, tuple) else None for n, v in curves.items()}; s.v = {n: np.asarray(v[1], float) if isinstance(v, tuple) else np.array([float(v)]) for n, v in curves.items()}; s.v0 = {n: v.copy() for n, v in s.v.items()}; s.shape = shape; s.free = free or {}; s.sp = {}; s.make()
    def make(s, names=None):
        for n in names or s.v:
            if s.k[n] is not None: s.sp[n] = CubicSpline(s.k[n], s.v[n], bc_type='natural')
    def __call__(s, n, t=None):
        if s.k[n] is None: return s.v[n][0]
        k = s.k[n]; u = np.clip(t, k[0], k[-1]); r = s.sp[n](u); d = t - u; return r + np.where(d == 0, 0, s.sp[n](u, 1) * d)
    def f(s, p): q = p.copy(); q[:, 0] = np.abs(q[:, 0]); return s.shape(s, q)
    def nearest(s, o, d, t0, t1, n=160):
        t = np.linspace(0, 1, n)[None] * (t1 - t0)[:, None] + t0[:, None]; P = o[:, None] + d[:, None] * t[..., None]; v = s.f(P.reshape(-1, 3)).reshape(len(o), n); i = v.argmin(1); a = t[np.arange(len(o)), np.maximum(i - 1, 0)]; b = t[np.arange(len(o)), np.minimum(i + 1, n - 1)]
        for _ in range(12): m1 = a + (b - a) * .382; m2 = a + (b - a) * .618; l = s.f(o + d * m1[:, None]) < s.f(o + d * m2[:, None]); b = np.where(l, m2, b); a = np.where(l, a, m1)
        return o + d * ((a + b) / 2)[:, None]
    def get(s): return np.concatenate([s.v[n] for n in s.names])
    def put(s, x):
        i = 0
        for n in s.names: m = len(s.v[n]); s.v[n] = x[i:i + m].copy(); i += m
        s.make(s.names)
    def fit(s, pts, wp, rays, it=12, tol=.05, bend=.4, verbose=1):
        """rays [(o, d, w)] only touch the body"""
        s.names = [n for n in s.v if s.free.get(n, 1.) > 0]; sig = np.concatenate([np.full(len(s.v[n]), .04 * s.free.get(n, 1.)) for n in s.names]); O, D = np.vstack([r[0] for r in rays]), np.vstack([r[1] for r in rays]); wr = np.concatenate([np.full(len(r[0]), r[2]) for r in rays]); pts = np.asarray(pts, float); w = np.r_[wp, wr]; x = s.get(); s.put(np.concatenate([s.v0[n] for n in s.names])); x0 = s.get(); s.put(x); B = []; i = 0
        for n in s.names:       # moves are shared by neighbouring knots
            m = len(s.v[n])
            for j in range(1, m - 1): r = np.zeros(len(x)); r[i + j - 1:i + j + 2] = np.array([-.5, 1, -.5]) / (.04 * s.free.get(n, 1.)); B.append(r)
            i += m
        B = np.array(B) if B else np.zeros((0, len(x)))
        for n in range(it):
            c = -np.einsum('ij,ij->i', O - [0, .6, 0], D); Q = np.vstack([pts, s.nearest(O, D, c - 3.2, c + 3.2)]); f = s.f(Q); k = [1, 1, .4, .3, .2, .15, .1, .08][min(n, 7)]; h = w / (1 + (f / k) ** 2); J = np.zeros((len(Q), len(x))); e = 1e-4
            for j in range(len(x)): y = x.copy(); y[j] += e; s.put(y); J[:, j] = (s.f(Q) - f) / e
            A = np.vstack([J * h[:, None], np.diag(tol * .1 / sig), B * tol * .3 * bend]); b = np.r_[-f * h, (x0 - x) * tol * .1 / sig, -(B @ (x - x0)) * tol * .3 * bend]; dx = np.linalg.lstsq(A, b, rcond=None)[0]; dx *= min(1, .15 / np.abs(dx).max()); x = x + dx * .9; s.put(x)
        c = -np.einsum('ij,ij->i', O - [0, .6, 0], D); f = s.f(np.vstack([pts, s.nearest(O, D, c - 3.2, c + 3.2)])); a = np.abs(f) * 1e3; n = len(pts)
        if verbose: print('points: median %.1f mm, 90%% %.1f, worst %.1f; outlines: %.1f, %.1f, %.1f' % (*np.percentile(a[:n], (50, 90, 100)), *np.percentile(a[n:], (50, 90, 100))))
        return f
    def state(s): return {n: (s.k[n].tolist() if s.k[n] is not None else None, [round(float(a), 5) for a in s.v[n]]) for n in s.v}
    def load(s, d):
        for n, (k, v) in d.items():
            if n in s.v and (s.k[n] is None) == (k is None) and (k is None or np.array_equal(s.k[n], k)): s.v[n] = np.array(v, float)
        s.make(); return s
def sm(t): t = np.clip(t, 0, 1); return t * t * t * (t * (6 * t - 15) + 10)
def bell(t): return np.exp(-t * t)
def soft(t, w): return .5 * (t + np.sqrt(t * t + w * w))      # max(t, 0) with a round corner
def slope(d, *g): return d / np.sqrt(1 + sum(x * x for x in g))
def _n(sg, a, S, u, v, e=2e-3): s0 = S(u, v); return slope(sg * (a - s0), (S(u + e, v) - s0) / e, (S(u, v + e) - s0) / e)
def basic(c, p, side=None, top=None):
    """side, top, front and rear of the lower body; side(z, y) and top(x, z) add a car's own shapes. Curves P half width at height ym, lean, belly (curvature), tuck (sill), Tc top on the centre line,
    crown, drop, crest at xc; Fc front on the centre line by height, f2 and f6 its sweep; Rc, r2, r6 the same for the rear"""
    x, y, z = p.T
    def S(z, y): u = y - c('ym', z); return c('P', z) - c('lean', z) * u - c('belly', z) * u * u - c('tuck', z) * soft(-u - .12, .1) ** 2 + (side(z, y) if side else 0)
    def T(x, z): return c('Tc', z) - c('crown', z) * x * x - c('drop', z) * x ** 6 + c('crest', z) * bell((x - c('xc', z)) / .20) + (top(x, z) if top else 0)
    def F(x, y): return c('Fc', y) - c('f2', y) * x * x - c('f6', y) * x ** 6
    def R(x, y): return c('Rc', y) + c('r2', y) * x * x + c('r6', y) * x ** 6
    return _n(1, x, S, z, y), _n(1, y, T, x, z), _n(1, z, F, x, y), _n(-1, z, R, x, y)
def cabin(c, p, back=False, under=0.):
    """side windows and roof (with windscreen); back = True adds a steep rear window z = B(x, y) from curves Bc, b2"""
    x, y, z = p.T
    def S(z, y): u = y - .9; return c('G', z) - c('tum', z) * u - .25 * u * u - (under * soft(-u - .02, .04) ** 2 if under else 0)
    def T(x, z): return c('roof', z) - c('rcr', z) * x * x - c('rdr', z) * x ** 4
    def B(x, y): return c('Bc', y) + c('b2', y) * x * x
    r = _n(1, x, S, z, y), _n(1, y, T, x, z); return r + (_n(-1, z, B, x, y),) if back else r
def flare(c, zf, zr, yh, r0):
    """wheel arch lips and a shoulder line, for `side`. Curves: flare (F, R amplitudes), cra (how much more the panel leans in above the line), cry (its height)"""
    def g(z, y): a = c('flF') * bell(soft(np.hypot(y - yh, z - zf) - r0, .01) / .055) + c('flR') * bell(soft(np.hypot(y - yh, z - zr) - r0, .01) / .055); return a - c('cra', z) * soft(y - c('cry', z), .012) - c('low', z) * bell((y - c('lowy', z)) / .075)
    return g
def hatch(c, p, wb, yh=.31, r0=.345, k=(.07, .09, .07), bottom=((-2.2, .20), (-1.3, .15), (1.4, .13), (2.1, .16)), blend=.05, spoiler=None, top=None, side=None, under=0.):
    """two-box car: lower body, cabin with steep tail, roof spoiler (tip distance beyond the rear window, thickness)"""
    fl = flare(c, wb / 2, -wb / 2, yh, r0); s, t, f, r = basic(c, p, (lambda z, y: fl(z, y) + side(z, y)) if side else fl, top); y, z = p[:, 1], p[:, 2]; low = smax(smax(s, t, k[0]), smax(f, r, .001), k[1]); a, b, h = cabin(c, p, True, under); cab = smax(smax(smax(a, b, k[2]), smax(h, r, .05), .03), np.interp(z, [1.25, 1.7], [.72, 1.15]) - y, .05); q = smin(low, cab, blend)
    if spoiler is not None: d, th = spoiler; w = smax(smax(smax(a + .02, b, .03), h - d, .02), -(b + th), .015); w = smax(w, -(z + 1.0 if d > 0 else z), .02) if False else w; q = smin(q, smax(w, z + 1.15, .02), .012)
    B = np.array(bottom); return smax(q, np.interp(z, B[:, 0], B[:, 1]) - y, .015)
def hips(c, zf, zr, y0=(.74, .70), y1=(.80, .70), reach=((.62, 1.05), (.40, 1.00))):
    """fenders that stand out over the wheels, for `hatch(side=...)`: amplitudes hF, hR; y0 and y1 = height of the shoulder at the inner end and over the wheel (front, rear)"""
    def one(a, t, y, yi, yo, r): k = 1 - sm((t - r[0]) / (r[1] - r[0])); top = yi + (yo - yi) * k; return a * k * (1 - sm((y - top) / .17)) * (.35 + .65 * sm((y - .16) / .30))
    return lambda z, y: one(c('hF'), soft(zf - z, .05), y, y0[0], y1[0], reach[0]) + one(c('hR'), soft(z - zr, .05), y, y0[1], y1[1], reach[1])
def press(p, lines, wf=1.1, wr=-1.1):
    """lines pressed into the sheet metal: how far the body moves outwards at p. A line is (where, knots, heights, out, hollow, sharp side, width, fade): where 'side' (knots along z), 'top' (knots along z, 'heights' are distances from the middle: bonnet and roof), 'front' or 'rear' (knots are degrees round the corner, 0 = middle of
    the car, about the point z = wf or wr); the metal stands out by `out` at the line and rolls over within two or three centimetres into the hollow on its sharp side (-1 below, 1 above), which runs out over `width`; fade: over how much of the knots' range it dies away at each end (0: not)"""
    from scipy.interpolate import PchipInterpolator as I
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; o = np.zeros(len(p))
    for where, k, h, a, b, side, w, fade in lines:
        k = np.asarray(k, float); y = x if where == 'top' else p[:, 1]; t = z if where in ('side', 'top') else np.degrees(np.arctan2(x, z - wf if where == 'front' else wr - z)); on = (x > .45) if where == 'side' else (p[:, 1] > .62) if where == 'top' else (z > wf if where == 'front' else z < wr); f0, f1 = fade if np.ndim(fade) else (fade, fade); m = on & (t > k[0]) & (t < k[-1]); m &= np.abs(y - .5 * (min(h) + max(h))) < .5 * (max(h) - min(h)) + 4 * w
        if not m.any(): continue
        u = t[m]; amp = (sm((u - k[0]) / f0) if f0 else 1.) * (sm((k[-1] - u) / f1) if f1 else 1.); d = (y[m] - I(k, h)(u)) * -side; S = 1 / (1 + np.exp(-np.clip(d / .0085, -40, 40)))
        o[m] += amp * (a * (1 - S) * np.exp(-(np.minimum(d, 0) / (1.1 * w)) ** 2) - b * S * (1 - sm((d - .4 * w) / (1.5 * w))))
    return o
