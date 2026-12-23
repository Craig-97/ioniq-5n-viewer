"""python -m lib.look photo.jpg out.png x0 y0 x1 y1 [scale] : crop with a labelled pixel grid"""
import sys, cv2, numpy as np
def crop(f, box, s=1., step=None, draw=None):
    a = cv2.imread(f) if isinstance(f, str) else f; h, w = a.shape[:2]; x0, y0, x1, y1 = [int(v) for v in box]; x1, y1 = min(x1, w), min(y1, h); b = cv2.resize(a[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    if step is None: step = [q for q in (10, 20, 50, 100, 200) if q * s >= 55][0]
    o = b.copy()
    for x in range((x0 // step + 1) * step, x1, step): X = int((x - x0) * s); cv2.line(o, (X, 0), (X, b.shape[0]), (255, 255, 0), 1); cv2.putText(o, str(x), (X + 2, 11), 0, .4, (0, 0, 255), 1, cv2.LINE_AA)
    for y in range((y0 // step + 1) * step, y1, step): Y = int((y - y0) * s); cv2.line(o, (0, Y), (b.shape[1], Y), (255, 255, 0), 1); cv2.putText(o, str(y), (2, Y - 2), 0, .4, (0, 0, 255), 1, cv2.LINE_AA)
    return cv2.addWeighted(b, .55, o, .45, 0)
if __name__ == '__main__': f, o, *b = sys.argv[1:]; cv2.imwrite(o, crop(f, [float(x) for x in b[:4]], float(b[4]) if len(b) > 4 else 1.))
