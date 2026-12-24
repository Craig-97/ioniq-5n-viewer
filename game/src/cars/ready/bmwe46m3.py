"""BMW M3 (E46), from "BMW M3 E46" by Marcio Meireles, CC BY 4.0"""
from build import *
ID = 'bmwe46m3'; SRC = 'e46m3'
SPEC = dict(length=4.492, width=1.780, height=1.372, wheelbase=2.731, trackF=1.508, trackR=1.525, radiusF=.330, radiusR=.331, disc=(.164, .028, -.03)); TYRE = (.330, .238, .2415)
FIT, K = fitter(SPEC, 1.63, -1.391, 2.494, -2.5, 1.976, -.768, .754)
RED = lambda L, v=1.: ('b', (.34 * v, .010 * v, .008 * v), 0, .10, L); CLEAR = lambda L: ('b', (.20, .20, .205), .4, .2, L)
cabin_items = [*range(34, 47), 54, 55, *range(93, 95), *range(96, 99), 100, 101, 102, 108, 109, 117, 118]; wheel_items = [*range(47, 63), *range(103, 121)]
I = {i: DROP for i in cabin_items + wheel_items}
I |= {i: PAINT for i in (4, 8, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 24, 29, 31, 32, 33)}
I |= {63: WIN, 65: WIN, 67: WIN, 73: WIN, 6: LENS, 74: LENS, 75: CLEAR(.8), 22: ('b', (.42, .16, .02), 0, .12, .8), 23: DROP, 25: ('b', (.55, .55, .56), .8, .28, 0), 92: DROP, 9: DROP, 26: ('f', (.006, .006, .0065), 0, .25, 0), 27: ('f', (.006, .006, .0065), 0, .25, 0), 122: SILVER, 124: SILVER, 125: SILVER, 126: SILVER, 7: SILVER, 5: SILVER, 77: SILVER, 78: ('b', (.03, .03, .032), .5, .3, 0), 82: SILVER, 86: SILVER, 85: SILVER, 76: ('b', (.03, .03, .032), .6, .25, 0), 79: ('b', (.03, .03, .032), .6, .25, 0), 80: ('b', (.8, .8, .8), 0, .3, .2), 81: ('b', (.8, .8, .8), 0, .3, .2), 89: CLEAR(0), 83: ('b', (.25, .27, .30), .3, .05, .2), 87: ('b', (.25, .27, .30), .3, .05, .2), 84: DROP, 88: DROP, 90: DROP,
  129: RED(.6), 131: RED(0), 130: CLEAR(.8), 135: DROP, 132: CLEAR(1.), 133: DROP, 127: DROP, 128: DROP, 134: DROP, 0: DROP, 1: BLK, 69: BLK, 70: BLK, 71: BLK}
def low_(p): f = p['V'][:, 1] < .7455; p['L'][f] = .4; return p
def tweak(p):
    if p['i'] == 129:
        a, r = slab(p, p['V'][:, 1], .745, .751); y = p['V'][:, 1].max(); return [tint(a, (.10, .006, .006)), low_(r)]
    if p['i'] == 130: return [soften(p, .003)]
def parts(): return simple(SRC, dict(fit=FIT, scale=K), I=I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE)
def rim():
    p = [q for q in load(SRC, dict(fit=lambda V, i: (V - [.8125, -.41, -1.391]) * [.9, .9, .9])) if q['i'] == 107][0]; p = strip(p); r = np.hypot(p['V'][:, 1], p['V'][:, 2]).max(); print('rim r', r); p['V'] = p['V'] * [1, .2425 / r, .2425 / r]; tint(p, (.50, .505, .51), .42, .75)
    return join([front_pieces(rim_only(p), -.2), barrel(.240, -.10, .085, C=(.3, .3, .3))])
def main():
    o, t, g, l = saved(ID); cab = join([std(hip=(.42, -.24), x=.35, wheel=(.80, .27), dash_=(.90, .38), half=.66, rear=(.48, -.98), helmet=(.50, .02, .02), stripe=(.8, .8, .8)), take(t, t['V'][t['F']].mean(1)[:, 2] < 1.1), tub(.70, .30, -1.55, .92, .88)])
    tp = pipes([(x, .235, -2.20, .036) for x in (-.425, -.335, .335, .425)]); k = wheels.caliper(.165, 0, -.01, w=.08, span=1., col=(.16, .16, .165), R=.4, n=240); fx = at_hubs(SPEC, k, k)
    finish(ID, o, join([g, l]), rim(), table(), cab, [('SQ03 QIZ', True, seat(o, .735, True, 0), 0), ('SQ03 QIZ', False, seat(o, .47, False), 0)], spec=SPEC, tyre=TYRE, fixed=[join([fx, tp[0]]), join([strip(simplify(fx, 160)), tp[1]])], hub=rings(lambda n: roundel(.045, .031, n=n)))
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
