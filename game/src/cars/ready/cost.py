"""python -I cost.py id : which items of the source cost most triangles after thinning"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
o, t, g, l = saved(sys.argv[1]); o = far_only(o, .08, .005); f0 = o['F'][:, 0]; r = take(o, ~(o['P'][f0] > .5) & ~((o['L'][f0] > .05) | (o['A'][f0] < -.5))); it = np.round(r['U'][r['F'][:, 0], 0] * 1000).astype(int); r['U'][:] = 0; x = []
for i in np.unique(it): q = take(r, it == i); y = simplify(weld(q, .0006, .55), 1, wn=.003, wc=.01, err=.016)['F']; x.append((len(y), i, len(q['F'])))
print('least', sum(a[0] for a in x)); print(*['item %d: %d of %d' % (i, a, b) for a, i, b in sorted(x)[::-1][:30]], sep='\n')
