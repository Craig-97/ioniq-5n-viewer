// Materials of the steering wheel and column. kit: the drawing and fabric helpers of ../cabin.js.
// Returns materials (by the names used in the model), and hand(uk): draw again for right-hand drive (uk = true: whatever is written must be drawn mirrored).
// The wheel is only moved, never mirrored, so nothing here depends on uk.
export default kit => {
  const {T, lin, std, k, n2, hide, grain, relief, noise, board, print, text, line, ring, badge, aniso, TAU} = kit;
  // dimples as counted on the rim: 4.4 mm apart, every other row set over by half
  const dots = relief(128, 4.4, (u, v) => { let d = 9; for (const [a, b] of [[.25, .25], [.75, .75]]) for (const p of [-1, 0, 1]) for (const q of [-1, 0, 1]) d = Math.min(d, Math.hypot(u - a + p, v - b + q)); return T.MathUtils.smoothstep(d, .05, .175) + noise(u, v, 24) * .06; }, 2.6, aniso, h => .10 + .90 * Math.min(1, h));
  // pebbled hide of the cover: rounded cells about 2 mm wide with narrow creases between them
  const hash = (i, j, k) => { const s = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return s - Math.floor(s); }, M = 24;
  const pebble = relief(256, 30, (u, v) => { const x = u * M, y = v * M, i = Math.floor(x), j = Math.floor(y); let a = 9, e = 9; for (let p = i - 1; p <= i + 1; p++) for (let q = j - 1; q <= j + 1; q++) { const P = (p + M) % M, Q = (q + M) % M, d = Math.hypot(p + .15 + .7 * hash(P, Q, 1) - x, (q + .15 + .7 * hash(P, Q, 2) - y) * 1.15); if (d < a) { e = a; a = d; } else if (d < e) e = d; } return T.MathUtils.smoothstep(e - a, 0, .34) + noise(u, v, 40) * .15; }, 1.1, aniso, h => .74 + .26 * Math.min(1, h));
  const b = {padL: board(732, 504, aniso), padR: board(732, 504, aniso), tabL: board(340, 136, aniso), tabR: board(340, 136, aniso), btnL: board(160, 160, aniso), btnR: board(160, 160, aniso),
    air: board(448, 320, aniso), stL: board(680, 640, aniso), stR: board(680, 640, aniso), seL: board(112, 112, aniso), seR: board(112, 112, aniso), pdL: board(128, 128, aniso), pdR: board(128, 128, aniso), gear: board(736, 480, aniso), ring: board(96, 512, aniso), gp: board(128, 128, aniso)};
  const m = {
    pod_frame: std({color: lin(.040, .041, .044), metalness: .85, roughness: .34}), spoke: std({color: lin(.070, .071, .075), metalness: .9, roughness: .36}), paddle: std({color: lin(.16, .163, .17), metalness: 1, roughness: .30}),
    roller: k(.004, .20), badge_bar: k(.012, .3), button: std({color: lin(.050, .051, .054), metalness: .75, roughness: .34}), gear_box: k(.006, .24), knob: std({color: lin(.40, .41, .43), metalness: 1, roughness: .27}), stalk: k(.017, .46),
    wheel_perf: k(.022, .52, {...dots, normalScale: n2(1)}), wheel_lea: k(.022, .5, hide(44, .45)), hub: k(.0205, .56, {...pebble, normalScale: n2(.5)}), wheel_back: k(.007, .5), tab_drive: std({color: lin(.20, .35, .70), roughness: .38}), tab_ngb: std({color: lin(.70, .070, .014), roughness: .36}), thread_lace: std({color: lin(.32, .47, .62), roughness: .6}),
    dec_airbag: print(b.air, .8), dec_wpadL: print(b.padL), dec_wpadR: print(b.padR), dec_wtabL: print(b.tabL), dec_wtabR: print(b.tabR), dec_wbtnL: print(b.btnL), dec_wbtnR: print(b.btnR),
    dec_wpdlL: print(b.pdL, .8), dec_wpdlR: print(b.pdR, .8), dec_stalkL: print(b.stL, .85), dec_stalkR: print(b.stR, .85), dec_stkendL: print(b.seL, .8), dec_stkendR: print(b.seR, .8), dec_gear: print(b.gear, 1), dec_gearring: print(b.ring, .8), dec_gearp: print(b.gp, .8),
  };
  // ---- the switch blocks, drawn in mm: x from the outer or inner end, z as on the wheel
  const S = 12, ink = '#eef2f6';
  const mm = (c, left, f) => { c.setTransform(S, 0, 0, S, 0, 0); const X = left ? x => 143 - x : x => x - 82, Z = z => 24 - z; Object.assign(c, {fillStyle: ink, strokeStyle: ink, lineWidth: .42}); f(X, Z); };
  const at = (c, x, y, f) => { c.save(); c.translate(x, y); f(); c.restore(); };
  const st = (c, pts, close) => { line(c, pts, close); c.stroke(); };
  const up = (c, d) => st(c, [[-1.75, .95 * d], [0, -.95 * d], [1.75, .95 * d]]);
  const plus = c => { st(c, [[-1.05, 0], [1.05, 0]]); st(c, [[0, -1.05], [0, 1.05]]); }, minus = c => st(c, [[-1.05, 0], [1.05, 0]]);
  const car = (c, w, h) => { c.beginPath(); c.moveTo(-w / 2, h * .35); c.lineTo(-w / 2, -h * .02); c.quadraticCurveTo(-w * .48, -h * .16, -w * .3, -h * .2); c.lineTo(-w * .17, -h * .5); c.lineTo(w * .2, -h * .5); c.lineTo(w * .36, -h * .2); };
  const padL = c => mm(c, true, (X, Z) => {
    c.lineWidth = .5;
    at(c, X(138.3), Z(7.1), () => plus(c)); at(c, X(138), Z(-1.4), () => minus(c)); at(c, X(93.8), Z(8.1), () => up(c, 1)); at(c, X(93.6), Z(-1.7), () => up(c, -1)); text(c, 'OK', X(93.8), Z(2.8), 3.05, ink, 500);
    c.lineWidth = .42;
    at(c, X(138), Z(2.4), () => { st(c, [[-1.9, -1.05], [-1.9, 1.05]]); st(c, [[-1.1, -1.05], [-1.1, 1.05]]); ring(c, .85, 0, 1.05, -2.5, 2.5); c.stroke(); line(c, [[-.45, -1.15], [.35, -.95], [-.2, -.25]], true); c.fill(); });
    at(c, X(123), Z(17.2), () => { c.beginPath(); c.moveTo(-1, 1.35); c.arc(-1.75, 1.3, .62, 0, TAU); c.moveTo(-2.4, 1.3); c.lineTo(-3.1, 1.3); c.lineTo(-3.1, .1); c.quadraticCurveTo(-3, -.55, -2.3, -.65); c.lineTo(-1.55, -1.95); c.lineTo(.9, -1.95); c.lineTo(1.5, -1.1); c.stroke(); ring(c, 1.75, .55, 1.5, Math.PI * .86, Math.PI * 2.14); c.stroke(); st(c, [[1.75, .6], [1.1, -.35]]); });
    at(c, X(98.9), Z(17.4), () => { c.beginPath(); c.roundRect(-1.9, -1.45, 2.95, 3.7, .35); c.stroke(); c.beginPath(); c.moveTo(-1, -2.2); c.lineTo(1.55, -2.2); c.quadraticCurveTo(1.9, -2.2, 1.9, -1.85); c.lineTo(1.9, 1.35); c.stroke(); for (const y of [-.5, .4, 1.3]) st(c, [[-1.15, y], [.3, y]]); });
    at(c, X(122.5), Z(-10.3), () => { c.beginPath(); c.moveTo(-1.55, -.2); c.lineTo(-1.15, -1.75); c.quadraticCurveTo(-1, -2.15, -.6, -2.15); c.lineTo(.6, -2.15); c.quadraticCurveTo(1, -2.15, 1.15, -1.75); c.lineTo(1.55, -.2); c.stroke(); c.beginPath(); c.roundRect(-1.8, -.9, 3.6, 1.25, .3); c.fill(); for (const [w, y] of [[.7, 1.25], [1.35, 2.0]]) st(c, [[-w, y], [w, y]]); });
    at(c, X(98.5), Z(-10.4), () => { ring(c, 0, 0, 1.75); c.stroke(); ring(c, 0, 0, .45); c.fill(); st(c, [[-1.7, -.15], [1.7, -.15]]); st(c, [[0, 0], [0, 1.7]]); st(c, [[-2.9, -1.7], [-4, 1.9]]); st(c, [[2.9, -1.7], [4, 1.9]]); });
  });
  const padR = c => mm(c, false, (X, Z) => {
    c.lineWidth = .5;
    at(c, X(137.9), Z(6.9), () => plus(c)); at(c, X(137.6), Z(-1.6), () => minus(c)); at(c, X(93.7), Z(7.9), () => up(c, 1)); at(c, X(93.6), Z(-1.7), () => up(c, -1)); text(c, 'MODE', X(98.9), Z(17), 3.5, ink, 500);
    c.lineWidth = .42;
    at(c, X(137.7), Z(2.6), () => { st(c, [[-1.6, -.65], [-.7, -.65], [.75, -1.8], [.75, 1.8], [-.7, .65], [-1.6, .65]], true); st(c, [[-1.8, 1.9], [1.75, -1.9]]); });
    at(c, X(122.4), Z(17.2), () => { line(c, [[1.5, -2.5], [.75, -1.3], [1.15, -.75], [.65, -.15], [1.2, .15], [1.05, .85], [2.15, .95], [2.15, 2.5]]); c.stroke(); for (const r of [1.15, 2.05, 2.95]) { ring(c, .55, .35, r, Math.PI * .62, Math.PI * 1.22); c.stroke(); } });
    at(c, X(99.2), Z(-10.7), () => { c.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .95 : 2.35, a = -TAU / 4 + i * TAU / 10; c[i ? 'lineTo' : 'moveTo'](r * Math.cos(a), r * Math.sin(a)); } c.closePath(); c.fill(); });
    at(c, X(122.2), Z(-10.6), () => { c.rotate(-.62); c.lineWidth = 1.05; c.beginPath(); c.arc(1.9, 0, 2.7, Math.PI * .72, Math.PI * 1.28); c.stroke(); for (const s of [-1, 1]) { c.beginPath(); c.roundRect(-.55, s * 2.05 - .75, 1.7, 1.5, .4); c.fill(); } });
  });
  const N = (c, w, outline) => { badge(c, w * .06, w * .32, w * .88, outline ? 'line' : '#f4f6f8'); if (outline) return; c.save(); c.globalCompositeOperation = 'source-in'; c.fillStyle = '#f4f6f8'; c.fillRect(0, 0, w, w); c.restore(); };
  const barrel = (c, w, h, right) => {                          // across: from the satin end inward; down: over the front of the barrel. 20 px per mm
    const mir = f => { c.save(); f(); c.restore(); }; c.lineWidth = 4;
    if (right) {
      const x = q => w - q * 20; text(c, '2', x(4), 150, 54, ink); text(c, '1', x(4.4), 270, 54, ink); text(c, '0', x(4.6), 390, 54, ink);
      line(c, [[x(19), 330], [x(21), 318], [x(21), 342]], true); c.fill(); c.lineWidth = 9; c.beginPath(); c.moveTo(x(24.6), 90); c.lineTo(x(24.6), 470); c.stroke(); c.lineWidth = 4;
      text(c, 'AUTO', x(28.6), 330, 46, ink, 600); ['2', '1'].forEach((s, i) => text(c, s, x(28), 170 + i * 80, 46, ink)); text(c, '0', x(28), 410, 46, ink); text(c, 'MIST', x(29), 500, 40, ink);
      for (const [q, y] of [[28.8, 60], [12, 40]]) mir(() => { c.translate(x(q), y); c.strokeRect(-26, -14, 40, 26); for (const d of [-20, -6, 8]) { c.beginPath(); c.arc(d, -22, 7, Math.PI, 0); c.stroke(); } });
    } else {
      const x = q => q * 20; text(c, 'AUTO', x(6.2), 330, 56, ink, 600); text(c, 'OFF', x(6), 460, 50, ink, 600);
      mir(() => { c.translate(x(6), 210); c.lineWidth = 6; for (const s of [-1, 1]) { ring(c, s * 15, 0, 13, s < 0 ? 1.57 : -1.57, s < 0 ? 4.71 : 1.57); c.closePath(); c.stroke(); for (const a of [-.6, 0, .6]) st(c, [[s * (36), a * 34], [s * 50, a * 50]]); } });
      mir(() => { c.translate(x(6.4), 90); c.lineWidth = 6; ring(c, 10, 0, 20, -1.57, 1.57); c.closePath(); c.stroke(); for (const d of [-14, 0, 14]) st(c, [[-10, d], [-40, d + 7]]); });
      c.lineWidth = 6; line(c, [[x(24), 260], [x(22.4), 250], [x(22.4), 270]], true); c.fill();
    }
  };
  const lamp = c => { c.strokeStyle = '#33373c'; c.lineWidth = 5; ring(c, 56, 50, 20, 2.4, 6.98); c.stroke(); c.strokeRect(45, 70, 22, 16); for (const a of [-2.6, -1.57, -.54]) st(c, [[56 + 28 * Math.cos(a), 50 + 28 * Math.sin(a)], [56 + 40 * Math.cos(a), 50 + 40 * Math.sin(a)]]); };
  const glass = c => { c.strokeStyle = '#33373c'; c.lineWidth = 5; c.strokeRect(26, 28, 58, 50); st(c, [[60, 84], [68, 40]]); };
  return {materials: m, hand() {
    b.padL.paint(padL); b.padR.paint(padR);
    b.tabL.paint((c, w, h) => ['DRIVE', 'MODE'].forEach((s, i) => text(c, s, w / 2, h * (.29 + .42 * i), 54, '#ffffff', 700))); b.tabR.paint((c, w, h) => text(c, 'NGB', w / 2, h / 2, 88, '#fff3ea', 700));
    b.btnL.paint((c, w) => N(c, w, false)); b.btnR.paint((c, w) => N(c, w, false));
    b.air.paint((c, w) => { for (const [dx, dy, col] of [[2.2, 2.6, 'rgba(255,255,255,.20)'], [0, 0, 'rgba(0,0,0,.62)']]) { c.save(); c.translate(dx, dy); c.fillStyle = col; c.strokeStyle = col; c.lineWidth = 5; text(c, 'AIRBAG', w / 2, 232, 92, col, 500); c.beginPath(); c.moveTo(150, 92); c.lineTo(246, 92); c.quadraticCurveTo(276, 88, 292, 66); c.lineTo(292, 136); c.quadraticCurveTo(276, 116, 246, 112); c.lineTo(150, 112); c.closePath(); c.stroke(); c.beginPath(); c.roundRect(176, 112, 48, 30, 12); c.stroke(); c.restore(); } });
    b.stL.paint(barrel, false); b.stR.paint(barrel, true); b.seL.paint(lamp); b.seR.paint(glass);
    for (const [t, s] of [[b.pdL, '−'], [b.pdR, '+']]) t.paint(c => { c.strokeStyle = '#2c3035'; c.lineWidth = 7; ring(c, 60, 68, 38, -.9, 4.9); c.stroke(); line(c, [[66, 44], [48, 72], [64, 70], [54, 94], [78, 62], [62, 64]], true); c.fillStyle = '#2c3035'; c.fill(); text(c, s, 106, 24, 44, '#2c3035', 700); });
    // the gear display: letters lit white, the parking mark blue; 16 px per mm, left is the column's side
    b.gear.paint((c, w, h) => { ['D', 'N', 'R'].forEach((s, i) => text(c, s, 246, 104 + i * 130, 122, '#f0f6ff', 600)); text(c, 'P', 394, 220, 112, '#6aa8ff', 600); c.fillStyle = '#5b9dff'; line(c, [[440, 220], [490, 185], [490, 255]], true); c.fill(); });
    b.ring.paint((c, w, h) => { c.lineWidth = 7; [84, 184, 284, 384].forEach((y, i) => { if (i % 3 === 0) { line(c, [[24, y + (i ? 16 : -16)], [72, y], [72, y + (i ? 32 : -32)]], true); c.fill(); } else c.strokeRect(30, y - 18, 36, 36); }); c.lineWidth = 9; for (const y of [134, 234, 334]) st(c, [[42, y], [54, y]]); });
    b.gp.paint((c, w) => { for (const [d, col] of [[2, 'rgba(255,255,255,.5)'], [0, '#6d7177']]) text(c, 'P', w / 2 + d, w / 2 + d + 4, 96, col, 500); });
  }};
};
