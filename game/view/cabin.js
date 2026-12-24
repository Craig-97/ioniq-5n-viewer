// The cabin's materials: fabrics, plastics, backlit buttons and working-looking screens, all drawn here at true size.
import exterior from './parts/exterior.js';
import * as T from './vendor/three.min.js';
import {lightIn} from './light.js';
import dash from './parts/dash.js';
import centre from './parts/console.js';
import doors from './parts/doors.js';
import wheel from './parts/wheel.js';
import body from './parts/body.js';
import floor from './parts/floor.js';
const lin = (r, g, b) => new T.Color().setRGB(r, g, b, T.LinearSRGBColorSpace);
const TAU = Math.PI * 2, FONT = 'Figtree,"Segoe UI",system-ui,sans-serif', RACE = 'Saira,"Segoe UI",system-ui,sans-serif';

// Every surface carries its own stored light (light.js). With the roof lifted off, only the nearby shade in it counts.
function baked(m, gain = 1) {
  m.userData.gi = {extra: 'if ( car_ < .5 ) roughnessFactor = roughnessFactor > .4 ? .4 + (roughnessFactor - .4) * .65 : roughnessFactor;', studio: `reflectedLight.indirectDiffuse *= near_ * ${gain.toFixed(2)}; reflectedLight.indirectSpecular *= near_ * near_ * mix(1., near_, .6); reflectedLight.directDiffuse *= mix(1., near_, .25); reflectedLight.directSpecular *= mix(1., near_, .4);`};
  return lightIn(m, 'v', m.userData.gi);
}

// ---------- drawing helpers
function board(w, h, aniso) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new T.CanvasTexture(c);
  Object.assign(t, {colorSpace: T.SRGBColorSpace, wrapS: T.RepeatWrapping, flipY: false, anisotropy: aniso, minFilter: T.LinearMipmapLinearFilter, generateMipmaps: true});
  t.paint = (draw, ...a) => { const x = c.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, w, h); Object.assign(x, {fillStyle: '#fff', strokeStyle: '#fff', lineWidth: 3, lineCap: 'round', lineJoin: 'round', textBaseline: 'middle', textAlign: 'center', globalAlpha: 1}); draw(x, w, h, ...a); t.needsUpdate = true; };
  return t;
}
const text = (c, s, x, y, px, fill, w = 500, align = 'center', font = FONT, it = '') => { c.font = `${it} ${w} ${px}px ${font}`; c.textAlign = align; if (fill) c.fillStyle = fill; c.fillText(s, x, y); };
const line = (c, pts, close) => { c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); if (close) c.closePath(); };
const ring = (c, x, y, r, a = 0, b = TAU) => { c.beginPath(); c.arc(x, y, r, a, b); };
// The N badge as two strokes: the letter, and the bar standing behind it.
function badge(c, x, y, w, style) {
  const k = w / 298, P = (a, b) => [x + (a - 958) * k, y + (b - 184) * k]; c.save();
  const letter = () => { c.beginPath(); c.moveTo(...P(958, 305)); c.lineTo(...P(1006, 203)); c.bezierCurveTo(...P(1012, 190), ...P(1040, 192), ...P(1056, 204)); c.bezierCurveTo(...P(1085, 226), ...P(1098, 262), ...P(1120, 256)); c.bezierCurveTo(...P(1140, 250), ...P(1142, 215), ...P(1160, 183)); c.lineTo(...P(1221, 184)); c.lineTo(...P(1163, 309)); c.bezierCurveTo(...P(1120, 304), ...P(1096, 250), ...P(1050, 249)); c.bezierCurveTo(...P(1034, 249), ...P(1030, 262), ...P(1010, 305)); c.closePath(); };
  const bar = () => { line(c, [P(1221, 184), P(1256, 200), P(1205, 308), P(1163, 309)], true); };
  if (style === 'line') { c.lineWidth = 6 * k; c.strokeStyle = '#d8dde3'; line(c, [P(1112, 256), P(1140, 199), P(1256, 200), P(1205, 308), P(1163, 309)]); c.stroke(); c.strokeStyle = '#7cc4f6'; letter(); c.stroke(); c.fillStyle = '#ff3b30'; ring(c, ...P(958, 305), 9 * k); c.fill(); }
  else { c.fillStyle = style; letter(); c.fill(); c.globalAlpha *= .55; bar(); c.fill(); c.globalAlpha /= .55; c.fillStyle = '#e3202a'; line(c, [P(1138, 216), P(1160, 183), P(1184, 183), P(1160, 232), P(1130, 246)], true); c.fill(); }
  c.restore();
}
const toggle = (c, x, y, on) => { c.fillStyle = on ? '#4f9fce' : '#4b5561'; c.beginPath(); c.roundRect(x, y - 12, 54, 24, 12); c.fill(); c.fillStyle = '#eef4f8'; ring(c, on ? x + 41 : x + 13, y, 13.5); c.fill(); };
function fan(c, x, y, r) { c.save(); c.translate(x, y); for (let i = 0; i < 4; i++) { c.rotate(TAU / 4); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(-r * .75, -r * .5, -r * .35, -r * 1.15, r * .18, -r); c.bezierCurveTo(r * .42, -r * .8, r * .1, -r * .45, 0, 0); c.stroke(); } c.restore(); }
const heat = (c, x, y, s) => { for (const d of [-.45, 0, .45]) { c.beginPath(); c.moveTo(x + d * s, y + s * .75); c.bezierCurveTo(x + d * s - s * .22, y + s * .35, x + d * s + s * .22, y + s * .1, x + d * s, y - s * .3); c.stroke(); } };

