"""python -I wheel.py car n wn wc ... : the wheel alone, near level, for settings"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import *
import importlib
m = importlib.import_module(sys.argv[1]); r = m.rim(); print(len(r['F']), r['V'].min(0).round(3), r['V'].max(0).round(3)); B = [r]
for q in sys.argv[2:]:
    n, wn, wc, wd, co = eval(q); w = simplify(weld(r, wd, co), n, wn=wn, wc=wc, err=.03); print(q, len(w['F']), round(w['err'] * 1e3, 2)); B.append(strip(w))
ty = wheels.tyre(*m.TYRE, 72, 1); d = wheels.disc(*m.SPEC['disc'], n=44); ims = []
for b in B: sheet(TMP + '_w.png', [glb.moved(join([strip(b), d, ty]), (0, .34, 0))], [], (.3, .02, .02), [((.95, .45, .35), (.05, .34, 0), 38)], size=(640, 640), cols=1); ims.append(cv2.imread(TMP + '_w.png'))
cv2.imwrite(TMP + 'w.jpg', np.hstack(ims))
