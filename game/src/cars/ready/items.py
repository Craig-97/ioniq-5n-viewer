"""python -I items.py file out.jpg scale x0 y0 z0 'a,b;c,d' [views]: groups of items, each in a colour of its own, one row per view"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
n, out = sys.argv[1:3]; k, *o = [float(x) for x in sys.argv[3:7]]; G = [[int(x) for x in g.split(',')] for g in sys.argv[7].split(';')]; import colorsys
P = load(n, dict(fit=lambda V, i: (V - o) * k, tex=False)); vs = [eval(v) if v[0] == '(' else v for v in sys.argv[8:]] or ['fq', 'rq']; b = []
for j, g in enumerate(G):
    for p in P:
        if p['i'] in g: p['C'][:] = np.array(colorsys.hsv_to_rgb((j * .381) % 1, .85, .7)) if len(G) > 1 else .4; p['M'][:] = 0; p['R'][:] = .5; b.append(p)
sheet(out, b, [], views=vs, size=(900, 560), ss=1.4)
