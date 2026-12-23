"""python -I size.py id ... : triangles, corners and kB of each node"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/..']
from lib import glb
for i in sys.argv[1:]:
    n = glb.load(os.path.dirname(os.path.abspath(__file__)) + '/../../../assets/cars/' + i + '.glb')
    print(i, {k: (len(p['F']), len(p['V']), (len(p['V']) * 20 + len(p['F']) * 6) // 1000) for k, p in n.items()})
    p = n['body0']; f = p['F'][:, 0]
    for nm, m in (('paint', p['P'][f] > .5), ('rest', p['P'][f] <= .5)): print('  ', nm, m.sum(), len(set(p['F'][m].ravel())))
