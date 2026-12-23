// The computer's drivers. They steer, brake and accelerate a car with the same physics as the player's, along the fastest line, and make room for others.
import {IONIQ} from './physics.js';
const G = 9.81, clamp = (x, a, b) => x < a ? a : x > b ? b : x;
// The line as seen by a driver: place, bend, height; made once
export class Line {
  // part: undefined for the ideal line, or a lane from -1 (right edge) to 1 (left edge)
  constructor(lap, part) {
    this.lap = lap; const n = this.n = lap.n, D = lap.D; this.len = lap.length; const X = this.X = new Float32Array(n), Z = this.Z = new Float32Array(n), Y = new Float32Array(n), o = this.o = new Float32Array(n); this.hw = new Float32Array(n);
    for (let i = 0; i < n; i++) { const l = o[i] = part === undefined ? D[i * 8 + 4] : part * (D[i * 8 + 7] - 1.15); X[i] = D[i * 8] + lap.tz[i] * l; Z[i] = D[i * 8 + 2] - lap.tx[i] * l; Y[i] = D[i * 8 + 1] + D[i * 8 + 3] * l; this.hw[i] = D[i * 8 + 7]; }
    const at = i => (i + n) % n, k = this.k = new Float32Array(n), d = this.d = new Float32Array(n), g = this.g = new Float32Array(n), vert = this.vert = new Float32Array(n), bank = this.bank = new Float32Array(n);
    const sm = (a, r) => { const b = a.slice(); for (let i = 0; i < n; i++) { let s = 0, w = 0; for (let j = -r; j <= r; j++) { const q = 1 - Math.abs(j) / (r + 1); s += b[at(i + j)] * q; w += q; } a[i] = s / w; } };
    for (let i = 0; i < n; i++) { const a = at(i - 2), c = at(i + 2), ux = X[i] - X[a], uz = Z[i] - Z[a], vx = X[c] - X[i], vz = Z[c] - Z[i]; k[i] = 2 * (uz * vx - ux * vz) / (Math.hypot(ux, uz) * Math.hypot(vx, vz) * Math.hypot(ux + vx, uz + vz)); d[i] = Math.hypot(X[at(i + 1)] - X[i], Z[at(i + 1)] - Z[i]); }
    const Ys = Y.slice(); sm(Ys, 6); for (let i = 0; i < n; i++) { g[i] = (Ys[at(i + 3)] - Ys[at(i - 3)]) / 6; bank[i] = D[i * 8 + 3]; } for (let i = 0; i < n; i++) vert[i] = (g[at(i + 3)] - g[at(i - 3)]) / 6; sm(k, part === undefined ? 3 : 5); sm(vert, 3); if (part === undefined) this.lanes = [-1, -.5, 0, .5, 1].map(q => new Line(lap, q)); this.known = new Map();
  }
  get(a, s) { const x = ((s % this.len) + this.len) % this.len / this.len * this.n, i = Math.floor(x) % this.n, f = x - Math.floor(x); return a[i] * (1 - f) + a[(i + 1) % this.n] * f; }
  // how fast a car can go everywhere; use: share of the grip the driver uses
  speeds(spec = IONIQ, use = {}) { const key = spec.id + JSON.stringify(use); if (!this.known.has(key)) this.known.set(key, this.work(spec, use)); return this.known.get(key); }
  work(spec, use) {
    const n = this.n, {side = .82, bold = .90, brake = .74, drive = .74} = use, mu = spec.mu, M = spec.mass, v = new Float32Array(n), room = new Float32Array(n), d = spec.drive, P = (d.kind === 'ev' ? (d.front.power + d.rear.power) * .93 : d.power) * d.eff, share = d.kind === 'ev' || d.layout === 'awd' ? 1 : d.layout === 'fwd' ? spec.front * .92 : (1 - spec.front) * 1.12;
    for (let i = 0; i < n; i++) { const k = Math.abs(this.k[i]), m = mu * (i < 330 || i > 1800 ? bold : side) * trackGrip(i), b = Math.sign(-this.k[i]) * this.bank[i], s = (m + b) * G; v[i] = Math.min(spec.top * .99, Math.sqrt(s / Math.max(k - m * this.vert[i] - (spec.clA[0] + spec.clA[1]) * .6 / M * m, 2e-3))); room[i] = s; }
    const vmax = v.slice(), air = .5 * 1.215 * spec.cdA / M, left = (u, i) => Math.sqrt(Math.max(.0, 1 - Math.min(1, u * u * Math.abs(this.k[i]) / Math.max(1, room[i] + mu * this.vert[i] * u * u)) ** 2));
    for (let pass = 0; pass < 2; pass++) {
      for (let q = 0; q < n * 2; q++) { const i = q % n, j = (i + 1) % n, u = v[i], a = Math.min(drive * mu * G * share * left(u, i), P / M / Math.max(u, 5)) - air * u * u - .013 * G - G * this.g[i]; v[j] = Math.min(v[j], Math.sqrt(Math.max(4, u * u + 2 * a * this.d[i]))); }
      for (let q = n * 2; q > 0; q--) { const i = q % n, j = (i + n - 1) % n, u = v[i], a = brake * mu * trackGrip(i) * G * left(u, i) + air * u * u + G * this.g[j]; v[j] = Math.min(v[j], Math.sqrt(u * u + 2 * a * this.d[j])); }
    }
    let t = 0; for (let i = 0; i < n; i++) t += this.d[i] * 2 / (v[i] + v[(i + 1) % n]); return {v, vmax, time: t};
  }
}
export class Driver {
  // pace: share of what the car can do; line: how wide from the best line, metres; seed for little mistakes
  constructor(car, line, {pace = 1, seed = 1, use, tidy = 1} = {}) {
    this.car = car; this.line = line; this.pace = pace; this.f = {}; this.in = {steer: 0, throttle: 0, brake: 0}; this.sp = line.speeds(car.spec, use); this.lanes = line.lanes.map(l => l.speeds(car.spec, use).v); this.mix = 0; this.abs = 0; this.want = null; this.cap = 99; this.follow = 1e9; this.seed = seed; this.tidy = tidy; this.ie = 0; this.wander = 0; this.stuck = 0; this.boostAt = null; this.latErr = 0; this.lo = -99; this.hi = 99;
  }
  update(dt) {
    const c = this.car, S = c.spec, L = this.line, f = this.f, o = this.in; L.lap.find(c.p[0], c.p[2], f); const s = f.s, v = Math.max(c.speed, .5), sg = Math.sign(c.forward) || 1;
    // alone: the ideal line. In traffic: a fixed place on the road, reached without hurry
    const busy = this.want !== null || this.lo > -90 || this.hi < 90; if (busy) { if (this.mix < .02) this.abs = f.lat; const w = clamp(this.want ?? L.get(L.o, s), this.lo, Math.max(this.lo, this.hi)); this.abs += clamp((w - this.abs) * 2.2, -1, 1) * dt * clamp(v * .11, .7, 3.4); } this.mix = clamp(this.mix + (busy ? 1.9 : -.85) * dt, 0, 1);
    // where the line is, and which way it runs, a little ahead
    const lane = q => { const w = L.get(L.hw, q) - S.width / 2 - .1, r = L.get(L.o, q); let y = this.mix ? r + (clamp(this.abs, -w - 1.6, w + 1.6) - r) * this.mix * this.mix * (3 - 2 * this.mix) : r; if (this.lo > this.hi) y = (this.lo + this.hi) / 2; else y = clamp(y, this.lo, this.hi); return clamp(y, Math.min(-w, r) - .3, Math.max(w, r) + .3); };
    const look = clamp(v * .32, 3.5, 17), a = L.lap.point(s + look, lane(s + look), T0), R = c.R, dx = a.x - c.p[0], dz = a.z - c.p[2], x = dx * R[0] + dz * R[6], z = dx * R[2] + dz * R[8], lat = lane(s) - f.lat; this.latErr = lat; const beta = Math.atan2(c.v[0] * R[0] + c.v[2] * R[6], Math.max(2, c.forward));
    let kLine = L.get(L.k, s + v * .13); if (this.mix > .05 || this.lo > -90 || this.hi < 90) { // the bend of the lane it really drives
      const q = s + v * .13, h = 5 + v * .12, A = L.lap.point(q - h, lane(q - h), P0), B = L.lap.point(q, lane(q), P1), C = L.lap.point(q + h, lane(q + h), P2), ux = B.x - A.x, uz = B.z - A.z, wx = C.x - B.x, wz = C.z - B.z; kLine = 2 * (uz * wx - ux * wz) / (Math.hypot(ux, uz) * Math.hypot(wx, wz) * Math.hypot(ux + wx, uz + wz) || 1); this.kNow = kLine; } else this.kNow = 0;
    const kGo = 2 * x / Math.max(9, x * x + z * z), k = .62 * kGo + .38 * kLine, us = .00125 * v * v, st = k * (S.wheelbase + us) + lat * .012 / (1 + v * .02) + (k * v - c.w[1]) * .055 + beta * .25;
    // no more steering than the front tyres can use
    const free = Math.atan2(c.v[0] * R[0] + c.v[2] * R[6] + c.w[1] * c.a, v), lim = S.peakA * 1.05; o.steer = clamp(clamp(st, v > 5 ? free - lim : -9, v > 5 ? free + lim : 9) / S.steerMax, -1, 1);
    // speed: what the bend allows, a touch ahead for the feet's delay
    const V = this.sp.v, p = this.pace, at = q => { const r = L.get(V, q); if (this.mix < .05) return r; const x = clamp(this.abs / Math.max(1, L.get(L.hw, q) - 1.15), -1, 1) * 2 + 2, i = Math.min(3, Math.floor(x)), g = x - i, u = L.get(this.lanes[i], q) * (1 - g) + L.get(this.lanes[i + 1], q) * g; return r + (Math.min(u, r * 1.02) - r) * this.mix; }, t0 = at(s + v * .06) * p, t1 = at(s + v * .06 + 4) * p; let target = Math.min(t0, this.cap); const acc = this.cap < t0 ? 0 : (t1 * t1 - t0 * t0) / 8, err = target - c.forward; const offLine = clamp(Math.abs(lat) - 1.2, 0, 3); target -= offLine * 1.5;
    let u = acc / G + err * (err > 0 ? .55 : .42) + .02; const room = Math.sqrt(Math.max(.06, 1 - (Math.abs(c.gLat) / S.mu / 1.0) ** 2)); if (this.follow < 1e8) u = Math.min(u, this.follow);
    if (u >= 0) { o.throttle = clamp(u * 1.4, 0, 1); if (Math.abs(c.gLat) > .55) o.throttle = Math.min(o.throttle, clamp(room * 1.25, .12, 1)); o.brake = 0; if (err > 1.2 && Math.abs(c.gLat) < .5) o.throttle = 1; } else { o.throttle = 0; const b = -u - .05; o.brake = clamp(b / 1.25, 0, room); if (b < .03) o.brake = 0; }
    if (Math.abs(beta) > .22 && v > 8) o.throttle *= .3;
    o.boost = 0; if (S.drive.boost && this.boost && c.cool <= 0 && !c.boost && o.throttle > .95 && Math.abs(c.gLat) < .55 && ((s > 1690 && s < 2030) || (s > 790 && s < 900))) o.boost = 1; o.boostOff = c.boost && o.brake > .3; return o;
  }
}
const T0 = {}, P0 = {}, P1 = {}, P2 = {};
// The owner's lap (75 mph at the first kerb, a high 58) asks for more grip in turn 1 and on the main straight than in the infield; the same split as in web/src/knockhill/raceline.py
export const trackGrip = s => s < 330 || s > 1800 ? 1.05 : s < 365 ? 1.05 - (s - 330) / 35 * .08 : s > 1770 ? .97 + (s - 1770) / 30 * .08 : .97;
// how the owner drives: bold at turn 1, some in hand elsewhere (a high 58)
export const OWNER = {side: .765, bold: .97, brake: .67, drive: .72};