// ---------- what the screens show. Coordinates are the pixels of a straight-on press photo.
// the still part of a screen is painted once and kept
const kept = {}; function still(c, w, h, key, draw) { let k = kept[key]; if (!k) { k = kept[key] = document.createElement('canvas'); k.width = w; k.height = h; const x = k.getContext('2d'); Object.assign(x, {lineCap: 'round', lineJoin: 'round', textBaseline: 'middle', textAlign: 'center'}); draw(x, w, h); } c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(k, 0, 0); }
// what moves on the middle screen: switches, torque front and rear, pedals, the circuit with the car on it, the lap timer, the clock
function navLive(c) {
  [214, 291, 367, 443].forEach((y, i) => toggle(c, 299, y, [true, LIVE.pedal, true, LIVE.drift][i])); const F = Math.round(LIVE.split); text(c, F + '%', 427, 283, 25, '#e8eef4'); text(c, 100 - F + '%', 833, 285, 25, '#e8eef4'); c.fillStyle = '#ff3b30'; const x = 474 + 312 * (100 - F) / 100; c.fillRect(Math.min(630, x), 322, Math.abs(x - 630), 6); c.fillRect(x - 2.5, 309, 5, 32);
  if (LIVE.torque > .02) { c.save(); c.globalAlpha = Math.min(1, LIVE.torque); for (const [px, k] of [[498, F / 100], [765, 1 - F / 100]]) { c.strokeStyle = '#ff5a36'; c.lineWidth = 7 * k + 1.5; ring(c, px, 238, 40, -2.6, -2.6 + 4.2 * k); c.stroke(); } c.restore(); }
  for (const [px, v, col] of [[401, LIVE.thr, '#5fd35f'], [640, LIVE.brk, '#ff4433']]) { c.fillStyle = '#1b242e'; c.fillRect(px + 2, 442, 55, 27); c.fillStyle = col; c.fillRect(px + 2, 442, 55 * v / 100, 27); text(c, String(v), px + 188, 457, 58, '#fff', 500, 'right'); text(c, '%', px + 194, 469, 24, '#fff', 500, 'left'); }
  const M = LIVE.track; if (M) { const k = Math.min(400 / M.w, 170 / M.h); c.save(); c.translate(1101 - M.w * k / 2, 268 - M.h * k / 2); c.scale(k, k); c.lineWidth = 9 / k; c.strokeStyle = '#17303f'; c.stroke(M.path); c.lineWidth = 4 / k; c.strokeStyle = '#7cc4f6'; c.stroke(M.path); if (M.line) { c.fillStyle = '#fff'; ring(c, ...M.line, 6 / k); c.fill(); } c.fillStyle = '#ff3b30'; ring(c, LIVE.at[0], LIVE.at[1], 10 / k); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 2.5 / k; c.stroke(); c.restore(); }
  text(c, LIVE.lap, 1303, 455, 62, LIVE.void ? '#ff6a55' : '#fff', 500, 'right'); text(c, 's', 1312, 469, 22, '#fff', 500); if (LIVE.best) text(c, 'Best ' + LIVE.best, 1318, 398, 22, '#9fb4c4', 500, 'right'); if (LIVE.lapNo) text(c, 'Lap ' + LIVE.lapNo, 888, 470, 22, '#9fb4c4', 500, 'left'); text(c, LIVE.clock, 1366, 98, 40, '#fff', 500, 'right');
}
function nav(c, w, h) {
  still(c, w, h, 'nav', navStill); c.setTransform(1.112, 0, 0, 1.112, -62 * 1.112, -72 * 1.112); navLive(c);
}
function navStill(c, w, h) {
  c.fillStyle = '#04060a'; c.fillRect(0, 0, w, h); c.setTransform(1.112, 0, 0, 1.112, -62 * 1.112, -72 * 1.112);
  const cell = (x0, y0, x1, y1, f = '#10161f') => { c.fillStyle = f; c.fillRect(x0, y0, x1 - x0, y1 - y0); };
  cell(83, 130, 380, 486); cell(388, 130, 862, 368); cell(388, 376, 862, 490); cell(868, 130, 1335, 368); cell(868, 376, 1335, 492); cell(62, 506, 378, 566, '#0b1017'); cell(1045, 506, 1366, 566, '#0e141c');
  c.save(); c.beginPath(); c.rect(388, 130, 947, 236); c.rect(388, 376, 474, 114); c.clip(); c.globalCompositeOperation = 'lighter';
  let g = c.createRadialGradient(640, 300, 10, 640, 300, 230); g.addColorStop(0, 'rgba(56,142,190,.75)'); g.addColorStop(1, 'rgba(20,60,90,0)'); c.fillStyle = g; c.fillRect(388, 130, 474, 360); g = c.createRadialGradient(850, 330, 10, 850, 330, 190); g.addColorStop(0, 'rgba(210,46,24,.9)'); g.addColorStop(1, 'rgba(90,16,10,0)'); c.fillStyle = g; c.fillRect(600, 130, 500, 360); c.restore();
  g = c.createLinearGradient(70, 70, 100, 105); g.addColorStop(0, '#6d8590'); g.addColorStop(1, '#c9dfe8'); c.fillStyle = g; ring(c, 86, 88, 21); c.fill(); badge(c, 130, 77, 58, '#f2f5f8');
  text(c, 'N Track', 158, 149, 25, '#fff', 600); text(c, 'N Battery', 306, 150, 25, '#5d6b7a', 500); c.fillStyle = '#fff'; c.fillRect(83, 172, 149, 4);
  ['N Torque', 'Distribution'].forEach((s, i) => text(c, s, 104, 199 + i * 31, 24, '#e8eef4', 500, 'left')); [['N Pedal', 290], ['N Race', 367], ['N Drift Optimizer', 444]].forEach(([s, y]) => text(c, s, 102, y, 24, '#e8eef4', 500, 'left')); c.fillStyle = '#1d2530'; for (const y of [252, 329, 406]) c.fillRect(90, y, 284, 1.5);
  c.strokeStyle = '#e8f3fa'; c.lineWidth = 4; line(c, [[104, 521], [92, 532], [104, 544]]); c.stroke(); line(c, [[196, 531], [206, 521], [217, 531], [217, 542], [196, 542]], true); c.stroke(); for (const y of [522, 532, 542]) { line(c, [[302, y], [322, y]]); c.stroke(); }
  text(c, 'N Torque Distribution', 408, 148, 25, '#e8eef4', 500, 'left'); text(c, 'Circuit', 888, 150, 25, '#e8eef4', 500, 'left'); text(c, 'Throttle', 403, 396, 24, '#e8eef4', 500, 'left'); text(c, 'Brake pedal', 640, 397, 24, '#e8eef4', 500, 'left'); text(c, 'Lap timer', 882, 398, 24, '#e8eef4', 500, 'left');
  g = c.createLinearGradient(440, 0, 830, 0); g.addColorStop(0, '#17364a'); g.addColorStop(.35, '#3f8fc0'); g.addColorStop(.75, '#2f77a8'); g.addColorStop(1, '#14222e'); c.fillStyle = g; c.beginPath(); c.moveTo(436, 232); c.bezierCurveTo(436, 205, 470, 200, 520, 197); c.lineTo(600, 172); c.lineTo(742, 172); c.lineTo(826, 196); c.lineTo(832, 226); c.lineTo(800, 246); c.lineTo(450, 246); c.closePath(); c.fill(); c.fillStyle = '#0b1117'; c.beginPath(); c.moveTo(545, 194); c.lineTo(607, 177); c.lineTo(735, 177); c.lineTo(770, 194); c.closePath(); c.fill(); c.fillStyle = '#b3261c'; c.fillRect(540, 242, 188, 5);
  for (const x of [498, 765]) { c.fillStyle = '#07090c'; ring(c, x, 238, 35); c.fill(); c.strokeStyle = '#aab4bd'; c.lineWidth = 2.4; for (let i = 0; i < 5; i++) { const a = i * TAU / 5 - .3; for (const d of [-.16, .16]) { line(c, [[x, 238], [x + 29 * Math.cos(a + d), 238 + 29 * Math.sin(a + d)]]); c.stroke(); } } }
  for (const [x, f, s] of [[428, '#3f86ab', -1], [829, '#8e8b90', 1]]) { c.fillStyle = f; ring(c, x, 325, 21); c.fill(); c.strokeStyle = '#0b1117'; c.lineWidth = 3; line(c, [[x - 4 * s, 316], [x + 5 * s, 325], [x - 4 * s, 334]]); c.stroke(); }
  c.fillStyle = '#dcebf5'; c.fillRect(474, 322, 312, 6); for (let i = 0; i <= 10; i++) c.fillRect(473 + i * 31.2, i % 10 ? 318 : 314, 3, i % 10 ? 14 : 22);
  for (const x of [401, 640]) { c.strokeStyle = '#c9d3dc'; c.lineWidth = 2; line(c, [[x, 460], [x, 472], [x + 59, 472], [x + 59, 460]]); c.stroke(); }
  c.fillStyle = '#e8eef4'; c.beginPath(); c.roundRect(631, 528, 27, 6, 3); c.fill(); c.fillStyle = '#4d5866'; c.beginPath(); c.roundRect(664, 528, 26, 6, 3); c.fill();
  g = c.createLinearGradient(0, 506, 0, 567); g.addColorStop(0, '#c8d86a'); g.addColorStop(.5, '#37551f'); g.addColorStop(1, '#8fc23a'); c.fillStyle = g; c.fillRect(1045, 506, 60, 60); c.fillStyle = '#132108'; for (const x of [1050, 1062, 1077, 1090, 1099]) c.fillRect(x, 506, 4, 46); text(c, 'Off', 1118, 536, 24, '#e8eef4', 500, 'left');
  c.fillStyle = '#dfe7ee'; for (let i = 0; i < 4; i++) c.fillRect(1238 + i * 7, 104 - i * 4, 4, 6 + i * 4);
}
// live values, set by the game
export const LIVE = {speed: 0, front: 46, rear: 48, batt: 35, gx: 0, gz: 0, power: 0, gear: 'D', ngb: 0, charge: 84, lap: '00:00.00', lapNo: 0, best: '', void: false, clock: '15:36', thr: 0, brk: 0, split: 50, torque: 0, pedal: true, drift: false, track: null, at: [0, 0], miles: 0, range: 220, shift: false, rpm: 0, gearNo: 1, regen: 0, coast: 1, esc: 2, escOn: false, absOn: false};
function gaugeStill(c, w, h, uk, E) {
  c.fillStyle = '#04060a'; c.fillRect(0, 0, w, h); const Q = w / 1490 * 1.336; c.setTransform(Q, 0, 0, Q, -147 * Q, -670 * Q); const R = (s, x, y, px, f = '#fff', al = 'center') => text(c, s, x, y, px, f, 700, al, RACE, 'italic');
  // the dial
  const X = 704, Y = 982, r = 224, a0 = Math.PI * 1.085, a1 = -Math.PI * .085, N = E || uk ? 9 : 12, lab = E ? [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] : uk ? [0, 20, 40, 60, 80, 100, 120, 140, 160, 180] : [0, 20, 40, 60, 80, 100, 120, 150, 180, 210, 240, 270, 300], at = k => a0 + (a1 - a0) * k;
  c.strokeStyle = '#4f86ad'; c.lineWidth = 5; c.beginPath(); c.arc(X, Y, r, -a0, -a1); c.stroke(); for (let i = 0; i <= N * 10; i++) { const a = at(i / N / 10), L = i % 10 ? (i % 5 ? 12 : 17) : 26; c.lineWidth = i % 10 ? 1.8 : 4; line(c, [[X + (r - 6) * Math.cos(a), Y - (r - 6) * Math.sin(a)], [X + (r - 6 - L) * Math.cos(a), Y - (r - 6 - L) * Math.sin(a)]]); c.stroke(); }
  if (E) { c.strokeStyle = '#ff3322'; c.lineWidth = 9; c.beginPath(); c.arc(X, Y, r + 1, -at(8 / 9), -a1); c.stroke(); }
  lab.forEach((s, i) => { const a = at(i / N), q = s > 99 ? 50 : 44; R(String(s), X + (r - 6 - q) * Math.cos(a), Y - (r - 4 - q * .93) * Math.sin(a), 27); });
}
function gauge(c, w, h, uk) {
  still(c, w, h, 'gauge' + (uk ? 'm' : 'k') + (LIVE.shift ? 's' : ''), (x) => gaugeStill(x, w, h, uk, LIVE.shift)); const Q = w / 1490 * 1.336; c.setTransform(Q, 0, 0, Q, -147 * Q, -670 * Q); const R = (s, x, y, px, f = '#fff', al = 'center') => text(c, s, x, y, px, f, 700, al, RACE, 'italic');
  text(c, 'Motor temp.', 306, 814, 22, '#e8eef4', 500); [['Front', String(LIVE.front), 858], ['Rear', String(LIVE.rear), 922]].forEach(([s, v, y]) => { text(c, s, 238, y, 17, '#e8eef4', 500); R(v, 340, y + 7, 50); text(c, '°C', 390, y + 18, 20, '#e8eef4'); }); text(c, 'Battery temp.', 306, 991, 22, '#e8eef4', 500); R(String(LIVE.batt), 340, 1040, 50); text(c, '°C', 390, 1050, 20, '#e8eef4');
  c.strokeStyle = '#9aa7b3'; c.lineWidth = 1.6; for (const y of [871, 936, 1045]) { line(c, [[212, y], [212, y + 11], [263, y + 11], [263, y]]); c.stroke(); c.fillStyle = '#cfe3f0'; for (let i = 0; i < 4; i++) c.fillRect(215 + i * 5, y - 1, 3.6, 10); }
  const X = 704, Y = 982, a0 = Math.PI * 1.085, a1 = -Math.PI * .085, at = k => a0 + (a1 - a0) * Math.max(0, Math.min(1.02, k)), E = LIVE.shift;
  c.fillStyle = '#ff3322'; const a = at(E ? LIVE.rpm / 9000 : uk ? LIVE.speed / 180 : LIVE.speed / 300), n = [-Math.sin(a), -Math.cos(a)]; line(c, [[X + 222 * Math.cos(a) + n[0] * 5, Y - 222 * Math.sin(a) + n[1] * 5], [X + 112 * Math.cos(a) + n[0], Y - 112 * Math.sin(a) + n[1]], [X + 112 * Math.cos(a) - n[0], Y - 112 * Math.sin(a) - n[1]], [X + 222 * Math.cos(a) - n[0] * 5, Y - 222 * Math.sin(a) - n[1] * 5]], true); c.fill();
  if (LIVE.ngb > 0) { c.fillStyle = '#ff3322'; c.beginPath(); c.roundRect(X - 52, 874, 104, 30, 6); c.fill(); } text(c, LIVE.ngb > 0 ? 'NGB ' + Math.ceil(LIVE.ngb) : E ? 'GEAR ' + LIVE.gearNo : 'N', X, 890, LIVE.ngb > 0 || E ? 23 : 20, E && LIVE.rpm > 7500 && !(LIVE.ngb > 0) ? '#ff4433' : '#fff', 600, 'center', RACE); R(String(Math.round(LIVE.speed)), X, 946, 74); text(c, uk ? 'mph' : 'km/h', X, 985, 21, '#9fb0bf', 400, 'center', FONT, 'italic');
  // how strongly it slows off the pedal, and what flows back to the battery
  text(c, LIVE.regen > 2 ? 'REGEN ' + LIVE.regen + ' kW' : E ? 'REGEN AUTO' : 'REGEN ' + LIVE.coast, X, 1024, 23, LIVE.regen > 2 ? '#5fd35f' : '#9fb0bf', 600); c.fillStyle = '#1b2a22'; c.fillRect(X - 75, 1042, 150, 7); c.fillStyle = '#5fd35f'; c.fillRect(X - 75, 1042, 150 * Math.min(1, LIVE.regen / 210), 7);
  // traction, steering and lane marks, then the g meter
  c.strokeStyle = '#8ea0b0'; c.lineWidth = 2.4; line(c, [[508, 778], [517, 760]]); c.stroke(); line(c, [[542, 778], [533, 760]]); c.stroke(); c.beginPath(); c.roundRect(516, 765, 18, 11, 3); c.stroke(); c.strokeStyle = '#1c2a36'; line(c, [[210, 795], [560, 795]]); c.stroke(); line(c, [[850, 797], [1230, 797]]); c.stroke();
  c.strokeStyle = '#e8eef4'; c.lineWidth = 3; c.beginPath(); c.roundRect(907, 764, 22, 15, 3); c.stroke(); ring(c, 1034, 768, 10); c.stroke(); c.strokeStyle = '#ff4433'; c.lineWidth = 5; for (const [x, k] of [[948, 4], [1058, 3]]) for (let i = 0; i < k; i++) { line(c, [[x + i * 13, 779], [x + 6 + i * 13, 763]]); c.stroke(); }
  c.strokeStyle = '#aeb9c4'; c.lineWidth = 1.8; ring(c, 1091, 932, 46); c.stroke(); for (let i = 0; i < 4; i++) { ring(c, 1091, 932, 92, i * TAU / 4 + .34, (i + 1) * TAU / 4 - .34); c.stroke(); } const gg = v => Math.max(0, v).toFixed(2) + ' G'; text(c, gg(-LIVE.gz), 1091, 844, 19, '#e8eef4'); text(c, gg(LIVE.gz), 1091, 1021, 19); text(c, gg(LIVE.gx), 1003, 933, 19); text(c, gg(-LIVE.gx), 1178, 933, 19); const bx = 1091 - Math.max(-1.5, Math.min(1.5, LIVE.gx)) * 61, by = 932 + Math.max(-1.5, Math.min(1.5, -LIVE.gz)) * -61; text(c, '1.5 G', 996, 866, 19, '#e8eef4', 600); c.fillStyle = '#ff4433'; ring(c, bx, by, 11); c.fill(); c.fillStyle = '#fff'; ring(c, bx, by, 7); c.fill();
  if (LIVE.esc < 2) text(c, LIVE.esc ? 'ESC SPORT' : 'ESC OFF', 706, 1088, 21, '#ffb020', 600); else if (LIVE.escOn) text(c, 'ESC', 706, 1088, 21, '#ffb020', 600); if (LIVE.absOn) text(c, 'ABS', 625, 1088, 21, '#ffb020', 600); text(c, 'READY', 480, 1088, 20, '#5fd35f', 600); text(c, '22°C', 566, 1088, 21, '#e8eef4'); text(c, LIVE.gear, 850, 1088, 24, '#e8eef4', 600); c.fillStyle = '#56b8ec'; c.strokeStyle = '#56b8ec'; c.lineWidth = 1.5; c.strokeRect(1010, 1080, 34, 18); c.fillRect(1010, 1080, 34 * LIVE.charge / 100, 18); text(c, Math.round(LIVE.range * (uk ? 1 : 1.609)) + (uk ? ' mi' : ' km'), 951, 1089, 22, '#e8eef4'); text(c, Math.round(LIVE.charge) + '%', 1072, 1089, 22, '#e8eef4'); text(c, (LIVE.miles * (uk ? 1 : 1.609)).toFixed(1) + (uk ? ' mi' : ' km'), 1226, 1091, 22, '#e8eef4');
  c.strokeStyle = '#5fd35f'; c.lineWidth = 2.4; for (const s of [-1, 1]) { ring(c, 688 + s * 4, 706, 6, s < 0 ? 1.57 : -1.57, s < 0 ? 4.71 : 1.57); c.stroke(); for (const d of [-4, 1, 6]) { line(c, [[688 + s * 11, 706 + d], [688 + s * 16, 706 + d * 1.3]]); c.stroke(); } }
}
const PX = 4.254, spot = (px, uk) => { const v = (px - 365) / PX, x = 98 - v; return uk ? -x : x; };   // photo pixel -> mm across, driver's side on the left (or right)
function keys(c, w, h, uk) { const k = w / 325, X = px => (uk ? spot(px, 1) + 166 : 159 - spot(px)) * k, y = h * .52; c.fillStyle = '#eef3f8';
  const L = [['HOME', 471], ['MAP', 577], ['SEARCH', 681], uk ? ['TRACK ›', 787] : ['‹ SEEK', 787], uk ? ['‹ SEEK', 892] : ['TRACK ›', 892], ['MEDIA', 995], ['☆', 1100], ['SETUP', 1203], ['TUNE', 1396]]; for (const [s, px] of L) text(c, s, X(px), y, s === '☆' ? 38 : 24, '', 600); text(c, 'VOL', X(276), y, 24, '', 600); c.lineWidth = 3; const x = X(276) - 37; ring(c, x, y, 8.5, -.9, 4.05); c.stroke(); line(c, [[x, y - 12], [x, y - 3]]); c.stroke(); }
