"""IONIQ 5 N for traffic: thins assets/car.glb (the player's car, made from photographs, see web/src/car/REPORT.md), adds tyres, a cabin and a driver. python ioniq5n.py"""
import numpy as np, trimesh, sys, os
from lib import glb, cabin, wheels
from lib.mesh import *
from lib.glb import smooth, mirror
from lib.build import plate, place
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/../../assets/car.glb'; OUT = HERE + '/../../assets/cars/ioniq5n.glb'
ZM = (1.633 - 1.367) / 2; GR = -.265; RAD = .344
# material -> colour, paint, metal, rough, lamp
B = dict(x_paint=((.113, .138, .159), 1, .8, .5, 0), x_gloss=((.0045, .0046, .005), 0, 0, .05, 0), x_black=((.0105, .0107, .0113), 0, 0, .6, 0), x_satin=((.4, .405, .42), 0, .95, .4, 0), x_accent=((.72, .062, .014), 0, 0, .3, 0), x_red=((.46, .008, .008), 0, 0, .3, 0),
  x_silver=((.52, .535, .56), 0, .92, .3, 0), x_ink=((.115, .118, .125), 0, .95, .2, 0), x_rubber=((.0095, .0097, .01), 0, 0, .78, 0), x_frit=((.0045, .0046, .0049), 0, 0, .3, 0), x_white=((.78, .79, .8), 0, 0, .38, 0), x_plate_f=((.78, .79, .8), 0, 0, .38, 0), x_plate_r=((.72, .5, .03), 0, 0, .38, 0),
  x_mirror=((.72, .75, .78), 0, 1, .03, 0), x_disc=((.3, .3, .31), 0, .95, .32, 0), x_void=((.004, .004, .0045), 0, 0, .7, 0), x_drl=((.6, .6, .6), 0, 0, .4, .2), x_tail=((.3, .01, .006), 0, 0, .35, .4), x_tail_off=((.16, .006, .006), 0, 0, .1, .6), x_pixel=((.36, .37, .385), 0, .85, .3, 0),
  x_lampgrid=((.3, .33, .38), 0, .9, .26, 0), x_projector=((.03, .035, .045), 0, 0, .06, .2), x_ind=((.62, .6, .55), 0, 0, .25, .8), x_cut=((.6, .605, .62), 0, .95, .28, 0), x_rim=((.04, .042, .046), 0, .35, .4, 0))
