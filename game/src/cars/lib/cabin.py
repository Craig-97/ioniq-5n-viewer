"""Seats, dashboard, steering wheel and a helmeted driver, as simple solids. All sizes in metres, driver on the right (x < 0)."""
import numpy as np
from .mesh import *
def _solid(f, lo, hi, h, col, n, **k):
    V, N, F = mc(f, lo, hi, h); p = part(V, F, N, C=col if not callable(col) else (.1, .1, .1), **k)
    if callable(col): p['C'], p['R'] = col(V)
    return simplify(p, target=n, wn=.01, wc=.03)
def seat(x, hip, back=.42, col=(.012, .012, .013), trim=None, n=700, bucket=1., top=.83, R=.8):
    """hip = (y, z) of the seat cushion's rear edge on top; top = height of the headrest above it"""
    y, z = hip; t = np.tan(back * .9); B = lambda s: np.array([0, y + s, z - .04 - s * t])
    def f(p):
        p = p - [x, 0, 0]; cu = box(p, (0, y - .03, z + .22), (.24, .075, .27), .06, rotx(-.16)); bo = cap(p * [1, 1, 1], (-.17, y + .03, z + .0), (-.17, y + .03, z + .44), .075, .06); bo = np.minimum(bo, cap(p, (.17, y + .03, z), (.17, y + .03, z + .44), .075, .06))
        ba = box(p, B(.30), (.215, .30, .055), .05, rotx(-back)); wi = np.minimum(cap(p, B(.10) + [-.22, 0, .05], B(.48) + [-.20, 0, .06], .062, .05), cap(p, B(.10) + [.22, 0, .05], B(.48) + [.20, 0, .06], .062, .05)); hd = box(p, B(top - .10) + [0, 0, .015], (.135, .095, .05), .045, rotx(-back * .8)); ne = box(p, B(.62), (.14, .10, .035), .03, rotx(-back))
        return smin(smin(smin(cu, bo, .04), smin(ba, wi, .05), .03), smin(hd, ne, .06), .03)
    def c(V):
        C = np.tile(col, (len(V), 1)).astype(float); q = V - [x, 0, 0]
        if trim is not None: C[(np.abs(q[:, 0]) < .13) & (q[:, 1] < y + .52) & (q[:, 1] > y - .02)] = trim
        return C, np.full(len(V), R)
    return _solid(f, (x - .33, y - .15, z - .60), (x + .33, y + top + .08, z + .55), .016, c, n)
def driver(x, hip, back=.36, wheel=None, suit=(.02, .03, .07), helmet=(.80, .80, .80), stripe=(.55, .02, .015), n=2200, head=.0):
    """hip like the seat's; wheel = (y, z) of the steering wheel's middle"""
    y, z = hip; t = np.tan(back * .9); B = lambda s: np.array([0, y + s, z + .09 - s * t]); wy, wz = wheel; H = B(.74 + head) + [0, 0, .04]; sh = B(.50)
    def body(p):
        d = smin(ell(p, B(.12), (.17, .16, .125)), ell(p, B(.34), (.195, .22, .13)), .08); d = smin(d, cap(p, B(.60), H, .06), .05)
        for s in (-1, 1): S = sh + [s * .185, 0, .01]; G = np.array([s * .165, wy + .06, wz - .02]); E = (S + G) / 2 + [s * .07, -.10, -.02]; d = smin(d, cap(p, S, E, .062, .05), .05); d = smin(d, cap(p, E, G, .047, .036), .02); d = smin(d, sph(p, G, .05), .015); K = np.array([s * .15, y + .17, z + .52]); d = smin(d, cap(p, B(.05) + [s * .09, 0, .02], K, .09, .07), .05); d = smin(d, cap(p, K, (s * .12, y - .16, z + .85), .06, .045), .03)
        return d
    def helm(p):
        q = p - H; d = ell(p, H + [0, .015, -.005], (.128, .142, .152)); d = smin(d, ell(p, H + [0, -.07, .06], (.092, .062, .10)), .05); return smax(d, -(q[:, 1] + .125), .02)
    f = lambda p: np.minimum(body(p - [x, 0, 0]), helm(p - [x, 0, 0]))
    def c(V):
        p = V - [x, 0, 0]; q = p - H; h = helm(p) < .004; C = np.tile(suit, (len(V), 1)).astype(float); R = np.full(len(V), .85); g = np.linalg.norm(p * [1, 1, 1] - np.array([0, wy + .06, wz - .02]) - np.sign(p[:, :1]) * [.165, 0, 0], axis=1) < .062; C[g] = (.012, .012, .012); C[h] = helmet; R[h] = .22
        C[h & (np.abs(q[:, 0]) < .028) & (q[:, 1] > .03)] = stripe; C[h & (q[:, 1] < -.062)] = (.02, .02, .022); v = h & (q[:, 2] > .035) & (q[:, 1] > -.045) & (q[:, 1] < .052); C[v] = (.004, .004, .006); R[v] = .06; return C, R
    return _solid(lambda p: f(p), (x - .36, y - .25, z - .32), (x + .36, y + 1.12, z + .92), .014, c, n)