function climate(c, w, h, uk) {
  c.fillStyle = '#030406'; c.fillRect(0, 0, w, h); const k = w / 340, X = px => (uk ? spot(px, 1) + 172 : 168 - spot(px)) * k, Y = py => (py - 1240) / 191 * h, B = '#9cc4ff'; c.strokeStyle = B; c.lineWidth = 2.2;
  text(c, 'CLIMATE', X(530), Y(1290), 18, B, 600); text(c, 'AUTO', X(618), Y(1322), 20, B, 600); text(c, 'TEMP', X(518), Y(1356), 12, B, 700); fan(c, X(790), Y(1288), 16); fan(c, X(777), Y(1354), 11); text(c, 'OFF', X(805), Y(1355), 15, B, 600);
  const s = X(uk ? 541 : 534), q = Y(1356); line(c, [[s - 5, q - 9], [s - 3, q + 6], [s + 6, q + 6]]); c.stroke(); ring(c, s + 15, q, 8); c.stroke(); line(c, [[s + 7, q], [s + 23, q]]); c.stroke();
  const f = X(877), fy = Y(1320); c.beginPath(); c.moveTo(f - 24, fy - 14); c.quadraticCurveTo(f, fy - 26, f + 24, fy - 14); c.lineTo(f + 15, fy + 12); c.quadraticCurveTo(f, fy + 6, f - 15, fy + 12); c.closePath(); c.stroke(); heat(c, f, fy, 22); const r = X(963); c.strokeRect(r - 20, fy - 17, 40, 32); heat(c, r, fy, 22);
  const m = X(1049); c.beginPath(); c.moveTo(m - 36, fy + 8); c.quadraticCurveTo(m - 36, fy - 4, m - 18, fy - 6); c.quadraticCurveTo(m, fy - 20, m + 14, fy - 7); c.quadraticCurveTo(m + 36, fy - 4, m + 36, fy + 8); c.closePath(); c.stroke(); for (const d of [-20, 20]) { ring(c, m + d, fy + 9, 6); c.stroke(); }
  const v = X(703), vy = Y(1320); ring(c, v + 12, vy - 13, 5); c.stroke(); line(c, [[v + 10, vy - 4], [v + 6, vy + 12], [v + 20, vy + 14]]); c.stroke(); line(c, [[v - 22, vy - 10], [v - 8, vy - 8]]); c.stroke(); line(c, [[v - 22, vy + 10], [v - 8, vy + 8]]); c.stroke();
  for (const px of [446, 1136]) { c.strokeStyle = '#ff4538'; line(c, [[X(px) - 11, Y(1294)], [X(px), Y(1285)], [X(px) + 11, Y(1294)]]); c.stroke(); c.strokeStyle = '#5b8dff'; line(c, [[X(px) - 11, Y(1352)], [X(px), Y(1361)], [X(px) + 11, Y(1352)]]); c.stroke(); }
  for (const px of [320, 1250]) text(c, '20.5', X(px), Y(1297), 40, '#7fb0ee', 400, 'center', RACE); const l = c.createLinearGradient(0, 0, 0, h); l.addColorStop(0, '#bfe0ff'); l.addColorStop(1, '#6ea7d6'); c.fillStyle = l; c.fillRect(X(241) - 5, Y(1254), 9, h * .72);
}
const round = (fn, col = '#fff') => (c, w) => { c.fillStyle = c.strokeStyle = col; fn(c, w / 2, w / 128); };
function pad(c, w, h, right) {   // the button blocks on the wheel spokes, 82 x 56 mm
  const k = w / 82; c.scale(k, k); c.strokeStyle = '#eef3f8'; c.fillStyle = '#eef3f8'; c.lineWidth = .55; const mx = right ? 82 - 39 : 39;
  const X = v => right ? 82 - v : v; if (right) { text(c, 'MODE', X(52), 13.4, 4.6, '', 600); c.beginPath(); c.arc(X(26), 12, 1.6, 0, TAU); c.fill(); line(c, [[X(28), 17], [X(24), 14.6]]); c.stroke(); text(c, '★', X(52), 42.6, 7, ''); c.lineWidth = 1.6; c.beginPath(); c.arc(X(26), 47, 6, -2.5, -.7); c.stroke(); c.lineWidth = .55; }
  else { ring(c, X(27), 14.6, 3.6, Math.PI, TAU); c.stroke(); line(c, [[X(27), 14.6], [X(29.4), 12.4]]); c.stroke(); c.strokeRect(X(52) - 2, 10.6, 4, 5.6); for (const d of [12.4, 13.8, 15]) { line(c, [[X(52) - 1.2, d], [X(52) + 1.2, d]]); c.stroke(); } c.beginPath(); c.roundRect(X(27) - 3, 40, 6, 4, 1.4); c.stroke(); line(c, [[X(27) - 3.4, 46.4], [X(27) + 3.4, 46.4]]); c.stroke(); ring(c, X(52), 43, 2.6); c.stroke(); line(c, [[X(52) - 6, 46.6], [X(52) - 4, 39.6]]); c.stroke(); line(c, [[X(52) + 6, 46.6], [X(52) + 4, 39.6]]); c.stroke(); }
  text(c, '+', X(12), 22.4, 5, ''); text(c, '–', X(12), 34, 5, ''); line(c, [[X(61) - 2, 24], [X(61), 22], [X(61) + 2, 24]]); c.stroke(); line(c, [[X(61) - 2, 32], [X(61), 34], [X(61) + 2, 32]]); c.stroke(); if (!right) text(c, 'OK', X(61), 28.2, 3.6, '', 700);
}
function lights(c, w, h, uk) { const k = w / 122; c.scale(k, k); const X = v => uk ? 122 - v : v; c.strokeStyle = '#eef3f8'; c.lineWidth = .6; text(c, 'OFF', X(35), 11.6, 3.6, '', 700); c.strokeRect(X(35) - 2.6, 3.4, 5.2, 4); text(c, '0 1', X(80), 7.6, 4, '', 600); ring(c, X(101), 7.4, 2.8, -1.57, 1.57); c.stroke(); for (const d of [-2, 0, 2]) { line(c, [[X(101) - 6, 7.4 + d], [X(101) - 2, 7.4 + d]]); c.stroke(); } ring(c, X(14), 7.4, 2.6); c.stroke(); ring(c, X(58), 7.4, 2.4); c.stroke();
  text(c, 'AUTO', X(97), 32, 6, '', 600); text(c, 'HOLD', X(97), 38.4, 6); text(c, 'P', X(40), 34, 6, '', 600); ring(c, X(40), 34, 4.6); c.stroke(); for (const s of [0, Math.PI]) { ring(c, X(40), 34, 6.8, s - .7, s + .7); c.stroke(); } }
