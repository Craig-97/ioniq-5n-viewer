// Materials of the pillars, roof and rear seats. kit: the drawing and fabric helpers of ../cabin.js.
// Returns materials (by the names used in the model), and hand(uk): draw again for right-hand drive (uk = true: whatever is written must be drawn mirrored).
export default kit => {
  const {T, lin, std, k, n2, hide, perf, pile, grain, relief, noise, board, print, text, line, ring, aniso, TAU} = kit;
  // Lining cloth: fine crosswise ribs of short loops, as on the headliner and visors.
  const loop = relief(128, 9.6, (u, v) => { const r = v * 6, row = Math.floor(r), c = u * 6 + (row % 2) * .5; return Math.pow(Math.abs(Math.sin(r * Math.PI)), .7) * (.55 + .45 * Math.abs(Math.sin(c * Math.PI))) + noise(u, v, 32) * .45; }, 1.3, aniso, h => .60 + .34 * h);
  const strap = relief(64, 7.2, (u, v) => { const x = u * 4, y = v * 4 + (Math.floor(x) % 2 ? x % 1 : 1 - x % 1) * .9; return Math.pow(Math.abs(Math.sin(x * Math.PI)), .6) * .8 + .5 * Math.abs(Math.sin(y * Math.PI)); }, 1.4, aniso, h => .62 + .3 * h);
  const suede = relief(256, 44, (u, v) => noise(u, v, 128) * .8 + noise(u, v, 40) * .5 + noise(u, v, 7) * .9, 1.5, aniso, h => .62 + .26 * h);
  const nap = (() => { const holes = perf.map, c = suede.normalMap; return {normalMap: perf.normalMap, map: holes, normalScale: n2(.75)}; })();
  const metal = (v, r, o = {}) => std({color: lin(v, v * 1.01, v * 1.03), metalness: 1, roughness: r, ...o});
  const sheet = board(1024, 1024, aniso);
  // name: x, y, w, h, the same table as SHEET in body.py
  const at = {sos: [0, 0, 300, 160], airbag: [0, 170, 608, 148], k0: [0, 330, 288, 208], k1: [300, 330, 264, 208], k2: [576, 330, 288, 208], k3: [0, 550, 264, 208], visor: [310, 546, 640, 474], abag: [640, 0, 320, 70], tether: [640, 80, 300, 120], vmark: [0, 780, 240, 60], press: [640, 210, 200, 90], tyre: [0, 860, 300, 150]};
  const ink = '#d9dee3';
  const bulb = (c, x, y, s) => { ring(c, x, y, 13 * s, 2.45, .7 + TAU); c.lineTo(x + 6 * s, y + 20 * s); c.lineTo(x - 6 * s, y + 20 * s); c.closePath(); c.stroke(); line(c, [[x - 5 * s, y + 26 * s], [x + 5 * s, y + 26 * s]]); c.stroke(); for (let i = 0; i < 5; i++) { const a = Math.PI + i * Math.PI / 4; line(c, [[x + 19 * s * Math.cos(a), y + 19 * s * Math.sin(a)], [x + 26 * s * Math.cos(a), y + 26 * s * Math.sin(a)]]); c.stroke(); } };
  const draw = {
    sos: (c, w, h) => text(c, 'SOS', w / 2, h / 2 + 4, 104, '#fff', 700),
    airbag: (c, w, h) => { text(c, 'PASSENGER', w * .36, h * .33, 46, '#b9774a', 600); text(c, 'AIR BAG', w * .36, h * .70, 46, '#b9774a', 600); c.strokeStyle = '#b9774a'; c.lineWidth = 5; ring(c, w * .78, h * .38, 27); c.stroke(); ring(c, w * .775, h * .30, 7); c.stroke(); line(c, [[w * .775, h * .40], [w * .775, h * .52]]); c.stroke(); text(c, 'ON', w * .78, h * .78, 34, '#b9774a', 600); },
    k0: (c, w, h) => { bulb(c, w / 2, h / 2 - 8, 1.7); }, k2: (c, w, h) => { bulb(c, w / 2, h / 2 - 8, 1.7); },
    k1: (c, w, h) => { c.strokeRect(w / 2 - 44, h / 2 - 30, 88, 62); line(c, [[w / 2, h / 2 - 30], [w / 2, h / 2 + 32]]); c.stroke(); text(c, 'DOOR', w / 2, h / 2 + 62, 34, ink, 600); },
    k3: (c, w, h) => { bulb(c, w / 2 - 34, h / 2 - 8, 1.4); bulb(c, w / 2 + 40, h / 2 - 8, 1.4); c.fillStyle = '#ff9a3c'; ring(c, w - 30, 30, 9); c.fill(); },
    visor: (c, w, h) => {      // the airbag warning: yellow head, white field with pictures and lines of small print
      c.fillStyle = '#dcdad3'; c.fillRect(0, 0, w, h); c.fillStyle = '#dba81c'; c.fillRect(0, 0, w, 118); c.fillStyle = '#17181a'; line(c, [[56, 98], [100, 20], [144, 98]], true); c.fill(); text(c, '!', 100, 70, 54, '#dba81c', 800); text(c, 'AIRBAG', 330, 64, 84, '#17181a', 800);
      c.strokeStyle = '#17181a'; c.lineWidth = 4; c.strokeRect(14, 132, 250, 326); c.strokeStyle = '#b8201b'; c.lineWidth = 18; ring(c, 139, 295, 104); c.stroke(); line(c, [[66, 222], [212, 368]]); c.stroke();
      c.strokeStyle = '#17181a'; c.lineWidth = 9; ring(c, 152, 246, 19); c.stroke(); line(c, [[142, 270], [118, 330], [176, 346]]); c.stroke(); line(c, [[100, 232], [84, 350], [184, 372]]); c.stroke();
      ring(c, 330, 188, 24); c.stroke(); line(c, [[322, 214], [302, 292], [386, 306], [398, 360]]); c.stroke(); c.lineWidth = 14; line(c, [[284, 170], [286, 306], [386, 326]]); c.stroke(); c.lineWidth = 7; ring(c, 420, 230, 34); c.stroke();
      c.fillStyle = '#4a4c50'; for (let i = 0; i < 13; i++) c.fillRect(i < 7 ? 474 : 284, 146 + i * 24, i < 7 ? [148, 130, 142, 96, 148, 136, 120][i] : [330, 318, 300, 336, 250, 180][i - 7], 9); },
    abag: (c, w, h) => { c.globalAlpha = .34; text(c, 'AIR BAG', w / 2, h / 2 + 3, 52, '#aeb2b8', 600); },
    tether: (c, w, h) => { c.lineWidth = 6; ring(c, w / 2 - 30, 26, 11); c.stroke(); line(c, [[w / 2 - 32, 42], [w / 2 - 14, 72], [w / 2 + 34, 74]]); c.stroke(); line(c, [[w / 2 - 56, 24], [w / 2 - 30, 80]]); c.stroke(); text(c, 'TOP TETHER', w / 2, 104, 30, ink, 700); },
    vmark: () => {}, press: (c, w, h) => { c.globalAlpha = .8; text(c, 'PRESS', w / 2, h / 2 + 3, 50, '#ffd9cf', 700); }, tyre: () => {},
  };
  return {
    materials: {
      roof_cloth: k(.056, .97, {...loop, normalScale: n2(.55), side: T.DoubleSide}), visor_cloth: k(.050, .95, {...loop, normalScale: n2(.6), side: T.DoubleSide}), trim_cloth: k(.058, .92, {...loop, normalScale: n2(.5), side: T.DoubleSide}),
      trim_low: k(.038, .62, {...grain, normalScale: n2(.55), side: T.DoubleSide}), trim_black: k(.010, .46), trim_vane: k(.008, .3), trim_gloss: k(.005, .12), trim_satin: metal(.46, .30),
      roof_chrome: metal(.72, .16), roof_dark: metal(.055, .24), roof_satin: std({color: lin(.115, .117, .121), metalness: .55, roughness: .46}), roof_gloss: k(.005, .13), hard_roof: k(.030, .6, {...grain, normalScale: n2(.35)}),
      sos_red: std({color: lin(.50, .018, .022), roughness: .38, emissive: lin(.10, .002, .003)}), sos_lid: new T.MeshPhysicalMaterial({color: 0xffffff, transparent: true, opacity: .12, roughness: .06, depthWrite: false}), lamp_lens: k(.42, .28),
      rear_lea: k(.036, .47, hide(80, .75)), rear_alc: k(.042, .97, nap), rear_carpet: k(.026, 1, {...pile, normalScale: n2(.9), side: T.DoubleSide}),
      belt: k(.080, .62, {...strap, normalScale: n2(.8), side: T.DoubleSide}), belt_red: std({color: lin(.62, .032, .022), roughness: .42}),
      seal_cloth: k(.044, .92, {side: T.DoubleSide}), mirror_rim: metal(.20, .30), seal_band: k(.016, .75, {side: T.DoubleSide}), dec_roof: print(sheet, .72),
    },
    hand(uk) {
      sheet.paint(c => { for (const [n, [x, y, w, h]] of Object.entries(at)) { c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); if (uk) { c.translate(x + w, y); c.scale(-1, 1); } else c.translate(x, y); c.strokeStyle = c.fillStyle = ink; c.lineWidth = 5; draw[n](c, w, h); c.restore(); } });
    },
  };
};
