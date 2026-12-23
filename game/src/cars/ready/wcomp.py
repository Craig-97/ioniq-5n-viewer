import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
import importlib
m = importlib.import_module(sys.argv[1]); r = m.rim(); c = components(r['V'], r['F']); n = np.bincount(c); 
for k in np.argsort(-n)[:16]: q = take(r, c == k); h = np.hypot(q['V'][:, 1], q['V'][:, 2]); print(k, n[k], 'x', q['V'][:, 0].min().round(3), q['V'][:, 0].max().round(3), 'r', h.min().round(3), h.max().round(3), 'C', q['C'].mean(0).round(2))
print(len(n), 'pieces')
