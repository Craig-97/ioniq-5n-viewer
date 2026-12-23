"""python -I list.py file.glb : nodes, materials and sizes of a source model"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src import *
s = Src(sys.argv[1]); print(s.j['asset']); V = np.vstack([i['V'] for i in s.items]); print('box', V.min(0).round(3), V.max(0).round(3), len(s.items), sum(len(i['F']) for i in s.items))
for i, m in enumerate(s.j['materials']): p = m.get('pbrMetallicRoughness', {}); print(i, m.get('name'), [round(x, 3) for x in p.get('baseColorFactor', [1, 1, 1, 1])], 'tex', p.get('baseColorTexture', {}).get('index'), 'm', round(p.get('metallicFactor', 1), 2), 'r', round(p.get('roughnessFactor', 1), 2), m.get('alphaMode'), 'emi', m.get('emissiveFactor'), m.get('emissiveTexture', {}).get('index'), sum(len(q['F']) for q in s.items if q['mat'] == i))
for k, im in enumerate(s.j.get('images', [])): print('image', k, im.get('name'), s.image([t for t, x in enumerate(s.j['textures']) if x['source'] == k][0]).shape)
for k, q in enumerate(s.items): print(k, q['short'][:40], '|', q['mat'], len(q['F']), q['V'].min(0).round(3), q['V'].max(0).round(3))
