// UK number plates for an electric car: 520 x 111 mm, green band on the left, white in front and yellow behind.
// Letters to the size the law sets: 79 mm high, 50 mm wide, strokes of 14 mm, 11 mm between letters and 33 mm between groups.
import * as T from './vendor/three.min.js';
const TEXT = 'B5 AXR', W = 520, H = 111, BAND = 46;
// middle line of each stroke, in a box 36 wide and 65 high (the letter less half a stroke all round), y downwards
const G = {
  B: [c => { c.moveTo(0, 32); c.lineTo(23, 32); c.bezierCurveTo(38, 32, 38, 65, 23, 65); c.lineTo(0, 65); c.lineTo(0, 0); c.lineTo(21, 0); c.bezierCurveTo(35, 0, 35, 32, 21, 32); }],
  5: [c => { c.moveTo(34, 0); c.lineTo(3, 0); c.lineTo(3, 29); c.bezierCurveTo(12, 23, 36, 21, 36, 44); c.bezierCurveTo(36, 71, 3, 71, 0, 51); }],
  A: [c => { c.moveTo(-3, 86); c.lineTo(18, -7); c.lineTo(39, 86); }, c => { c.moveTo(6, 46); c.lineTo(30, 46); }],
  X: [c => { c.moveTo(-7, -21); c.lineTo(43, 86); }, c => { c.moveTo(43, -21); c.lineTo(-7, 86); }],
  R: [c => { c.moveTo(0, 86); c.lineTo(0, 0); c.lineTo(22, 0); c.bezierCurveTo(38, 0, 38, 35, 22, 35); c.lineTo(0, 35); }, c => { c.moveTo(17, 30); c.lineTo(42.5, 88); }],
};
export function plate(rear, aniso = 8) {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 448; const x = c.getContext('2d'); x.scale(2048 / W, 448 / H);
  x.fillStyle = rear ? '#f6c412' : '#f4f5f2'; x.fillRect(0, 0, W, H); x.fillStyle = '#00843d'; x.fillRect(0, 0, BAND, H);
  const wide = [...TEXT].reduce((a, g, i) => a + (g === ' ' ? 33 - 11 : 50) + (i && g !== ' ' ? 11 : 0), 0); let at = BAND + (W - BAND - wide) / 2; x.strokeStyle = '#0b0b0c'; x.lineWidth = 14; x.lineJoin = 'miter'; x.miterLimit = 12; x.lineCap = 'butt';
  for (const g of TEXT) { if (g === ' ') { at += 33 - 11; continue; } x.save(); x.beginPath(); x.rect(at - 2, 16, 54, 79); x.clip(); x.translate(at + 7, 23); for (const f of G[g]) { x.beginPath(); f(x); x.stroke(); } x.restore(); at += 61; }
  x.strokeStyle = 'rgba(0,0,0,.35)'; x.lineWidth = 1; x.strokeRect(1.5, 1.5, W - 3, H - 3);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = aniso; t.name = rear ? 'rear' : 'front'; return t;
}
