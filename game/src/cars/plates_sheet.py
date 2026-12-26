"""assets/plates.webp: 64 number plates for the parked cars, 4 across and 16 down, each 512 x 128 dots, letters and all, on white; the shader turns the rear ones yellow.
Groups by age, so that no car wears a plate from before or long after its time: 0-15 a letter in front, 16-27 2002-2008, 28-39 2009-2014, 40-55 2015-2020, 56-63 2021-2025 with the blue UK end."""
import numpy as np, cv2
from lib.plate import plate
R = np.random.default_rng(73); L = 'ABCDEFGHJKLMNOPRSTUVWXY'; TWO = ['SA', 'SB', 'SC', 'SD', 'SF', 'SG', 'SH', 'SJ', 'SK', 'SL', 'SM', 'SN', 'SP', 'SR', 'ST', 'SV', 'SW', 'SY', 'ND', 'MA']
pick = lambda s, n: ''.join(R.choice(list(s), n)); three = lambda: pick('BCDFGHJKLMNPRSTVWXY', 3)      # no vowels: no words
def new(years): y = int(R.choice(years)); return f'{R.choice(TWO)}{y + (50 if R.random() < .5 else 0):02d} {three()}'
T = [f"{pick('EFGHJKLMNPRST', 1)}{R.integers(20, 999)} {three()}" for _ in range(16)] + [new(range(2, 9)) for _ in range(12)] + [new(range(9, 15)) for _ in range(12)] + [new(range(15, 21)) for _ in range(16)] + [new(range(21, 26)) for _ in range(8)]
def draw(t, W=512, H=128, k=4):
    p = plate(t, False, turn=False, band=None); im = np.full((H * k, W * k, 3), .80, np.float32); q = np.c_[(p['V'][:, 0] / .520 + .5) * W * k, (.5 - p['V'][:, 1] / .111) * H * k]; flat = np.abs(p['V'][p['F']][:, :, 2]).max(1) < 1e-6
    for f in p['F'][flat]: cv2.fillConvexPoly(im, np.round(q[f] * 16).astype(np.int32), tuple(float(c) for c in p['C'][f[0]]), cv2.LINE_8, 4)
    im = im.reshape(H, k, W, k, 3).mean((1, 3)); return np.where(im < .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055)
if __name__ == '__main__':
    P = [draw(t) for t in T]; s = np.vstack([np.hstack(P[i:i + 4]) for i in range(0, 64, 4)]); cv2.imwrite('../../assets/plates.webp', np.clip(s[..., ::-1] * 255 + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92]); print(s.shape, T[::8])
