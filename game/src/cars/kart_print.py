"""The printed and scuffed skin of the kart: assets/kart_c.jpg (colour) and kart_p.jpg (red: how much is the kart's own colour, green: roughness, blue: height).
Drawn from scratch after what can be seen on Knockhill's karts: navy number panel, colour fading over the shield, white flashes, worn black skirts.  python kart_print.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(HERE, '../../assets/'); FD = '/usr/share/fonts/opentype/inter/InterDisplay-'
W = 2048
# x, y, width, height in pixels of 2048
CELL = {'front': (4, 4, 1392, 292), 'corner': (1404, 4, 320, 292), 'plate': (1732, 4, 308, 292), 'side': (4, 304, 1792, 232), 'tail': (4, 544, 1200, 220), 'shield': (1212, 544, 400, 480), 'digits': (4, 772, 1000, 150), 'pod': (4, 932, 700, 420), 'cowl': (712, 1032, 600, 400), 'hub': (1320, 1032, 256, 256), 'tray': (1584, 1032, 456, 400), 'grip': (0, 1440, 2048, 112), 'seat': (4, 1560, 512, 480), 'black': (524, 1560, 480, 480), 'metal': (1012, 1560, 480, 480), 'tyre': (1500, 1560, 540, 480)}
S = 2; rng = np.random.default_rng(7)
def F(k, s): return ImageFont.truetype(FD + k + '.otf', int(s * S))
def noise(h, w, cells, seed):
    q = np.random.default_rng(seed).random((max(2, int(h / cells) + 2), max(2, int(w / cells) + 2))).astype(np.float32); return np.asarray(Image.fromarray(q).resize((w, h), Image.BICUBIC))
def fbm(h, w, c, seed): return sum(noise(h, w, max(1.5, c / 2 ** k), seed + k) / 2 ** k for k in range(4)) / 1.875
def scratches(h, w, n, seed, dirn=0., spread=.35, ln=(20, 160)):
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for _ in range(n):
        x, y = r.random() * w, r.random() * h; a = dirn + r.normal(0, spread); L = r.uniform(*ln); d.line((x, y, x + np.cos(a) * L, y + np.sin(a) * L), fill=int(r.uniform(40, 255)), width=1)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.5))).astype(np.float32) / 255
class Cell:
    """one cell: C colour, P own colour, R roughness, H height, all drawn at double size"""
    def __init__(s, k, c=(17, 17, 18), rough=.55, own=0):
        s.k = k; x, y, s.w, s.h = CELL[k]; z = (s.w * S, s.h * S); s.C = Image.new('RGB', z, c); s.P = Image.new('L', z, int(own * 255)); s.R = Image.new('L', z, int(rough * 255)); s.H = Image.new('L', z, 128)
    def poly(s, pts, c=None, own=None, rough=None, height=None):
        p = [(x * s.w * S, y * s.h * S) for x, y in pts]
        for im, v in ((s.C, c), (s.P, own), (s.R, rough), (s.H, height)):
            if v is not None: ImageDraw.Draw(im).polygon(p, fill=v if im is s.C else int(v * 255))
    def line(s, pts, w, c=None, own=None, rough=None, height=None):
        p = [(x * s.w * S, y * s.h * S) for x, y in pts]
        for im, v in ((s.C, c), (s.P, own), (s.R, rough), (s.H, height)):
            if v is not None: ImageDraw.Draw(im).line(p, fill=v if im is s.C else int(v * 255), width=int(w * S), joint='curve')
    def text(s, x, y, t, size, c=(240, 240, 240), f='BlackItalic', a='mm', rot=0, own=0):
        T = Image.new('L', s.C.size); ImageDraw.Draw(T).text((x * s.w * S, y * s.h * S), t, font=F(f, size), fill=255, anchor=a)
        if rot: T = T.rotate(rot, Image.BICUBIC, center=(x * s.w * S, y * s.h * S))
        s.C.paste(c, (0, 0), T); s.P.paste(int(own * 255), (0, 0), T)
    def screw(s, x, y, r=5):
        X, Y, q = x * s.w * S, y * s.h * S, r * S; e = (X - q, Y - q, X + q, Y + q); ImageDraw.Draw(s.H).ellipse(e, fill=170); ImageDraw.Draw(s.C).ellipse((X - q - S, Y - q - S, X + q + S, Y + q + S), fill=(8, 8, 8)); ImageDraw.Draw(s.C).ellipse(e, fill=(120, 120, 122)); i = q * .45; ImageDraw.Draw(s.C).ellipse((X - i, Y - i, X + i, Y + i), fill=(20, 20, 20)); ImageDraw.Draw(s.R).ellipse(e, fill=90)
    def slot(s, pts):
        """an opening: dark, sunk, with a lip"""
        s.poly(pts, (3, 3, 3), 0, .9, .10); s.line([*pts, pts[0]], 3, (30, 30, 31), 0, .5, .62)
    def wear(s, amount=1., seed=1, dirn=0., base=True, grey=(142, 140, 134), dirt=(96, 86, 70)):
        """scraped plastic: pale scratches along the way it rubs, dust low down"""
        w, h = s.C.size; C = np.asarray(s.C).astype(np.float32); own = np.asarray(s.P)[..., None] / 255.; Y = (np.arange(h) / h)[:, None]
        blot = np.clip(fbm(h, w, 260, seed) * 1.0 + fbm(h, w, 40, seed + 9) * .5 - .74, 0, 1) * 2.6; sc = scratches(h, w, int(w * h / 1700), seed, dirn, .30) * np.clip(blot + .12, 0, 1) + scratches(h, w, int(w * h / 14000), seed + 1, dirn + .6, .8, (60, 420)) * .55
        a = np.clip((sc * .75 + blot * .16) * amount, 0, .8)[..., None] * (1 - .55 * own); C = C * (1 - a) + np.array(grey, np.float32) * a
        if base: low = np.clip((Y - .72) / .28, 0, 1) ** 1.6 * (.25 + .9 * fbm(h, w, 60, seed + 3)); low = np.clip(low * .55 * amount, 0, .7)[..., None]; C = C * (1 - low) + np.array(dirt, np.float32) * low; a = np.maximum(a, low)
        C *= (1 + (noise(h, w, 2.2, seed + 5) - .5) * .10)[..., None]; s.C = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)); R = np.asarray(s.R).astype(np.float32) / 255 + a[..., 0] * .3 + (fbm(h, w, 30, seed + 7) - .5) * .16; s.R = Image.fromarray((np.clip(R, .05, 1) * 255).astype(np.uint8)); H = np.asarray(s.H).astype(np.float32) - sc * 26 + (noise(h, w, 3., seed + 8) - .5) * 14; s.H = Image.fromarray(np.clip(H, 0, 255).astype(np.uint8)); return s
    def fade(s, a, b, axis=1, keep=None):
        """in the kart's own colour the picture holds how light it is: from a to b"""
        w, h = s.C.size; t = ((np.arange(h) / h)[:, None] if axis else (np.arange(w) / w)[None]) * np.ones((h, w)); m = (np.asarray(s.P) > 127)[..., None]; g = (a + (b - a) * t) * 255; C = np.asarray(s.C); s.C = Image.fromarray(np.where(m, np.repeat(g[..., None], 3, 2), C).astype(np.uint8))
