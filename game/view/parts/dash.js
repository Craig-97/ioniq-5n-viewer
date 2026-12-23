// Materials of the dash, vents, screens and switches. kit: the drawing and fabric helpers of ../cabin.js.
// Returns materials (by the names used in the model), and hand(uk): draw again for right-hand drive (uk = true: whatever is written must be drawn mirrored).
export default kit => {
  const {T, lin, std, k, n2, hide, relief, noise, grain, board, print, text, line, ring, fan, heat, aniso, RACE, TAU} = kit;
  const step = T.MathUtils.smoothstep, plain = (r, g, b, metalness, roughness, o = {}) => std({color: lin(r, g, b), metalness, roughness, ...o});

  // ---------- surfaces
  // Outer band and lower pad: rows of small rounded bricks, every second row shifted by half.
  const bricks = relief(128, 7.2, (u, v) => { const y = v * 4, j = Math.floor(y), x = u * 2 + (j % 2) * .5, a = Math.abs((x % 1) - .5) * 2, b = Math.abs((y % 1) - .5) * 2; return (1 - step(a, .45, 1)) * (1 - step(b, .35, 1)) + noise(u, v, 32) * .12; }, 1.5, aniso, h => .80 + .20 * Math.min(1, h));
  // Driver's end of the display: grey cloth woven in fine rows.
  const cloth = relief(128, 9.6, (u, v) => { const y = v * 6, j = Math.floor(y), x = u * 6 + (j % 2) * .5, a = Math.sin((x % 1) * Math.PI), b = Math.sin((y % 1) * Math.PI); return b * (.6 + .4 * a) + noise(u, v, 48) * .5; }, 1.1, aniso, h => .80 + .16 * h);
  const ribs = relief(64, 3.4, (u, v) => .5 + .5 * Math.sin((u + v) * TAU), 1.3, aniso);
  const fine = relief(128, 17, (u, v) => Math.min(noise(u, v, 40), .6) * 1.4 + noise(u, v, 64) * .3, .9, aniso);
  const materials = {
    d_top: k(.040, .78, {...grain, normalScale: n2(.45)}), d_soft: k(.037, .64, hide(58, .42)), d_band: k(.041, .7, {...bricks, normalScale: n2(.8)}),
    d_hard: k(.026, .66, {...fine, normalScale: n2(.4)}), d_well: k(.020, .62), d_plate: k(.036, .62, {...fine, normalScale: n2(.3)}), d_dome: k(.022, .34),
    d_case: k(.024, .5), d_glass: plain(.012, .012, .0125, 1, .06), d_cloth: k(.062, .95, {...cloth, normalScale: n2(.8)}), d_dark: k(.007, .5), d_gloss: plain(.021, .021, .022, 1, .10),
    d_fin: plain(.135, .135, .138, .4, .42), d_shell: plain(.034, .033, .035, .6, .36), d_line: plain(.52, .53, .55, 1, .24), d_tab: plain(.034, .034, .036, .2, .5, {...ribs, normalScale: n2(.5)}),
    d_vane: k(.05, .55), d_cap: plain(.17, .17, .175, .5, .36), d_edge: plain(.13, .13, .14, 1, .3), d_key: plain(.040, .040, .042, .45, .40), d_btn: plain(.030, .030, .032, .3, .34), d_knurl: plain(.075, .075, .078, .7, .34),
    d_red: plain(.55, .012, .010, 0, .3, {emissive: lin(.75, .02, .015), emissiveIntensity: .9}),
  };

  // ---------- printed symbols, drawn in mm.  x1 = the driver's end of the sheet, z1 = its top; X, Y turn car mm into drawing mm.
  const INK = '#eef3f8', BLUE = '#a9c6ff', sheets = [];
  function sheet(name, x0, x1, z0, z1, s, draw, v) {
    const w = x1 - x0, h = z1 - z0, b = board(Math.round(w * s), Math.round(h * s), aniso); materials[name] = print(b, v);
    sheets.push(uk => { b.paint(c => { c.scale(b.image.width / w, b.image.height / h); c.lineWidth = .5; c.strokeStyle = c.fillStyle = INK; draw(c, x => uk ? x - x0 : x1 - x, z => z1 - z, uk); }); b.repeat.x = uk ? -1 : 1; b.offset.x = uk ? 1 : 0; });
  }
  const go = (c, pts, close) => { line(c, pts, close); c.stroke(); };
  // a small car from the side, 14 mm long
  const car = (c, x, y, s = 1) => { c.save(); c.translate(x, y); c.scale(s, s); c.beginPath(); c.moveTo(-7, 1.6); c.quadraticCurveTo(-7.2, -.4, -4.4, -.8); c.quadraticCurveTo(-1.6, -3.4, 1.6, -3.1); c.quadraticCurveTo(3.4, -2.9, 4.6, -1); c.quadraticCurveTo(7, -.6, 7, 1.6); c.stroke(); for (const d of [-4, 4]) { ring(c, d, 1.7, 1.25); c.stroke(); } go(c, [[-2.6, 1.7], [2.6, 1.7]]); c.restore(); };
  const tee = (c, x, y) => { ring(c, x, y, 2.6); c.stroke(); go(c, [[x - 2.4, y - .3], [x + 2.4, y - .3]]); go(c, [[x, y], [x, y + 2.4]]); };

  sheet('dec_ckeys', -162, 170, 589.6, 604.8, 6, (c, X, Y, uk) => {
    const y = Y(597.6), L = [['HOME', 71.4], ['MAP', 47.1], ['SEARCH', 22.6], [uk ? 'TRACK›' : '‹SEEK', -1.8], [uk ? '‹SEEK' : 'TRACK›', -26], ['MEDIA', -50.3], ['SETUP', -98.7], ['TUNE', -144.2]];
    for (const [s, x] of L) text(c, s, X(x), y, 4.5, INK, 600); text(c, '/VOL', X(119) + 1.2, y, 4.5, INK, 600);
    const p = X(119) - 6.4; c.lineWidth = .62; ring(c, p, y, 1.75, -.85, 4); c.stroke(); go(c, [[p, y - 2.6], [p, y - .7]]);
    c.lineWidth = .5; line(c, Array.from({length: 10}, (_, i) => { const r = i % 2 ? 1.15 : 2.6, a = i * TAU / 10 - TAU / 4; return [X(-74.7) + r * Math.cos(a), y + r * Math.sin(a)]; }), true); c.stroke();
  });
  sheet('dec_cclim', -150, 114, 551.5, 587.5, 6, (c, X, Y, uk) => {
    c.strokeStyle = BLUE; c.lineWidth = .5;
    text(c, 'CLIMATE', X(57.5), Y(577.4), 3.7, BLUE, 600); text(c, 'AUTO', X(36.7), Y(569.8), 4.2, BLUE, 600); text(c, 'TEMP', X(62), Y(562.6), 2.3, BLUE, 700); text(c, 'OFF', X(uk ? -3.8 : -6.9) , Y(562.1), 3.2, BLUE, 600);
    fan(c, X(-3.3), Y(577.1), 3.4); fan(c, X(uk ? -9.6 : -.6), Y(562.1), 2.5);
    const s = X(57) , q = Y(562); go(c, [[s - 1.2, q - 2.2], [s - .8, q + 1.8], [s + 1.8, q + 1.8]]); ring(c, s + 4.4, q, 2.1); c.stroke(); go(c, [[s + 2.4, q], [s + 6.4, q]]); go(c, [[s + 4.4, q], [s + 4.4, q + 2]]);
    const v = X(16.9), w = Y(569.6); c.beginPath(); c.moveTo(v - 3.8, w - 3.4); c.quadraticCurveTo(v - 1.8, w - 4.4, v + .2, w - 3.4); c.lineTo(v - .5, w - .9); c.lineTo(v - 3.1, w - .9); c.closePath(); c.stroke(); ring(c, v + 4, w - 2.6, .7); c.fillStyle = BLUE; c.fill(); go(c, [[v + 3.6, w - 1.2], [v + 2.2, w + 1.8], [v - .6, w + 3]]); go(c, [[v - 4, w + 1], [v - 1.6, w + 2.2]]);
    const f = X(-23.7), y = Y(569.6); c.beginPath(); c.moveTo(f - 3.9, y - 2); c.quadraticCurveTo(f, y - 4, f + 3.9, y - 2); c.lineTo(f + 2.5, y + 1.9); c.quadraticCurveTo(f, y + .9, f - 2.5, y + 1.9); c.closePath(); c.stroke(); heat(c, f, y + .6, 3.2);
    const r = X(-43.5); c.strokeRect(r - 3.2, y - 2.8, 6.4, 5); heat(c, r, y + .8, 3.2); car(c, X(-63.4), Y(569.9), .78); ring(c, X(-63.4), Y(570.8), .9, .5, 5.4); c.stroke();
    ring(c, X(-144.3) , Y(580.8), 1.2, -1.2, 2); c.stroke(); ring(c, X(-144.3) + 1.6, Y(580.8) + 1.4, 1.2, 2, 5.2); c.stroke();
    c.lineWidth = .6; for (const x of [77.2, -83.5]) { c.strokeStyle = '#ff4a3c'; go(c, [[X(x) - 2, Y(576.1)], [X(x), Y(577.9)], [X(x) + 2, Y(576.1)]]); c.strokeStyle = '#6f98ff'; go(c, [[X(x) - 2, Y(562.4)], [X(x), Y(560.6)], [X(x) + 2, Y(562.4)]]); }
    for (const [s, x] of [['20', 105.6], ['21', -110.4]]) { text(c, s, X(x) - 2, Y(574.9), 9.4, '#8fb6ee', 400, 'center', RACE); text(c, '.5', X(x) + 6, Y(573.3), 6, '#8fb6ee', 400, 'center', RACE); }
  }, .85);
  sheet('dec_cstart', -14, 14, -14, 14, 9, (c, X, Y) => ['EV', 'START', 'STOP'].forEach((s, i) => text(c, s, 14, 14 + (i - 1) * 4.7, 4.5, INK, 600)));
  sheet('dec_haz', -16, 16, -12, 20, 8, (c, X, Y) => { c.strokeStyle = '#ffd9d2'; for (const [s, l] of [[.70, .95], [.40, .8]]) { c.lineWidth = l; line(c, [[16, 20 - 16.9 * s], [16 + 14 * s, 20 + 8.4 * s], [16 - 14 * s, 20 + 8.4 * s]], true); c.stroke(); } });
  // the driver's small keys: headlamp level with its wheel, stability control off, tailgate, charge flap
  sheet('dec_dkeys', 556, 668, 589.4, 607.6, 9, (c, X, Y, uk) => {
    const y = Y(598.4); let x = X(646); c.beginPath(); c.arc(x + 2, y, 2.3, -TAU / 4, TAU / 4); c.closePath(); c.stroke(); for (const d of [-1.7, 0, 1.7]) go(c, [[x + .9, y + d], [x - 1.8, y + d + .9]]); for (const s of [-1, 1]) go(c, [[x - 2.4, y + s * 3.6], [x - 1.8, y + s * 2.6], [x - .6, y + s * 3.3]]);
    text(c, '2', X(633), Y(604.4), 2.7, INK, 600); text(c, '1', X(633), Y(600.4), 3.2, INK, 600); text(c, '0', X(633), Y(596), 3.2, INK, 600); c.fillRect(X(622.6) - 1.4, Y(598.3) - .4, 2.8, .8);
    x = X(604.8); c.beginPath(); c.moveTo(x - 1.9, y - 1.6); c.lineTo(x - 1.5, y - 4); c.quadraticCurveTo(x, y - 4.7, x + 1.5, y - 4); c.lineTo(x + 1.9, y - 1.6); c.closePath(); c.stroke(); go(c, [[x - 1.7, y - 2.8], [x + 1.7, y - 2.8]]); for (const s of [-1, 1]) go(c, [[x + s * 1.2, y - 1], [x + s * 2, y - .3], [x + s * 1, y + .4], [x + s * 1.8, y + 1.1]]); text(c, 'OFF', x, y + 3.6, 3, INK, 600);
    x = X(585); car(c, x - .4, y - 1.8, .72); go(c, [[x + 4.6, y - 2.6], [x + 5.8, y - 4.4], [x + 5.2, y - 5]]); text(c, 'HOLD', x, y + 3.4, 3, INK, 600);
    x = X(565); c.strokeRect(x - .4, y - 3.6, 4, 7); go(c, [[x + .6, y - 2.4], [x + 2.6, y - 2.4], [x + 2.6, y - .4], [x + .6, y - .4]], true); go(c, [[x - .4, y + 2.4], [x - 2, y + 2.4], [x - 2, y - .6], [x - 3, y - .6]]); go(c, [[x - 3.8, y - 2.4], [x - 2.2, y - 2.4], [x - 2.2, y - 1.2], [x - 3.8, y - 1.2]], true);
  });
  sheet('dec_dpanel', 556, 668, 554, 589.4, 8, (c, X, Y) => {
    text(c, 'AUTO', X(637.4), Y(577.3), 4.3, INK, 600); text(c, 'HOLD', X(637.4), Y(572.9), 4.3, INK, 600); const x = X(577), y = Y(572.4); c.lineWidth = .62; ring(c, x, y, 2.9); c.stroke(); text(c, 'P', x + .1, y + .1, 3.9, INK, 700); for (const s of [0, Math.PI]) { ring(c, x, y, 4.1, s - .72, s + .72); c.stroke(); }
  });
  return {materials, hand(uk) { for (const f of sheets) f(uk); }};
};
