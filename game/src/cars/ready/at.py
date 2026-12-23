"""python -I at.py car item ... : pieces of source items at the real car's size"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
import importlib
m = importlib.import_module(sys.argv[1]); want = [int(a) for a in sys.argv[2:]]; s = Src(OBD + m.SRC + '.glb')
for p in load(m.SRC, dict(fit=m.FIT, scale=m.K, tex=False, drop=[i for i in range(len(s.items)) if i not in want])): print('item', p['i'], p['m'], len(p['F']), p['V'].min(0).round(3), p['V'].max(0).round(3)); p = strip(p); c = components(p['V'], p['F']); n = np.bincount(c); [print('    ', n[k], take(p, c == k)['V'].min(0).round(3), take(p, c == k)['V'].max(0).round(3)) for k in np.argsort(-n)[:14]]