GL = dict(x_glass_f=.12, x_glass_s=.16, x_glass_r=.80, x_glass_d=.80)
def main():
    body, glass, wheel, plates = [], [], [], []
    for nd, m, a, F, M in glb.read(SRC):
        if nd in ('shade',) or m == 'x_lens' or nd in ('wheel_fr_mesh', 'wheel_rl_mesh', 'wheel_rr_mesh'): continue
        V = a['POSITION'] @ M[:3, :3].T + M[:3, 3]; c = a['COLOR_0'][:, :2]
        if m in GL: glass.append(part(V - [0, GR, ZM], F, a['NORMAL'], C=(.004, .008, .006), A=GL[m], R=.02)); continue
        
        if m.startswith('x_plate'): back = m.endswith('r'); W = V - [0, GR, ZM]; n = np.cross(W[F[:, 1]] - W[F[:, 0]], W[F[:, 2]] - W[F[:, 0]]); n = n[np.argmax(np.linalg.norm(n, axis=1) * (np.sign(n[:, 2]) == (-1 if back else 1)))]; n /= np.linalg.norm(n); plates.append(place(plate('N24 TRK', back), (W.min(0) + W.max(0)) / 2 * [0, 1, 1] + n * .006, n))
        col, p, me, r, l = B[m]; q = part(V - ([.82, .079, 1.633] if nd == 'wheel_fl_mesh' else [0, GR, ZM]), F, a['NORMAL'], C=np.outer(c[:, 1], col) if m != 'x_paint' else col, P=p, M=me, R=r, L=l); q['A'] = c[:, 0]; q['m'] = m; (wheel if nd == 'wheel_fl_mesh' else body).append(q)
    # what cannot be seen from outside goes first
    b = join(body); g = join(glass); s = seen(b['V'], b['F'], 160, .005, share=.02) | (b['L'] > 0)[b['F'][:, 0]]; g0 = b['P'][b['F'][:, 0]] > .5; s &= ~g0 | seen(b['V'], b['F'], 160, .005, share=.12); print('seen', s.sum(), 'of', len(s)); b = take(b, s)
    cab = cabin.make(hip=(.62, -.17), x=.38, wheel=(.985, .37), dash_=(1.02, .47), half=.70, rear=(.62, -1.06), trim=None, helmet=(.85, .85, .85))
    occ = trimesh.Trimesh(*(lambda j: (j['V'], j['F']))(join([b, g, cab])), process=False); bake(cab, occ, 64)
    # a dark tub under the glass, so that nothing shows through to the road
    out = {}; tyre0, tyre1 = wheels.tyre(.361, .275, .2675, 96, 1), wheels.tyre(.361, .275, .2675, 40, 0)
    wb = join([w for w in wheel]); wb = take(wb, seen(wb['V'], wb['F'], 90, .003, -1.) & (wb['V'][wb['F']].mean(1)[:, 0] > -.12))
    disc = wheels.disc(.200, .03, -.02); lampy = lambda q: (q['L'] > 0) | (q['P'] > .5)
    def thin(b, n, wn, far):
        o = []
        if far: b = take(b, seen(b['V'], b['F'], 90, .008, share=.12) | ((b['L'] > 0) | (b['P'] > .5))[b['F'][:, 0]])
        for i, g in enumerate((lambda q: q['P'] > .5, lambda q: q['L'] > 0, lambda q: q['C'].max(1) > .4 + 9 * (q['M'] > .5), lambda q: q['M'] > .5, lambda q: q['M'] < 9)):
            x, b = groups(b, g(b)); x = weld(x, (.001, .0025 if far else .0015, .001, .0002, .0002)[i], (.85, .5, .5, .3, .3)[i])
            if far: x = drop_small(x, (.12, .02, .10, .10, .12)[i])
            y = simplify(x, n[i], wn=wn[i], wc=.02 if i == 0 else .006, err=(.03, .02, .006, .004, .004)[i] * (2 if far else 1), wa=.002); y = sloppy(x, n[i]) if far and i > 2 and len(y['F']) > 1.3 * n[i] else y; print(len(y['F']), 'error', round(y['err'], 4) if 'err' in y else 'rough'); o.append(y)
            if far and i > 1: y['R'] = np.maximum(y['R'], .45)
            if far and i > 2: y['N'] = smooth(y['V'], y['F'])
        return join(o)
    def tail_quads(b):
        t = take(b, np.abs(b['L'] - .4)[b['F'][:, 0]] < .01); v = t['V'][t['F']].mean(1); v = v[(v[:, 0] > .1) & (v[:, 1] < 1.1)]; v = v[np.argsort(v[:, 0])]; cut = np.where(np.diff(v[:, 0]) > .02)[0] + 1; o = []
        for g in np.split(v, cut):
            if np.ptp(g[:, 0]) < .05: continue
            (x0, y0, _), (x1, y1, _) = np.percentile(g, 2, 0), np.percentile(g, 98, 0); z0, z1 = [g[np.abs(g[:, 0] - x) < .03][:, 2].min() - .006 for x in (x0, x1)]; o.append(part([[x0, y0, z0], [x1, y0, z1], [x1, y1, z1], [x0, y1, z0]], [[0, 2, 1], [0, 3, 2]], C=(.3, .01, .006), R=.35, L=.4))
        return join(o + [mirror(x) for x in o])
    for k, (nb, wn, nc, nw, ng, ty) in enumerate((((13500, 3200, 3000, 7000, 17000), (.04, .002, .003, .002, .003), 4300, 5200, 700, tyre0), ((5600, 420, 500, 900, 3200), (.02, .001, .001, .001, .002), 900, 520, 220, tyre1))):
        q = compare(b, backs(compare(b, thin(b, nb, wn, k)), off=.012, n_max=(700, 200)[k])); c = simplify(cab, nc, wn=.01, wc=.02); w = simplify(weld(wb, (.0002, .001)[k], (.85, .3)[k]), nw, wn=.002, wc=.004, err=.03); w = sloppy(wb, nw) if len(w['F']) > nw * 1.5 else w; print('wheel', len(w['F']))
        out[f'body{k}'] = join([q, c] + ([tail_quads(b)] if k else plates)); out[f'glass{k}'] = simplify(g, ng, wn=.02, wc=.02, wa=.05); out[f'wheel{k}_l'] = join([w, ty, disc] if k == 0 else [w, ty])
    print(glb.write(OUT, out), os.path.getsize(OUT) // 1024, 'kB')
if __name__ == '__main__': main()
