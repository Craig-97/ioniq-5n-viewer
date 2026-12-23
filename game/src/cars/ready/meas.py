import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src import *
W = {'bmw-m3': (11, 21), 'honda-civic': (7, 11), 'renault-megane': (15, 17), 'ford-fiesta': (14, 19)}; PNT = {'bmw-m3': [0], 'honda-civic': [2], 'renault-megane': [0], 'ford-fiesta': [12]}
for n, (f, r) in W.items():
    s = Src(sys.argv[1] + '/' + n + '.glb'); k = 100 if n[0] in 'rf' else 1; q = [i['V'] * k for i in s.items]; V = np.vstack(q); lo, hi = V.min(0), V.max(0); P = np.vstack([q[i] for i in PNT[n]]); b = [P[np.abs(P[:, 1] - h) < .06] for h in (.45, .6, .75)]
    print(n, 'L', (hi - lo)[2].round(3), 'H', hi[1].round(3), 'width at .45/.6/.75', [np.ptp(x[:, 0]).round(3) for x in b], 'paint z', P[:, 2].min().round(3), P[:, 2].max().round(3), 'top', P[:, 1].max().round(3), 'cx', ((P[:, 0].min() + P[:, 0].max()) / 2).round(4))
    for i in (f, r): l, h = q[i].min(0), q[i].max(0); print('  tyre', l.round(3), h.round(3), 'centre', ((l + h) / 2).round(4), 'r', ((h - l) / 2)[1:].round(4), 'w', (h - l)[0].round(3))
