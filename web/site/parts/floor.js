// Materials of the floor, mats and pedals. kit: the drawing and fabric helpers of ../cabin.js.
// Returns materials (by the names used in the model), and hand(uk): draw again for right-hand drive (uk = true: whatever is written must be drawn mirrored).
export default kit => {
  const {T, lin, std, k, n2, relief, noise, board, print, badge, aniso, TAU} = kit, step = T.MathUtils.smoothstep;
  // needle felt of the carpet; ribbed weave of the mats: cords 2.6 mm apart across the car, each a row of short loops
  const felt = relief(256, 46, (u, v) => noise(u, v, 128) + noise(u, v, 64) * .8 + noise(u, v, 12) * .3, 2.2, aniso, h => .42 + .36 * h);
  const cord = relief(256, 20.8, (u, v) => { const y = v * 8 + .10 * Math.sin(u * TAU * 3) + .08 * Math.sin(u * TAU * 7 + 1), r = Math.floor(y), f = y - r, a = Math.sin(Math.PI * f), x = u * 10 + (r % 2) * .5, loop = .72 + .28 * Math.sin(x * TAU); return Math.pow(a, .7) * loop + noise(u, v, 64) * .28; }, 2.3, aniso, h => .34 + .62 * Math.min(1, h));
  // binding of the mats: dark tape, 11 mm wide, two rows of red stitches 7.8 mm apart
  const cv = document.createElement('canvas'); cv.width = 128; cv.height = 192; const c = cv.getContext('2d'); c.fillStyle = '#2a2a2d'; c.fillRect(0, 0, 128, 192);
  for (let i = 0; i < 128; i += 8) { c.fillStyle = i % 16 ? '#242427' : '#303034'; c.fillRect(i, 0, 5, 192); }
  c.lineCap = 'round'; c.lineWidth = 15; for (const [y, o] of [[58, 0], [112, 34]]) for (const d of [-128, 0, 128]) { c.strokeStyle = '#141416'; c.lineWidth = 21; c.beginPath(); c.moveTo(o + d + 24, y + 3); c.lineTo(o + d + 90, y + 3); c.stroke(); c.strokeStyle = '#a8243a'; c.lineWidth = 13; c.beginPath(); c.moveTo(o + d + 24, y); c.lineTo(o + d + 90, y); c.stroke(); }
  const tape = new T.CanvasTexture(cv); Object.assign(tape, {wrapS: T.RepeatWrapping, wrapT: T.ClampToEdgeWrapping, colorSpace: T.SRGBColorSpace, anisotropy: aniso, flipY: false}); tape.repeat.set(2048 / 7.8, 1);
  const n = board(360, 156, aniso);
  const materials = {
    floor_carpet: k(.023, 1, {...felt, normalScale: n2(.9)}), mat_rib: k(.0225, 1, {...cord, normalScale: n2(1)}), mat_edge: std({map: tape, roughness: .95}), mat_pipe: std({color: lin(.36, .006, .022), roughness: .62}),
    pedal_rubber: k(.034, .6), pedal_satin: std({color: lin(.34, .345, .355), metalness: 1, roughness: .38}), pedal_arm: k(.010, .5), rest_rubber: k(.022, .62), rest_ledge: k(.034, .5), dec_floorn: print(n, .62),
  };
  return {materials, hand(uk) { n.paint((c, w, h) => { if (uk) { c.translate(w, 0); c.scale(-1, 1); } c.transform(1, 0, .136, 1, -.136 * h / 2, 0); badge(c, 13, 7, w - 26, '#d3d7de');
    const s = (w - 26) / 298, q = [[1226, 187], [1252, 200], [1203, 305], [1172, 305]]; c.beginPath(); q.forEach(([x, y], i) => c[i ? 'lineTo' : 'moveTo'](13 + (x - 958) * s, 7 + (y - 184) * s)); c.closePath(); c.fillStyle = '#060607'; c.fill(); c.lineWidth = 7; c.strokeStyle = '#d3d7de'; c.stroke(); }); }};
};
