"""python -I raw.py file out.jpg scale x0 y0 z0 [drop,items] [views ...] : the untouched source in our ray tracer"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
n, out = sys.argv[1:3]; k, *o = [float(x) for x in sys.argv[3:7]]; dr = [int(x) for x in sys.argv[7].split(',') if x] if len(sys.argv) > 7 else []
P = load(n, dict(fit=lambda V, i: (V - o) * k, drop=dr)); g = [p for p in P if p['a'] == 'BLEND']; b = [p for p in P if p['a'] != 'BLEND']
for p in g: p['A'][:] = p['al']
vs = [eval(v) if v[0] == '(' else v for v in sys.argv[8:]]; sheet(out, b, g, views=vs or ['fq', 'rq', 'front', 'rear'], size=(1000, 620), ss=1.5)