function usb(c, w, h) { const k = w / 116; c.scale(k, k); c.strokeStyle = '#eef3f8'; c.lineWidth = .7; const slot = (x, y) => { c.beginPath(); c.roundRect(x - 6.5, y - 3.6, 13, 7.2, 3.6); c.stroke(); c.fillStyle = '#d7683c'; c.beginPath(); c.roundRect(x - 4, y - 1.1, 8, 2.2, 1.1); c.fill(); }; slot(22, 15); slot(86, 13); line(c, [[29, 15], [36, 15], [36, 8.4], [48, 8.4]]); c.stroke(); line(c, [[36, 15], [36, 21.6], [48, 21.6]]); c.stroke(); for (const [x, y] of [[58, 13], [64, 26], [86, 22]]) c.strokeRect(x - 3.6, y - 2.2, 7.2, 4.4); c.strokeStyle = '#4b5058'; for (const x of [42, 74]) { line(c, [[x, 0], [x, 30]]); c.stroke(); } }
function switches(c, w, h) { const k = w / 54; c.scale(k, k); c.strokeStyle = '#eef3f8'; c.lineWidth = .7; const win = (x, y) => { c.beginPath(); c.moveTo(x - 6, y + 3); c.lineTo(x - 5, y - 1); c.quadraticCurveTo(x - 1, y - 3.4, x + 6, y - 3.4); c.lineTo(x + 6, y + 3); c.closePath(); c.stroke(); };
  text(c, 'L', 9, 32, 5, '', 700); text(c, 'R', 45, 32, 5, '', 700); for (const y of [92, 128]) { win(15, y); win(39, y); } win(18, 164); win(33, 164); c.fillStyle = '#eef3f8'; for (const [x, y, a] of [[27, 30, 0], [35, 38, 1.57], [27, 46, 3.14], [19, 38, 4.71]]) { c.save(); c.translate(x, y); c.rotate(a); line(c, [[0, -1.6], [1.8, 1.2], [-1.8, 1.2]], true); c.fill(); c.restore(); } win(12, 56); win(42, 56); }
