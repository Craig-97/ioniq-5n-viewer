// Sets the scanned objects out: beside vans, lorries and awnings, along the walls of the buildings, under trees and in the rough grass.   node src/dress/place.mjs  ->  assets/dress.json
// Seeded, so the same every time. Nothing stands in front of a door, a window, on a road marking lane or closer than its own size to anything else.
import fs from 'fs'; import {ground, lap, buf} from '../../test/setup.mjs'; import {Walls} from '../../js/world.js';
const A = new URL('../../assets/', import.meta.url), J = f => JSON.parse(fs.readFileSync(new URL(f, A))), pit = J('pit.json'), roam = J('roam.json'), barriers = JSON.parse(fs.readFileSync(new URL('../../barriers.json', import.meta.url)));
const db = fs.readFileSync(new URL('dress.bin', A)), H = JSON.parse(db.subarray(4, 4 + db.readUInt32LE(0))), M = Object.fromEntries(H.map((h, i) => [h.name, {...h, i}])), dv = new DataView(buf), C = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 12, dv.getUint32(4, true))));
const W = new Walls(barriers, pit, roam), solid = [], out = [], o = {}, taken = new Map(); let seed = 77; const R = () => (seed = seed * 16807 % 2147483647) / 2147483647, U = (a, b) => a + (b - a) * R(), pick = a => a[Math.floor(R() * a.length)];
const free = (x, z, r) => { for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const t of taken.get((Math.floor(x / 4) + i) * 1e4 + Math.floor(z / 4) + j) || []) if (Math.hypot(t[0] - x, t[1] - z) < t[2] + r) return false; return true; }, take = (x, z, r) => { const k = Math.floor(x / 4) * 1e4 + Math.floor(z / 4); if (!taken.has(k)) taken.set(k, []); taken.get(k).push([x, z, r]); };
const wallAway = (x, z) => { let d = 9; for (const s of W.near(x, z)) { const t = Math.max(0, Math.min(s.l, (x - s.ax) * s.tx + (z - s.az) * s.tz)); d = Math.min(d, Math.hypot(s.ax + s.tx * t - x, s.az + s.tz * t - z)); } return d; };
const lapAway = (x, z) => { let b = 1e9; for (let i = 0; i < lap.n; i += 3) b = Math.min(b, Math.hypot(lap.D[i * 8] - x, lap.D[i * 8 + 2] - z)); return b; };
// yaw: front (z of the model) towards (sin, cos)
function put(name, x, z, yaw, {s = 1, y = 0, gap = 0, grass = false, wall = .02, hard = true, r, tilt = 0, on = null} = {}) {
  const m = M[name]; if (!m) throw name; r ??= Math.min(.9, Math.max(m.hi[0] - m.lo[0], m.hi[2] - m.lo[2]) * .5 * s); const g = ground.at(x, z, o); if (!Number.isFinite(g.y)) return false; const soft = g.kind === 3; if (grass !== null && soft !== grass) return false;
  if (!on) { if (!free(x, z, r + gap) || wallAway(x, z) < wall) return false; take(x, z, r); } const v = [m.i, x, g.y + y + (on ? on : 0), z, yaw, s, tilt].map((q, i) => i ? +q.toFixed(3) : q); out.push(v);
  if (hard && !on && m.hi[1] * s > .3 && y < .5) { const a = m.lo[0] * s, b = m.hi[0] * s, c = tilt ? a : m.lo[2] * s, d = tilt ? b : m.hi[2] * s, S = Math.sin(yaw), K = Math.cos(yaw), P = [[a, c], [b, c], [b, d], [a, d], [a, c]].map(([u, w]) => [+(x + u * K + w * S).toFixed(2), +(z - u * S + w * K).toFixed(2)]); solid.push({name: 'dress', h: +(m.hi[1] * s).toFixed(2), p: P}); } return true;
}
const P = C.parked.map(([k, c, x, y, z, yaw]) => ({k, x, z, yaw})), HALF = {'lorry-a': [8.3, 1.3], 'lorry-b': [8.3, 1.3], 'lorry-c': [8.3, 1.3], awning: [3, 3], boxtrailer: [2.6, 1.1], cartrailer: [2.6, 1.1], 'mercedes-sprinter': [3, 1.05], shelter: [3, 2], picnic: [1, 1], booth: [1.2, 1.2]};
for (const p of P) { const [l, w] = HALF[p.k] || [2.2, .95], c = Math.cos(p.yaw), s = Math.sin(p.yaw); for (let t = -l + w; t <= l - w + .01; t += Math.max(.5, w * .8)) take(p.x + c * t, p.z + s * t, w + .05); }
const holes = C.fixed.map(([k, c, x, y, z, yaw, w, h]) => ({k, x, z, w: w || 1, h, y}));
let n0 = 0;
// ---- people who came with a van: tools, fuel, wheels, somewhere to sit
const LOOSE = [['metal_tool_chest', 3], ['metal_toolbox', 3], ['tool_cart', 2], ['plastic_jerrycan', 4], ['metal_jerrycan_green', 2], ['metal_jerrycan', 4], ['plastic_crate_01', 3], ['plastic_crate_02', 4], ['cardboard_box_01', 2], ['trashbag', 1], ['folding_wooden_stool', 4], ['plastic_monobloc_chair_01', 5], ['old_tyre', 5], ['small_lpg_tank', 1], ['hand_truck', 1], ['wooden_crate_02', 1]].flatMap(([n, k]) => Array(k).fill(n));
for (const p of P) {
  const big = /lorry|awning|boxtrailer/.test(p.k), van = /sprinter|cartrailer/.test(p.k); if (!big && !van || !big && R() > .72) continue; const [l, w] = HALF[p.k], c = Math.cos(p.yaw), s = Math.sin(p.yaw);
  for (const side of big ? [-1, 1] : [R() < .5 ? -1 : 1]) { const n = Math.floor(U(3, big ? 9 : 7)), mid = U(-l * .6, l * .2); for (let i = 0; i < n; i++) { const t = mid + U(-1.6, 1.6), q = side * (w + U(.35, 1.15)), x = p.x + c * t - s * q, z = p.z + s * t + c * q; let k = pick(LOOSE); const face = Math.atan2(-s * side, c * side) + U(-.5, .5);
    if (k === 'old_tyre') { const m = 1 + Math.floor(R() * 3.6), a = U(0, 6); if (free(x, z, .36) && wallAway(x, z) > .4) { let g = 0; for (let j = 0; j < m; j++) { if (j === 0) { if (!put(k, x, z, a, {tilt: 1, r: .32, wall: .35, grass: null})) break; } else put(k, x + U(-.03, .03), z + U(-.03, .03), a + j, {tilt: 1, on: j * .166, grass: null}); } } }
    else if (put(k, x, z, face, {wall: .45, grass: null}) && /crate_0[12]$/.test(k) && k[0] === 'p' && R() < .5) put(k, x, z, face + U(-.12, .12), {on: M[k].hi[1] * .93, grass: null}); } }
}
console.log('by vans', out.length - n0); n0 = out.length;
// ---- along the walls of buildings
const poly = (p, x, z) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > z) !== (p[j][1] > z) && x < (p[j][0] - p[i][0]) * (z - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
const BUILT = /Cafe$|assembly|Office|Bistro|Control|Centre|Admin|toilets|garage row|Scrut|workshop|shed|^store|building|Timekeepers|hut/;
for (const w of pit.walls.filter(w => BUILT.test(w.name) && Math.hypot(w.p[0][0] - w.p.at(-1)[0], w.p[0][1] - w.p.at(-1)[1]) < .1)) {
  const cafe = /Cafe|Bistro|Office|Admin|Media/.test(w.name), work = /garage|shed|store|workshop|Scrut|Kart|building/.test(w.name);
  for (let i = 0; i + 1 < w.p.length; i++) { const [ax, az] = w.p[i], [bx, bz] = w.p[i + 1], l = Math.hypot(bx - ax, bz - az); if (l < 2.2) continue; const tx = (bx - ax) / l, tz = (bz - az) / l; let nx = -tz, nz = tx; if (poly(w.p, (ax + bx) / 2 + nx * .3, (az + bz) / 2 + nz * .3)) { nx = -nx; nz = -nz; }
    const yaw = Math.atan2(nx, nz), at = (t, d) => [ax + tx * t + nx * d, az + tz * t + nz * d], shut = (x, z, r, only) => holes.some(h => (only ? only.test(h.k) : true) && Math.hypot(h.x - x, h.z - z) < h.w / 2 + r);
    const stand = (k, t, opt = {}) => { const m = M[k], [x, z] = at(t, -m.lo[2] * (opt.s || 1) + (opt.off ?? .04)); if (shut(x, z, (m.hi[0] - m.lo[0]) / 2 + (m.hi[1] > 1 ? .15 : .1) + (opt.d || 0), m.hi[1] < .95 ? /door|roller/ : null)) return false; return put(k, x, z, yaw + (opt.a || 0), {wall: .02, grass: null, ...opt}); };
    for (let t = U(.8, 7); t < l - .8; t += U(3, cafe ? 11 : 8.5)) { const r = R();
      if (cafe && r < .34) stand('planter_box_01', t); else if (cafe && r < .46) stand(pick(['metal_trash_can_b', 'utility_box_01']), t);
      else if (r < (cafe ? .52 : .15)) { const k = pick(['metal_trash_can_a', 'metal_trash_can_b']); if (stand(k, t, {a: U(-1, 1)})) { if (R() < .5) stand(pick(['metal_trash_can_b', 'trashbag']), t + .85, {a: U(-1, 1)}); if (R() < .2) stand('trashbag', t - .75, {a: U(-2, 2)}); } }
      else if (r < (cafe ? .60 : .24)) { if (stand('propane_tank', t, {off: .08})) { stand('propane_tank', t + .4, {off: .08, a: U(-3, 3)}); if (R() < .5) stand('small_lpg_tank', t + .86, {off: .08}); } }
      else if (r < (cafe ? .67 : .32)) stand(pick(['utility_box_01', 'utility_box_02']), t); else if (r < (cafe ? .76 : .41)) stand(pick(['exterior_aircon_unit_a', 'exterior_aircon_unit_b']), t, {off: .05});
      else if (work && r < .90) { const k = pick(['Barrel_01', 'barrel_03', 'tool_cart', 'industrial_storage_cart', 'wooden_crate_02', 'hand_truck', 'ladder_sectioned_01', 'old_tyre', 'old_tyre', 'plastic_crate_02', 'plastic_broom']); if (k === 'old_tyre') { const [x, z] = at(t, .36); if (!shut(x, z, .5, /door|roller/) && put(k, x, z, U(0, 6), {tilt: 1, r: .32, wall: .2, grass: null})) { const m = Math.floor(U(1, 6)); for (let j = 1; j < m; j++) put(k, x + U(-.03, .03), z + U(-.03, .03), U(0, 6), {tilt: 1, on: j * .166, grass: null}); } } else if (k === 'ladder_sectioned_01') stand(k, t, {off: .1}); else if (stand(k, t, {a: k[0] === 'w' ? Math.PI / 2 : U(-.12, .12), off: k[0] === 'w' ? .3 : .08}) && /arrel/.test(k)) for (let j = 1; j < U(1, 4); j++) stand(pick(['Barrel_01', 'barrel_03']), t + j * .68, {off: U(.06, .2), a: U(0, 6)}); }
      else if (r < .95) stand('plastic_crate_01', t, {off: .06}); }
    // up on the wall
    if (l > 5 && w.h > 2.4) for (const k of ['power_box_01', 'garden_hose_wall_mounted_01', 'security_camera_02.0']) if (R() < (k[0] === 's' ? .28 : .18)) { const t = U(1, l - 1), [x, z] = at(t, k[0] === 's' ? .17 : .05), y = k[0] === 's' ? Math.min(3.1, w.h - .55) : 1.05; if (!shut(x, z, .45)) put(k, x, z, yaw, {y, on: 1e-4, grass: null, hard: false}); }
  }
}
console.log('by walls', out.length - n0); n0 = out.length;
// ---- under the trees and in the rough: ferns, stones, stumps, fallen branches
const T_ = roam.trees; for (const [x, z] of T_) { if (R() > .5) continue; const n = Math.floor(U(1, 4)); for (let i = 0; i < n; i++) { const a = U(0, 6.3), d = U(.7, 3.4), X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; if (lapAway(X, Z) < 13) continue; const r = R(); if (r < .72) put(pick(['fern_02.0', 'fern_02.1', 'fern_02.2', 'fern_02.3']), X, Z, U(0, 6.3), {s: U(.9, 1.7), grass: true, hard: false, y: -.02}); else if (r < .88) put(pick(['dry_branches_medium_01.0', 'dry_branches_medium_01.1', 'dry_branches_medium_01.2']), X, Z, U(0, 6.3), {s: U(.9, 1.8), grass: true, hard: false, y: -.02}); else if (r < .97) put('rock_07', X, Z, U(0, 6.3), {s: U(1, 2.6), grass: true, hard: false, y: -.05}); else put('tree_stump_01', X, Z, U(0, 6.3), {s: U(.5, .8), grass: true, y: -.06}); } }
console.log('under trees', out.length - n0); n0 = out.length;
for (let i = 0; i < 900; i++) { const x = U(-330, 420), z = U(-200, 480); if (ground.at(x, z, o).kind !== 3 || lapAway(x, z) < 24 || wallAway(x, z) < 1.5) continue; if (R() < .16) put(pick(['rock_moss_set_01.0', 'rock_moss_set_01.1', 'rock_moss_set_01.2']), x, z, U(0, 6.3), {s: U(.22, .6), grass: true, y: -.12}); else put('rock_07', x, z, U(0, 6.3), {s: U(.8, 2.4), grass: true, hard: false, y: -.05}); }
console.log('in the rough', out.length - n0); n0 = out.length;
// ---- covers in the hard ground
for (let i = 0; i < 400; i++) { const x = U(-230, 200), z = U(-170, 20), g = ground.at(x, z, o); if (g.kind === 3 || lapAway(x, z) < 14 || wallAway(x, z) < 1.2 || !free(x, z, 9)) continue; put('water_manhole_cover', x, z, U(0, 6.3), {grass: false, hard: false, y: -.0585, r: .4, gap: 8}); }
// ---- the walls of tyres (src/knockhill/roam_props.py) up close: a scanned tyre over each modelled one
{ const T = M.old_tyre, L = JSON.parse(fs.readFileSync(new URL('../knockhill/data/heaps.json', import.meta.url))); for (const [x, y, z, r] of L) out.push([T.i, x, +(y - .006).toFixed(3), z, +U(0, 6.28).toFixed(2), +(r * 1.045 / .3).toFixed(3), 2]); }
console.log('covers', out.length - n0, 'all', out.length, 'solid', solid.length); fs.writeFileSync(new URL('dress.json', A), JSON.stringify({list: out, walls: solid}));
const cnt = {}; for (const v of out) cnt[H[v[0]].name] = (cnt[H[v[0]].name] || 0) + 1; console.log(JSON.stringify(cnt));
