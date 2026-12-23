"""python -I raw.py name out.jpg : the untouched source in our ray tracer"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
n, out = sys.argv[1:3]; k = 100 if n[0] in 'rf' else 1; zm = {'bmw-m3': .0547, 'honda-civic': .0018, 'renault-megane': -.341, 'ford-fiesta': -.115}[n]
P = load(n, dict(fit=lambda V, i: V * k - [0, 0, zm])); g = [p for p in P if p['a'] == 'BLEND']; b = [p for p in P if p['a'] != 'BLEND']
for p in g: p['A'][:] = p['al']
sheet(out, b, g, views=['fq', 'rq', 'front', 'rear'] + sys.argv[3:], size=(1000, 620))