const plate = s => (c, w, h) => { s.forEach((t, i) => text(c, t, w / 2, h / 2 + (i - (s.length - 1) / 2) * h * .36, h * (s.length > 1 ? .34 : .62), s.length > 1 ? '#5a74a8' : '#fff', 600)); };

// ---------- fabrics as small repeating height maps
function relief(size, mm, height, strength, aniso, shade) {
  const n = size, H = new Float32Array(n * n), N = new Uint8Array(n * n * 4), C = shade && new Uint8Array(n * n * 4); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) H[j * n + i] = height(i / n, j / n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const at = (a, b) => H[((b + n) % n) * n + (a + n) % n], dx = (at(i - 1, j) - at(i + 1, j)) * strength, dy = (at(i, j - 1) - at(i, j + 1)) * strength, l = 1 / Math.hypot(dx, dy, 1), o = (j * n + i) * 4; N[o] = 127.5 + dx * l * 127.5; N[o + 1] = 127.5 + dy * l * 127.5; N[o + 2] = 127.5 + l * 127.5; N[o + 3] = 255; if (C) { const v = Math.max(0, Math.min(255, 255 * shade(H[j * n + i]))); C[o] = C[o + 1] = C[o + 2] = v; C[o + 3] = 255; } }
  const tex = d => { const t = new T.DataTexture(d, n, n); Object.assign(t, {wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, magFilter: T.LinearFilter, minFilter: T.LinearMipmapLinearFilter, generateMipmaps: true, anisotropy: aniso, needsUpdate: true}); t.repeat.set(2048 / mm, 2048 / mm); return t; };
  return {normalMap: tex(N), ...(C ? {map: tex(C)} : {})};
}
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = (u, v, f) => { const x = u * f, y = v * f, i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, s = a * a * (3 - 2 * a), t = b * b * (3 - 2 * b), h = (p, q) => hash(((p % f) + f) % f, ((q % f) + f) % f); return (h(i, j) * (1 - s) + h(i + 1, j) * s) * (1 - t) + (h(i, j + 1) * (1 - s) + h(i + 1, j + 1) * s) * t; };

