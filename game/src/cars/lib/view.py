"""python -m lib.view out.png file.glb [views...] : sheet of views. LOD=1 for the far version, PAINT=r,g,b linear."""
import sys, os, json, numpy as np, cv2; from . import glb, rt
def spec(i):
    for c in json.load(open(os.path.join(os.path.dirname(__file__), '../../../assets/cars/cars.json'))): 
        if c['id'] == i: return c
if __name__ == '__main__':
    out, f, *vs = sys.argv[1:]; n = glb.load(f); sp = json.loads(os.environ['SPEC']) if 'SPEC' in os.environ else spec(os.path.basename(f)[:-4]); b, g = rt.assemble(n, sp, int(os.environ.get('LOD', 0)), float(os.environ.get('STEER', 0)))
    sc = rt.Scene(b, [float(x) for x in os.environ.get('PAINT', '.30,.31,.33').split(',')], g, brake=float(os.environ.get('BRAKE', 0)), paintM=float(os.environ.get('PM', 0))); W, H = [int(x) for x in os.environ.get('SIZE', '800,500').split(',')]; ims = []
    for v in vs or ['fq', 'rq', 'side', 'follow']: e, a, fo = rt.VIEWS[v]; ims.append(rt.render(sc, rt.camera(e, a, fo, W, H), 2))
    k = int(os.environ.get('COLS', 2)) if len(ims) > 1 else 1; ims += [np.zeros_like(ims[0])] * (-len(ims) % k); cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + k]) for i in range(0, len(ims), k)]))
