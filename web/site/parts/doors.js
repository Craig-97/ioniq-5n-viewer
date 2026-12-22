// Materials of the doors. kit: the drawing and fabric helpers of ../cabin.js.
// Returns materials (by the names used in the model), and hand(uk): draw again for right-hand drive (uk = true: whatever is written must be drawn mirrored).
export default kit => {
  const {T, lin, std, k, n2, hide, relief, noise, board, print, text, line, ring, grain, aniso, TAU} = kit;
  // Woven cover of the speaker panel and the edge of the armrest: fine ribs crossed by a slanting thread. Hard trims: a tight, sand-like skin.
  const cloth = relief(192, 13.2, (u, v) => { const x = u * 12, y = v * 12, o = Math.floor(y) % 2, a = Math.abs(Math.sin((x + o * .5) * Math.PI)), b = Math.abs(Math.sin(y * Math.PI)); return Math.pow(a, .6) * Math.pow(b, .7) * 1.1 + noise(u, v, 48) * .35; }, 1.5, aniso, h => .56 + .34 * h);
  const sand = relief(256, 30, (u, v) => noise(u, v, 120) * .7 + noise(u, v, 60) * .5, .8, aniso);
  const speck = relief(256, 64, (u, v) => noise(u, v, 110) * .5 + noise(u, v, 40) * .4, .5, aniso, h => .72 + .30 * h);
  const boards = {sw: board(800, 1600, aniso), chk: board(1100, 38, aniso), grille: board(1024, 1024, aniso), bose: board(336, 84, aniso), tw: board(256, 256, aniso), glow: board(128, 64, 1)};
  const materials = {
    door_roll: k(.034, .66, hide(70, .5)), door_arm: k(.032, .62, hide(70, .55)), door_panel: k(.030, .82, {...sand, normalScale: n2(.55)}), door_low: k(.026, .78, {...sand, normalScale: n2(.6)}),
    door_strip: k(.046, .74, {...speck, normalScale: n2(.5)}), door_weave: k(.050, .93, {...cloth, normalScale: n2(.8)}), door_hard: k(.030, .7, {...grain, normalScale: n2(.3)}),
    door_rim: k(.034, .5), door_key: k(.013, .38), door_bowl: k(.010, .36), door_pull: std({color: lin(.055, .056, .060), metalness: .8, roughness: .3}),
    door_ring: std({color: lin(.012, .115, .33), roughness: .24, metalness: .1, emissive: lin(.006, .055, .19), emissiveIntensity: .7}), door_grille: std({map: boards.grille, roughness: .62}),
    mirror_cap: std({color: lin(.026, .066, .15), metalness: .1, roughness: .42}), mirror_shell: new T.MeshPhysicalMaterial({color: lin(.005, .005, .0055), roughness: .12, specularIntensity: .5}),
    door_seal: k(.010, .55), door_frame: k(.014, .5),
    dec_doorsw: print(boards.sw, .95), dec_doorchk: print(boards.chk, .45), dec_doorbose: print(boards.bose, .7), dec_doortw: print(boards.tw, 1), dec_doorglow: std({color: lin(0, 0, 0), roughness: 1, emissive: lin(1, 1, 1), emissiveMap: boards.glow, emissiveIntensity: .1, transparent: true, depthWrite: false, alphaMap: null, map: boards.glow, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2}),
  };
  const ink = '#eef3f8';
  // One picture for the three switch units, 8 px to the mm: driver 50 x 200 mm on the left, front passenger and rear 25 x 85 mm.
  const win = (c, x, y, s, up) => { c.save(); c.translate(x, y); c.scale(s, s); c.lineWidth = .55; line(c, [[-4.2, 2.6], [-4.2, .2], [-1.2, -2.6], [4.2, -2.6], [4.2, 2.6]], true); c.stroke(); if (!up) c.fillRect(-4.2, .6, 8.4, 2); if (up) for (const d of [-1, 1]) { line(c, [[-.9, d * 1.5 - .9 + .4], [0, d * 1.5 - .9 + .4 + d * .8], [.9, d * 1.5 - .9 + .4]]); c.stroke(); } c.restore(); };
  const lock = (c, x, y, open) => { c.lineWidth = .55; c.strokeRect(x - 2.6, y - .6, 5.2, 3.4); c.beginPath(); c.arc(x + (open ? 1.4 : 0), y - .8, 1.6, Math.PI, TAU); c.stroke(); c.fillRect(x - .3, y + .4, .6, 1.4); };
  const inField = (c, uk, x, y, w, h, fn) => { c.save(); c.scale(8, 8); c.translate(x + w / 2, y + h / 2); if (uk) c.scale(-1, 1); c.beginPath(); c.rect(-w / 2, -h / 2, w, h); c.clip(); c.fillStyle = c.strokeStyle = ink; fn(); c.restore(); };
  function switches(c, w, h, uk) {
    inField(c, uk, 0, 0, 50, 200, () => {
      const cut = p => { c.lineWidth = .7; c.strokeStyle = '#000'; line(c, p); c.stroke(); c.lineWidth = .25; c.strokeStyle = 'rgba(150,158,170,.5)'; line(c, p.map(([a, b]) => [a + .1, b + .5])); c.stroke(); c.strokeStyle = ink; };
      cut([[-24, -81.4], [24, -81.4]]); cut([[-24, -54], [-15, -54]]); cut([[15, -54], [24, -54]]); cut([[0, -36.6], [0, -21]]); cut([[0, 11], [0, 30]]); cut([[0, 57.6], [0, 76.5]]);
      c.fillStyle = '#000'; c.beginPath(); c.roundRect(-6.2, -79.6, 12.4, 4, .8); c.fill(); c.fillStyle = ink;
      c.lineWidth = .55; c.beginPath(); c.roundRect(-3.4, -91.6, 6.8, 3.6, 1.6); c.stroke(); c.beginPath(); c.arc(2.6, -87.4, 2, -.4, 2.2); c.stroke(); line(c, [[-3.4, -87], [-3.4, -88.6]]); c.stroke();
      text(c, 'L', -13.6, -73.4, 4.4, ink, 700); text(c, 'R', 13.6, -73.4, 4.4, ink, 700);
      for (const a of [0, 1, 2, 3]) { c.save(); c.translate(0, -52); c.rotate(a * TAU / 4); line(c, [[0, -8.6], [1.3, -6.6], [-1.3, -6.6]], true); c.fill(); c.restore(); }
      lock(c, -16.6, -35.4, true); lock(c, 16.6, -35.4); c.fillStyle = '#ff7a2a'; c.fillRect(-10.2, -32.8, 1.7, 1.2); c.fillStyle = ink;
      win(c, -12, 18, .74, true); win(c, 11, 18, .74, true); win(c, -12, 66, .74); win(c, 11, 66, .74);
      win(c, -8.4, 90, .82); c.lineWidth = .45; line(c, [[-10, 88.8], [-7.2, 91]]); c.stroke(); c.lineWidth = .55; c.beginPath(); c.arc(-.2, 90, 2.6, Math.PI, TAU); c.lineTo(2.4, 92.4); c.lineTo(-2.8, 92.4); c.closePath(); c.stroke(); c.beginPath(); c.arc(-.2, 88.9, .75, 0, TAU); c.fill(); c.fillRect(-.8, 89.8, 1.2, 2.2); c.fillStyle = '#ff7a2a'; c.fillRect(9, 89.4, 1.7, 1.2);
    });
    inField(c, uk, 50, 0, 25, 85, () => win(c, 0, 25, .95));
    inField(c, uk, 75, 0, 25, 85, () => { win(c, 0, 28, .9); c.lineWidth = .7; line(c, [[-2.4, -24], [-1.4, -20], [2.6, -20]]); c.stroke(); for (const d of [-.2, 1.4, 3]) { c.beginPath(); c.arc(d, -23, 1, -1, 1); c.stroke(); } c.fillStyle = '#6d737c'; for (const d of [-3, 0]) { c.beginPath(); c.arc(-1.4, -31 + d, .5, 0, TAU); c.fill(); } });
  }
  function squares(c, w, h) { const s = w / 270.8; c.fillStyle = '#b9d6ec'; for (let i = 0; i < 28; i++) { c.fillRect(i * 9.87 * s, h / 2, 4.35 * s, 4.35 * s); if (i < 27) c.fillRect((i * 9.87 + 4.935) * s, h / 2 - 4.35 * s - 1, 4.35 * s, 4.35 * s); } }
  function grille(c, w) {   // 160 mm across, two fields of slots either side of a slanting bar
    const s = w / 160; c.fillStyle = '#17181a'; c.fillRect(0, 0, w, w); c.save(); c.scale(s, s); c.translate(80, 80);
    const field = (path, dir, off) => { c.save(); line(c, path, true); c.clip(); c.rotate(dir); for (let d = -120; d < 120; d += 3.25) { c.fillStyle = '#030303'; c.fillRect(-140, d + off, 280, 1.35); c.fillStyle = '#4a4f56'; c.fillRect(-140, d + off + 1.35, 280, .34); } c.restore(); };
    c.beginPath(); c.arc(0, 0, 75, 0, TAU); c.clip(); field([[-90, -58], [20.6, -65], [-28.6, 82], [-90, 82]], -.075, 0); field([[25, -90], [90, -90], [90, 90], [-31, 90]], 1.887, 0); c.restore();
  }
  function badge(c, w, h, uk) { c.save(); if (uk) { c.translate(w, 0); c.scale(-1, 1); } c.fillStyle = '#08090a'; c.beginPath(); c.moveTo(8, h - 6); c.lineTo(24, 14); c.lineTo(w - 6, 8); c.lineTo(w - 14, 28); c.lineTo(w - 44, 30); c.lineTo(w - 58, h - 6); c.closePath(); c.fill(); c.font = 'italic 900 62px Arial, Helvetica, sans-serif'; c.textAlign = 'center'; c.fillStyle = '#cfd4da'; c.save(); c.translate(w * .47, h * .82); c.scale(1.42, .92); c.fillText('BOSE', 0, 0); c.restore(); c.fillRect(w - 78, 14, 66, 10); c.restore(); }
  function tweeter(c, w) {   // three fields of ribs, each along one arm of a Y
    const s = w / 31.4; c.save(); c.scale(s, s); c.translate(15.7, 15.7); c.beginPath(); c.arc(0, 0, 15.5, 0, TAU); c.clip(); c.fillStyle = 'rgba(12,13,14,.92)'; c.fillRect(-16, -16, 32, 32);
    const arms = [78, 198, 318].map(a => -a * TAU / 360); arms.forEach((a, i) => { const b = arms[(i + 1) % 3]; c.save(); line(c, [[0, 0], [30 * Math.cos(a), 30 * Math.sin(a)], [40 * Math.cos((a + b + (b > a ? -TAU : 0)) / 2), 40 * Math.sin((a + b + (b > a ? -TAU : 0)) / 2)], [30 * Math.cos(b), 30 * Math.sin(b)]], true); c.clip(); c.rotate(b); c.fillStyle = '#50555b'; for (let d = -30; d < 30; d += 2.25) c.fillRect(-32, d - .45, 64, .95); c.restore(); }); c.restore();
  }
  function glow(c, w, h) { const d = c.createImageData(w, h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const u = i / (w - 1), v = j / (h - 1), o = (j * w + i) * 4; d.data.set([22, 74, 190, 78 * Math.pow(v, 2.6) * Math.pow(Math.sin(Math.PI * u), .7)], o); } c.putImageData(d, 0, 0); }
  return {materials, hand(uk) { boards.sw.paint(switches, uk); boards.chk.paint(squares); boards.grille.paint(grille); boards.bose.paint(badge, uk); boards.tw.paint(tweeter); boards.glow.paint(glow); }};
};
