// Free roam on foot: get out when standing still, walk about, get back in, or sit in one of the karts beside the kart track.
const clamp = (x, a, b) => x < a ? a : x > b ? b : x, NONE = {}, R = .30, EYE = 1.66, STEP = .5;   // metres; lower things are stepped over
export class Walker {
  constructor(world) { this.w = world; this.on = false; this.p = [0, 0, 0]; this.v = [0, 0]; this.yaw = 0; this.pitch = 0; this.way = 0; this.bob = 0; this.sink = 0; this.kind = 0; this.steps = 0; }
  get car() { return this.w.me.car; }
  canLeave() { return !this.on && this.w.free && this.car.speed < .7; }
  // where a person is in relation to a car: across it (left is +), along it, half width, half length
  rel(c, x, z) { const M = c.R, dx = x - c.p[0], dz = z - c.p[2]; return [dx * M[0] + dz * M[6], dx * M[2] + dz * M[8], c.spec.width / 2, c.spec.length / 2]; }
  // the driver sits on the right: out through that door, or on the other side when something is in the way
  leave() {
    if (!this.canLeave()) return false; const c = this.car, M = c.R; for (const [s, k] of [[-1, 0], [1, 0], [-1, -1], [1, -1], [0, -1], [0, 1]]) { const u = s * (c.spec.width / 2 + .55), w = s ? .15 + k * 1.6 : k * (c.spec.length / 2 + .6), x = c.p[0] + M[0] * u + M[2] * w, z = c.p[2] + M[6] * u + M[8] * w; if (!this.free(x, z)) continue; this.stand(x, z, Math.atan2(M[2], M[8])); return true; }
    return false;
  }
  stand(x, z, yaw, y = this.car.p[1]) { this.on = true; this.p[0] = x; this.p[2] = z; this.p[1] = this.w.ground.at(x, z, NONE, y + 1.2).y; this.v[0] = this.v[1] = 0; this.yaw = yaw; this.pitch = 0; }
  free(x, z) { for (const s of this.w.walls.near(x, z)) { if (s.h < STEP) continue; const t = clamp((x - s.ax) * s.tx + (z - s.az) * s.tz, 0, s.l); if (Math.hypot(s.ax + s.tx * t - x, s.az + s.tz * t - z) < R + .02) return false; } for (const e of this.w.every) if (!e.gone) { const [a, b, hx, hz] = this.rel(e.car, x, z); if (Math.abs(a) < hx + R && Math.abs(b) < hz + R) return false; } return true; }
  // what can be got into from here: {e, kart} or null
  near() { let b = null, d = 1.5; for (const e of this.w.cars) { if (e.gone || !e.human && !(e.parked && (e.spec.kart || e.spec.rally))) continue; const [a, l, hx, hz] = this.rel(e.car, this.p[0], this.p[2]), D = Math.hypot(Math.max(0, Math.abs(a) - hx), Math.max(0, Math.abs(l) - hz)); if (D < d) { d = D; b = {e, kart: !e.human && !!e.spec.kart, rally: !e.human && !!e.spec.rally}; } } return b; }
  // i: ahead and right -1..1, run, turn and tilt in radians since the last picture
  step(dt, i) {
    this.yaw -= i.turn; this.pitch = clamp(this.pitch - i.tilt, -1.25, 1.2); const n = Math.max(1, Math.hypot(i.ahead, i.right)), top = i.run ? 4.6 : 1.9, s = Math.sin(this.yaw), c = Math.cos(this.yaw), a = i.ahead / n * top, r = i.right / n * top * .85, k = 1 - Math.exp(-dt * 9), p = this.p;
    // right of a person facing +z is -x
    this.v[0] += (s * a - c * r - this.v[0]) * k; this.v[1] += (c * a + s * r - this.v[1]) * k; const x0 = p[0], z0 = p[2], m = Math.max(1, Math.ceil(Math.hypot(...this.v) * dt / .12)); for (let j = 0; j < m; j++) { p[0] += this.v[0] * dt / m; p[2] += this.v[1] * dt / m; this.push(); }
    const g = this.w.ground.at(p[0], p[2], NONE, p[1] + .8); this.kind = g.kind; p[1] += (g.y - p[1]) * (1 - Math.exp(-dt * 16)); if (p[1] < g.y - .25) p[1] = g.y; const went = Math.hypot(p[0] - x0, p[2] - z0), pace = dt > 0 ? went / dt : 0, was = Math.floor(this.way); this.way += went / (i.run ? 1.15 : .74); this.bob += (clamp(pace / 2, 0, 1.4) - this.bob) * k; if (Math.floor(this.way) !== was) this.steps++; this.pace = pace;
  }
  push() {
    const p = this.p; for (let n = 0; n < 2; n++) { for (const s of this.w.walls.near(p[0], p[2])) { if (s.h < STEP) continue; const t = clamp((p[0] - s.ax) * s.tx + (p[2] - s.az) * s.tz, 0, s.l), dx = p[0] - s.ax - s.tx * t, dz = p[2] - s.az - s.tz * t, d = Math.hypot(dx, dz); if (d < R && d > 1e-6) { p[0] += dx / d * (R - d); p[2] += dz / d * (R - d); } }
      for (const e of this.w.every) { if (e.gone) continue; const [a, l, hx, hz] = this.rel(e.car, p[0], p[2]), u = hx + R - Math.abs(a), w = hz + R - Math.abs(l), M = e.car.R; if (u <= 0 || w <= 0 || Math.abs(p[1] - e.car.p[1]) > 2.5) continue; const q = u < w ? [M[0], M[6], u * Math.sign(a || 1)] : [M[2], M[8], w * Math.sign(l || 1)]; p[0] += q[0] * q[2]; p[2] += q[1] * q[2]; } }
  }
  // eye: place, and the small sway of walking
  eye() { const a = this.way * Math.PI, b = this.bob; return {x: this.p[0] + Math.cos(this.yaw) * Math.cos(a) * .012 * b, y: this.p[1] + EYE - Math.abs(Math.cos(a)) * .028 * b, z: this.p[2] - Math.sin(this.yaw) * Math.cos(a) * .012 * b}; }
}