def steering(x, wy, wz, tilt=.42, r=.18, n=500):
    R = rotx(-tilt); c = np.array([x, wy, wz])
    def f(p):
        q = (p - c) @ R; a = np.hypot(q[:, 0], q[:, 1]); d = np.hypot(a - r, q[:, 2]) - .0165; d = smin(d, box(q, (0, -.01, .012), (.062, .05, .02), .018), .01)
        for a_, b_ in (((-.05, 0, .01), (-r, .01, 0)), ((.05, 0, .01), (r, .01, 0)), ((0, -.04, .01), (0, -r, 0))): d = smin(d, cap(q, a_, b_, .014, .011), .012)
        return smin(d, cap(q, (0, 0, .01), (0, 0, .28), .035), .01)
    return _solid(f, c - [.24, .24, .16], c + [.24, .24, .32], .011, (.012, .012, .013), n, R=.55)
def dash(half, y, z, depth=.45, n=700, col=(.011, .011, .012), hood=None, screen=None):
    """top edge height y, rear face at z (towards the driver), half = half width; hood = x of the instrument cowl"""
    def f(p):
        d = box(p, (0, y - .13, z + depth / 2), (half, .13, depth / 2), .055); d = smin(d, box(p, (0, y - .30, z + .10), (.14, .22, .16), .05), .06)
        if hood is not None: d = smin(d, box(p, (hood, y + .005, z + .06), (.19, .05, .09), .04), .05)
        return d
    def c(V):
        C = np.tile(col, (len(V), 1)).astype(float); R = np.full(len(V), .7)
        if screen: m = (np.abs(V[:, 0]) < screen) & (V[:, 1] > y - .13) & (V[:, 1] < y - .015) & (V[:, 2] < z + .03); C[m] = (.006, .010, .018); R[m] = .1
        return C, R
    return _solid(f, (-half - .03, y - .56, z - .10), (half + .03, y + .10, z + depth + .05), .02, c, n)
def make(hip=(.50, -.10), x=.37, wheel=None, dash_=(.93, .42), half=.68, rear=None, trim=None, seats=(.012, .012, .013), q=1., helmet=(.80, .80, .80), suit=(.02, .03, .07), top=.83, rearw=.55, back=.40, stripe=(.55, .02, .015), belts=None):
    """whole cabin. hip (y, z), wheel (y, z), rear = (y, z) of a rear bench"""
    w = wheel or (hip[0] + .36, hip[1] + .50); o = [seat(s * x, hip, back, seats, trim, int(620 * q), top=top) for s in (-1, 1)] + [driver(-x, hip, wheel=w, n=int(1900 * q), helmet=helmet, suit=suit, stripe=stripe), steering(-x, w[0], w[1], n=int(420 * q)), dash(half, dash_[0], dash_[1], hood=-x, n=int(420 * q), screen=.12)]
    if rear:
        y, z = rear; f = lambda p: smin(box(p, (0, y - .03, z + .22), (rearw, .08, .26), .06, rotx(-.12)), smin(box(p, (0, y + .27, z - .13), (rearw, .30, .06), .05, rotx(-.42)), np.minimum(box(np.abs(p) * [1, 1, 0] + p * [0, 0, 1], (rearw * .58, y + .62, z - .26), (.12, .075, .04), .035, rotx(-.35)), 9), .05), .05)
        o.append(_solid(f, (-rearw - .05, y - .15, z - .5), (rearw + .05, y + .75, z + .55), .02, seats, int(420 * q), R=.8))
    return join(o)
