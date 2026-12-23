"""BMW M2 (F87), from "BMW M2" by Manuel Contento, CC BY 4.0; its livery is left out"""
from build import *
ID = 'bmwm2'; SRC = 'm2'
SPEC = dict(length=4.468, width=1.854, height=1.410, wheelbase=2.693, trackF=1.579, trackR=1.601, radiusF=.327, radiusR=.334, disc=(.185, .034, -.035)); TYRE = (.330, .250, .2435)
FIT, K = fitter(SPEC, .318, -.282, .497, -.496, .4125, -.159, .1565)
RED = lambda L, v=1.: ('b', (.34 * v, .008 * v, .008 * v), 0, .15, L); DARK = ('b', (.02, .02, .022), .3, .3, 0); LED = ('b', (.8, .8, .8), 0, .3, .2)
M = dict(MAT_LIVERY=PAINT, MAT_MECHS=BLK, MAT_GLASS=WIN, MAT_RIM1=DROP, Piano=DROP, MAT_FRONTLIGHT=DARK, MAT_BACKLIGHT=('b', (.05, .004, .004), .2, .2, 0))
I = {0: ('b', (.045, .004, .004), 0, .2, 0), 1: RED(.6), 69: RED(.4), 68: RED(.4), 11: ('b', (.45, .42, .42), .3, .2, .8), 8: ('b', (.35, .3, .3), .5, .25, 0), 12: DROP, 10: DROP, 13: DROP, 7: DROP, 5: DROP, 17: ('b', (.10, .006, .006), .7, .25, 0), 14: LED, 22: LED, 15: DARK, 18: ('b', (.35, .36, .37), .8, .25, 0), 20: SILVER, 21: SILVER, 26: SILVER, 28: SILVER, 29: SILVER, 23: ('b', (.05, .055, .07), 0, .05, 0), 24: ('b', (.05, .055, .07), 0, .05, 0), 36: LENS, 37: ('l', (.08, .06, .06), 0, .02, 0), 42: DROP, 45: GLOSS, 46: GLOSS, 58: MIRROR, 50: GLOSS, 57: GLOSS, 43: ('f', None, .3, .3, 0), 61: ('f', None, .3, .3, 0), 64: ('f', None, .2, .3, 0), 65: ('f', None, .2, .3, 0), 70: DROP, 72: DROP, 75: DROP}
def tweak(p):
    if p['i'] in (20, 21, 27, 30, 1, 69, 11, 9, 16): return [soften(p, .0045)]
    if p['i'] == 48: c = p['V'][p['F']].mean(1); return [take(p, ~((c[:, 1] > .72) & (np.abs(c[:, 0]) < .80) & (c[:, 2] < .95) & (c[:, 2] > -1.9)))]
def parts(): return simple(SRC, dict(fit=FIT, scale=K, refine=dict(MAT_MECHS=dict(tol=.25, small=.003, where=lambda c: np.abs(c[:, 0]) > 9), MAT_LIVERY=dict(tol=.16, small=.0025, k=3, where=lambda c: (np.hypot(c[:, 0], c[:, 1] - .75) < .06) & (c[:, 2] > 2.0) | (np.hypot(c[:, 0], c[:, 1] - .93) < .05) & (c[:, 2] < -2.0)))), M, I, tweak=tweak)
def split(): prepare(ID, parts(), SPEC, TYRE)
def rim():
    p = [q for q in load(SRC, dict(fit=lambda V, i: (V - [.1775, -.084, -.282]) * 4.489, refine=dict(MAT_RIM1=dict(tol=.25, small=.0035, k=1, rounds=8, where=lambda c: (np.abs(c[:, 0]) < .3) & (np.hypot(c[:, 1], c[:, 2]) < .25))))) if q['i'] == 76]; o = []
    for q in p:
        c = q['V'][q['F']].mean(1); r = np.hypot(c[:, 1], c[:, 2]); q['V'] = q['V'] * [1, .985, .985]; q = take(strip(q), (np.abs(c[:, 0]) < .3) & (r < .2465)); q['M'][:] = 0; q['R'][:] = .3; o.append(two_tone(q))
    return join([front_pieces(rim_only(join(o)), .03), barrel(.243, -.10, .100)])
def main():
    o, t, g, l = saved(ID); cab = join([cabin.make(hip=(.44, -.20), x=.36, wheel=(.80, .30), dash_=(.93, .42), half=.68, rear=(.50, -.95), helmet=(.05, .10, .45), stripe=(.8, .8, .8)), take(t, t['V'][t['F']].mean(1)[:, 2] < 1.2), tub(.74, .32, -1.55, .95, .92)])
    tp = pipes([(x, .286, -2.272, .043) for x in (-.425, -.327, .322, .420)]); k = wheels.caliper(.180, 0, -.015, w=.085, span=1.1, col=(.02, .05, .16), R=.3, n=260); fx = at_hubs(SPEC, k, k)
    finish(ID, o, join([g, l]), rim(), table(paint=13500, rest=7300), cab, [('SQ16 QIZ', True, seat(o, .825, True, 8), 8), ('SQ16 QIZ', False, seat(o, .50, False), 0)], spec=SPEC, tyre=TYRE, fixed=[join([fx, tp[0]]), join([strip(simplify(fx, 160)), tp[1]])], hub=rings(lambda n: roundel(.062, .032, n=n)))
def look(): look_(ID, SPEC)
def far(): distant(ID, SPEC)