WHITE, NAVY, GREY = (226, 227, 228), (15, 19, 34), (128, 131, 134)
flip = lambda p: [(1 - x, y) for x, y in p]
def cells():
    o = []
    c = Cell('front'); tri = [(.115, .60), (.335, .575), (.285, .73), (.245, .735)]
    for f in (lambda p: p, flip): c.poly(f(tri), (150,) * 3, 1, .32, .55); c.slot(f([(.105, .19), (.115, .17), (.27, .29), (.295, .38), (.29, .40), (.13, .33), (.135, .47), (.118, .47)])); c.poly(f([(.135, .225), (.262, .315), (.28, .365), (.145, .285)]), (120,) * 3, 1, .35, .2)
    c.fade(.42, .75, 0); c.slot([(.39, .30), (.61, .30), (.60, .37), (.56, .46), (.44, .46), (.40, .37)]); c.line([(.0, .52), (.10, .53), (.36, .53), (.40, .56), (.60, .56), (.64, .53), (.90, .53), (1, .52)], 5, None, None, None, .42)
    for x in (.02, .42, .58, .98): c.screw(x, .78 if .3 < x < .7 else .66)
    for x in (.035, .965): c.screw(x, .30)
    c.text(.5, .66, 'KNOCKHILL', 26, (170, 171, 172)); o.append(c.wear(1.05, 11))
    c = Cell('corner'); c.line([(.03, 0), (.03, 1)], 5, (4, 4, 4), None, None, .1); c.line([(.04, .52), (1, .5)], 5, None, None, None, .42)
    for q in ((.12, .3), (.12, .72), (.8, .3)): c.screw(*q)
    o.append(c.wear(1.05, 23))
    c = Cell('side'); c.line([(0, .53), (1, .53)], 5, None, None, None, .40); c.poly([(.30, .16), (.62, .13), (.60, .46), (.34, .46)], (150,) * 3, 1, .32, .55); c.fade(.40, .78, 0); c.text(.465, .31, 'SODI KART', 44, WHITE); c.slot([(.66, .18), (.73, .18), (.715, .36), (.655, .36)])
    for x in (.05, .22, .64, .78, .95): c.screw(x, .75); c.screw(x, .28)
    c.line([(.80, 0), (.80, 1)], 4, (4, 4, 4), None, None, .15); o.append(c.wear(.95, 31))
    c = Cell('tail'); c.line([(0, .53), (1, .53)], 5, None, None, None, .40); c.text(.5, .28, 'SODI', 52, (190, 191, 192))
    for x in (.04, .25, .75, .96): c.screw(x, .5)
    for f in (lambda p: p, flip): c.slot(f([(.10, .62), (.34, .62), (.32, .84), (.12, .84)]))
    o.append(c.wear(.8, 41))
    # shield: u over the full spread sheet, the flat face lies between .19 and .81; v from top to bottom
    c = Cell('shield', (150,) * 3, .30, 1); c.fade(.30, .82)
    c.poly([(.0, .0), (.19, 0), (.19, 1), (0, 1)], (52,) * 3, 1); c.poly([(.81, .0), (1, 0), (1, 1), (.81, 1)], (52,) * 3, 1)
    for f in (lambda p: p, flip): c.poly(f([(.19, .04), (.26, .10), (.31, .38), (.40, .52), (.50, .52), (.50, .57), (.36, .57), (.25, .40)]), WHITE, 0, .28); c.poly(f([(.19, .20), (.225, .40), (.33, .62), (.42, 1), (.36, 1), (.27, .66), (.19, .44)]), NAVY, 0, .28); c.poly(f([(.19, .52), (.25, .70), (.31, 1), (.28, 1), (.215, .72), (.19, .62)]), (238,) * 3, 0, .28)
    c.text(.5, .645, 'SODI', 34); c.text(.5, .715, 'KNOCKHILL', 13.5, WHITE, 'Bold')
    c.text(.5, .765, 'PRO KARTS', 13, WHITE, 'Bold'); c.text(.5, .81, 'FIFE  SCOTLAND', 9, WHITE, 'Medium'); c.screw(.5, .88, 5); o.append(c.wear(.42, 51, 1.2, False))
    c = Cell('plate', NAVY, .34); e = [(.13, .06), (.87, .06), (.965, .36), (.80, .94), (.20, .94), (.035, .36)]; c.line([*e, e[0], e[1]], 4, (150, 160, 175)); c.screw(.5, .13, 4); c.screw(.5, .87, 4); o.append(c.wear(.35, 61, .8, False))
    c = Cell('digits', NAVY, .34)
    for i in range(10): c.text(i / 10 + .05, .52, str(i), 150, (242, 243, 244), 'Bold')
    o.append(c)
    # pod cover, spread flat: u from the front to the back, v from the outer edge in to the seat
    c = Cell('pod', (150,) * 3, .30, 1); c.fade(.72, .30, 0); c.poly([(.0, .0), (.55, .0), (.42, .30), (.0, .34)], WHITE, 0, .30); c.poly([(.30, .0), (.44, 0), (.30, .33), (.18, .33)], (90,) * 3, 1); c.poly([(.60, .0), (.68, 0), (.55, .40), (.95, 1), (.84, 1), (.45, .42)], WHITE, 0, .3); c.poly([(.08, .46), (.36, .42), (.46, .74), (.12, .80)], (9, 9, 10), 0, .16, .40); c.line([(.08, .46), (.36, .42), (.46, .74), (.12, .80), (.08, .46)], 4, (70, 70, 72), 0, .4, .6)
    c.poly([(.0, .86), (.7, .86), (.74, 1), (0, 1)], NAVY, 0, .3); c.text(.74, .16, 'SODI', 48, WHITE); c.line([(0, .36), (.40, .35), (.56, .40), (1, .38)], 4, (6, 6, 6), 0, .6, .25)
    for q in ((.04, .08), (.96, .08), (.04, .93), (.96, .93)): c.screw(*q, 4)
    o.append(c.wear(.5, 71, .2, False))
    c = Cell('cowl', GREY, .42); c.poly([(.0, .62), (1, .62), (1, 1), (0, 1)], (96, 99, 102), 0, .45); c.poly([(.0, 0), (.30, 0), (.18, .30), (0, .30)], (140,) * 3, 1, .3); c.poly([(.70, 0), (1, 0), (1, .22), (.62, .16)], WHITE, 0, .3); c.slot([(.16, .70), (.84, .70), (.80, .92), (.20, .92)])
    for i in range(9): c.line([(.22 + i * .07, .73), (.22 + i * .07, .89)], 5, (70, 72, 74), 0, .5, .5)
    c.text(.5, .44, 'HONDA  GX270', 34, (176, 26, 30), 'ExtraBold'); c.line([(0, .60), (1, .60)], 4, (20, 20, 20), 0, .6, .25)
    for q in ((.06, .5), (.94, .5), (.06, .95), (.94, .95)): c.screw(*q, 5)
    o.append(c.wear(.5, 81, .3, False))
    c = Cell('hub', (16, 16, 17), .5); q = c.w * S; d = ImageDraw.Draw(c.C); d.ellipse((q * .03, q * .03, q * .97, q * .97), outline=(60, 60, 62), width=4 * S); c.text(.5, .44, 'SODI', 62, (214, 215, 216)); c.text(.5, .66, 'KART', 30, (190, 30, 34), 'Bold'); o.append(c.wear(.5, 91, .5, False))
    c = Cell('tray', (150, 151, 153), .38); c.wear(1.2, 95, .1, False, (205, 205, 206)); o.append(c)
    # grip: u once round the rim, v round its section; v 0 and 1 lie on the inner side, where the seam is
    c = Cell('grip', (25, 25, 26), .96); w, h = c.C.size; H = 128 + (noise(h, w, 3, 1) - .5) * 64 + (noise(h, w, 9, 2) - .5) * 60; C = np.asarray(c.C) * (1 + (fbm(h, w, 14, 3) - .5) * .9 + (fbm(h, w, 220, 4) - .5) * .7)[..., None]; Y = np.arange(h)[:, None] / h; X = np.arange(w)[None] / w; edge = np.minimum(Y, 1 - Y); H -= 90 * np.exp(-(edge / .035) ** 2)
    for s_ in (0, 1): st = (np.abs(((X * 150 + (Y if s_ == 0 else -Y) * 3.) % 1) - .5) < .27) & (np.abs((Y if s_ == 0 else 1 - Y) - .062) < .030); C = np.where(st[..., None], np.array([92, 93, 96]), C); H = np.where(st, 235, H)
    shiny = np.clip(fbm(h, w, 120, 6) * 1.5 - .6, 0, 1); c.C = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)); c.H = Image.fromarray(np.clip(H, 0, 255).astype(np.uint8)); c.R = Image.fromarray(((.96 - .28 * shiny * np.ones((h, w))) * 255).astype(np.uint8)); o.append(c)
    c = Cell('seat', (20, 20, 21), .62)
    for i in range(1, 7): c.line([(0, i / 7), (1, i / 7)], 4, (9, 9, 9), None, None, .22)
    for x in (.12, .88): c.line([(x, 0), (x, 1)], 4, (9, 9, 9), None, None, .22)
    o.append(c.wear(.35, 101, 1.2, False, (90, 90, 90)))
    o.append(Cell('black', (19, 19, 20), .56).wear(.75, 111, .3, False)); o.append(Cell('metal', (150, 151, 153), .34).wear(.8, 121, 0, False, (190, 188, 184), (90, 60, 40)))
    # tyre: v from the tread over the shoulder to the bead; u round
    c = Cell('tyre', (30, 30, 31), .88); w, h = c.C.size; Y = np.arange(h)[:, None] / h; g = fbm(h, w, 26, 5); C = np.asarray(c.C).astype(float) * (1 + (g - .5) * .8)[..., None]; dust = np.clip(fbm(h, w, 90, 8) * 1.4 - .55, 0, 1)[..., None] * .35; C = C * (1 - dust) + np.array([92, 86, 76]) * dust; c.C = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)); c.H = Image.fromarray(np.clip(128 + (noise(h, w, 4, 3) - .5) * 80, 0, 255).astype(np.uint8)); o.append(c); return o
def draw():
    C = Image.new('RGB', (W, W), (19, 19, 20)); P = Image.new('RGB', (W, W), (0, 140, 128))
    for c in cells(): x, y, w, h = CELL[c.k]; z = (w, h); C.paste(c.C.resize(z, Image.LANCZOS), (x, y)); P.paste(Image.merge('RGB', [q.resize(z, Image.LANCZOS) for q in (c.P, c.R, c.H)]), (x, y))
    C.save(AS + 'kart_c.jpg', quality=88, subsampling=0, optimize=True); P.resize((1024, 1024), Image.LANCZOS).save(AS + 'kart_p.jpg', quality=88, subsampling=0, optimize=True)
def uv(k, u, v):
    """place in the picture, 0..1 from the top left; half a pixel in from the edge"""
    x, y, w, h = CELL[k]; return np.stack([(x + 1 + np.clip(u, 0, 1) * (w - 2)) / W, (y + 1 + np.clip(v, 0, 1) * (h - 2)) / W], -1)
if __name__ == '__main__': draw()