export function cabinMaterials(loader, aniso) {
  const std = (o, g) => baked(new T.MeshStandardMaterial(o), g), k = (v, r, o = {}) => std({color: lin(v, v * 1.01, v * 1.045), roughness: r, ...o}), n2 = v => new T.Vector2(v, v);
  const hide = (mm, s) => { const t = loader.load(new URL('../assets/leather_normal.jpg', import.meta.url).href); t.wrapS = t.wrapT = T.RepeatWrapping; t.flipY = false; t.repeat.set(2048 / mm, 2048 / mm); t.anisotropy = aniso; return {normalMap: t, normalScale: n2(s)}; };
  const perf = relief(128, 5.2, (u, v) => { let d = 9; for (const [a, b] of [[.25, .25], [.75, .75]]) for (const p of [-1, 0, 1]) for (const q of [-1, 0, 1]) d = Math.min(d, Math.hypot(u - a + p, v - b + q)); return T.MathUtils.smoothstep(d, .075, .15) + noise(u, v, 24) * .1; }, 2.2, aniso, h => .12 + .88 * Math.min(1, h));
  const weave = relief(128, 7.2, (u, v) => { const x = u * 8, y = v * 8, o = (Math.floor(x) + Math.floor(y)) % 2, a = Math.sin((x % 1) * Math.PI), b = Math.sin((y % 1) * Math.PI); return (o ? a * (.55 + .45 * b) : b * (.55 + .45 * a)) + noise(u, v, 32) * .5; }, 1.7, aniso, h => .62 + .36 * h);
  const pile = relief(256, 60, (u, v) => noise(u, v, 128) + noise(u, v, 64) * .8 + noise(u, v, 12) * .35, 2.4, aniso, h => .45 + .36 * h);
  const grain = relief(256, 34, (u, v) => { const a = noise(u, v, 48), b = noise(u, v, 96); return Math.min(a, .62) * 1.5 + b * .35; }, 1.1, aniso);
  const twill = relief(64, 4.4, (u, v) => .5 + .5 * Math.sin((u + v) * TAU * 3) + .4 * Math.sin(u * TAU * 6), 1.0, aniso, h => .7 + .22 * h);
  const boards = {nav: board(1460, 550, aniso), gauge: board(1118, 431, aniso), climate: board(1360, 180, aniso), hazard: board(128, 112, aniso), keys: board(1625, 76, aniso), lights: board(610, 290, aniso), start: board(256, 256, aniso), padL: board(656, 448, aniso), padR: board(656, 448, aniso), drive: board(128, 128, aniso), n: board(128, 128, aniso), p: board(128, 128, aniso), usb: board(580, 150, aniso), usbc: board(128, 128, aniso), pod: board(304, 80, aniso), '12v': board(128, 128, aniso), tabL: board(240, 96, aniso), tabR: board(240, 96, aniso), check: board(1024, 36, aniso), grille: board(512, 188, aniso), 'switch': board(270, 960, aniso), mat: board(390, 180, aniso), helmet: board(512, 512, aniso)};
  const screen = (t, i = 1.15) => std({color: lin(.004, .004, .005), roughness: .1, emissive: lin(1, 1, 1), emissiveMap: t, emissiveIntensity: i}, .15);
  const print = (t, v = .95) => std({map: t, transparent: true, depthWrite: false, color: lin(v * .8, v * .8, v * .8), roughness: .5, emissiveMap: t, emissive: lin(.05, .05, .05), polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
  const m = {
    dash_top: k(.040, .82, {...grain, normalScale: n2(.55)}), dash_soft: k(.034, .7, hide(70, .55)), door_top: k(.034, .7, hide(70, .55)), door_arm: k(.030, .66, hide(70, .6)), door_insert: k(.036, .9, {...twill, normalScale: n2(.5)}),
    hard: k(.022, .55, {...grain, normalScale: n2(.3)}), hard_soft: k(.027, .72, {...grain, normalScale: n2(.5)}), hard_roof: k(.035, .6, {...grain, normalScale: n2(.3)}), pillar: k(.055, .85, {...twill, normalScale: n2(.4)}), headliner: k(.085, .97, {...twill, normalScale: n2(.4)}), headliner2: k(.095, .95, {...twill, normalScale: n2(.4)}),
    gloss: k(.006, .13), gloss_roof: k(.006, .16), glass_black: k(.004, .07), gap: k(.004, .9), key: k(.016, .42), key_black: k(.010, .4), rubber: k(.012, .85), frit: k(.004, .5), lamp_off: k(.35, .35), lamp: k(.35, .35),
    carpet: k(.020, 1, {...pile, normalScale: n2(.9)}), mat: k(.018, 1, {...pile, normalScale: n2(.9)}), knit: k(.034, .95, {...weave, normalScale: n2(.9)}), belt: k(.016, .6, {...twill, normalScale: n2(1)}),
    leather_r: k(.026, .55, hide(80, .8)), alc_r: k(.026, .95, {...pile, normalScale: n2(.35)}), wheel_lea: k(.022, .5, hide(60, .5)), wheel_perf: k(.022, .52, {...perf, normalScale: n2(.9)}), hub: k(.021, .58, hide(46, .9)),
    satin: std({color: lin(.42, .43, .45), metalness: 1, roughness: .32}), satin_dark: std({color: lin(.10, .102, .108), metalness: 1, roughness: .36}), satin_ball: std({color: lin(.62, .63, .65), metalness: 1, roughness: .2}),
    logo_white: std({color: lin(.72, .74, .77), metalness: .9, roughness: .24}), logo_red: std({color: lin(.7, .01, .015), roughness: .3}), press_red: std({color: lin(.8, .045, .018), roughness: .4}), pipe_red: std({color: lin(.42, .008, .014), roughness: .7}), thread_blue: std({color: lin(.27, .52, .8), roughness: .55}),
    tab_blue: std({color: lin(.42, .58, .86), roughness: .35}), tab_orange: std({color: lin(.86, .085, .018), roughness: .32}),
    glow_blue: new T.MeshBasicMaterial({color: lin(.10, .42, 1.25)}), glow_white: new T.MeshBasicMaterial({color: lin(.85, .95, 1.1)}),
    suit: std({color: lin(.020, .034, .066), roughness: .85, ...twill, normalScale: n2(.25)}), glove: k(.014, .75, hide(50, .6)), helmet: std({map: boards.helmet, roughness: .16}), visor: k(.004, .05),
    hood: std({color: lin(.17, .36, .64), metalness: .15, roughness: .42}), mirror_shell: k(.005, .14), mirror: new T.MeshStandardMaterial({color: lin(.72, .75, .78), metalness: 1, roughness: .03}),
    glass: new T.MeshPhysicalMaterial({color: 0x0a0f12, transparent: true, opacity: .055, roughness: .04, depthWrite: false, side: T.DoubleSide}),
    scr_nav: screen(boards.nav), scr_gauge: screen(boards.gauge), scr_climate: screen(boards.climate, .9), scr_hazard: screen(boards.hazard, .9), dec_check: print(boards.check, .5), dec_grille: print(boards.grille, 1), dec_mat: print(boards.mat, .42),
  };
  for (const s of ['keys', 'lights', 'start', 'padL', 'padR', 'drive', 'n', 'p', 'usb', 'usbc', 'pod', '12v', 'tabL', 'tabR', 'switch']) m['dec_' + s] = print(boards[s]);
  for (const s of ['pillar', 'headliner', 'headliner2', 'belt', 'lamp_off']) m[s].side = T.DoubleSide;
  // Each area of the cabin adds or replaces materials of its own.
  const kit = {T, lin, std, k, n2, hide, perf, weave, pile, grain, twill, relief, noise, board, screen, print, text, line, ring, badge, fan, heat, aniso, loader, boards, base: m, FONT, RACE, TAU};
  const areas = [dash, centre, doors, wheel, body, floor, exterior].map(f => f(kit)); for (const a of areas) Object.assign(m, a.materials);
  for (const q of new Set(Object.values(m))) if (q.normalMap) q.normalScale?.multiplyScalar(1.7);      // grain as deep as the light on it shows it to be
  for (const s of ['roof_cloth', 'visor_cloth', 'hard_roof']) m[s].color.multiplyScalar(1.8);      // measured against the slow reference: the stored light leaves the roof a stop too dark
  boards.helmet.paint((x, w) => { const f = (c, ...r) => { x.fillStyle = c; x.fillRect(...r); }; f('#c3c8ce', 0, 0, w, w); f('#5f9fdc', w / 2 - 38, 0, 76, w); f('#d3152d', w / 2 - 50, 0, 7, w); f('#d3152d', w / 2 + 43, 0, 7, w); x.beginPath(); x.moveTo(0, w * .775); x.quadraticCurveTo(w / 2, w * .84, w, w * .775); x.lineTo(w, w); x.lineTo(0, w); x.fillStyle = '#15181c'; x.fill(); });
  // Right-hand drive is the mirror image, so everything written in it is drawn again the other way and turned back.
  const onCar = ['nav', 'gauge', 'climate', 'hazard', 'keys', 'lights', 'start', 'usb', 'usbc', 'pod', '12v', 'switch', 'mat'];
  m.hand = uk => {
    boards.nav.paint(nav); boards.gauge.paint(gauge, uk); boards.climate.paint(climate, uk); boards.keys.paint(keys, uk); boards.lights.paint(lights, uk); boards.usb.paint(usb); boards.switch.paint(switches);
    boards.hazard.paint((c, w, h) => { c.fillStyle = '#d3271c'; c.fillRect(0, 0, w, h); c.strokeStyle = '#fff'; for (const [s, l] of [[1, 7], [.5, 6]]) { c.lineWidth = l; line(c, [[w / 2, h * .54 - 38 * s], [w / 2 + 44 * s, h * .54 + 32 * s], [w / 2 - 44 * s, h * .54 + 32 * s]], true); c.stroke(); } });
    boards.start.paint((c, w) => { ['EV', 'START', 'STOP'].forEach((s, i) => text(c, s, w / 2, w / 2 + (i - 1) * 46, 40, '#eef3f8', 600)); });
    boards.padL.paint(pad, false); boards.padR.paint(pad, true); boards.tabL.paint(plate(['DRIVE', 'MODE'])); boards.tabR.paint((c, w, h) => text(c, 'NGB', w / 2, h / 2, h * .6, '#ffe9df', 600));
    boards.drive.paint((c, w) => badge(c, w * .2, w * .38, w * .6, '#fff')); boards.n.paint((c, w) => badge(c, w * .2, w * .38, w * .6, '#fff')); boards.p.paint((c, w) => text(c, 'P', w / 2, w / 2, w * .62, '#e9eff6', 700));
    boards.usbc.paint(round((c, o, u) => { c.lineWidth = 5 * u; c.beginPath(); c.roundRect(o - 34 * u, o - 14 * u, 68 * u, 28 * u, 14 * u); c.stroke(); c.fillRect(o - 20 * u, o - 3 * u, 40 * u, 6 * u); }, '#c9d2da')); boards['12v'].paint(round((c, o, u) => { text(c, '12V', o, o - 8 * u, 34 * u, '#c9d2da', 700); text(c, '180W', o, o + 24 * u, 22 * u); }));
    boards.pod.paint((c, w, h) => { c.lineWidth = 4; c.strokeRect(w * .26 - 20, h / 2 - 11, 40, 22); line(c, [[w * .26 + 20, h / 2 - 4], [w * .26 + 32, h / 2 - 11], [w * .26 + 32, h / 2 + 11], [w * .26 + 20, h / 2 + 4]]); c.stroke(); text(c, 'P', w * .7, h / 2, 34, '#fff', 700); for (const d of [10, 18, 26]) { ring(c, w * .74, h / 2, d, -.7, .7); c.stroke(); } });
    boards.mat.paint((c, w, h) => badge(c, w * .16, h * .2, w * .68, '#c9ced4'));
    boards.check.paint((c, w, h) => { const s = h / 2; c.fillStyle = '#a9c9e2'; for (let i = 0; i < w / s; i++) c.fillRect(i * s, i % 2 ? s : 0, s, s); });
    boards.grille.paint((c, w, h) => { c.fillStyle = '#05060a'; c.save(); c.beginPath(); c.ellipse(w / 2, h / 2, w / 2 - 2, h / 2 - 2, 0, 0, TAU); c.clip(); for (let y = 5; y < h; y += 9) for (let x = (y % 18 < 9 ? 4 : 9); x < w; x += 10) { ring(c, x, y, 2.9); c.fill(); } c.restore(); });
    for (const a of areas) a.hand?.(uk);
    for (const s of onCar) { boards[s].repeat.x = uk ? -1 : 1; boards[s].offset.x = uk ? 1 : 0; }
  };
  m.live = uk => boards.gauge.paint(gauge, uk); m.timer = () => boards.nav.paint(nav);
  return m;
}
