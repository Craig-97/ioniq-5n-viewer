"""One more tree into the pictures from eight sides (gl_treesun.jpg, gl_treesky.jpg).  tree_row.py SHOTS_PREFIX ROW   shots by web/src/looks/tree_shots.py; the other rows stay as they are"""
import sys, os, numpy as np, cv2, bpy
P, r = sys.argv[1], int(sys.argv[2]); A_ = os.path.dirname(os.path.abspath(__file__)) + '/../../assets/'; W, H = 256, 512
def rd(f): im = bpy.data.images.load(f); w, h = im.size; a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1]; bpy.data.images.remove(im); return a
def bleed(c, a):
    n = c * a[..., None]; res = np.where(a[..., None] > .02, n / np.maximum(a, 1e-6)[..., None], 0)
    for s in (1.5, 4, 12, 40): k = cv2.GaussianBlur(n, (0, 0), s); d = cv2.GaussianBlur(a, (0, 0), s); f = k / np.maximum(d, 1e-5)[..., None]; m = (res.sum(-1) == 0) & (d > 1e-3); res[m] = f[m]
    return res
un = lambda q: np.where(q[..., 3:] > .004, q[..., :3] / np.maximum(q[..., 3:], .004), 0); sun, sky = (cv2.imread(A_ + f'gl_tree{k}.jpg')[..., ::-1].copy() for k in ('sun', 'sky')); S = []; K = []; C = []
for i in range(8): s, k = rd(f'{P}_sun_{i}.exr'), rd(f'{P}_sky_{i}.exr'); a = np.clip((s[..., 3] + k[..., 3]) / 2, 0, 1); S.append(bleed(un(s), a)); K.append(bleed(un(k), a)); C.append(a)
S, K, C = (np.concatenate(q, 1) for q in (S, K, C)); S = S * np.array([float(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [1, 1, 1]); o_ = int(sys.argv[3]) if len(sys.argv) > 3 else r - 1; old = (sun[o_ * H:o_ * H + H] / 255.) ** 2 * 2; oa = sky[o_ * H:o_ * H + H, :, :1] / 255.; lum = [.2126, .7152, .0722]; g = ((old * oa).sum((0, 1)) / oa.sum() @ lum) / ((S * C[..., None]).sum((0, 1)) / C.sum() @ lum); print('gain', g, 'cover', C.mean())          # as bright as the tree in the row above, or in row argv[3]
sun[r * H:r * H + H] = np.sqrt(np.clip(S * g / 2, 0, 1)) * 255 + .5; q = sky[r * H:r * H + H]; q[..., 0] = C * 255 + .5; q[..., 1] = q[..., 2] = np.sqrt(np.clip(K @ lum * g * 1.15 / 1.2, 0, 1)) * 255 + .5
jp = [1, 88, cv2.IMWRITE_JPEG_OPTIMIZE, 1]; cv2.imwrite(A_ + 'gl_treesun.jpg', sun[..., ::-1], jp); cv2.imwrite(A_ + 'gl_treesky.jpg', sky[..., ::-1], jp + [cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); a = C[..., None]; cv2.imwrite('/tmp/claude-0/s/355479576542/scratchpad/shots/row.jpg', (np.clip(S * g * a + (1 - a) * [.5, .6, .8], 0, 1) ** .4545 * 255).astype(np.uint8)[..., ::-1])
