// Everything that happens on track, without any drawing: walls, contact between cars, laps and sectors, traffic, races.
import {Car, IONIQ, ASSISTS} from './physics.js';
import {Line, Driver, trackGrip} from './driver.js';
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
export const SECTORS = [697, 1508];      // timing points of the circuit's own timekeepers, metres after the line (TSL result sheets)
export class Walls {
  constructor(barriers, pit) {
    this.seg = []; const cut = pit?.openings || [];
    const add = (w, solid) => { const P = w.p; for (let i = 0; i + 1 < P.length; i++) { const [ax, az] = P[i], [bx, bz] = P[i + 1], mx = (ax + bx) / 2, mz = (az + bz) / 2, l = Math.hypot(bx - ax, bz - az); if (l < .02 || cut.some(o => inside(o, mx, mz))) continue; this.seg.push({ax, az, bx, bz, l, tx: (bx - ax) / l, tz: (bz - az) / l, soft: w.kind === 'tyre' ? .12 : .22, hard: solid || w.kind !== 'tyre', side: solid ? 0 : w.side}); } };
    const inside = (o, x, z) => o.x0 !== undefined ? x > o.x0 && x < o.x1 && z > o.z0 && z < o.z1 : o.p ? poly(o.p, x, z) : Math.hypot(x - o.x, z - o.z) < (o.r || 5);
    const poly = (p, x, z) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > z) !== (p[j][1] > z) && x < (p[j][0] - p[i][0]) * (z - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
    const own = pit?.walls?.length; for (const w of barriers.walls) if (!(own && w.name === 'pit')) add(w, false); for (const w of pit?.walls || []) add(w, true);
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
    c.kick(rx, -.15, rz, nx * J + tx * Jt, 0, nz * J + tz * Jt); c.hit = Math.max(c.hit, -vn); c.hitAt = [rx, rz]; if (Math.abs(vt) > 3) c.rub = Math.max(c.rub || 0, Math.abs(vt));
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
  b.kick(rb[0], 0, rb[1], nx * J + tx * Jt, 0, nz * J + tz * Jt); a.kick(ra[0], 0, ra[1], -nx * J - tx * Jt, 0, -nz * J - tz * Jt); a.hit = Math.max(a.hit, -vn); b.hit = Math.max(b.hit, -vn); a.hitAt = ra; b.hitAt = rb; return true;
}
// Laps of one car
export class Timer {
  constructor(length) { this.L = length; this.laps = []; this.lap = 0; this.t = 0; this.on = false; this.valid = true; this.why = ''; this.split = []; this.last = null; this.best = null; this.bestSplit = [null, null, null]; this.trace = null; this.bestTrace = null; this.delta = null; this.dist = 0; this.s = null; this.events = []; this.off = 0; }
  // s: place on the lap, out: all four wheels off, now: seconds since the last call
  tick(s, dt, out) {
    if (this.s === null) { this.s = s; return; } const L = this.L; let d = s - this.s; if (d > L / 2) d -= L; if (d < -L / 2) d += L; const was = this.s; this.s = s; this.dist += d; const back = d < 0;
    if (this.on) { this.t += dt; if (out) { this.off += dt; if (this.off > .12 && this.valid) { this.valid = false; this.why = 'Track limits'; this.events.push({kind: 'limits'}); } } else this.off = 0; if (Math.abs(d) > 30) { this.valid = false; this.why = 'Missed part of the lap'; } }
    if (this.on && this.trace) { const i = Math.floor(s / 10); if (d > 0 && this.trace[i] === undefined) this.trace[i] = this.t; if (this.bestTrace) { const b = this.bestTrace, x = s / 10 - .5, k = Math.floor(s / 10), u = b[k], w = b[k + 1]; if (u !== undefined && w !== undefined) this.delta = this.t - (u + (w - u) * (s / 10 - k)); } } void back;
    const cross = q => was < q && s >= q && d > 0 && d < 30; const frac = q => d > 0 ? (s - q) / d * dt : 0;
    if (this.on) for (let i = 0; i < 2; i++) if (cross(SECTORS[i]) && this.split.length === i) { const T = this.t - frac(SECTORS[i]) - (i ? this.split[0] : 0); this.split.push(T); this.sector(i, T); }
    if (was > L - 60 && s < 60 && d > 0) { const f = d > 0 ? s / d * dt : 0; if (this.on) { const T = this.t - f; if (this.split.length === 2) { const q = T - this.split[0] - this.split[1]; this.split.push(q); this.sector(2, q); } else { this.valid = false; this.why = this.why || 'Missed part of the lap'; } const rec = {n: this.lap, time: T, split: this.split, valid: this.valid, why: this.why}, best = this.valid && !this.standing && (!this.best || T < this.best.time); this.laps.push(rec); this.last = rec; if (best) { this.best = rec; this.bestTrace = this.trace; this.bestTrace[Math.ceil(L / 10)] = T; this.bestTrace[Math.floor(L / 10)] ??= T; } this.events.push({kind: 'lap', rec, best}); } this.start(f); }
    else if (was < 60 && s > L - 60 && d < 0 && this.on) { this.valid = false; this.why = 'Wrong way'; }
  }
  sector(i, T) { const b = this.bestSplit[i], good = this.valid && (b === null || T < b); this.events.push({kind: 'sector', i, time: T, diff: b === null ? null : T - b, best: good, valid: this.valid}); if (good && !(this.standing && i === 0)) this.bestSplit[i] = T; }
  start(t = 0, standing = false) { this.on = true; this.t = t; this.lap++; this.split = []; this.valid = true; this.why = ''; this.trace = []; this.trace[0] = t; this.delta = null; this.standing = standing; this.off = 0; }
}
const NAMES = ['A. Reid', 'C. Muir', 'J. Kerr', 'S. Baxter', 'L. Drummond', 'R. Innes', 'E. Sinclair', 'M. Lockhart', 'D. Rennie', 'F. Galbraith', 'N. Pringle', 'I. Haldane', 'K. Ogilvie', 'T. Buchan', 'G. Strachan', 'P. Dunbar', 'H. Laing', 'B. Moffat', 'V. Cairns', 'O. Tennant', 'W. Geddes', 'Y. Forsyth'];
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// places on the painted grid: rows of three and two by turns, the front row 69.4 m after the line
export const gridSpot = i => { let row = 8, k = i; for (;;) { const n = row % 2 ? 2 : 3; if (k < n) return {s: 17.4 + row * 6.5 - 2.6, lat: row % 2 ? .6 + (k ? -1.55 : 1.55) : .15 + (1 - k) * 3.05}; k -= n; row--; if (row < 0) row = -1 - 8 + 8, k = Math.min(k, 1); if (row < -4) return {s: -20, lat: 0}; } };
export class World {
  // opt: {mode: practice|trackday|race, player: spec, field: [{spec, colour, pace, name}], laps, assists, start: line|pit|grid, seed}
  constructor({ground, lap, barriers, pit = null, line = new Line(lap)}, opt) {
    Object.assign(this, {ground, lap, pit, line, opt}); this.walls = new Walls(barriers, pit); this.time = 0; this.cars = []; this.rnd = rng(opt.seed || Math.floor(Math.random() * 1e9)); this.state = opt.mode === 'race' ? 'grid' : 'go'; this.lights = 0; this.clock = 0; this.events = []; this.acc = 0; this.finish = []; this.fast = null;
    const field = opt.field || [], names = NAMES.slice().sort(() => this.rnd() - .5); this.me = this.add(opt.player || IONIQ, {name: 'You', human: true, assists: opt.assists}); field.forEach((f, i) => this.add(f.spec, {...f, name: f.name || names[i % names.length]}));
    if (opt.even) { const t = this.me.ai.sp.time; for (const e of this.cars) if (!e.human) { e.pace = clamp(e.pace * e.ai.sp.time / t, .7, 1.04); e.ai.pace = e.pace; } }
    if (opt.mode === 'race') { const order = this.cars.slice(1), at = opt.gridPlace === undefined ? order.length : clamp(opt.gridPlace, 0, order.length); order.sort((a, b) => a.ai.sp.time / a.pace - b.ai.sp.time / b.pace); order.splice(at, 0, this.me); order.forEach((e, i) => { const g = gridSpot(i); this.put(e, g.s, g.lat, 0); e.grid = i + 1; e.lapsDone = 0; }); this.hold = 3 + this.rnd() * .5; }
    else { const g = pit?.garages?.[pit.playerGarage]; if (opt.start === 'pit' && g) { this.me.car.place(g.x, g.z, Math.sin(g.heading), Math.cos(g.heading)); lap.find(g.x, g.z, this.me.f); } else this.put(this.me, opt.start === 'corner' ? 1560 : 1905, null, opt.start === 'corner' ? 25 : 38); const n = this.cars.length; this.cars.slice(1).forEach((e, i) => { const s = (1905 + 150 + (i + .5) * (this.lap.length - 260) / (n - 1)) % this.lap.length; this.put(e, s, null, this.line.get(e.ai.sp.v, s) * e.pace * .8); }); }
  }
  add(spec, o) { const car = new Car(spec, this.ground, o.human ? o.assists : {...ASSISTS.real, tc: 2, esc: 2}), e = {car, spec, human: !!o.human, name: o.name, colour: o.colour, pace: o.pace || 1, f: {}, timer: new Timer(this.lap.length), i: this.cars.length, inp: {steer: 0, throttle: 0, brake: 0}, lapsDone: 0, off: 0, wrong: 0, still: 0, side: 0, gap: 0}; e.ai = new Driver(car, this.line, {pace: e.pace, seed: this.cars.length, use: o.use}); e.ai.boost = !!spec.drive.boost; this.cars.push(e); return e; }
  put(e, s, lat, v) { const p = this.lap.point(s, lat === null ? this.lap.get(s, 4) : lat); e.car.place(p.x, p.z, p.tx, p.tz, v); e.f = {}; this.lap.find(p.x, p.z, e.f); e.timer.s = null; e.ai.off = e.ai.want = 0; e.still = 0; }
  // back on the track where it left it, standing
  reset(e = this.me) { const s = e.f.s ?? 1905, w = Math.max(0, this.lap.get(s, 7) - 1.6); this.put(e, s, clamp(e.f.lat || 0, -w, w), 0); e.timer.valid = false; e.timer.why = 'Reset'; }
  // advance by the time of one picture; input for the player. alpha: how far the picture lies between two steps
  step(dt, inp) {
    const H = 1 / 120; this.acc = Math.min(this.acc + dt, H * 12); while (this.acc >= H) { this.acc -= H; this.tick(H, inp); } return this.acc / H;
  }
  tick(dt, inp) {
    this.time += dt; for (const e of this.cars) { const c = e.car, a = e.was ||= {p: [0, 0, 0], q: [0, 0, 0, 1]}; for (let i = 0; i < 3; i++) a.p[i] = c.p[i]; for (let i = 0; i < 4; i++) a.q[i] = c.q[i]; } const race = this.opt.mode === 'race'; if (this.state === 'grid') { this.clock += dt; const n = Math.floor(this.clock - 1.5); this.lights = clamp(n, 0, 5); if (this.clock > 6.5 + this.hold * .5) { this.state = 'go'; this.lights = 0; this.events.push({kind: 'go'}); for (const e of this.cars) { e.timer.s = e.f.s; e.timer.start(0, true); e.react = .15 + this.rnd() * .25; } this.me.react = 0; } }
    const me = this.me; me.inp = inp; const C = this.cars; for (const e of C) { this.lap.find(e.car.p[0], e.car.p[2], e.f); e.v = e.car.speed; e.car.track = trackGrip(e.f.s); }
    if (this.auto) me.inp = me.ai.update(dt); this.plan(dt);
    for (const e of C) {
      const c = e.car; let i = e.inp; if (!e.human) { if (this.state === 'grid') i = HOLD; else if (e.react > 0) { e.react -= dt; i = HOLD; } else { i = e.ai.update(dt); if (e.inPit) i = HOLD; } e.inp = i; }
      if (this.state === 'grid' && e.human) i = {...i, brake: 1, throttle: 0, boost: 0, reverse: 0}; if (e.human && c.assists.brake && this.state === 'go' && !i.reverse && !this.auto) { const sp = e.ai.sp.v, t = Math.min(this.line.get(sp, e.f.s + e.v * .12), this.line.get(sp, e.f.s + 4)) * 1.0, over = e.v - t; this.helping = over > 0; if (over > -1.5) { i = {...i, throttle: Math.min(i.throttle, clamp(-over / 1.5, 0, 1))}; if (over > .3) i.brake = Math.max(i.brake, clamp(over * .3, 0, .95)); } } if (e.stop) i = {steer: i.steer, throttle: 0, brake: .5}; c.reverse = !!i.reverse; const n = e.human ? 4 : 2; for (let k = 0; k < n; k++) c.step(dt / n, i); this.walls.hit(c);
      if (!Number.isFinite(c.p[0] + c.v[0] + c.q[0] + c.w[1])) { c.q = [0, 0, 0, 1]; this.reset(e); }
    }
    for (let a = 0; a < C.length; a++) for (let b = a + 1; b < C.length; b++) if (!C[a].ghost && !C[b].ghost && collide(C[a].car, C[b].car)) { if (C[a].human || C[b].human) { const o = C[a].human ? C[b] : C[a]; this.touch = o; } }
    for (const e of C) {
      const out = e.car.wheels.every(w => w.kind > 2); e.out = out; const n = e.timer.laps.length; if (this.state !== 'grid') e.timer.tick(e.f.s, dt, out);
      if (e.timer.laps.length > n) { const r = e.timer.last; if (r.valid && !e.timer.laps[n].standing && (!this.fast || r.time < this.fast.time)) { this.fast = {time: r.time, name: e.name, e}; this.events.push({kind: 'fastest', e, time: r.time}); } if (race) { e.lapsDone++; if (!e.done && (e.lapsDone >= this.opt.laps || this.finish.length)) { e.done = this.time; e.total = e.timer.laps.reduce((a, b) => a + b.time, 0); this.finish.push(e); this.events.push({kind: 'finish', e, place: this.finish.length}); } } }
      const dir = Math.cos(e.car.heading - Math.atan2(this.lap.tx[e.f.i], this.lap.tz[e.f.i])); e.wrong = dir < -.3 && e.car.forward > 4 ? e.wrong + dt : 0;
      if (!e.human && this.state === 'go') { e.still = e.v < 1.2 && !(e.react > 0) ? e.still + dt : 0; if (e.still > 5 || e.f.d > 45) { if (Math.hypot(e.car.p[0] - me.car.p[0], e.car.p[2] - me.car.p[2]) > 25 || e.still > 12) { this.put(e, e.f.s, null, 8); if (e.timer.on) { e.timer.valid = false; } } } }
    }
    if (race) this.order();
  }
  prog(e) { return e.lapsDone * this.lap.length + e.f.s; }
  order() { this.rank = this.cars.slice().sort((a, b) => (a.done && b.done ? this.finish.indexOf(a) - this.finish.indexOf(b) : a.done ? -1 : b.done ? 1 : this.prog(b) - this.prog(a))); this.rank.forEach((e, i) => e.place = i + 1); }
  // who is where: passing, following, making room
  plan(dt) {
    const C = this.cars, L = this.lap.length, race = this.opt.mode === 'race'; for (const e of C) e.car.draft = 0;
    for (const e of C) {
      const d = e.ai; let cap = 99, follow = 1e9, want = 0, squeeze = 0; const v = e.v, s = e.f.s, lat = e.f.lat, base = this.line.get(this.line.o, s), hw = this.lap.get(s, 7), half = e.spec.width / 2; let ahead = null, gapA = 1e9, faster = null;
      for (const o of C) {
        if (o === e || o.ghost) continue; let g = o.f.s - s; if (g > L / 2) g -= L; if (g < -L / 2) g += L; if (Math.abs(g) > 95 || o.f.d > 14) continue; const dl = o.f.lat - lat, len = (o.spec.length + e.spec.length) / 2, w = (o.spec.width + e.spec.width) / 2; if (g > 2 && g < 40 && Math.abs(dl) < 1.6 && v > 25) e.car.draft = Math.max(e.car.draft, 1 - g / 40);
        if (e.human) continue;
        if (g > len * .5 && g < 90) { const clear = Math.abs(dl) > w + .35; if (!clear && g < gapA) { ahead = o; gapA = g; } }
        if (Math.abs(g) <= len + 1.5) { const need = w + .55; if (Math.abs(dl) < need + 1) squeeze = -Math.sign(dl || (e.i > o.i ? 1 : -1)) * Math.max(0, need - Math.abs(dl) + .35); }
        if (!race && g < 0 && g > -55 && (o.v > v - 1) && o.human | (o.pace > e.pace + .02)) faster = o;
      }
      if (e.human) continue;
      if (ahead) {
        const o = ahead, len = (o.spec.length + e.spec.length) / 2, room = gapA - len, mine = this.line.get(d.sp.v, s + 25) * e.pace, over = mine - o.v, w = (o.spec.width + e.spec.width) / 2 + .7, ol = o.f.lat;
        const L_ = hw - half - .15, lefts = L_ - (ol + w), rights = (ol - w) + L_; // room on either side
        const straight = Math.abs(this.line.get(this.line.k, s + 30)) < .012 && Math.abs(this.line.get(this.line.k, s + 70)) < .02, can = (over > (race ? .8 : 1.5) || e.passing === o) && room < 14 + over * 3 && (race || straight || o.v < mine * .6);
        if (can && (lefts > 0 || rights > 0)) { if (e.passing !== o) { e.passing = o; e.side = lefts > 0 && (rights <= 0 || Math.abs(ol + w - base) < Math.abs(ol - w - base)) ? 1 : -1; } if ((e.side > 0 ? lefts : rights) <= 0) e.side *= -1; want = clamp(ol + e.side * w, -L_, L_) - base; if (Math.abs(lat - ol) < w - .5) cap = Math.sqrt(Math.max(0, o.v * o.v + 2 * 6 * Math.max(0, room - 1.5))) + .5; }
        else { e.passing = null; const keep = race ? 3 + v * .10 : 8 + v * .42; cap = Math.max(0, Math.sqrt(Math.max(0, o.v * o.v + 2 * 6.5 * Math.max(0, room - keep))) + clamp((room - keep) * .35, -4, 2)); }
      } else e.passing = null;
      if (e.passing || Math.abs(d.off) > .8) { const bend = Math.abs(this.line.get(this.line.k, s + v * .5)); if (bend > .012) cap = Math.min(cap, this.line.get(d.sp.v, s + v * .1) * e.pace * .965); }
      // on a track day the slower car keeps to its side on the straights and lifts for the faster one
      if (faster && !race && !ahead) { const k = Math.abs(this.line.get(this.line.k, s + v * 1.2)); if (k < .008 && v > 20) { want = (base > 0 ? hw - half - .3 : -(hw - half - .3)) - base; cap = Math.min(cap, faster.v * .93); e.point = 1.5; } } e.point = Math.max(0, (e.point || 0) - dt);
      if (squeeze) want = lat + squeeze - base; d.want = want; d.cap = cap; d.pace = e.pace * (1 + .006 * Math.sin(this.time * .13 + e.i * 2.1)) * (e.done ? .75 : 1);
    }
  }
}
const HOLD = {steer: 0, throttle: 0, brake: 1};
