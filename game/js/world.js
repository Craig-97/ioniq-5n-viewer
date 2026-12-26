// Everything that happens on track, without any drawing: walls, contact between cars, laps and sectors, traffic, races.
import {Weather} from './weather.js';
import {Car, IONIQ, ASSISTS} from './physics.js';
import {Line, Driver} from './driver.js';
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
// timing points: lap.R.sectors, for the full circuit those of its own timekeepers, metres after the line (TSL result sheets)
export class Walls {
  constructor(barriers, pit, roam) {
    this.seg = []; const cut = pit?.openings || [];
    const add = (w, solid) => { const P = w.p, X = P.map(q => q[0]), Z = P.map(q => q[1]), slim = w.name === 'shelter' || w.name === 'awning' || w.name === 'tree' || Math.hypot(Math.max(...X) - Math.min(...X), Math.max(...Z) - Math.min(...Z)) < 3.1; for (let i = 0; i + 1 < P.length; i++) { const [ax, az] = P[i], [bx, bz] = P[i + 1], mx = (ax + bx) / 2, mz = (az + bz) / 2, l = Math.hypot(bx - ax, bz - az); if (l < .02 || cut.some(o => inside(o, mx, mz))) continue; this.seg.push({ax, az, bx, bz, l, tx: (bx - ax) / l, tz: (bz - az) / l, soft: w.kind === 'tyre' ? .12 : .22, hard: solid || w.kind !== 'tyre', side: solid ? 0 : w.side, h: w.h || 1, slim}); } };
    const inside = (o, x, z) => o.x0 !== undefined ? x > o.x0 && x < o.x1 && z > o.z0 && z < o.z1 : o.p ? poly(o.p, x, z) : Math.hypot(x - o.x, z - o.z) < (o.r || 5);
    const poly = (p, x, z) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > z) !== (p[j][1] > z) && x < (p[j][0] - p[i][0]) * (z - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
    const own = pit?.walls?.length; for (const w of barriers.walls) if (!(own && w.name === 'pit')) add(w, false); for (const w of pit?.walls || []) add(w, true);
    if (roam) { for (const w of roam.walls) add(w, true); for (const [x, z, r] of roam.trees) { add({name: 'tree', h: 4, p: [[x - r, z - r], [x + r, z + r]]}, true); add({name: 'tree', h: 4, p: [[x - r, z + r], [x + r, z - r]]}, true); } }
    const S = this.S = 12, m = this.m = new Map(); this.seg.forEach(s => { const x0 = Math.floor((Math.min(s.ax, s.bx) - 4) / S), x1 = Math.floor((Math.max(s.ax, s.bx) + 4) / S), z0 = Math.floor((Math.min(s.az, s.bz) - 4) / S), z1 = Math.floor((Math.max(s.az, s.bz) + 4) / S); for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) { const k = x * 4096 + z; if (!m.has(k)) m.set(k, []); m.get(k).push(s); } });
  }
  near(x, z) { return this.m.get(Math.floor(x / this.S) * 4096 + Math.floor(z / this.S)) || NONE; }
  hit(c) {
    const list = this.near(c.p[0], c.p[2]); if (!list.length) return; const S = c.spec, R = c.R, hx = S.width / 2, hz = S.length / 2, px = c.p[0], pz = c.p[2], lx = R[0], lz = R[6], fx = R[2], fz = R[8], off = c.b - c.a > 0 ? 0 : 0;
    for (const s of list) {
      const nx = -s.tz, nz = s.tx, dc = (px - s.ax) * nx + (pz - s.az) * nz, sg = dc < 0 ? -1 : 1, T = (px - s.ax) * s.tx + (pz - s.az) * s.tz; if (Math.abs(dc) > 3.2 || T < -3 || T > s.l + 3) continue; let deep = 0, rx = 0, rz = 0, n = 0;
      for (let i = 0; i < 6; i++) { const u = i % 2 ? -hx : hx, w = i < 2 ? hz + off : i < 4 ? -hz + off : 0, x = u * lx + w * fx, z = u * lz + w * fz, X = px + x - s.ax, Z = pz + z - s.az, t = X * s.tx + Z * s.tz; if (t < -.05 || t > s.l + .05) continue; const d = (X * nx + Z * nz) * sg - .06; if (d < 0 && d > -2.2) { n++; if (d < deep) { deep = d; rx = x; rz = z; } } }
      if (n) this.bounce(c, rx, rz, nx * sg, nz * sg, -deep, s);
      else for (const [ex, ez] of [[s.ax, s.az], [s.bx, s.bz]]) { const X = ex - px, Z = ez - pz, u = X * lx + Z * lz, w = X * fx + Z * fz, a = hx - Math.abs(u), b = hz - Math.abs(w); if (a > 0 && b > 0) { const k = a < b ? [-lx * Math.sign(u), -lz * Math.sign(u), a] : [-fx * Math.sign(w), -fz * Math.sign(w), b]; this.bounce(c, X, Z, k[0], k[1], k[2], s); } }
    }
  }
  bounce(c, rx, rz, nx, nz, deep, s) {
    const m = Math.min(deep, .25); c.p[0] += nx * m; c.p[2] += nz * m; const vn = c.pointV(rx, rz, nx, nz); if (vn >= 0) return; const J = -(1 + s.soft) * vn / c.soft(rx, rz, nx, nz), tx = -nz, tz = nx, vt = c.pointV(rx, rz, tx, tz), Jt = clamp(-vt / c.soft(rx, rz, tx, tz), -(s.hard ? .22 : .42) * J, (s.hard ? .22 : .42) * J);
    c.kick(rx, -.15, rz, nx * J + tx * Jt, 0, nz * J + tz * Jt); c.hit = Math.max(c.hit, -vn); c.hitAt = [rx, rz]; c.dent(rx, rz, nx, nz, -vn, s.hard ? 1 : .7); if (Math.abs(vt) > 3) c.rub = Math.max(c.rub || 0, Math.abs(vt));
  }
}
const NONE = [];
export function collide(a, b) {
  const dx = b.p[0] - a.p[0], dz = b.p[2] - a.p[2]; if (dx * dx + dz * dz > 30 || Math.abs(a.p[1] - b.p[1]) > 2) return false; const A = a.spec, B = b.spec; let best = 1e9, nx = 0, nz = 0;
  const ax = [[a.R[0], a.R[6]], [a.R[2], a.R[8]], [b.R[0], b.R[6]], [b.R[2], b.R[8]]];
  for (const q of ax) { const l = Math.hypot(q[0], q[1]), x = q[0] / l, z = q[1] / l, r = (o, S) => Math.abs(o.R[0] * x + o.R[6] * z) * S.width / 2 + Math.abs(o.R[2] * x + o.R[8] * z) * S.length / 2, d = dx * x + dz * z, o = r(a, A) + r(b, B) - Math.abs(d); if (o <= 0) return false; if (o < best) { best = o; nx = x * Math.sign(d); nz = z * Math.sign(d); } }
  // where they touch: the corners of each that lie inside the other
  let n = 0, cx = 0, cz = 0; for (const [p, q] of [[a, b], [b, a]]) for (let i = 0; i < 4; i++) { const u = (i % 2 ? -1 : 1) * p.spec.width / 2, w = (i < 2 ? 1 : -1) * p.spec.length / 2, X = p.p[0] + u * p.R[0] + w * p.R[2], Z = p.p[2] + u * p.R[6] + w * p.R[8], x = X - q.p[0], z = Z - q.p[2]; if (Math.abs(x * q.R[0] + z * q.R[6]) < q.spec.width / 2 + .08 && Math.abs(x * q.R[2] + z * q.R[8]) < q.spec.length / 2 + .08) { n++; cx += X; cz += Z; } }
  if (n) { cx /= n; cz /= n; } else { cx = (a.p[0] + b.p[0]) / 2; cz = (a.p[2] + b.p[2]) / 2; }
  const k = B.mass / (A.mass + B.mass), m = Math.min(best, .2) * .6; a.p[0] -= nx * m * k; a.p[2] -= nz * m * k; b.p[0] += nx * m * (1 - k); b.p[2] += nz * m * (1 - k);
  const ra = [cx - a.p[0], cz - a.p[2]], rb = [cx - b.p[0], cz - b.p[2]], vn = b.pointV(...rb, nx, nz) - a.pointV(...ra, nx, nz); if (vn >= 0) return true; const J = -1.12 * vn / (a.soft(...ra, nx, nz) + b.soft(...rb, nx, nz)), tx = -nz, tz = nx, vt = b.pointV(...rb, tx, tz) - a.pointV(...ra, tx, tz), Jt = clamp(-vt / (a.soft(...ra, tx, tz) + b.soft(...rb, tx, tz)), -.25 * J, .25 * J);
  b.kick(rb[0], 0, rb[1], nx * J + tx * Jt, 0, nz * J + tz * Jt); a.kick(ra[0], 0, ra[1], -nx * J - tx * Jt, 0, -nz * J - tz * Jt); a.hit = Math.max(a.hit, -vn); b.hit = Math.max(b.hit, -vn); a.hitAt = ra; b.hitAt = rb; a.dent(ra[0], ra[1], -nx, -nz, -vn * k * 1.4, 1); b.dent(rb[0], rb[1], nx, nz, -vn * (1 - k) * 1.4, 1); return true;
}
// Laps of one car
export class Timer {
  constructor(length, sectors) { this.L = length; this.S = sectors; this.laps = []; this.lap = 0; this.t = 0; this.on = false; this.valid = true; this.why = ''; this.split = []; this.last = null; this.best = null; this.bestSplit = [null, null, null]; this.trace = null; this.bestTrace = null; this.delta = null; this.dist = 0; this.s = null; this.events = []; this.off = 0; }
  // s: place on the lap, out: all four wheels off, now: seconds since the last call
  tick(s, dt, out) {
    if (this.s === null) { this.s = s; return; } const L = this.L; let d = s - this.s; if (d > L / 2) d -= L; if (d < -L / 2) d += L; const was = this.s; this.s = s; this.dist += d; const back = d < 0;
    if (this.on) { this.t += dt; if (out) { this.off += dt; if (this.off > .12 && this.valid) { this.valid = false; this.why = 'Track limits'; this.events.push({kind: 'limits'}); } } else this.off = 0; if (Math.abs(d) > 30) { this.valid = false; this.why = 'Missed part of the lap'; } }
    if (this.on && this.trace) { const i = Math.floor(s / 10); if (d > 0 && this.trace[i] === undefined) this.trace[i] = this.t; if (this.bestTrace) { const b = this.bestTrace, x = s / 10 - .5, k = Math.floor(s / 10), u = b[k], w = b[k + 1]; if (u !== undefined && w !== undefined) this.delta = this.t - (u + (w - u) * (s / 10 - k)); } } void back;
    const cross = q => was < q && s >= q && d > 0 && d < 30; const frac = q => d > 0 ? (s - q) / d * dt : 0;
    if (this.on) for (let i = 0; i < 2; i++) if (cross(this.S[i]) && this.split.length === i) { const T = this.t - frac(this.S[i]) - (i ? this.split[0] : 0); this.split.push(T); this.sector(i, T); }
    if (was > L - 60 && s < 60 && d > 0) { const f = d > 0 ? s / d * dt : 0; if (this.on) { const T = this.t - f; if (this.split.length === 2) { const q = T - this.split[0] - this.split[1]; this.split.push(q); this.sector(2, q); } else { this.valid = false; this.why = this.why || 'Missed part of the lap'; } const rec = {n: this.lap, time: T, split: this.split, valid: this.valid, why: this.why}, best = this.valid && !this.standing && (!this.best || T < this.best.time); this.laps.push(rec); this.last = rec; if (best) { this.best = rec; this.bestTrace = this.trace; this.bestTrace[Math.ceil(L / 10)] = T; this.bestTrace[Math.floor(L / 10)] ??= T; } this.events.push({kind: 'lap', rec, best}); } this.start(f); }
    else if (was < 60 && s > L - 60 && d < 0 && this.on) { this.valid = false; this.why = 'Wrong way'; }
  }
  sector(i, T) { const b = this.bestSplit[i], good = this.valid && (b === null || T < b); this.events.push({kind: 'sector', i, time: T, diff: b === null ? null : T - b, best: good, valid: this.valid}); if (good && !(this.standing && i === 0)) this.bestSplit[i] = T; }
  start(t = 0, standing = false) { this.on = true; this.t = t; this.lap++; this.split = []; this.valid = true; this.why = ''; this.trace = []; this.trace[0] = t; this.delta = null; this.standing = standing; this.off = 0; }
}
const NAMES = ['A. Reid', 'C. Muir', 'J. Kerr', 'S. Baxter', 'L. Drummond', 'R. Innes', 'E. Sinclair', 'M. Lockhart', 'D. Rennie', 'F. Galbraith', 'N. Pringle', 'I. Haldane', 'K. Ogilvie', 'T. Buchan', 'G. Strachan', 'P. Dunbar', 'H. Laing', 'B. Moffat', 'V. Cairns', 'O. Tennant', 'W. Geddes', 'Y. Forsyth'];
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// places on the painted grid, as the BTCC lines up here: two by two, pole on the right (the inside of turn 1), the car on the left a little back.
// The front line lies 69.4 m after the start line. The paint in view/surface.js uses the same numbers as LAPS in ground.js. Row distance, set-back and width between the columns are estimates.
export const gridSpot = (G, i, length = 4.7) => { const left = i % 2; return {s: G.front - (i >> 1) * G.row - left * G.back - .3 - length / 2, lat: G.mid + (left ? G.half : -G.half)}; };
// where free roam can begin: x, z, heading; and the rows in the paddocks where cars may stand: from, to, heading
export const STARTS = [['gate', 'At the gate', [-187, -168, 0]], ['road', 'On the A823', [148, -242.6, -2.27]], ['paddock', 'In the paddock', [-88, -85, 1.65]], ['kart', 'By the kart track', [33, -74, .5]], ['rally', 'By the rally stage', [-262, 116, 1.25]]];
// where the rally school's cars wait, beside the start of the stage: x, z, heading
const RALLYROW = [[-233, 124, 2.5], [-228.4, 127.4, 2.5]];
// the karts stand nose to tail in their own pits
const KARTROW = [[55.6, -81.7], [59.3, -84.5], [63.3, -85.3], [67.6, -84.6], [73.4, -82.2]];
const ROWS = [[-160, -78, -20, -67, .08], [-150, -92, -30, -79, 3.2], [-280, -112, -215, -106, .08], [-290, -92, -215, -86, 3.2]];
export class World {
  // opt: {mode: practice|trackday|race, player: spec, field: [{spec, colour, pace, name}], laps, assists, start: line|pit|grid, seed}
  constructor({ground, lap, barriers, pit = null, roam = null, line = new Line(lap)}, opt) {
    if (roam?.kerbs && !ground.extra) ground.mark([[2, roam.paint], [1, roam.kerbs]]);
    const free = this.free = opt.mode === 'roam' && roam; Object.assign(this, {ground, lap, pit, roam, line, opt}); this.walls = new Walls(barriers, pit, free || (lap.R.kart || lap.R.rally) && roam); this.time = 0; this.cars = []; this.rnd = rng(opt.seed || Math.floor(Math.random() * 1e9)); this.state = opt.mode === 'race' ? 'grid' : 'go'; this.lights = 0; this.clock = 0; this.events = []; this.acc = 0; this.finish = []; this.fast = null; this.extra = [];
    const field = opt.field || [], names = NAMES.slice().sort(() => this.rnd() - .5); this.me = this.add(opt.player || IONIQ, {name: 'You', human: true, assists: opt.assists}); field.forEach((f, i) => this.add(opt.even ? line.match(f.spec, this.me.spec) : f.spec, {...f, name: f.name || names[i % names.length]}));
    this.weather = new Weather(opt.weather || 'sunny', rng((opt.seed || Math.floor(Math.random() * 1e9)) + 5)); if (!this.weather.dry) for (const e of this.cars) if (!e.parked) for (let i = 0; i < 9; i++) e.ai.sky(this.weather.grip(0, 1, !!e.spec.kart, 22) * (e.human ? 1 : .985));
    for (const e of this.cars) e.car.frail = !!opt.damage; if (opt.mode === 'race') { const order = this.cars.slice(1), at = opt.gridPlace === undefined ? order.length : clamp(opt.gridPlace, 0, order.length); for (const e of order) e.quali = e.ai.sp.time / e.pace * (1 + (this.rnd() - .5) * .07); order.sort((a, b) => a.quali - b.quali); order.splice(at, 0, this.me); order.forEach((e, i) => { const g = gridSpot(lap.R.grid, i, e.spec.length); this.put(e, g.s, g.lat, 0); e.grid = i + 1; e.lapsDone = 0; }); this.hold = 3 + this.rnd() * .5; }
    else if (free) this.scatter(opt); else if (lap.R.rally) { this.stage(); }
    else { const g = pit?.garages?.[pit.playerGarage]; if (opt.start === 'pit' && g) { this.me.car.place(g.x, g.z, Math.sin(g.heading), Math.cos(g.heading)); lap.find(g.x, g.z, this.me.f); } else this.put(this.me, opt.start === 'corner' ? lap.R.corner : lap.R.from, null, lap.R.kart ? 12 : opt.start === 'corner' ? 25 : lap.R.reverse ? 30 : 38); const n = this.cars.length; this.cars.slice(1).forEach((e, i) => { const s = (lap.R.from + 150 + (i + .5) * (this.lap.length - 260) / (n - 1)) % this.lap.length; this.put(e, s, null, this.line.get(e.ai.sp.v, s) * e.pace * .8); }); }
  }
  // opt.at: x, z, heading of the car when you come back to it
  // free roam: you start off the lap, some cars go round it, others stand in the paddock
  scatter(opt) {
    const [x, z, h] = opt.at || (STARTS.find(q => q[0] === opt.start) || STARTS[0])[2]; this.me.car.place(x, z, Math.sin(h), Math.cos(h)); this.lap.find(x, z, this.me.f); const run = this.cars.slice(1).filter(e => !e.parked), school = this.cars.filter(e => e.parked && e.spec.rally), rest = this.cars.filter(e => e.parked && !e.spec.kart && !e.spec.rally), karts = this.cars.filter(e => e.parked && e.spec.kart); school.forEach((e, i) => { const [x, z, h] = RALLYROW[i % RALLYROW.length]; e.car.place(x, z, Math.sin(h), Math.cos(h)); this.lap.find(x, z, e.f); }); karts.forEach((e, i) => { let d = .3 + i * 2.55, k = 0; const K = KARTROW, len = k => Math.hypot(K[k + 1][0] - K[k][0], K[k + 1][1] - K[k][1]); while (k < K.length - 2 && d > len(k)) d -= len(k++); const [ax, az] = K[k], [bx, bz] = K[k + 1], l = len(k), x = ax + (bx - ax) * d / l, z = az + (bz - az) * d / l, a = Math.atan2(bx - ax, bz - az) + (this.rnd() - .5) * .1; e.car.place(x, z, Math.sin(a), Math.cos(a)); this.lap.find(x, z, e.f); }); run.forEach((e, i) => { const s = (150 + (i + .5) * (this.lap.length - 260) / run.length) % this.lap.length; this.put(e, s, null, this.line.get(e.ai.sp.v, s) * e.pace * .8); });
    // rows with room in them: nothing solid within reach, tarmac all round
    const spots = []; for (const [x0, z0, x1, z1, yaw] of ROWS) { const L = Math.hypot(x1 - x0, z1 - z0), n = Math.floor(L / 3.3); for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, z = z0 + (z1 - z0) * i / n; if (Math.hypot(x - this.me.car.p[0], z - this.me.car.p[2]) > 9 && this.clear(x, z, 2.9)) spots.push([x, z, yaw]); } }
    rest.forEach(e => { if (!spots.length) { e.car.place(-900, -900, 0, 1); e.gone = true; return; } const k = Math.floor(this.rnd() * Math.min(6, spots.length)), [x, z, yaw] = spots.splice(k, 1)[0], a = yaw + (this.rnd() - .5) * .05; e.car.place(x, z, Math.sin(a), Math.cos(a)); this.lap.find(x, z, e.f); });
  }
  clear(x, z, r) { const o = {}; for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; if (this.ground.at(x + Math.cos(a) * r * .8, z + Math.sin(a) * r * .8, o).kind % 5 > 2) return false; } for (const s of this.walls.near(x, z)) { const t = clamp((x - s.ax) * s.tx + (z - s.az) * s.tz, 0, s.l); if (Math.hypot(s.ax + s.tx * t - x, s.az + s.tz * t - z) < r) return false; } return true; }
  // back on the nearest road, away from the lap
  resetRoam(e) { const x = e.car.p[0], z = e.car.p[2]; let b = 1e9, q = null; for (const r of this.roam.roads) for (let i = 1; i < r.p.length - 1; i++) { const d = Math.hypot(r.p[i][0] - x, r.p[i][1] - z); if (d < b && Math.abs(r.p[i][0] - 45) < 480 && Math.abs(r.p[i][1] - 150) < 480) { b = d; q = [r.p[i], r.p[i + 1]]; } }
    for (const [, , [sx, sz, h]] of STARTS) { const d = Math.hypot(sx - x, sz - z); if (d < b) { b = d; q = [[sx, sz], [sx + Math.sin(h), sz + Math.cos(h)]]; } } if (Math.abs(e.f.lat ?? 99) < 25 && e.f.d < b) return false; const dx = q[1][0] - q[0][0], dz = q[1][1] - q[0][1], l = Math.hypot(dx, dz) || 1, side = 1.5; e.car.place(q[0][0] + dz / l * -side, q[0][1] + dx / l * side, dx / l, dz / l); this.lap.find(e.car.p[0], e.car.p[2], e.f); e.timer.s = null; return true; }
  add(spec, o) { const car = new Car(spec, this.ground, o.human ? o.assists : spec.kart ? {...ASSISTS.off} : {...ASSISTS.real, tc: 2, esc: 2}), e = {car, spec, human: !!o.human, parked: !!o.parked, name: o.name, colour: o.colour, pace: o.pace || 1, f: {}, timer: new Timer(this.lap.length, this.lap.R.sectors), i: this.cars.length, inp: {steer: 0, throttle: 0, brake: 0}, lapsDone: 0, off: 0, wrong: 0, still: 0, side: 0, gap: 0, fight: o.fight ?? .3 + this.rnd() * .7}; e.ai = new Driver(car, this.line, {pace: e.pace, seed: this.cars.length, use: o.use}); e.ai.boost = !!spec.drive.boost; this.cars.push(e); return e; }
  put(e, s, lat, v) { const p = this.lap.point(s, lat === null ? this.lap.get(s, 4) : lat); e.car.place(p.x, p.z, p.tx, p.tz, v); e.f = {}; this.lap.find(p.x, p.z, e.f); e.timer.s = null; e.ai.clear(lat === null ? 0 : clamp(this.line.place(e.f.s, e.f.lat), -1, 1)); e.still = 0; }
  // back on the track where it left it, standing
  reset(e = this.me) { if (this.free && this.resetRoam(e)) return; const s = e.f.s ?? this.lap.R.from, w = Math.max(0, this.lap.get(s, 7) - 1.6); this.put(e, s, clamp(e.f.lat || 0, -w, w), 0); e.timer.valid = false; e.timer.why = 'Reset'; }
  // cars that belong to another road than the lap of this session: the rally school at work on its stage
  others(L) { for (const {spec, colour, line, pace, s} of L) { const lap = line.lap, car = new Car(spec, this.ground, {...ASSISTS.off, abs: 0}), p = lap.point(s, 0, {}), e = {car, spec, colour, lap, name: 'Rally school', human: false, parked: false, outside: true, f: {}, i: 900 + this.extra.length, inp: HOLD, wait: 0, still: 0, v: 0, me: {}}; car.place(p.x, p.z, p.tx, p.tz, 0); lap.find(p.x, p.z, e.f); e.ai = new Driver(car, line, {pace, seed: 40 + this.extra.length}); this.extra.push(e); } this.all = this.cars.concat(this.extra); }
  get every() { return this.all || this.cars; }
  extras(dt) {
    for (const e of this.extra) { const c = e.car, L = e.lap, was = e.f.s; L.find(c.p[0], c.p[2], e.f); e.v = c.speed; let i = e.ai.update(dt); if (was > L.length - 30 && e.f.s < 30) e.wait = 14 + this.rnd() * 22; if (e.wait > 0) { e.wait -= dt; i = HOLD; } // never into somebody on the road ahead
      let near = false; for (const o of [this.me, ...this.extra]) { if (o === e || o.gone) continue; const q = L.find(o.car.p[0], o.car.p[2], o === this.me ? e.me : o.f); if (o === this.me && q.d > 60) continue; const g = L.wrap(q.s - e.f.s); if (q.d < 5 && g < 9 + e.v * 2.2) { near = true; i = HOLD; } }
      e.inp = i; c.reverse = !!i.reverse; e.still = e.v < .6 && !near && !(e.wait > 0) ? e.still + dt : 0; if (e.still > 6 && Math.hypot(c.p[0] - this.me.car.p[0], c.p[2] - this.me.car.p[2]) > 60) { const p = L.point(e.f.s, 0, {}); c.place(p.x, p.z, p.tx, p.tz, 0); e.ai.clear(); e.still = 0; }
      for (let k = 0; k < 2; k++) c.step(dt / 2, i); if (collide(this.me.car, c)) this.touch = e; for (const o of this.cars) if (o.parked && o.spec.rally && collide(o.car, c)) o.wake = 4; if (!Number.isFinite(c.p[0] + c.v[0])) { const p = L.point(e.f.s || 0, 0, {}); c.q = [0, 0, 0, 1]; c.w = [0, 0, 0]; c.place(p.x, p.z, p.tx, p.tz, 0); } }
  }
  // the rally stage: nose on the line, held until the co-driver has counted down
  stage() { this.put(this.me, 2.4, 0, 0); this.state = 'hold'; this.me.timer.on = false; this.me.stop = false; this.me.wide = 0; }
  send() { if (this.state !== 'hold') return; this.state = 'go'; this.me.timer.s = this.me.f.s; this.me.timer.start(0); }
  // advance by the time of one picture; input for the player. alpha: how far the picture lies between two steps
  step(dt, inp) {
    const H = 1 / 120; this.acc = Math.min(this.acc + dt, H * 12); while (this.acc >= H) { this.acc -= H; this.tick(H, inp); } return this.acc / H;
  }
  tick(dt, inp) {
    this.time += dt; for (const e of this.every) { const c = e.car, a = e.was ||= {p: [0, 0, 0], q: [0, 0, 0, 1]}; for (let i = 0; i < 3; i++) a.p[i] = c.p[i]; for (let i = 0; i < 4; i++) a.q[i] = c.q[i]; } const race = this.opt.mode === 'race'; if (this.state === 'grid') { this.clock += dt; const n = Math.floor(this.clock - 1.5); this.lights = clamp(n, 0, 5); if (this.clock > 6.5 + this.hold * .5) { this.state = 'go'; this.lights = 0; this.gone = this.time; this.events.push({kind: 'go'}); for (const e of this.cars) { e.timer.s = e.f.s; e.timer.start(0, true); e.react = .15 + this.rnd() * .25; } this.me.react = 0; } }
    const me = this.me, W = this.weather; W.step(dt); me.inp = inp; const C = this.cars; for (const e of C) { this.lap.find(e.car.p[0], e.car.p[2], e.f); e.v = e.car.speed; e.car.track = this.lap.R.rally ? 1 : this.lap.R.grip(e.f.s); if (!W.dry) { const d = (e.f.lat - this.line.get(this.line.o, e.f.s)) / 1.7; e.car.onLine = Math.exp(-d * d); } e.car.sky = W.dry ? null : W; }
    if ((this.planT = (this.planT || 0) - dt) < 0) { this.planT = .1; for (const e of C) if (!e.parked) e.ai.sky(W.grip(0, 1, !!e.spec.kart, 22) * (e.human ? 1 : (W.dry ? 1 : .985) * (1 - .16 * Math.max(...e.car.wheels.map(w => w.bent))))); }
    if (me.car.frail) this.pitStop(me, dt);
    if (!this.free && !this.lap.R.kart && !this.lap.R.rally) this.pitLane(me);
    if (this.auto) { me.inp = this.state === 'hold' ? HOLD : me.ai.update(dt); } this.plan(dt);
    for (const e of C) {
      if (e.parked && !(e.wake > 0)) continue; if (e.parked) { e.wake -= dt; e.inp = HOLD; }
      const c = e.car; let i = e.inp; if (!e.human) { if (this.state === 'grid') i = HOLD; else if (e.react > 0) { e.react -= dt; i = HOLD; } else { i = e.parked ? HOLD : e.ai.update(dt); if (e.inPit) i = HOLD; } e.inp = i; }
      if ((this.state === 'grid' || this.state === 'hold') && e.human) i = {...i, brake: 1, throttle: 0, boost: 0, reverse: 0}; if (e.human && c.assists.brake && Math.abs(e.f.lat) < 14 && this.state === 'go' && !i.reverse && !this.auto) { const sp = e.ai.sp.v, t = Math.min(this.line.get(sp, e.f.s + e.v * .12), this.line.get(sp, e.f.s + 4)) * 1.0, over = e.v - t; this.helping = over > 0; if (over > -1.5) { i = {...i, throttle: Math.min(i.throttle, clamp(-over / 1.5, 0, 1))}; if (over > .3) i.brake = Math.max(i.brake, clamp(over * .3, 0, .95)); } } if (e.human && this.limit && this.opt.pitLimiter !== false) { const over = e.v - this.limit + .4; if (over > -1) i = {...i, boost: 0, throttle: Math.min(i.throttle, clamp(-over, 0, 1)), brake: Math.max(i.brake, clamp((over - .6) * .25, 0, .7))}; } if (e.stop) i = {steer: i.steer, throttle: 0, brake: .5}; c.reverse = !!i.reverse; const n = e.human ? 4 : 2; for (let k = 0; k < n; k++) c.step(dt / n, i); this.walls.hit(c);
      if (!Number.isFinite(c.p[0] + c.v[0] + c.q[0] + c.w[1])) { c.q = [0, 0, 0, 1]; this.reset(e); }
    }
    for (let a = 0; a < C.length; a++) for (let b = a + 1; b < C.length; b++) if (!C[a].ghost && !C[b].ghost && !(C[a].parked && C[b].parked) && collide(C[a].car, C[b].car)) { if (C[a].human || C[b].human) { const o = C[a].human ? C[b] : C[a]; this.touch = o; } C[a].wake = C[b].wake = 4; }
    for (const e of C) {
      if (e.parked) continue; if (this.free && Math.abs(e.f.lat) > this.lap.get(e.f.s, 7) + 9) { e.timer.on = false; e.timer.s = null; e.wrong = 0; if (e.human) continue; }
      const out = this.lap.R.rally ? Math.abs(e.f.lat) > this.lap.get(e.f.s, 7) + 1.6 : e.car.wheels.every(w => w.soft > .5 || w.kind > 2); e.out = out; const n = e.timer.laps.length; if (this.state !== 'grid' && this.state !== 'hold') e.timer.tick(e.f.s, dt, out);
      if (e.timer.laps.length > n) { if (!race && !e.human && e.car.worst) e.car.mend(.6); const r = e.timer.last; if (r.valid && !e.timer.laps[n].standing && (!this.fast || r.time < this.fast.time)) { this.fast = {time: r.time, name: e.name, e}; this.events.push({kind: 'fastest', e, time: r.time}); } if (race) { e.lapsDone++; if (!e.done && (e.lapsDone >= this.opt.laps || this.finish.length)) { e.done = this.time; e.total = e.timer.laps.reduce((a, b) => a + b.time, 0); this.finish.push(e); this.events.push({kind: 'finish', e, place: this.finish.length}); } } }
      const dir = Math.cos(e.car.heading - Math.atan2(this.lap.tx[e.f.i], this.lap.tz[e.f.i])); e.wrong = !this.free && dir < -.3 && e.car.forward > 4 ? e.wrong + dt : 0;
      if ((!e.human || this.auto) && this.state === 'go') { e.still = e.v < 1.2 && !(e.react > 0) ? e.still + dt : 0; if (e.still > 5 || e.f.d > this.lap.R.far) { if (e.still > 14 || !this.cars.some(o => o !== e && (d => d > -90 && d < 20)((o.f.s - e.f.s + this.lap.length * 1.5) % this.lap.length - this.lap.length / 2) && o.f.d < 9)) { this.put(e, e.f.s, (this.lap.get(e.f.s, 4) > 0 ? -1 : 1) * (this.lap.get(e.f.s, 7) - 1.4), 8); if (e.timer.on) { e.timer.valid = false; } } } }
    }
    if (this.extra.length) this.extras(dt);
    if (race) this.order();
  }
  // damage: tell the player what broke; standing by the pit garages the crew puts it right, the longer the more there is to do
  pitStop(e, dt) {
    const c = e.car, W = c.wheels; if (c.harmN !== this.harmN) { const first = this.harmN === undefined; this.harmN = c.harmN; if (!first || c.harmN) this.told = .25; } if (this.told > 0 && (this.told -= dt) <= 0 && !this.crew) this.events.push({kind: 'harm', wheels: W.map(w => w.bent), power: 1 - .35 * c.hurtE});
    const by = c.worst > .02 && e.v < .6 && this.pit?.garages?.some(g => Math.hypot(g.x - c.p[0], g.z - c.p[2]) < 17); if (!by) { if (this.crew) this.events.push({kind: 'mending', stop: true}); this.crew = 0; return; }
    if (!this.crew) { this.crew = this.crewT = 3 + 9 * c.worst; this.events.push({kind: 'mending', time: this.crewT}); } this.crew -= dt; if (this.crew <= 0) { this.crew = 0; this.repair(e); }
  }
  repair(e = this.me) { e.car.mend(1); this.harmN = e.car.harmN; this.told = 0; this.crew = 0; this.events.push({kind: 'mended'}); }
  // the player in the pit lane: this.lane is the place along it (or -1), this.limit the speed allowed there. A lap through the lane does not count; too fast costs five seconds in a race
  pitLane(e) {
    const p = this.pit; this.limit = 0; if (!p?.lane) return; const x = e.car.p[0], z = e.car.p[2]; let k = -1, b = 1e9; for (let i = 0; i < p.lane.length; i++) { const dx = p.lane[i][0] - x, dz = p.lane[i][2] - z, d = dx * dx + dz * dz; if (d < b) { b = d; k = i; } }
    const w = p.width[k] / 2 + .6, was = this.lane; this.lane = b < w * w + 2.5 && k > 0 && k < p.lane.length - 1 ? k : -1; if (this.lane < p.limitFrom || this.lane > p.limitTo) { if (this.lane < 0) this.sped = false; return; }
    this.limit = p.speedLimitMph / 2.23694; if (e.timer.on && this.state === 'go' && e.timer.valid) { e.timer.valid = false; e.timer.why = 'Pit lane'; } if (!(was >= p.limitFrom && was <= p.limitTo)) this.events.push({kind: 'pit', mph: p.speedLimitMph}); this.inZone = was >= p.limitFrom && was <= p.limitTo ? (this.inZone || 0) + 1 : 0;
    if (!this.sped && this.inZone > 120 && e.v > this.limit + 1.4) { this.sped = true; const race = this.opt.mode === 'race' && !e.done; if (race) e.penalty = (e.penalty || 0) + 5; this.events.push({kind: 'sped', race}); }
  }
  prog(e) { return e.lapsDone * this.lap.length + e.f.s; }
  order() { this.rank = this.cars.slice().sort((a, b) => (a.done && b.done ? a.done + (a.penalty || 0) - b.done - (b.penalty || 0) || this.finish.indexOf(a) - this.finish.indexOf(b) : a.done ? -1 : b.done ? 1 : this.prog(b) - this.prog(a))); this.rank.forEach((e, i) => e.place = i + 1); }
  // now and then a driver gets a corner wrong: brakes too late, runs wide or slides. More often under pressure and for slower drivers; opt.mistakes scales it, 0 for none
  slip(e, near, beside) {
    const d = e.ai, s = e.f.s, m = this.opt.mistakes ?? 1, race = this.opt.mode === 'race', was = e.s1 ?? s; e.s1 = s; if (e.yankAt !== undefined && Math.abs(s - e.yankAt) < 6) { d.yank = .22; e.yankAt = undefined; } const T = d.sp.turns; if (d.wide && !(e.wideT > this.time)) d.wide = Math.abs(d.wide) < .02 ? 0 : d.wide * .985; if (!m || this.state !== 'go' || e.done || beside || Math.abs(d.off) > .5 || e.v < 12) return;
    const t = T.find(t => was < t.from + 4 && s >= t.from + 4 && s - was < 20); if (!t) return; const push = near.some(q => q.g < 0 && q.g > -14), p = m * (race ? .11 : .045) / T.length * (push ? 1.8 : 1) * clamp(1 + (.95 - e.pace) * 6, .6, 2); if (this.rnd() > p) return;
    const x = this.rnd(), y = this.rnd(), big = race && x < .42, kind = big ? 'off' : y < .5 ? 'late' : y < .8 ? 'wide' : 'slide'; d.left = ((t.low - t.from + this.lap.length) % this.lap.length) + 12; d.over = 0; const vc = this.line.get(d.sp.v, t.low); if (kind === 'off') { d.late = 24 + 14 * this.rnd(); d.over = Math.min((.46 + .16 * this.rnd()) * vc, 9.5); d.left = Math.max(d.left - 12, 20); } else if (kind === 'late') { d.late = 4 + 8 * this.rnd(); d.over = (.08 + .12 * this.rnd()) * vc; }
    if (kind === 'wide') { d.wide = -t.side * (.8 + .5 * this.rnd()); e.wideT = this.time + 3.5; d.late = 3; } if (kind === 'slide') e.yankAt = t.low; if (e.spec.kart) { d.late *= .35; d.left *= .6; } (this.slips ||= []).push({e, kind, time: this.time, s, late: d.late, over: d.over});
  }
  // who is where: every driver looks for a clear lane, keeps beside a car alongside, and slows for one in the way
  plan(dt) {
    const C = this.cars, L = this.lap.length, race = this.opt.mode === 'race', I = this.line, turn = this.turn = ((this.turn || 0) + 1) % 4; // a quarter of the cars each time, to save work: every driver decides 30 times a second
    for (const e of C) { const l = e.f.lat, d = l - (e.lat0 ?? l); e.lv = Math.abs(d) > 1 ? 0 : (e.lv || 0) * .8 + d / dt * .2; e.lat0 = l; const a = e.ai; e.q = e.human && !this.auto || Math.abs(a.off) > .6 ? clamp(I.place(e.f.s, l), -1.3, 1.3) : a.q; if (e.i % 4 === turn) { e.car.draft = 0; e.sideL0 = e.sideL; e.sideR0 = e.sideR; e.sideL = e.sideR = null; } }
    dt *= 4; for (const e of C) {
      if (e.i % 4 !== turn || e.parked) continue; const d = e.ai, v = e.v, s = e.f.s, lat = e.f.lat, hw = this.lap.get(s, 7), near = e.near ||= [], mid = I.get(I.mid, s); let faster = null, n = 0;
      for (const o of C) {
        if (o === e || o.ghost || o.parked) continue; let g = o.f.s - s; if (g > L / 2) g -= L; if (g < -L / 2) g += L; if (g > 160 || g < -60 || o.f.d > 14) continue; const dl = o.f.lat - lat; if (g > 2 && g < 60 && Math.abs(dl) < 1.6 && v > 25) e.car.draft = Math.max(e.car.draft, race ? 2.5 * (1 - g / 60) : 1 - g / 40); if (e.human && !this.auto) continue;
        if (g > -30 && g < 40) g *= clamp(1 - mid * (lat + o.f.lat) / 2, .5, 1.4); const k = near[n++] ||= {}; k.o = o; k.g = g; k.beside = false; k.dl = dl; k.ol = o.f.lat; k.len = (o.spec.length + e.spec.length) / 2; k.w = (o.spec.width + e.spec.width) / 2; if (!race && g < 0 && g > -55 && (o.v > v - 1) && o.human | (o.pace > e.pace + .02)) faster = o;
      }
      near.length = n; if (e.human && !this.auto) continue; let cap = 99, lo = -9, hi = 9, beside = null, dodge = 0, capA = 0, attack = false;
      // how soon the road bends: 0 on a straight, 1 in or just before a corner
      const kb = Math.max(Math.abs(I.get(I.k, s + v * .5)), Math.abs(I.get(I.k, s + v * 1.2)), Math.abs(I.get(I.k, s + v * 2))), bend = clamp((kb - .003) / .005, 0, 1), inner = Math.sign(I.get(I.k, s + v * .9)), span = Math.min(I.span(s), I.span(s + v * .5), I.span(s + Math.max(v * 1.2, 16)), I.span(s + Math.max(v * 1.2, 32))), mine = d.speed(0, s + 25) * e.pace, edge = hw - e.spec.width / 2 - .1;
      for (const q of near) {
        const {o, g, dl, len, w} = q, close = g > 0 ? v - o.v : o.v - v; if (Math.abs(g) > len + .8 + clamp(close * .5, 0, 5) || Math.abs(dl) < w - .3 && Math.abs(g) > len - .3 || Math.abs(dl) > 5 && Math.min(Math.abs(I.lane(o.q, s + Math.max(v, 16)) - I.lane(e.q, s + Math.max(v, 16))), Math.abs(I.lane(o.q, s + 30) - I.lane(e.q, s + 30))) > 5) continue;
        // alongside, or about to be: the two share the road, one lane each side of the ideal line
        const sg = dl > 0 ? 1 : -1; q.beside = true; if (!beside || Math.abs(g) < Math.abs(beside.g)) beside = q; if (sg > 0) { if (!e.sideL || Math.abs(dl) < Math.abs(e.sideL.f.lat - lat)) e.sideL = o; } else if (!e.sideR || Math.abs(dl) < Math.abs(e.sideR.f.lat - lat)) e.sideR = o;
        const h = Math.min(.62, (w + (race ? .24 - .11 * (e.fight + o.fight) : .8) + (o.human ? .25 : 0)) / span), far = sg > 0 ? o.sideL0 : o.sideR0, now = clamp((e.q + o.q) / 2, h - 1, 1 - h), c = now * (1 - bend) + bend * (.07 * sg * (e.fight - o.fight) - (race && (sg === inner ? g : -g) > -1 ? .13 * inner : 0)); // the car on the inside with its nose ahead gets more of the road
        if (far && far !== e) { if (sg > 0) hi = Math.min(hi, -Math.min(1, 1.9 * h)); else lo = Math.max(lo, Math.min(1, 1.9 * h)); } else if (sg > 0) hi = Math.min(hi, c - h); else lo = Math.max(lo, c + h);
        // lean away while the gap closes
        const gap = Math.abs(dl) - w - clamp((e.lv - (o.lv || 0)) * sg, -1, 4) * .3; if (Math.abs(g) < len + 1 && gap < (race ? .1 : .4)) dodge -= sg * clamp(((race ? .1 : .4) - gap) * 1.1, 0, 1.1);
      }
      // three side by side do not fit round a corner: the one furthest back lifts. So does a car with only its nose alongside
      if (beside) { const l = e.sideL, r = e.sideR, m = l && r ? [l, r] : l && l.sideL0 && l.sideL0 !== e ? [l, l.sideL0] : r && r.sideR0 && r.sideR0 !== e ? [r, r.sideR0] : null, ahead = o => { let g = o.f.s - s; if (g > L / 2) g -= L; if (g < -L / 2) g += L; return g; }; if (m && (bend > .3 || span < 8.5) && ahead(m[0]) > 0 && ahead(m[1]) > 0) cap = Math.min(cap, Math.max(3, Math.min(m[0].v, m[1].v) - 3)); else if (bend > .5 && beside.g > beside.len * (race ? Math.sign(beside.dl) === inner ? .3 : .6 + .35 * e.fight : .1)) cap = Math.min(cap, Math.max(3, beside.o.v - 1.2)); }
      // off the road: run along beside it, and come back when there is a gap
      const lost = Math.abs(lat) > Math.max(hw, Math.abs(I.get(I.o, s))) + 1; d.stay = 0; if (lost) { const busy = near.some(q => q.g < q.len + 2 && q.g > -q.len - Math.max(3, (q.o.v - v) * 3) && Math.abs(q.ol) < hw + .5 && Math.min(Math.abs(q.ol - Math.sign(lat) * edge), Math.abs(I.lane(q.o.q, s + 10) - Math.sign(lat) * edge)) < q.w + .8); cap = Math.min(cap, Math.abs(lat) > hw + 2.5 ? 20 : 30, d.speed(Math.sign(lat), s + v * .5) * .85); if (busy) { d.stay = Math.sign(lat) * 2.6; if (lat > 0) lo = Math.max(lo, 1); else hi = Math.min(hi, -1); } }
      // slow at the edge: stay there until the faster ones have gone by
      else if (v < mine * .65 && Math.abs(e.q) > .5 && near.some(q => q.g < -2 && q.o.v > v + 3 && -q.g < (q.o.v - v) * 4)) { d.stay = d.off; if (e.q > 0) lo = Math.max(lo, Math.min(e.q, .9)); else hi = Math.min(hi, Math.max(e.q, -.9)); }
      // choose a lane: what it costs in time, against being held up in it
      const hold = race && this.time - (this.gone || 0) < 4 && v < 34; let want = 0;
      if (hold) want = d.q; else if (beside || near.some(q => q.g > 0 && q.g < 80)) { if (e.think > 0 && e.goal >= lo - .1 && e.goal <= hi + .1) { e.think -= dt; want = e.goal; } else {
        e.think = .06; let best = 1e9; const s1 = s + v * .7, s2 = s + v * 1.6, s3 = s + v * 2.8, f1 = d.speed(0, s1), f2 = d.speed(0, s2), f3 = d.speed(0, s3);
        const list = near.filter(q => q.g > -q.len - 9 && q.g < 80 && !(q.beside && q.g < q.len * .5)); for (const q of list) { const s = q.o.f.s, u = s + 20; q.a0 = I.get(I.o, s); q.aL = I.get(I.left, s) - q.a0; q.aR = I.get(I.right, s) - q.a0; q.b0 = I.get(I.o, u); q.bL = I.get(I.left, u) - q.b0; q.bR = I.get(I.right, u) - q.b0; q.bo = I.lane(q.o.q, u); q.u = race ? d.speed(0, s) * d.pace - q.o.v : mine - q.o.v; }
        for (let i = -7; i <= 7; i++) {
          const T = i / 7; if (T < lo - .1 || T > hi + .1 || Math.abs(T) > .9 && bend > .2 && lo < .8 && hi > -.8) continue; let c = (3 - d.speed(T, s1) / f1 - d.speed(T, s2) / f2 - d.speed(T, s3) / f3) * 3.2 + Math.abs(T) * .1 + Math.abs(T - d.q) * .35 + Math.abs(T - (e.goal || 0)) * .15;
          for (const {o, g, len, w, u, a0, aL, aR, b0, bL, bR, bo} of list) { const X = Math.abs(T), a = Math.abs(a0 + (T > 0 ? aL : aR) * X - o.f.lat), b = Math.abs(b0 + (T > 0 ? bL : bR) * X - bo), m = w + (race ? .4 : .7), in_ = Math.max(clamp((m - a) / .6, 0, 1), clamp((m - b) / .6, 0, 1));
            if (g > 0) { const reach = len + (race ? 5 : 8) + Math.max(0, u) * 4.5; if (g < reach && in_ && (race ? u > .2 : u > 1.5)) c += Math.min(5, .5 + u) * .5 * in_ * (1 - (g - len) / (reach - len) * .6); }
            else if (in_ && o.v > v - 1 && Math.abs(T - d.q) > .2) c += .5; }
          if (c < best) { best = c; want = T; }
        } e.goal = want; }
      } else e.think = 0;
      // close behind another as a corner comes: dive for the inside, brake later there
      const t = race && !hold && d.sp.turns.find(t => { const g = t.low - s; return g > v * .8 && g < t.low - t.from + 40 + 1.6 * v; }), prey = t && near.find(q => q.g > q.len * .3 && q.g < q.len + 1 + v * .23 && q.o.v < v + 1.5 && !q.o.done); if (!prey) e.dive = null; else if (!e.dive) e.dive = {go: this.rnd() < .75 + .25 * e.fight && !(prey.o.q * t.side > .35) && !near.some(q => q !== prey && Math.abs(q.g) < q.len + 2 && q.dl * t.side > 0), side: t.side}; if (e.dive?.go) { want = clamp(e.dive.side * .45, lo, hi); attack = Math.abs(prey.dl) > prey.w - .3; } e.passing = null;
      for (const q of near) {
        const {o, g, dl, len, w} = q; if (g < len * .5) continue; const y = I.lane(d.q + clamp(clamp(want, lo, hi) - d.q, -1, 1) * Math.min(1, g / Math.max(1, v - o.v) * 1.6 / (Math.abs(want - d.q) * span / 2 + .01)), o.f.s), apart = Math.abs(y - o.f.lat); if (apart > w && mine > o.v && g < 25) e.passing = o; const soon = dl + ((o.lv || 0) - e.lv) * clamp((g - len) / Math.max(2, v - o.v), 0, .8); if (Math.abs(dl) > w - .1 && (q.beside || apart > w - .1 && (!race || soon * Math.sign(dl) > w - .1))) continue;
        const room = g - len, keep = race ? 1.5 - .7 * e.fight + v * (.07 - .03 * e.fight) : e.passing === o ? 3 : 8 + v * .42, a = race ? (e.spec.kart ? 2.9 : 6.2) * e.spec.mu * e.ai.g * (1 - .35 * Math.min(1, Math.abs(e.car.gLat))) : 5; let b = room > keep ? Math.sqrt(o.v * o.v + 2 * a * (room - keep)) + (race ? 0 : clamp((room - keep) * .35, 0, 2)) : Math.max(race ? Math.min(o.v * .7, 12) + (room > .4 ? 1 : 0) : 0, o.v - (keep - room) * (race ? 1.6 : .9)); let A = clamp(o.car.gLong * 9.81, -9, 2);
        // a car that races on at its normal speed: brake where it braked, not when it brakes, or the gap only grows
        const rate = race && room > 1 && !o.out ? o.v / d.speed(0, o.f.s) : 0; if (rate > .7) { const w = d.speed(0, s + v * .06) * rate * (1 + clamp((room - 1) / v - .16 + .07 * e.fight, -.1, .3) * .3); if (w > b) { b = w; A = null; } }
        if (b < cap) { cap = b; capA = A; }
      }
      // somebody is lining up to pass before a bend: cover the inside, while there is room to do it
      if (race && !hold && !beside && !e.passing && v > 25 && e.fight > .55 && Math.abs(I.get(I.k, s + v * .4)) < .004) { const k = I.get(I.k, s + v * 2.1); if (Math.abs(k) > .008 && near.some(q => q.g < -q.len && q.g > -q.len - 10 && q.o.v > v + .3 && Math.abs(q.dl) < 1.6)) want = Math.sign(k) * .3; }
      // no weaving under braking: do not move over to the side a car behind is coming on
      if (race && !beside && e.car.gLong < -.2 && near.some(q => q.g < 0 && q.g > -q.len - 14 && q.o.v > v - 1 && q.dl * (want - d.q) > 0 && Math.abs(q.dl) > .8)) want = d.q;
      let ahead = 999; for (const q of near) if (q.g > 0 && q.g < ahead && !q.o.done) ahead = q.g; e.zeal = (e.zeal || 0) + ((race && !hold ? ahead < 150 ? .014 + .016 * e.fight : -.014 : 0) - (e.zeal || 0)) * Math.min(1, dt * .6); const chase = e.zeal + (e.dive?.go || beside && race && beside.g > 0 ? .02 : 0); // drivers push when there is somebody to catch, and look after the car with a clear road
      if (race && e.spec.drive.boost) d.boost = d.hunt = ahead < 45 || e.fight > .75 && near.some(q => q.g < 0 && q.g > -14); // the boost is kept for attack and defence
      // on a track day the slower car keeps to its side on the straights and lifts for the faster one
      if (faster && !race && !beside && bend < .7 && v > 20) { want = (Math.abs(d.q) > .3 ? d.q : I.get(I.o, s + v)) > 0 ? .9 : -.9; cap = Math.min(cap, faster.v * .93); e.point = 1.5; } e.point = Math.max(0, (e.point || 0) - dt);
      this.slip(e, near, beside);
      d.lo = lo; d.hi = hi; d.want = want; d.dodge = clamp(dodge, -1.2, 1.2); d.cap = cap; d.capA = capA; d.attack = attack ? .8 + .12 * e.fight : 0; d.pace = Math.min(1.05, e.pace * (1 + chase + (race ? .03 : .006) * Math.sin(this.time * (.1 + .02 * (e.i % 4)) + e.i * 2.1))) * (e.done ? Math.max(.75, 1 - (this.time - e.done) * .02) : 1);
    }
  }
}
const HOLD = {steer: 0, throttle: 0, brake: 1};
