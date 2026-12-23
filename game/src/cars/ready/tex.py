import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2; from src import *
s = Src(sys.argv[1]); o = []
for t in range(len(s.j.get('textures', []))):
    im = s.image(t); use = [m.get('name') + ':' + k for m in s.j['materials'] for k, x in {**m, **m.get('pbrMetallicRoughness', {})}.items() if isinstance(x, dict) and x.get('index') == t]
    a = im[..., 2::-1] * im[..., 3:] + (1 - im[..., 3:]) * np.array([1, 0, 1.]); a = cv2.resize(a.astype(np.float32), (400, 400), interpolation=cv2.INTER_AREA); a = np.ascontiguousarray((a.clip(0, 1) * 255).astype(np.uint8)); cv2.putText(a, f'{t} {im.shape[0]} ' + ' '.join(use)[:45], (4, 14), 0, .42, (0, 255, 0), 1); o.append(a)
o += [o[0] * 0] * (-len(o) % 5); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(o[i:i + 5]) for i in range(0, len(o), 5)]))
