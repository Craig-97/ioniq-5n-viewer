// Materials of the centre console and armrest. kit: the drawing and fabric helpers of ../cabin.js.
// Returns materials (by the names used in the model), and hand(uk): draw again for right-hand drive (uk = true: whatever is written must be drawn mirrored).
export default kit => {
  const {T, lin, std, k, n2, hide, grain, relief, noise, board, print, text, line, ring, aniso, TAU} = kit;
  const step = (a, b, x) => T.MathUtils.smoothstep(x, a, b);
  // floor mat: raised 3.2 mm squares every 5.8 mm; charging pad: a fine groove every 5.6 mm
  const squares = relief(64, 5.8, (u, v) => { const e = q => step(.21, .27, q) * (1 - step(.73, .79, q)); return e(u) * e(v) + noise(u, v, 16) * .05; }, 1.5, aniso, h => .74 + .26 * h);
  const ribs = relief(64, 5.6, u => 1 - step(.0, .10, .12 - Math.abs(u - .5)), 1.4, aniso, h => .55 + .45 * h);
  // side panels: a tight weave, threads 1 mm apart, every second row shifted
  const cloth = relief(128, 8, (u, v) => { const x = u * 8, y = v * 8, r = Math.floor(y) % 2, a = Math.abs(Math.sin((x + r * .5) * Math.PI)), c = Math.abs(Math.sin(y * Math.PI)); return a * .7 + c * .45 + noise(u, v, 32) * .45; }, 1.5, aniso, h => .55 + .40 * h);
  const b = {usb: board(949, 232, aniso), usbc: board(272, 272, aniso), v12: board(300, 130, aniso), pod: board(576, 104, aniso), push: board(240, 96, aniso), nfc: board(200, 240, aniso), press: board(320, 80, aniso)}, ink = '#e4e9ee';
  const fine = {...grain, normalScale: n2(.42)};
  const materials = {
    con_soft: k(.036, .66, hide(46, .35)), con_hard: k(.026, .62, {...grain, normalScale: n2(.55)}), con_smooth: k(.025, .5, {...grain, normalScale: n2(.18)}), con_dark: k(.010, .85), con_well: k(.016, .42), con_felt: k(.030, 1, {...cloth, normalScale: n2(.35)}), con_knit: k(.078, .95, {...cloth, normalScale: n2(.9)}),
    con_frame: k(.013, .34), con_band: std({color: lin(.085, .086, .090), metalness: .85, roughness: .34}),
    con_black: k(.011, .38), con_key: k(.021, .46), con_rubber: k(.014, .74, fine), con_mat: k(.016, .8, {...squares, normalScale: n2(1)}), con_charge: k(.021, .7, {...ribs, normalScale: n2(1)}),
    dec_con_usb: print(b.usb, .8), dec_con_usbc: print(b.usbc, .85), dec_con_12v: print(b.v12, .85), dec_con_pod: print(b.pod, .85), dec_con_push: print(b.push, .5), dec_con_nfc: print(b.nfc, .3), dec_con_press: print(b.press, .55),
  };
  // all drawn in mm, x to the reader's right, y down
  const mm = (c, s, w = .5) => { c.setTransform(s, 0, 0, s, 0, 0); Object.assign(c, {fillStyle: ink, strokeStyle: ink, lineWidth: w, lineJoin: 'round', lineCap: 'round'}); };
  const at = (c, x, y, f, a = 0) => { c.save(); c.translate(x, y); c.rotate(a); f(); c.restore(); };
  const bolt = (c, s) => { line(c, [[.35 * s, -1.3 * s], [-.75 * s, .2 * s], [-.1 * s, .2 * s], [-.35 * s, 1.3 * s], [.75 * s, -.2 * s], [.1 * s, -.2 * s]], true); c.fill(); };
  const cell = (c, x, y, s = 1) => at(c, x, y, () => { c.beginPath(); c.roundRect(-3.8 * s, -2.1 * s, 7 * s, 4.2 * s, .5 * s); c.stroke(); c.beginPath(); c.moveTo(3.2 * s, -1 * s); c.lineTo(4.1 * s, -1 * s); c.lineTo(4.1 * s, 1 * s); c.lineTo(3.2 * s, 1 * s); c.stroke(); at(c, -.3 * s, 0, () => bolt(c, s)); });
  const slot = (c, x, y, s = 1) => { const w = c.lineWidth; c.lineWidth = .75 * s; c.beginPath(); c.roundRect(x - 6.4 * s, y - 3.5 * s, 12.8 * s, 7 * s, 3.5 * s); c.stroke(); c.lineWidth = w; c.fillStyle = '#050506'; c.beginPath(); c.roundRect(x - 4.7 * s, y - 1.8 * s, 9.4 * s, 3.6 * s, 1.8 * s); c.fill(); c.strokeStyle = '#6d6f73'; c.lineWidth = .28; c.stroke(); c.fillStyle = '#9c7f62'; c.beginPath(); c.roundRect(x - 3.3 * s, y - .5 * s, 6.6 * s, 1.2 * s, .5 * s); c.fill(); c.fillStyle = c.strokeStyle = ink; c.lineWidth = w; };
  const led = (c, x, y, on, w = 4.4) => { c.fillStyle = on ? '#ff8a3c' : '#3a3d41'; c.beginPath(); c.roundRect(x - w / 2, y - .7, w, 1.4, .7); c.fill(); c.fillStyle = ink; };
  const trident = (c, x, y) => at(c, x, y, () => { c.lineWidth = .5; line(c, [[-3.4, 0], [3, 0]]); c.stroke(); ring(c, -3.5, 0, .85); c.fill(); line(c, [[2.8, -.8], [4.3, 0], [2.8, .8]], true); c.fill(); line(c, [[-2, 0], [-.7, -1.5], [.6, -1.5]]); c.stroke(); ring(c, .9, -1.5, .55); c.fill(); line(c, [[-.9, 0], [.3, 1.5], [1.4, 1.5]]); c.stroke(); c.fillRect(1.3, 1, 1, 1); });
  const usb = c => { mm(c, 8, .5); slot(c, 23.5, 13.4); line(c, [[30, 13.4], [37.4, 13.4]]); c.stroke(); c.beginPath(); c.moveTo(48.4, 7.2); c.lineTo(39.4, 7.2); c.quadraticCurveTo(37.4, 7.2, 37.4, 9.2); c.lineTo(37.4, 16.9); c.quadraticCurveTo(37.4, 18.9, 39.4, 18.9); c.lineTo(48.4, 18.9); c.stroke(); for (const y of [7.2, 18.9]) { ring(c, 48.8, y, .75); c.fill(); }
    led(c, 59, 6.6, false); cell(c, 59.7, 11.2); led(c, 60.4, 18.4, true, 5.2); trident(c, 54.6, 22.8); text(c, '+', 61.6, 22.9, 3.6, ink, 500); cell(c, 67.6, 22.8);
    slot(c, 88, 12.8); cell(c, 89.2, 19.6); for (const [x, y] of [[105.8, 5.8], [106.5, 10.7], [107.2, 15.6]]) led(c, x, y, false, 4.6); at(c, 107.8, 20.6, () => { ring(c, 0, 0, 1.9, .5, TAU - .3); c.stroke(); line(c, [[.2, -2.6], [.2, 2.7]]); c.stroke(); }); };
  const usbc = c => { mm(c, 8, .55); slot(c, 17, 14.4, 1.03); cell(c, 17, 22.8, .98); };
  const v12 = c => { mm(c, 10); text(c, '12V', 9.4, 6.7, 6.6, '#cfd4d8', 700); text(c, '180W', 21.8, 6.9, 4, '#cfd4d8', 700); };
  // camera with a P in its box; a warning lamp; P with waves that end in a bumper
  const pod = c => { mm(c, 8, .5); at(c, 19.4, 6.5, () => { c.beginPath(); c.roundRect(-2.2, -2.1, 5.6, 4.2, .5); c.stroke(); line(c, [[-2.4, -.3], [-4, -1.6], [-4, 1.6], [-2.4, .3]], true); c.stroke(); text(c, 'P', .6, .15, 3.5, ink, 700); });
    c.fillStyle = '#b06a40'; c.beginPath(); c.roundRect(44.6, 5.1, 1, 2.8, .4); c.fill(); c.fillStyle = ink; text(c, 'P', 52.4, 6.7, 4.9, ink, 700); c.lineWidth = .6; [[55, .6], [56.1, 1], [57.2, 1.4]].forEach(([x, h]) => { line(c, [[x, 6.9 - h], [x, 6.9 + h]]); c.stroke(); }); line(c, [[58.3, 8.2], [60.4, 8.2], [60.4, 5], [58.3, 6.6]], true); c.stroke(); };
  const push = c => { mm(c, 16); for (const [o, f] of [[.14, 'rgba(0,0,0,.9)'], [0, 'rgba(120,124,130,.9)']]) text(c, 'PUSH', 7.5 + o, 3.1 + o, 3.5, f, 600); };
  const nfc = c => { mm(c, 6, .8); c.strokeStyle = c.fillStyle = '#7d8187'; ring(c, 16.6, 14, 7.6, .7, TAU - .4); c.stroke(); ring(c, 16.6, 14, 4.4, -2.4, 2.6); c.stroke(); line(c, [[16.6, 3], [16.6, 25]]); c.stroke(); text(c, 'NFC', 16.6, 33, 6.4, '#7d8187', 700); };
  const press = c => { mm(c, 16); for (const [o, f] of [[.16, 'rgba(255,190,170,.8)'], [0, 'rgba(120,8,4,.95)']]) text(c, 'PRESS', 10 + o, 2.5 + o, 3.9, f, 600); };
  return {materials, hand(uk) {
    b.usb.paint(usb); b.usbc.paint(usbc); b.v12.paint(v12); b.pod.paint(pod); b.push.paint(push); b.nfc.paint(nfc); b.press.paint(press);
    for (const t of [b.push, b.press]) { t.repeat.x = uk ? -1 : 1; t.offset.x = uk ? 1 : 0; }   // the other marks are on pieces in node `centre`, which is never mirrored
  }};
};
