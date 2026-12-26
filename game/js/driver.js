// The computer's drivers. They steer, brake and accelerate a car with the same physics as the player's, along the fastest line, and make room for others.
import {IONIQ, tuned} from './physics.js';
const G = 9.81, clamp = (x, a, b) => x < a ? a : x > b ? b : x;
// The line as seen by a driver: place, bend, height; made once
export const LANES = [-1, -.66, -.33, 0, .33, .66, 1];
export class Line {
  // side: 0 for the ideal line; up to -1 (right edge) or 1 (left edge) for a lane beside it, which bends with the ideal line but uses less of the road
  constructor(lap, side = 0, main) {
    this.lap = lap; const n = this.n = lap.n, D = lap.D; this.len = lap.length; const X = this.X = new Float32Array(n), Z = this.Z = new Float32Array(n), Y = new Float32Array(n), o = this.o = new Float32Array(n); this.hw = new Float32Array(n);
    if (!main) { const w = i => Math.min(lap.R.lane, D[i * 8 + 7] - lap.R.margin), // the wide patch of tarmac in the hairpin is no lane
        l = this.left = new Float32Array(n), r = this.right = new Float32Array(n); for (let i = 0; i < n; i++) { l[i] = Math.max(w(i), D[i * 8 + 4] + .3); r[i] = Math.min(-w(i), D[i * 8 + 4] - .3); }
      const m = this.mid = new Float32Array(n); for (let i = 0; i < n; i++) { const a = (i + n - 4) % n, b = (i + 4) % n; m[i] = (lap.tz[a] * lap.tx[b] - lap.tx[a] * lap.tz[b]) / 8 / lap.ds; } // bend of the middle of the road
    }
    for (let i = 0; i < n; i++) { const l = o[i] = D[i * 8 + 4] + (main ? ((side > 0 ? main.left[i] : main.right[i]) - D[i * 8 + 4]) * Math.abs(side) : 0); X[i] = D[i * 8] + lap.tz[i] * l; Z[i] = D[i * 8 + 2] - lap.tx[i] * l; Y[i] = D[i * 8 + 1] + D[i * 8 + 3] * l; this.hw[i] = D[i * 8 + 7]; }
    const at = i => (i + n) % n, k = this.k = new Float32Array(n), d = this.d = new Float32Array(n), g = this.g = new Float32Array(n), vert = this.vert = new Float32Array(n), bank = this.bank = new Float32Array(n);
    const sm = (a, r) => { const b = a.slice(); for (let i = 0; i < n; i++) { let s = 0, w = 0; for (let j = -r; j <= r; j++) { const q = 1 - Math.abs(j) / (r + 1); s += b[at(i + j)] * q; w += q; } a[i] = s / w; } };
    for (let i = 0; i < n; i++) { const a = at(i - 2), c = at(i + 2), ux = X[i] - X[a], uz = Z[i] - Z[a], vx = X[c] - X[i], vz = Z[c] - Z[i]; k[i] = 2 * (uz * vx - ux * vz) / (Math.hypot(ux, uz) * Math.hypot(vx, vz) * Math.hypot(ux + vx, uz + vz)); d[i] = Math.hypot(X[at(i + 1)] - X[i], Z[at(i + 1)] - Z[i]); }
    const Ys = Y.slice(); sm(Ys, 6); for (let i = 0; i < n; i++) { g[i] = (Ys[at(i + 3)] - Ys[at(i - 3)]) / 6; bank[i] = D[i * 8 + 3]; } for (let i = 0; i < n; i++) vert[i] = (g[at(i + 3)] - g[at(i - 3)]) / 6; sm(k, main ? 5 : 3); sm(vert, 3); if (!main) this.lanes = LANES.map(q => q ? new Line(lap, q, this) : this); this.known = new Map();
  }
  get(a, s) { const L = this.len, n = this.n; if (s < 0 || s >= L) s = ((s % L) + L) % L; const x = s / L * n; let i = x | 0; const f = x - i; if (i >= n) i = 0; return a[i] * (1 - f) + a[i + 1 < n ? i + 1 : 0] * f; }
  // metres left of the middle for lane q at s; beyond 1 it lies off the road
  lane(q, s) { const o = this.get(this.o, s); if (!q) return o; const a = Math.abs(q), e = this.get(q > 0 ? this.left : this.right, s); return a <= 1 ? o + (e - o) * a : e + Math.sign(q) * (a - 1) * 3; }
  // the lane a car at this place is in
  place(s, lat) { const o = this.get(this.o, s), g = lat > o ? 1 : -1, w = Math.abs(this.get(g > 0 ? this.left : this.right, s) - o), d = Math.abs(lat - o); return g * (d < w ? d / w : 1 + (d - w) / 3); }
  span(s) { return this.get(this.left, s) - this.get(this.right, s); }
  // how fast a car can go everywhere; use: share of the grip the driver uses
  speeds(spec = IONIQ, use = {}) { const key = spec.id + (spec.tune || '') + JSON.stringify(use); if (!this.known.has(key)) this.known.set(key, this.work(spec, use)); return this.known.get(key); }
  // the same on ground with less grip: g is the share of the dry grip, in steps of 4 %
  slick(spec, use, g) { const k = Math.round(g * 25) / 25; if (k >= .995) return this.speeds(spec, use); const key = 'g' + k + spec.id + (spec.tune || '') + JSON.stringify(use || {}); if (!this.known.has(key)) this.known.set(key, this.work({...spec, mu: spec.mu * k, muX: spec.muX * k}, use || {})); return this.known.get(key); }
  // the car tuned until its best lap by the sums is that of another car
  match(spec, like = IONIQ) {
    const key = 'match' + spec.id + like.id; if (spec.id === like.id) return spec; if (!this.known.has(key)) { const t = this.speeds(like).time; let a = Math.log(.4), b = Math.log(6); for (let i = 0; i < 11; i++) { const m = (a + b) / 2; if (this.work(tuned(spec, Math.exp(m)), {}).time > t) a = m; else b = m; } this.known.set(key, tuned(spec, Math.exp((a + b) / 2))); } return this.known.get(key);
  }
  // where the braking for each corner starts, and where the car is slowest in it
  turns(v) {
    const n = this.n, out = []; for (let i = 0; i < n; i++) { let low = true; for (let j = 1; j <= 25 && low; j++) if (v[(i + j) % n] < v[i] || v[(i - j + n) % n] <= v[i]) low = false; if (!low) continue; let a = i, top = v[i]; for (let j = 1; j < 220; j++) { const q = (i - j + n) % n; if (v[q] < top - .3) break; if (v[q] > top * 1.002) { top = v[q]; a = q; } } if (top > v[i] * 1.1) out.push({from: a * this.len / n, low: i * this.len / n, side: Math.sign(this.k[i])}); }
    return out;
  }
  work(spec, use) {
    const pull = spec.drive.gears?.length === 1 ? spec.drive.torque * spec.drive.final * spec.drive.eff / spec.radius / spec.mass : 99; // one gear: no more thrust however slowly it goes
    const T = this.lap.R, ds = this.lap.ds, n = this.n, {side = .82, bold = .90, brake = .74, drive = .74} = {...spec.use, ...use}, mu = spec.mu, M = spec.mass, v = new Float32Array(n), room = new Float32Array(n), d = spec.drive, P = (d.kind === 'ev' ? (d.front.power + d.rear.power) * .93 : d.power) * d.eff, share = d.kind === 'ev' || d.layout === 'awd' ? 1 : d.layout === 'fwd' ? spec.front * .92 : (1 - spec.front) * 1.12;
    for (let i = 0; i < n; i++) { const k = Math.abs(this.k[i]), m = mu * (T.bold(i * ds) ? bold : side) * T.grip(i * ds), b = Math.sign(-this.k[i]) * this.bank[i], s = (m + b) * G; v[i] = Math.min(spec.top * .99, Math.sqrt(s / Math.max(k - m * this.vert[i] - (spec.clA[0] + spec.clA[1]) * .6 / M * m, 2e-3))); room[i] = s; }
    const vmax = v.slice(), air = .5 * 1.215 * spec.cdA / M, left = (u, i) => Math.sqrt(Math.max(.0, 1 - Math.min(1, u * u * Math.abs(this.k[i]) / Math.max(1, room[i] + mu * this.vert[i] * u * u)) ** 2));
    for (let pass = 0; pass < 2; pass++) {
      for (let q = 0; q < n * 2; q++) { const i = q % n, j = (i + 1) % n, u = v[i], a = Math.min(drive * mu * (T.rally ? T.grip(i * ds) : 1) * G * share * left(u, i), P / M / Math.max(u, 5), pull) - air * u * u - .013 * G - G * this.g[i]; v[j] = Math.min(v[j], Math.sqrt(Math.max(4, u * u + 2 * a * this.d[i]))); }
      for (let q = n * 2; q > 0; q--) { const i = q % n, j = (i + n - 1) % n, u = v[i], a = brake * mu * T.grip(i * ds) * G * left(u, i) + air * u * u + G * this.g[j]; v[j] = Math.min(v[j], Math.sqrt(u * u + 2 * a * this.d[j])); }
    }
    let t = 0; for (let i = 0; i < n; i++) t += this.d[i] * 2 / (v[i] + v[(i + 1) % n]); return {v, vmax, time: t, turns: this.turns(v)};
  }
}
export class Driver {
  // pace: share of what the car can do; line: how wide from the best line, metres; seed for little mistakes
  constructor(car, line, {pace = 1, seed = 1, use, tidy = 1} = {}) {
    this.car = car; this.line = line; this.pace = pace; this.use = use; this.g = 1; this.f = {}; this.in = {steer: 0, throttle: 0, brake: 0}; this.sp = line.speeds(car.spec, use); this.lanes = line.lanes.map(l => l.speeds(car.spec, use).v); this.grips = line.lanes.map(l => l.speeds(car.spec, use).vmax); this.seed = seed; this.tidy = tidy; this.latErr = 0; this.stuck = 0; this.back = 0; this.clear();
  }
  // the road has become wetter or drier: plan with that grip, one lane at a time so that no picture has to wait
  sky(g) { const k = Math.round(g * 25) / 25, L = this.line, S = this.car.spec; if (k !== this.g) { this.g = k; this.todo = 0; } if (this.todo === undefined) return; const i = this.todo++; if (i === 0) { this.sp = L.slick(S, this.use, this.g); return; } const q = L.lanes[i - 1].slick(S, this.use, this.g); this.lanes[i - 1] = q.v; this.grips[i - 1] = q.vmax; if (i >= L.lanes.length) this.todo = undefined; }
  // late: metres it brakes too late, over: how much too fast it means to go through (m/s), left: metres until it notices, wide: metres it runs wide, yank: seconds of locked rear wheels, all by mistake (see World.slip)
  // q: the lane it is in, 0 is the ideal line; off: metres beside that lane after a knock or an excursion; want, lo, hi: the lane it is told to take and its limits; dodge: metres to lean away from a car alongside; stay: metres outside the lane to keep while waiting to rejoin
  clear(q = 0) { this.q = q; this.qv = 0; this.off = 0; this.want = 0; this.lo = -9; this.hi = 9; this.dodge = 0; this.stay = 0; this.cap = 99; this.capA = 0; this.attack = 0; this.late = 0; this.over = 0; this.left = 0; this.wide = 0; this.yank = 0; }
  // speed on lane q at s
  speed(q, s) { const L = this.line; if (!q) return L.get(this.sp.v, s); const x = (clamp(q, -1, 1) + 1) * 3, i = Math.min(5, Math.floor(x)), g = x - i; return Math.min(L.get(this.lanes[i], s) * (1 - g) + L.get(this.lanes[i + 1], s) * g, L.get(this.sp.v, s)) * (1 - .008 * Math.min(1, Math.abs(q) * 4)); }
  // the highest speed at s from which lane q can still be driven when braking with share b of the grip: later than its usual braking
  latest(q, s, b) { const L = this.line, x = (clamp(q, -1, 1) + 1) * 3, i = Math.min(5, Math.floor(x)), g = x - i; let m = 99; for (let p = 0; p < 130; p += 10) { const u = L.get(this.grips[i], s + p) * (1 - g) + L.get(this.grips[i + 1], s + p) * g; m = Math.min(m, Math.sqrt(u * u * .97 + 2 * b * this.car.spec.mu * this.g * G * p)); } return m; }
  update(dt) {
    const c = this.car, S = c.spec, L = this.line, f = this.f, o = this.in; L.lap.find(c.p[0], c.p[2], f); const s = f.s, v = Math.max(c.speed, .5);
    // move to the wanted lane without hurry
    const half = L.span(s) / 2, bend = Math.abs(c.gLat), top = clamp(v * .11, .7, 3.4) * (1 - .4 * Math.min(1, bend)), to = this.lo > this.hi ? (this.lo + this.hi) / 2 : clamp(this.want, this.lo, this.hi);
    if (to || this.q || this.qv) { const w = clamp((to - this.q) * half * 1.7, -top, top); this.qv += clamp(w - this.qv, -6 * dt, 6 * dt); this.q = clamp(this.q + this.qv / half * dt, -1, 1); if (!to && Math.abs(this.q) < .004 && Math.abs(this.qv) < .06) this.q = this.qv = 0; }
    if (this.off) { const w = clamp((this.stay - this.off) * 1.1, -2.4, 2.4) * dt; this.off = Math.abs(this.off) < .02 && !this.stay ? 0 : this.off + w; }
    // knocked or drifted away from its lane: plan on from where it is, do not swerve back
    { const e = L.lane(this.q, s) + this.off - f.lat, m = this.q || this.off || this.lo > -9 || this.hi < 9 ? 1 : 1.6; if (Math.abs(e) > m) { const at = f.lat + Math.sign(e) * m, r = L.get(L.o, s), w = Math.max(3, Math.abs(L.get(at > r ? L.left : L.right, s) - r)); this.q = clamp((at - r) / w, -1, 1); this.qv = 0; this.off = at - L.lane(this.q, s); } }
    // where the lane is, a little ahead
    const plain = !this.q && !this.off && !this.dodge, lane = p => { const r = L.lane(this.q, p); if (plain) return r; const w = L.get(L.hw, p) - S.width / 2 - .1, x = Math.abs(this.off) < 1.5 ? 0 : 99, i = L.get(L.o, p); return clamp(r + this.off + this.dodge, Math.min(-w, i) - .3 - x, Math.max(w, i) + .3 + x); };
    const look = clamp(v * .32, L.lap.R.look, 17), a = L.lap.point(s + look, lane(s + look) + this.wide + (plain ? 0 : this.qv * look / v * .6), T0), R = c.R, dx = a.x - c.p[0], dz = a.z - c.p[2], x = dx * R[0] + dz * R[6], z = dx * R[2] + dz * R[8], lat = lane(s) - f.lat; this.latErr = lat; const beta = Math.atan2(c.v[0] * R[0] + c.v[2] * R[6], Math.max(2, c.forward));
    let kLine = L.get(L.k, s + v * .13); if (!plain) { // the bend of the lane it really drives
      const q = s + v * .13, h = 5 + v * .12, A = L.lap.point(q - h, lane(q - h), P0), B = L.lap.point(q, lane(q), P1), C = L.lap.point(q + h, lane(q + h), P2), ux = B.x - A.x, uz = B.z - A.z, wx = C.x - B.x, wz = C.z - B.z; kLine = 2 * (uz * wx - ux * wz) / (Math.hypot(ux, uz) * Math.hypot(wx, wz) * Math.hypot(ux + wx, uz + wz) || 1); this.kNow = kLine; } else this.kNow = 0;
    const kGo = 2 * x / Math.max(9, x * x + z * z), k = .62 * kGo + .38 * kLine, us = .00125 * v * v, st = k * (S.wheelbase + us) + lat * .012 / (1 + v * .02) + (k * v - c.w[1]) * .055 + beta * .25 - c.pull;
    // no more steering than the front tyres can use
    const free = Math.atan2(c.v[0] * R[0] + c.v[2] * R[6] + c.w[1] * c.a, v), lim = S.peakA * 1.05; o.steer = clamp(clamp(st, v > 5 ? free - lim : -9, v > 5 ? free + lim : 9) / S.steerMax, -1, 1);
    // speed: what the bend allows, a touch ahead for the feet's delay
    const p = this.pace, ahead = s + v * .06; let t0 = this.speed(this.q, ahead) * p; const t1 = this.speed(this.q, s + v * .06 + 4) * p; if (this.late) { t0 = Math.max(t0, this.speed(this.q, ahead - this.late) * p) + this.over; this.left -= v * dt; if (this.left < 0 || Math.abs(this.off) > .8) this.late = 0; } let push = false; if (this.attack) { const u = this.latest(this.q, ahead, this.attack) * p; if (u > t0) { t0 = u; push = true; } } let target = Math.min(t0, this.cap); const acc = push && t0 <= this.cap ? c.forward > t0 - 1.5 ? -this.attack * S.mu * G * .85 : 0 : this.cap < t0 && this.capA !== null ? this.capA : (t1 * t1 - t0 * t0) / 8, err = target - c.forward; const offLine = clamp(Math.abs(lat) - 1.2, 0, 3) + clamp(Math.abs(this.off) - .5, 0, 3); target -= offLine * 1.5;
    let u = acc / G + err * (err > 0 ? .55 : .42) + .02; const room = Math.sqrt(Math.max(.06, 1 - (Math.abs(c.gLat) / (S.mu * this.g)) ** 2)); 
    if (u >= 0) { o.throttle = clamp(u * 1.4, 0, 1); if (Math.abs(c.gLat) > .55) o.throttle = Math.min(o.throttle, clamp(room * 1.25, .12, 1)); o.brake = 0; if (err > 1.2 && Math.abs(c.gLat) < .5) o.throttle = 1; } else { o.throttle = 0; const b = -u - .05; o.brake = clamp(b / (S.brake.g || 1.25), 0, room); if (b < .03) o.brake = 0; }
    // on the grass: little brake, or it only slides
    if (this.off && c.wheels[0].soft > .5 && c.wheels[1].soft > .5) o.brake = Math.min(o.brake, Math.abs(beta) < .1 ? .6 : .3);
    if (Math.abs(beta) > .22 && v > 8) o.throttle *= .3;
    o.handbrake = this.yank > 0 ? 1 : 0; if (this.yank > 0) this.yank -= dt;
    // nose against a wall: back out, then try again
    o.reverse = false; this.stuck = c.speed < 1 && this.cap > 4 && this.off ? this.stuck + dt : 0; if (this.stuck > 1.2) this.back = 1.8; if (this.back > 0) { this.back -= dt; this.stuck = 0; o.reverse = true; o.steer = -Math.sign(o.steer || 1); o.throttle = .5; o.brake = 0; }
    o.boost = 0; if (S.drive.boost && this.boost && c.cool <= 0 && !c.boost && o.throttle > .95 && Math.abs(c.gLat) < .55 && L.lap.R.boost(s, this.hunt)) o.boost = 1; o.boostOff = c.boost && o.brake > .3; return o;
  }
}
const T0 = {}, P0 = {}, P1 = {}, P2 = {};
// how the owner drives: bold at turn 1, some in hand elsewhere (a high 58)
export const OWNER = {side: .765, bold: .97, brake: .67, drive: .72};
