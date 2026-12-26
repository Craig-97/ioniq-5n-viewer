"""The rally school's stickers, drawn after pictures of the cars on knockhill.com: assets/rally_s.png (stickers) and assets/rally_m.png (where the two stripe colours go: red channel the wide one, green the thin one)."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '../../assets/'); S = 2
FD = '/usr/share/fonts/truetype/'; fnt = sys.modules[__name__].__dict__
def font(k, s): return ImageFont.truetype({'x': FONT_X, 'b': FD + 'liberation/LiberationSans-Bold.ttf', 'bi': FD + 'liberation/LiberationSans-BoldItalic.ttf', 'r': FD + 'liberation/LiberationSans-Regular.ttf', 'sc': FD + 'crosextra/Caladea-Italic.ttf'}[k], int(s))
import glob
FONT_X = next(iter(sorted(glob.glob('/usr/share/fonts/**/Montserrat-Black.*', recursive=True)) + sorted(glob.glob('/usr/share/fonts/**/*Black.[ot]tf', recursive=True)) + [FD + 'liberation/LiberationSans-Bold.ttf']))
RED = (205, 24, 34); YEL = (255, 218, 20); BLK = (14, 14, 15); WHT = (246, 246, 244); ORA = (255, 96, 28)
I = Image.new('RGBA', (2048 * S, 1024 * S), (0, 0, 0, 0))
def text(t, k, box, col, shear=0., stroke=0, sc=BLK):
    """text stretched into a box, leaning"""
    x0, y0, x1, y1 = [int(v * S) for v in box]; f = font(k, 300); sw = int(stroke * 300); b = f.getbbox(t, stroke_width=sw); w, h = b[2] - b[0], b[3] - b[1]; g = Image.new('RGBA', (w + 8, h + 8), (*(sc if stroke else col), 0)); ImageDraw.Draw(g).text((4 - b[0], 4 - b[1]), t, font=f, fill=(*col, 255), stroke_width=sw, stroke_fill=(*sc, 255)); p = int(abs(shear) * h)
    g = g.transform((w + 8 + p, h + 8), Image.AFFINE, (1, shear, -p if shear > 0 else 0, 0, 1, 0), Image.BICUBIC); g = g.resize((x1 - x0, y1 - y0), Image.LANCZOS); I.alpha_composite(g, (x0, y0))
def rect(b, c, r=0, o=None, w=0): ImageDraw.Draw(I).rounded_rectangle([v * S for v in b], r * S, fill=(*c, 255), outline=(*o, 255) if o else None, width=int(w * S))
def flag(x, y, w, h, nx=7, ny=4, wave=.10):
    d = ImageDraw.Draw(I); f = lambda u, v: ((x + u * w) * S, (y + v * h + np.sin(u * 5.2) * h * wave) * S)
    q = [f(u, 0) for u in np.linspace(0, 1, 20)] + [f(u, 1) for u in np.linspace(1, 0, 20)]; d.polygon(q, fill=(*WHT, 255)); d.line(q + q[:1], fill=(*BLK, 255), width=4 * S)
    for i in range(nx):
        for j in range(ny):
            if (i + j) % 2 == 0: d.polygon([f(i / nx, j / ny), f((i + 1) / nx, j / ny), f((i + 1) / nx, (j + 1) / ny), f(i / nx, (j + 1) / ny)], fill=(*BLK, 255))
def logo(x, y):
    """420 x 417: flag behind, red plate with KNOCKHILL, black one with Racing Circuit"""
    flag(x + 115, y + 6, 240, 400); rect((x + 6, y + 112, x + 414, y + 330), WHT, 34, BLK, 5); rect((x + 16, y + 122, x + 404, y + 250), RED, 26, BLK, 4); rect((x + 30, y + 246, x + 390, y + 320), BLK, 18)
    text('KNOCKHILL', 'x', (x + 26, y + 140, x + 394, y + 236), YEL, .16, .05); text('Racing Circuit', 'bi', (x + 48, y + 256, x + 372, y + 314), WHT)
def rally(x, y):
    """560 x 340: red box, yellow rim, yellow corner"""
    rect((x, y, x + 560, y + 330), BLK); rect((x + 5, y + 5, x + 555, y + 325), YEL); rect((x + 18, y + 18, x + 542, y + 312), RED); rect((x + 420, y + 5, x + 555, y + 118), YEL)
    text('RALLY', 'b', (x + 36, y + 36, x + 408, y + 164), WHT, .12, .03); text('EXPERIENCE', 'b', (x + 36, y + 176, x + 528, y + 296), WHT, .12, .03)
rally(435, 40); logo(2, 0); rally(1034, 40); logo(1600, 0)                                   # cells: logo at the left (0,0,1000,417), logo at the right (1030,0,1000,417)
rect((0, 424, 1300, 554), WHT); rect((250, 434, 900, 544), RED, 30, BLK, 3); text('KNOCKHILL.com', 'x', (285, 452, 870, 528), YEL, .16, .05); d_ = ImageDraw.Draw(I)
for i in range(8):
    for j in range(3): d_.rectangle([v * S for v in (930 + i * 30, 442 + j * 32, 959 + i * 30, 473 + j * 32)], fill=(*(BLK if (i + j) % 2 else WHT), 255))
rect((0, 566, 700, 706), WHT, 10, (70, 70, 70), 3); text('Zetec', 'sc', (40, 590, 310, 684), BLK, .1); text('RALLY', 'r', (335, 596, 664, 676), BLK)
for i in range(1, 8): text(str(i), 'b', (720 + (i - 1) * 140 + 16, 572, 720 + (i - 1) * 140 + 124, 742), ORA)
a = np.asarray(I.resize((2048, 1024), Image.LANCZOS)).astype(np.float32); al = a[..., 3:] / 255; c = a[..., :3] * al; w = al.copy()     # colour spread outwards, so that the edges do not turn dark when seen from afar
for r in (3, 9, 27): c = c + cv2.GaussianBlur(c, (0, 0), r) * .02; w = w + cv2.GaussianBlur(w, (0, 0), r)[..., None] * .02
c = np.where(al > .99, a[..., :3], c / np.maximum(w, 1e-5)); Image.fromarray(np.dstack([np.clip(c, 0, 255), a[..., 3]]).astype(np.uint8)).save(OUT + 'rally_s.webp', quality=88, method=6, exact=True)
# ---- stripes. Metres: side z ahead, y up; top z, x; front and rear x, y
from scipy.interpolate import splprep, splev
M = np.zeros((2, 1024 * 2, 1024 * 2), np.uint8); K = 512
def pol(ch, P, f): cv2.fillPoly(M[ch], [np.round(np.array([f(*p) for p in P]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); 
def cut(ch, P, f): cv2.fillPoly(M[ch], [np.round(np.array([f(*p) for p in P]) * 16).astype(np.int32)], 0, cv2.LINE_AA, 4)
def cur(P, n=40): P = np.array(P, float); t, _ = splprep(P.T, s=0, k=min(3, len(P) - 1)); return np.array(splev(np.linspace(0, 1, n), t)).T
def under(ch, top, low, f): pol(ch, np.r_[cur(top), cur(low)[::-1]], f)
def band(ch, top, w, f): P = cur(top); T = np.gradient(P, axis=0); N = np.stack([T[:, 1], -T[:, 0]], 1) / np.hypot(*T.T)[:, None]; N *= np.sign(-N[:, 1:]); u = np.linspace(0, 1, len(P))[:, None]; pol(ch, np.r_[P, (P + N * (w[0] * (1 - u) + w[1] * u))[::-1]], f)
sd = lambda z, y: ((z + 2) * K, (1.3 - y) * K)
T1 = [(2.0, .535), (1.70, .60), (1.30, .69), (.90, .80), (.45, .90), (-.30, 1.0)]; under(0, T1, [(2.0, .36), (1.62, .33), (1.25, .30), (.86, .22), (.70, .44), (.46, .68), (.18, .83), (-.30, .995)], sd); band(1, T1, (.055, .02), sd)
T2 = [(-.42, .93), (-.85, 1.0), (-1.25, 1.07), (-1.75, 1.15)]; under(0, [(-.42, .935), (-.85, 1.10), (-1.30, 1.27), (-1.75, 1.36)], T2, sd); band(1, T2, (.012, .05), sd)
T3 = [(-.02, .16), (-.28, .33), (-.55, .47), (-.95, .60)]; under(0, T3, [(-.02, .10), (-.35, .10), (-.65, .10), (-.95, .10)], sd); band(1, T3, (.02, .055), sd)
T4 = [(-1.52, .60), (-1.62, .66), (-1.75, .69), (-2.0, .70)]; under(0, T4, [(-1.52, .44), (-1.65, .46), (-1.8, .47), (-2.0, .47)], sd); band(1, T4, (.05, .055), sd)
O = 570; tp = lambda z, x: ((z + 2) * K, O + (x + .8) * K)
for s in (1, -1):
    pol(0, [(z, s * x) for z, x in ((1.72, .40), (.95, .60), (.95, .47), (1.62, .30))], tp); pol(1, [(z, s * x) for z, x in ((1.62, .30), (.95, .47), (.95, .40), (1.50, .27))], tp)          # bonnet
    pol(0, [(z, s * x) for z, x in ((.30, .47), (-1.75, .42), (-1.75, .32), (.30, .36))], tp); pol(1, [(z, s * x) for z, x in ((.30, .36), (-1.75, .32), (-1.75, .26), (.30, .30))], tp)   # roof
fr = lambda x, y: ((x + .9) * K, 1410 + (1.3 - y) * K); re = lambda x, y: ((x + .9) * K + 940, 1410 + (1.3 - y) * K)
for s in (1, -1):
    under(0, [(s * .50, .47), (s * .66, .52), (s * .90, .54)], [(s * .46, .30), (s * .66, .31), (s * .90, .36)], fr); band(1, [(s * .50, .47), (s * .66, .52), (s * .90, .54)], (.045, .05), fr)
    under(0, [(s * .50, .66), (s * .70, .685), (s * .90, .70)], [(s * .56, .48), (s * .70, .47), (s * .90, .47)], re); band(1, [(s * .50, .665), (s * .70, .69), (s * .90, .70)], (.045, .05), re); pol(0, [(s * .55, .43), (s * .78, .44), (s * .74, .38), (s * .62, .36)], re)
M[0] = np.where(M[1] > 0, np.minimum(M[0], 255 - M[1]), M[0]); m = [cv2.resize(q, (1024, 1024), interpolation=cv2.INTER_AREA) for q in M]; cv2.imwrite(OUT + 'rally_m.png', np.dstack([np.zeros_like(m[0]), m[1], m[0]]))
