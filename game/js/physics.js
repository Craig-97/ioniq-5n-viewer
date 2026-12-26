// Car physics. A rigid body in free space, four wheels that move up and down on springs and dampers, tyres that slip along and across at once. Metres, seconds, newtons.
// World: x east, y up, z south. Car: x left, y up, z forward, origin at the centre of gravity. Wheels: 0 front left, 1 front right, 2 rear left, 3 rear right.
import {SURFACE, KIND, stageSurface} from './ground.js';
const G = 9.81, clamp = (x, a, b) => x < a ? a : x > b ? b : x, sign = Math.sign;

// ---------- tyre: force as a share of grip against slip as a share of the slip where grip peaks. Falls to .77 when sliding.
const BB = 1.62, CC = 1.55, EE = .05;
{ /* the curve is scaled below so that it peaks at 1 for slip 1 */ }
const raw = x => Math.sin(CC * Math.atan(BB * x - EE * (BB * x - Math.atan(BB * x)))); let PK = 1; { let m = 0; for (let x = .3; x < 3; x += .001) if (raw(x) > m) { m = raw(x); PK = x; } }
const TAB = new Float32Array(1025); for (let i = 0; i <= 1024; i++) TAB[i] = raw(i / 64 * PK); export const grip = r => { const x = Math.min(r, 15.99) * 64, i = x | 0; return TAB[i] + (TAB[i + 1] - TAB[i]) * (x - i); };

// IONIQ 5 N. From Hyundai's data sheet (12/2023): length, width, wheelbase, tracks, power, torque of each motor, top speed, tyre size. Mass: 2,230 kg kerb weight and the driver.
// Estimated: height of the centre of gravity, springs, dampers, bars, inertia, reduction ratio (that of the standard car). Grip, drag and losses are set so that measured tests and the owner's lap come out (see test/robot.mjs).
// past the peak: the share that is left when the tyre slides freely depends on the ground (.77 of the peak on asphalt)
const hold_ = (rho, keep) => { const g = grip(rho); return 1 - (1 - g) * (1 - keep) / .23; };
export const IONIQ = {
  id: 'ioniq', name: 'Hyundai IONIQ 5 N', mass: 2315, h: .53, wheelbase: 3.0, front: .495, trackF: 1.667, trackR: 1.672, radius: .3615, length: 4.715, width: 1.94, height: 1.585,
  inertia: [4050, 4750, 820],                  // about x (pitch), y (yaw), z (roll), kg m2
  unsprung: 58, spring: [62e3, 66e3], bump: [4200, 4500], rebound: [6200, 6600], bar: [44e3, 34e3], travel: [.085, .095], tyreRate: 330e3, tyreDamp: 900, antiRoll: [.10, .13], antiPitch: .22,
  mu: 1.26, muX: 1.24, load: 5700, sens: .11, peakA: .118, peakK: .092, relaxY: .42, relaxX: .20, wheelInertia: 2.3, trail: .034,
  steerMax: .62, steerRatio: 12.6, ackermann: .55, toe: [0, .0022], camberGain: .05,
  drive: {kind: 'ev', ratio: 10.65, eff: .925, front: {torque: 350, boost: 370, power: 166e3, inertia: .042}, rear: {torque: 390, boost: 400, power: 282e3, inertia: .055}, boost: 478 / 448, fade: [36, 72, .84], split: .42, lsd: 900, maxRpm: 21000},
  brake: {torque: 13800, bias: .635, regen: .24}, cdA: .88, clA: [.02, .05], roll: .0125, top: 260 / 3.6,
};
// the same car with x times the power, grip to go with it and a lower, stiffer body to carry that, as racing series do to let different cars fight each other
export function tuned(spec, x) {
  const d = spec.drive, g = x ** .45, s = {...spec, tune: x, mu: spec.mu * g, muX: spec.muX * g, h: spec.h / Math.max(1, g), spring: spec.spring.map(k => k * Math.max(1, g)), bar: spec.bar.map(k => k * Math.max(1, g)), brake: {...spec.brake, torque: spec.brake.torque * Math.max(1, g)}}; if (d.kind === 'ev') s.drive = {...d, front: {...d.front, torque: d.front.torque * x, boost: d.front.boost * x, power: d.front.power * x}, rear: {...d.rear, torque: d.rear.torque * x, boost: d.rear.boost * x, power: d.rear.power * x}}; else s.drive = {...d, power: d.power * x, torque: d.torque * x, curve: d.curve && d.curve.map(([r, t]) => [r, t * x])};
  return s;
}
// a car for the others, from a line of cars.json
export function carFrom(c) {
  const r = c.radiusF || .33, m = c.mass + 80, k = m / 2315;
  return {...IONIQ, id: c.id, name: c.name, mass: m, h: c.cg || c.height * .335, wheelbase: c.wheelbase, front: c.frontWeight, trackF: c.trackF, trackR: c.trackR, radius: r - .006, length: c.length, width: c.width, height: c.height,
    inertia: [m * (.205 * c.length * .92) ** 2 * 1.9, m * (.29 * c.length) ** 2, m * (.33 * c.width) ** 2 * .9], unsprung: 42, spring: [40e3, 40e3].map((x, i) => x * k * 1.55 * (i ? 2 * (1 - c.frontWeight) : 2 * c.frontWeight)), bump: [3100 * Math.sqrt(k) * 1.2, 3100 * Math.sqrt(k) * 1.2], rebound: [4700 * Math.sqrt(k) * 1.2, 4700 * Math.sqrt(k) * 1.2], bar: [30e3 * k * (c.drive === 'fwd' ? .7 : 1.1), 30e3 * k * (c.drive === 'fwd' ? 1.4 : .7)], tyreRate: 280e3, tyreDamp: 700,
    mu: c.mu || (c.g ? c.g * 1.19 * (c.drive === 'rwd' ? .95 : 1) : 1.2), muX: (c.mu || (c.g ? c.g * 1.19 : 1.2)) * .98, load: m * G / 4, wheelInertia: 1.3, steerRatio: 13,
    drive: {kind: 'ice', layout: c.drive, eff: .87, power: c.powerKW * 1e3, torque: c.torqueNm, gears: c.gears, final: c.finalDrive, redline: c.redline, idle: c.idle || 800, split: c.drive === 'awd' ? .4 : c.drive === 'fwd' ? 1 : 0, lsd: 1300 * (c.lock ?? .8), inertia: c.sound === 'flat6' ? .11 : .15, shift: c.shift || .09, curve: c.curve || null, lag: c.lag || 0, launch: c.launch || 3000},
    brake: {torque: 13800 * k * r / .3615, bias: clamp(c.frontWeight + .72 * (c.cg || c.height * .335) / c.wheelbase + .01, .57, .80), regen: 0}, cdA: c.cdA || .68, clA: c.clA || [.02, .06], top: (c.topSpeedMph || 155) / 2.237};
}
// a rental kart with its driver, after the Sodi GT5 with the Honda GX270 engine: no springs, one solid rear axle that alone is driven and braked, a clutch that takes hold at about 2,000/min.
// Published: engine 6.3 kW at 3600/min and 19 Nm (a little more here, as karts kept for racing have), wheelbase 1.07 m, tyre sizes. Weight, grip and tyre curves are estimated so that a good driver laps in about the 32 s of the track record.
export const KART = {
  id: 'kart', name: 'Sodi SR5', kart: true, sound: 'kart', mass: 238, h: .27, wheelbase: 1.07, front: .42, trackF: 1.13, trackR: 1.14, radius: .1335, length: 1.93, width: 1.34, height: 1.05, inertia: [34, 44, 20], light: .10, tough: true, clear: .045,
  unsprung: 9, spring: [52e3, 60e3], bump: [900, 950], rebound: [1000, 1050], bar: [9e3, 26e3], travel: [.016, .016], tyreRate: 95e3, tyreDamp: 260, antiRoll: [.2, .2], antiPitch: .2,
  mu: 1.42, muX: 1.36, load: 584, sens: .06, peakA: .125, peakK: .10, relaxY: .22, relaxX: .14, wheelInertia: .035, trail: .02, steerMax: .46, steerRatio: 1.9, steerRate: 2.6, ackermann: .5, toe: [0, 0], camberGain: 0,
  drive: {kind: 'ice', layout: 'rwd', eff: .94, power: 6.7e3, torque: 20.5, gears: [1], final: 3.05, redline: 4500, idle: 1500, split: 0, lsd: 60, lockK: 3, inertia: .012, shift: .1, curve: [[1500, 17], [2500, 20.5], [3000, 20], [3600, 17.8], [4100, 14.6], [4500, 10]], lag: 0, launch: 2300},
  brake: {torque: 235, bias: 0, regen: 0, g: .75}, use: {brake: .34, side: .87, bold: .87, drive: .5}, cdA: .62, clA: [0, 0], roll: .015, top: 21,
};
export const ASSISTS = {
  easy: {abs: 1, tc: 2, esc: 2, steer: 1, brake: 1, line: 1}, normal: {abs: 1, tc: 1, esc: 1, steer: 1, brake: 0, line: 1}, real: {abs: 1, tc: 1, esc: 1, steer: 0, brake: 0, line: 0}, off: {abs: 1, tc: 0, esc: 0, steer: 0, brake: 0, line: 0},
};
const COAST = [.015, .06, .11, .17];     // slowing down off the throttle, chosen with the paddles
const ESHIFT = 1.2;
const REACH = [.09, .10, .30];
const T1 = {}, T2 = {};
const torque = (C, rpm) => { if (rpm <= C[0][0]) return C[0][1] * Math.max(.5, rpm / C[0][0]); for (let i = 1; i < C.length; i++) if (rpm <= C[i][0]) { const a = C[i - 1], b = C[i]; return a[1] + (b[1] - a[1]) * (rpm - a[0]) / (b[0] - a[0]); } return C[C.length - 1][1]; };
export class Car {
  constructor(spec, ground, assists = ASSISTS.normal) {
    this.spec = spec; this.ground = ground; this.assists = {...assists}; const S = spec, a = S.wheelbase * (1 - S.front), b = S.wheelbase * S.front; this.a = a; this.b = b;
    this.p = [0, 0, 0]; this.v = [0, 0, 0]; this.q = [0, 0, 0, 1]; this.w = [0, 0, 0]; this.R = new Float64Array(9);
    const sprung = S.mass - 4 * S.unsprung; this.sprung = sprung;
    this.wheels = [0, 1, 2, 3].map(i => {
      const f = i < 2, side = i % 2 ? -1 : 1, x = side * (f ? S.trackF : S.trackR) / 2, z = f ? a : -b, load = sprung * G * (f ? b : a) / S.wheelbase / 2, all = load + S.unsprung * G;
      return {i, front: f, side, x, z, k: S.spring[f ? 0 : 1], c: S.bump[f ? 0 : 1], r: S.rebound[f ? 0 : 1], bar: S.bar[f ? 0 : 1], rest: load / S.spring[f ? 0 : 1], load0: all, y0: -S.h + S.radius - all / S.tyreRate * 0, travel: 0, tv: 0, om: 0, turn: 0, bent: 0, bend: 0, sy: 0, sx: 0, Fz: all, Fx: 0, Fy: 0, kind: 0, soft: 0, clog: 0, grip: 0, slip: 0, slipA: 0, slipK: 0, steer: 0, temp: 70, core: 70, abs: 1, tc: 1, brake: 0, slide: 0, gy: 0, cx: 0, cz: 0, nx: 0, ny: 1, nz: 0, lock: false};
    });
    this.steer = 0; this.throttle = 0; this.brakePedal = 0; this.handbrake = 0; this.reverse = false; this.gear = 1; this.rpm = 0; this.shiftT = 0; this.boost = false; this.boostLeft = 10; this.cool = 0; this.power = 0; this.acc = [0, 0, 0]; this.gLat = 0; this.gLong = 0; this.yawFix = 0; this.time = 0; this.hit = 0; this.scrape = 0; this.escOn = 0; this.tcOn = 0; this.absOn = 0; this.regen = 0; this.used = 0; this.auto = true; this.eshift = false; this.coast = 1; this.tcCut = [1, 1]; this.draft = 0; this.limit = false; this.track = 1; this.frail = false; this.hurtE = 0; this.hurtA = 0; this.harmN = 0;
    this.matrix();
  }
  matrix() { const [x, y, z, w] = this.q, R = this.R; R[0] = 1 - 2 * (y * y + z * z); R[1] = 2 * (x * y - z * w); R[2] = 2 * (x * z + y * w); R[3] = 2 * (x * y + z * w); R[4] = 1 - 2 * (x * x + z * z); R[5] = 2 * (y * z - x * w); R[6] = 2 * (x * z - y * w); R[7] = 2 * (y * z + x * w); R[8] = 1 - 2 * (x * x + y * y); }
  get speed() { return Math.hypot(this.v[0], this.v[2]); }
  get forward() { const R = this.R; return this.v[0] * R[2] + this.v[1] * R[5] + this.v[2] * R[8]; }
  get heading() { return Math.atan2(this.R[2], this.R[8]); }
  // puts the car on the road, facing along (tx, tz)
  place(x, z, tx, tz, speed = 0) {
    const h = Math.atan2(tx, tz), o = this.ground.at(x, z, T1); let {nx, ny, nz} = o; const S = this.spec;
    // plane through the four wheels
    const c = Math.cos(h), s = Math.sin(h), Y = this.wheels.map(w => this.ground.at(x + c * w.x + s * w.z, z - s * w.x + c * w.z, T2, o.y + 1.2).y), pitch = Math.atan2((Y[2] + Y[3] - Y[0] - Y[1]) / 2, S.wheelbase), roll = Math.atan2((Y[0] + Y[2] - Y[1] - Y[3]) / 2, S.trackF), mean = (Y[0] + Y[1]) / 2 * (this.b / S.wheelbase) + (Y[2] + Y[3]) / 2 * (this.a / S.wheelbase);
    const qy = [0, Math.sin(h / 2), 0, Math.cos(h / 2)], qx = [Math.sin(pitch / 2), 0, 0, Math.cos(pitch / 2)], qz = [0, 0, Math.sin(roll / 2), Math.cos(roll / 2)]; this.q = mul(mul(qy, qx), qz); this.matrix();
    this.p = [x, mean + S.h - S.mass * G / 4 / S.tyreRate, z]; const R = this.R; this.v = [R[2] * speed, R[5] * speed, R[8] * speed]; this.w = [0, 0, 0]; for (const w of this.wheels) { w.travel = w.tv = w.sx = w.sy = w.Fx = w.Fy = 0; w.om = speed / S.radius; w.Fz = w.load0; w.abs = w.tc = 1; } this.gear = 1; this.steer = 0; if (this.spec.drive.gears) this.pickGear(speed); return this;
  }
  pickGear(v) { const d = this.spec.drive; this.gear = 1; while (this.gear < d.gears.length && v / this.spec.radius * d.gears[this.gear - 1] * d.final * 9.55 > d.redline * .9) this.gear++; }
  shift(n) { const d = this.spec.drive, top = d.gears ? d.gears.length : 8; if (this.shiftT > 0) return; const g = clamp(this.gear + n, 1, top); if (g !== this.gear) { if (n < 0 && this.rpmIn(g) > (d.redline || 8000) * 1.03) return; this.gear = g; this.shiftT = d.shift || .075; if (n > 0) this.upAt = this.time; this.shifted = n; this.shiftN = (this.shiftN || 0) + 1; } }
  // N e-Shift: the car pretends to have eight gears. Ratios as speeds at which the pretend engine reaches 8000/min, m/s
  static E = [15, 24, 33, 42.5, 52, 61, 69, 77];
  rpmIn(g) { const d = this.spec.drive, v = Math.max(0, this.avgOm() * this.spec.radius); return d.gears ? Math.max(d.idle, this.avgOm() * d.gears[g - 1] * d.final * 9.55) : Math.max(900, v / Car.E[g - 1] * 8000); }
  // the pretend gear that suits the speed
  fit() { this.gear = 1; while (this.gear < 8 && this.rpmIn(this.gear) > 7000) this.gear++; }
  avgOm() { const W = this.wheels, d = this.spec.drive, s = d.gears ? d.split : .5; return Math.abs(s === 1 ? (W[0].om + W[1].om) / 2 : s === 0 ? (W[2].om + W[3].om) / 2 : (W[0].om + W[1].om + W[2].om + W[3].om) / 4); }
  // torque at the wheels of each axle, Nm
  engine(dt, thr) {
    const S = this.spec, d = S.drive, W = this.wheels, v = Math.abs(this.forward); let F = 0, B = 0; this.shiftT = Math.max(0, this.shiftT - dt);
    if (d.kind === 'ev') {
      const on = this.boost && this.boostLeft > 0; if (on) { this.boostLeft -= dt; if (this.boostLeft <= 0) { this.boost = false; this.cool = 10; } } else { if (this.boost) this.boost = false; if (this.cool > 0) { this.cool -= dt; if (this.cool <= 0) { this.cool = 0; this.boostLeft = 10; } } }
      const fade = 1 - (1 - d.fade[2]) * clamp((v - d.fade[0]) / (d.fade[1] - d.fade[0]), 0, 1), ax = (m, a, b) => { const om = Math.abs((a.om + b.om) / 2) * d.ratio, P = m.power * d.eff * (on ? d.boost : 1) * fade; return Math.min((on ? m.boost : m.torque) * d.ratio * .97 * (1 - .25 * this.hurtE), P * (1 - .35 * this.hurtE) / Math.max(om, 20) * d.ratio) * (om * 9.55 > d.maxRpm ? 0 : 1); };
      let f = ax(d.front, W[0], W[1]), r = ax(d.rear, W[2], W[3]); const s = d.split; let want = (f + r) * thr; // share to the front as set, the rest goes where there is room
      let tf = Math.min(f, want * s), tr = Math.min(r, want - tf); tf = Math.min(f, want - tr); let cut = v > S.top ? 0 : 1;
      // N e-Shift: eight pretend gears up to 8000/min. Torque drops out for a moment at each shift and comes back with a shove; at the limiter it is cut as if the fuel stopped
      if (this.eshift) { const rpm = this.rpmIn(this.gear), x = rpm / 8000; if (this.shiftT > 0) { cut *= this.shifted > 0 ? .12 : .4; this.shove = .09; } else if (this.shove > 0) { this.shove -= dt; cut *= this.shifted > 0 ? 1.07 : 1; } if (rpm > 8000) this.fuel = .055; this.fuel = Math.max(0, (this.fuel || 0) - dt); this.limit = this.fuel > 0; cut *= this.limit ? 0 : clamp((.50 + 1.02 * x - .56 * x * x) * ESHIFT, .4, .96); if (this.auto) { if (rpm > (thr > .8 ? 7850 : 3600 + 4000 * thr) && this.gear < 8 && this.shiftT <= 0) this.shift(1); else if (this.gear > 1 && this.shiftT <= 0 && this.rpmIn(this.gear - 1) < (thr > .6 || this.brakePedal > .25 ? 6500 : 2600 + 2500 * thr)) this.shift(-1); } }
      F = tf * cut; B = tr * cut; this.tqF = F; this.tqR = B; this.power = (F * Math.abs(W[0].om + W[1].om) + B * Math.abs(W[2].om + W[3].om)) / 2; this.rpm = this.eshift ? this.rpmIn(this.gear) : v * 60; if (this.reverse) { F = -Math.min(F, 2200) * (v > 9 ? 0 : 1); B = -Math.min(B, 2200) * (v > 9 ? 0 : 1); }
    } else {
      const om = this.avgOm(), g = d.gears[this.gear - 1] * d.final, e = Math.max(d.idle / 9.55, om * g), rpm = e * 9.55; this.rpm = rpm; this.limit = rpm > d.redline;
      // off the line the clutch slips at the revs the driver holds; a turbo needs a moment to fill
      const held = this.gear === 1 && thr > .4 ? Math.max(e * 9.55, Math.min(d.launch, d.redline * .8)) : e * 9.55, full = d.curve ? torque(d.curve, held) : Math.min(d.torque * clamp(.55 + .5 * rpm / (d.idle * 2.6), .5, 1), d.power * (1.0 - .10 * clamp((rpm / d.redline - .93) / .07, 0, 1)) / e); if (this.gear === 1 && held > rpm) this.rpm = held;
      if (d.lag) { const goal = clamp(thr * 1.15 - .1, 0, 1) * clamp((held - 900) / 1500, 0, 1); this.spool = (this.spool || 0) + (goal - (this.spool || 0)) * Math.min(1, dt / (goal > (this.spool || 0) ? d.lag : .18)); } const T = full * (d.lag ? .55 + .45 * this.spool : 1) * (rpm > d.redline ? 0 : 1) * (1 - .35 * this.hurtE);
      let q = T * thr * g * d.eff * (this.shiftT > 0 ? 0 : 1); if (thr < .02 && this.shiftT <= 0) q -= d.torque * .12 * g * clamp(rpm / d.redline, 0, 1) * (om > 1 ? 1 : 0); if (held > rpm + 1 && this.assists.tc) { const f = d.split, on = (f > 0 ? W[0].Fz + W[1].Fz : 0) + (f < 1 ? W[2].Fz + W[3].Fz : 0); q = Math.min(q, on * S.muX * S.radius * .97); } if (this.auto) { if (rpm > d.redline * .985 && this.gear < d.gears.length) this.shift(1); else if (this.gear > 1 && this.rpmIn(this.gear - 1) < d.redline * (thr > .6 || this.brakePedal > .2 ? S.dirt ? .74 : .86 : .55) && !(S.dirt && this.time - (this.upAt || 0) < 1.1)) this.shift(-1); }
      if (this.reverse) q = -Math.min(q, 2500) * (v > 9 ? 0 : 1); F = q * d.split; B = q - F; this.power = Math.max(0, q * om);
    }
    this.used += this.power * dt; return [F, B];
  }
  // one step; input: {steer -1..1 (left is +) or angle at the wheels in radians as steerAngle, throttle, brake, handbrake, boost}
  step(dt, inp) {
    const S = this.spec, lt = S.light || 1, A = this.assists, W = this.wheels, R = this.R, p = this.p, v = this.v, w = this.w, gr = this.ground; this.time += dt;
    const vf = v[0] * R[2] + v[1] * R[5] + v[2] * R[8], vl = v[0] * R[0] + v[1] * R[3] + v[2] * R[6], sp = Math.abs(vf);
    // pedals and steering move no faster than feet and hands
    const thr0 = clamp(inp.throttle || 0, 0, 1), brk0 = clamp(inp.brake || 0, 0, 1); this.throttle += clamp(thr0 - this.throttle, -14 * dt, 9 * dt); this.brakePedal += clamp(brk0 - this.brakePedal, -14 * dt, 11 * dt); this.handbrake = inp.handbrake || 0;
    if (this.eshift && this.boost) { this.boost = false; this.cool = 10 * (1 - this.boostLeft / 10) + .01; } if (inp.boost && !this.eshift && !this.boost && this.boostLeft > 0 && this.cool <= 0) this.boost = true; else if (inp.boostOff && this.boost) { this.boost = false; if (this.boostLeft < 9.8) this.cool = 10 * (1 - this.boostLeft / 10) + .01; }
    let want = clamp(inp.steer || 0, -1, 1) * S.steerMax;
    // steering help: never turn the front tyres far past the angle where they grip best, and steer into a slide
    if (A.steer && sp > 6) { const beta = Math.atan2(vl, sp), free = beta + Math.atan2(w[1] * this.a, sp), soft = Math.max(W[0].soft, W[1].soft), room = S.peakA * (1.12 + 1.1 * soft); const lo = free - room, hi = free + room; want = this.handbrake > .3 ? want : clamp(want + clamp(beta, -.5, .5) * .55 * clamp((Math.abs(beta) - .035) / .06, 0, 1), Math.min(lo, 0), Math.max(hi, 0)); want = clamp(want, -S.steerMax, S.steerMax); }
    { const r_ = (S.steerRate || 1.5) * dt; this.steer += clamp(want - this.steer, -r_, r_); }; const st = this.steer;
    // stability control: compares the turning of the car with what the steering asks for
    let yawT = 0, escCut = 1; this.escOn = Math.max(0, this.escOn - dt * 5);
    if (A.esc && sp > 7 && !this.reverse) { const lim = 1.0 * S.mu * G * this.track * (this.sky ? this.sky.grip(0, this.onLine, S.kart, sp) : 1) / sp, ref = clamp(sp * st / (S.wheelbase + .0022 * sp * sp), -lim, lim), e = w[1] - ref, dead = A.esc === 2 ? .045 : .13, beta = Math.atan2(vl, sp), over = Math.abs(e) > dead && e * w[1] > 0, slip = Math.abs(beta) - (A.esc === 2 ? .06 : .115); if (over) { yawT = -sign(e) * (Math.abs(e) - dead) * (A.esc === 2 ? 34e3 : 22e3); } if (slip > 0) { yawT += sign(beta) * slip * (A.esc === 2 ? 8e4 : 5e4); escCut = clamp(1 - slip * 9, 0, 1); } if (Math.abs(yawT) > 600) this.escOn = 1; }
    let [Tf, Tr] = this.engine(dt, this.throttle * escCut); 
    // traction control: takes away power where an axle spins
    this.tcOn = Math.max(0, this.tcOn - dt * 5); for (let ax = 0; ax < 2; ax++) { let c = 1; if (A.tc && (ax ? Tr : Tf) !== 0) { const s = Math.max(Math.abs(W[ax * 2].slipK), Math.abs(W[ax * 2 + 1].slipK) * 1), lat = Math.min(1, Math.max(Math.abs(W[ax * 2].slipA), Math.abs(W[ax * 2 + 1].slipA)) / S.peakA), t = S.peakK * (A.tc === 2 ? .85 : 1.15) * (1 - .45 * lat * lat) + (S.drive.kind === 'ice' ? .5 * clamp(1 - sp / 6, 0, 1) : 0); c = clamp(1 - (s - t) * 9, .05, 1); if (s > t) this.tcOn = 1; } const cut = this.tcCut[ax] += clamp(c - this.tcCut[ax], -40 * dt, 5 * dt); if (ax) Tr *= cut; else Tf *= cut; }
    const d = S.drive, split = (T, a, b, lock) => { const L = lock ? clamp((a.om - b.om) * (d.lockK || 260), -lock, lock) : 0; a.drive = T / 2 - L; b.drive = T / 2 + L; }; split(Tf, W[0], W[1], d.kind === 'ice' && d.layout === 'fwd' ? 650 : 0); split(Tr, W[2], W[3], d.lsd);
    let bt = this.brakePedal * S.brake.torque; const rg = d.kind === 'ev' && this.throttle < .02 && sp > 1 && !this.reverse ? (this.eshift ? .035 + .15 * clamp(this.rpmIn(this.gear) / 8000, 0, 1) * (1.12 - .06 * this.gear) : COAST[this.coast]) * S.mass * G * S.radius * clamp(sp / 6, 0, 1) : 0; this.regen = Math.min(1, rg / 1500 + this.brakePedal);
    // what flows back into the battery: the motors do up to about .6 g of the braking, less than 210 kW
    { const want = d.kind === 'ev' ? Math.min(210, (rg / S.radius + Math.min(this.brakePedal * S.brake.torque / S.radius, .6 * S.mass * G)) * Math.max(0, this.forward) * .90 / 1000) : 0; this.regenKW = (this.regenKW || 0) + (want - (this.regenKW || 0)) * Math.min(1, dt * 14); }
    // forces on the body, gathered in world axes
    let Fx = 0, Fy = -this.sprung * G, Fz = 0, Mx = 0, My = 0, Mz = 0; this.absOn = Math.max(0, this.absOn - dt * 5); const cs = [0, 0]; for (let ax = 0; ax < 2; ax++) cs[ax] = (W[ax * 2].travel - W[ax * 2 + 1].travel) * W[ax * 2].bar;
    const ux = R[1], uy = R[4], uz = R[7]; this.sliding = 0; let used = 0;
    for (const o of W) {
      const rx = R[0] * o.x + R[1] * (o.y0 + o.travel) + R[2] * o.z, ry = R[3] * o.x + R[4] * (o.y0 + o.travel) + R[5] * o.z, rz = R[6] * o.x + R[7] * (o.y0 + o.travel) + R[8] * o.z, X = p[0] + rx, Y = p[1] + ry, Z = p[2] + rz;
      // the tread rests on the highest place under it
      const gx = R[0] * .085, gz = R[6] * .085, a = gr.at(X + gx, Z + gz, T1, Y + .25), b = gr.at(X - gx, Z - gz, T2, Y + .25); let q = a; if (b.y - (b.nx * 0) > a.y) q = b; let gy = Math.max(a.y, b.y); const kind = q.kind, sf = q.k > 19 ? stageSurface(q.k) : SURFACE[kind], loose = sf.soft; o.kind = kind; o.soft = loose; const nx = (a.nx + b.nx) / 2, ny = (a.ny + b.ny) / 2, nz = (a.nz + b.nz) / 2; o.nx = nx; o.ny = ny; o.nz = nz;
      if (sf.rough > .001) { gy += sf.rough * (kind === KIND.kerb ? Math.max(0, Math.sin((q.k < 0 ? (X + Z * .7) * .8 : q.k) * 12.566)) * 1.2 : Math.sin(X * 2.9 + Z * 1.7) * Math.sin(Z * 2.3 - X * 1.1) + .5 * Math.sin(X * 7.1) * Math.sin(Z * 6.3)); }
      // speed of the ground point of the wheel
      const wx = R[0] * w[0] + R[1] * w[1] + R[2] * w[2], wy = R[3] * w[0] + R[4] * w[1] + R[5] * w[2], wz = R[6] * w[0] + R[7] * w[1] + R[8] * w[2], cy = ry - S.radius, vx = v[0] + wy * rz - wz * cy, vy = v[1] + wz * rx - wx * rz + o.tv * uy, vz = v[2] + wx * cy - wy * rx;
      const def = S.radius - (Y - gy) * ny, vn = vx * nx + vy * ny + vz * nz; let N = def > 0 ? Math.max(0, S.tyreRate * def - S.tyreDamp * vn) : 0; if (N > 42e3) N = 42e3; o.Fz = N; o.gy = gy; o.cx = X; o.cz = Z;
      // the wheel's own axes on the ground: ahead (f) and to the left (l)
      const toe = (o.front ? S.toe[0] : S.toe[1]) * -o.side, inner = st * o.side > 0 ? 1 : 0, ang = (o.front ? st * (1 + S.ackermann * Math.abs(st) * (inner ? .28 : -.22)) : 0) + toe + o.bend; o.steer = ang; const sn = Math.sin(ang), co = Math.cos(ang); let fx = R[0] * sn + R[2] * co, fy = R[3] * sn + R[5] * co, fz = R[6] * sn + R[8] * co; let k = fx * nx + fy * ny + fz * nz; fx -= k * nx; fy -= k * ny; fz -= k * nz; k = 1 / Math.hypot(fx, fy, fz); fx *= k; fy *= k; fz *= k; const lx = ny * fz - nz * fy, ly = nz * fx - nx * fz, lz = nx * fy - ny * fx;
      const Vx = vx * fx + vy * fy + vz * fz, Vy = vx * lx + vy * ly + vz * lz, roll = o.om * S.radius, aVx = Math.abs(Vx);
      // slip builds up over a short stretch of road, not at once
      const den = Math.max(aVx, .5); { const e = dt * den / S.relaxY; o.sy += (Vy / den - o.sy) * (e / (1 + e)); const f = dt * den / S.relaxX; o.sx += ((roll - Vx) / den - o.sx) * (f / (1 + f)); } o.sy = clamp(o.sy, -3, 3); o.sx = clamp(o.sx, -3, 3);
      const n = N / S.load, wide = 1 + .12 * (n - 1), pa = S.peakA * wide, wd = 1 + (sf.wide - 1) * (S.dirt ? .8 : 1), pk = S.peakK * wide * wd * (1 + .2 * loose), X_ = o.sx / pk, Y_ = o.sy / (pa * wd), rho = Math.hypot(X_, Y_), T = o.temp, heat = 1 - clamp(Math.abs(T - 88) - 14, 0, 90) * .0016, mu = sf.grip * this.track * (this.sky ? this.sky.grip(kind, this.onLine, S.kart, sp) : 1) * heat * Math.max(.6, 1 - S.sens * (n - 1)) * (1 - .14 * o.bent) * (S.dirt ? 1 + S.dirt * loose : 1) * (1 - .24 * o.clog * (1 - loose)), g = (rho > 1 ? hold_(rho, sf.keep) : grip(rho)) / Math.max(rho, 1e-4), hold = clamp((den - .5) / 2.5, 0, 1);
      let Fl = X_ * g * N * mu * S.muX, Fs = -Y_ * g * N * mu * S.mu; if (hold < 1) { const c = (1 - hold) * N * .9; Fs -= clamp(Vy * 4000 * lt / Math.max(N, 1) * 2, -1, 1) * c * .5; if (o.brake > 200 * lt || Math.abs(o.drive) < lt) Fl -= clamp(Vx * 4000 * lt / Math.max(N, 1) * 2, -1, 1) * c * .35 * (o.brake > 200 * lt ? 1 : .06); const m = N * mu * S.mu; const l = Math.hypot(Fl, Fs); if (l > m) { Fl *= m / l; Fs *= m / l; } }
      // soft ground: the tyre sinks in and pushes stones and earth ahead of it. That holds the car itself, whatever the motors do, and more so when the tyre goes sideways
      let Dl = 0, Ds = 0; if (sf.dig) { const V_ = Math.hypot(Vx, Vy) + 1e-6, k_ = N * sf.dig * clamp(V_ / .6, 0, 1) * (.45 + .55 * Math.min(1, V_ / 11)) / V_; Dl = -Vx * k_; Ds = -Vy * k_ * 1.8; }
      // standing water: a wall of it to push through, less for the back wheels in the track of the front ones. Mud stays in the tread and is thrown out again within some dozens of metres
      if (kind === KIND.water && N > 0) { const V_ = Math.hypot(Vx, Vy), k_ = (o.front ? 4.2 : 1.7) * (S.wide_ || 1) * lt * V_; Dl -= Vx * k_; Ds -= Vy * k_; }
      if (kind === KIND.mud) o.clog = Math.min(1, o.clog + dt * (.4 + aVx * .12)); else if (o.clog > 0) o.clog = Math.max(0, o.clog - dt * (Math.max(aVx, Math.abs(roll)) * (kind === KIND.water ? .10 : .022)));
      o.Fx = Fl; o.Fy = Fs; o.slipA = o.sy; o.slipK = o.sx; o.slip = rho; o.grip = N > 50 ? Math.hypot(Fl / S.muX, Fs / S.mu) / (N * mu) : 0; const slideV = Math.hypot(roll - Vx, Vy); o.slide = N > 200 ? slideV : 0; if (o.slide * (rho > 1 ? 1 : 0) > this.sliding) this.sliding = o.slide; used = Math.max(used, rho);
      // heat: from sliding, lost to air and road, passed on to the core
      const heatIn = (Math.abs(Fl * (roll - Vx)) + Math.abs(Fs * Vy)) * .55 + N * .012 * aVx * .5; o.temp += dt * (heatIn / 1750 - (o.temp - 22) * (.010 + .0011 * aVx) * 1.15 - (o.temp - o.core) * .18); o.core += dt * (o.temp - o.core) * .035;
      // brakes: disc brakes and motors together; each wheel is eased when it is about to lock
      let B = bt * (o.front ? S.brake.bias : 1 - S.brake.bias) / 2 + rg / 4; if (!o.front && this.handbrake) B += this.handbrake * (S.handbrake || 3400) * lt;
      if (yawT && N > 0) { const need = yawT > 0 ? (o.side > 0 ? yawT : 0) : (o.side < 0 ? -yawT : 0); const outerFront = o.front && ((yawT > 0) === (o.side > 0)); if (outerFront) B += Math.min(4200, need / (S.trackF / 2) * S.radius * .8); }
      if (A.abs && !S.noAbs && sp > 1.6 && !(this.handbrake && !o.front)) { const lat = Math.min(1, Math.abs(o.sy) / pa), t = -pk * (1.02 - .34 * lat * lat), e = (o.sx - t) / pk; o.abs = clamp(o.abs + clamp(e * 26, -34, 9) * dt, .12, 1); if (e < 0 && B > 500 * lt) this.absOn = 1; if (o.abs < 1) B *= o.abs; } else o.abs = 1;
      o.brake = B; const RR = (S.roll * (1 + 2.5 * o.bent) + sf.roll * clamp(aVx / 4, 0, 1)) * N * S.radius, I = S.wheelInertia + (d.kind === 'ev' ? (o.front ? d.front.inertia : d.rear.inertia) * d.ratio * d.ratio / 2 : d.inertia * (d.gears[this.gear - 1] * d.final) ** 2 * (o.front ? d.split : 1 - d.split) / 2 * (this.shiftT > 0 ? 0 : .5));
      // the tyre's hold on the wheel is stiff: solved for the end of the step, so it cannot swing up
      const Cx = N * mu * S.muX * Math.max(.05, g) / pk, gain = Cx * S.radius * S.radius * dt * dt / (S.relaxX + dt * den); let om = o.om + (o.drive - Fl * S.radius) * dt / (I + gain * 1); const stop = (B + RR) * dt / (I + gain); om = Math.abs(om) <= stop ? 0 : om - sign(om) * stop; o.om = om; o.lock = B > 300 * lt && Math.abs(om) * S.radius < .35 * aVx && aVx > 2; o.turn = (o.turn + om * dt) % (Math.PI * 2);
      // spring, damper, anti-roll bar, bump stops
      const lim = S.travel[o.front ? 0 : 1], comp = o.travel; let Fsp = o.k * (comp + o.rest) + (o.tv > 0 ? o.c : o.r) * clamp(o.tv, -1.2, 1.2) + (o.side > 0 ? 1 : -1) * cs[o.front ? 0 : 1]; if (comp > lim * .62) Fsp += (comp - lim * .62) ** 2 * 6.5e7 * .5; if (comp < -lim) Fsp += (comp + lim) * 1.5e5; Fsp = Math.max(Fsp, -2000);
      // part of the sideways and lengthways force goes straight through the links instead of the springs
      const geo = Fs * (o.front ? S.antiRoll[0] : S.antiRoll[1]) * -o.side * 2 / (o.front ? S.trackF : S.trackR) * 1 + (o.front ? -1 : 1) * Fl * S.antiPitch * S.h / (S.wheelbase / 2) * .5; const Fu = Fsp + geo * 1;
      // hub, up and down along the car's own upright
      const up = N * (nx * ux + ny * uy + nz * uz); o.tv += ((up - Fu) / S.unsprung - G * uy) * dt; o.travel += o.tv * dt; if (o.travel > lim * 1.25) { o.travel = lim * 1.25; o.tv = Math.min(0, o.tv); } if (o.travel < -lim * 1.35) { o.travel = -lim * 1.35; o.tv = Math.max(0, o.tv); }
      const Px = Fu * ux + fx * (Fl + Dl) + lx * (Fs + Ds) + N * (nx - ux * (nx * ux + ny * uy + nz * uz)), Py = Fu * uy + fy * (Fl + Dl) + ly * (Fs + Ds) + N * (ny - uy * (nx * ux + ny * uy + nz * uz)), Pz = Fu * uz + fz * (Fl + Dl) + lz * (Fs + Ds) + N * (nz - uz * (nx * ux + ny * uy + nz * uz)); Fx += Px; Fy += Py; Fz += Pz; Mx += cy * Pz - rz * Py; My += rz * Px - rx * Pz; Mz += rx * Py - cy * Px;
      const st_ = -Fs * S.trail * clamp(1.4 - rho, -.1, 1); if (o.front) { o.align = st_; My += st_; }
    }
    this.used_ = used;
    // air
    const V = Math.hypot(v[0], v[1], v[2]), air = .5 * 1.215 * V * (1 - .28 * this.draft) * (1 + .22 * this.hurtA); Fx -= air * S.cdA * v[0]; Fy -= air * S.cdA * v[1]; Fz -= air * S.cdA * v[2]; const df = .5 * 1.215 * vf * vf, d0 = df * S.clA[0], d1 = df * S.clA[1]; Fx -= ux * (d0 + d1); Fy -= uy * (d0 + d1); Fz -= uz * (d0 + d1); const lift = d0 * this.a - d1 * this.b; Mx += lift * R[0]; My += lift * R[3]; Mz += lift * R[6];
    // body: the wheels' mass goes along sideways, only the body's own up and down
    const m = S.mass, ms = this.sprung + 0, ax = Fx / m, ay = Fy / ms, az = Fz / m; v[0] += ax * dt; v[1] += ay * dt; v[2] += az * dt; const k1 = 1 - Math.exp(-dt * 14); this.gLat += ((ax * R[0] + ay * 0 + az * R[6]) / G - this.gLat) * k1; this.gLong += ((ax * R[2] + az * R[8]) / G - this.gLong) * k1;
    const I = S.inertia, tx = R[0] * Mx + R[3] * My + R[6] * Mz, ty = R[1] * Mx + R[4] * My + R[7] * Mz, tz = R[2] * Mx + R[5] * My + R[8] * Mz; w[0] += (tx - (I[2] - I[1]) * w[1] * w[2]) / I[0] * dt; w[1] += (ty - (I[0] - I[2]) * w[2] * w[0]) / I[1] * dt; w[2] += (tz - (I[1] - I[0]) * w[0] * w[1]) / I[2] * dt;
    // underside on the ground (over a crest, on the raised kerb, on its roof)
    this.scrape = 0; for (let i = 0; i < 6; i++) { const lx = (i % 2 ? -1 : 1) * S.width * .42, lz = (i < 2 ? .44 : i < 4 ? -.44 : 0) * S.length, ly = i < 4 ? -S.h + (S.clear || .16) : S.height - S.h - .03, rx = R[0] * lx + R[1] * ly + R[2] * lz, ry = R[3] * lx + R[4] * ly + R[5] * lz, rz = R[6] * lx + R[7] * ly + R[8] * lz; if (i > 3 && uy > .5) continue; const g = gr.at(p[0] + rx, p[2] + rz, T1, p[1] + ry + .6), dep = g.y - p[1] - ry; if (dep > 0 && dep < .8) this.push(rx, ry, rz, g.nx, g.ny, g.nz, Math.min(dep, .1) * 9e5 * lt * dt, .35, true); }
    p[0] += v[0] * dt; p[1] += v[1] * dt; p[2] += v[2] * dt;
    const q = this.q, hx = (R[0] * w[0] + R[1] * w[1] + R[2] * w[2]) * dt / 2, hy = (R[3] * w[0] + R[4] * w[1] + R[5] * w[2]) * dt / 2, hz = (R[6] * w[0] + R[7] * w[1] + R[8] * w[2]) * dt / 2, [a, b, c, e] = q; q[0] = a + hx * e + hy * c - hz * b; q[1] = b + hy * e + hz * a - hx * c; q[2] = c + hz * e + hx * b - hy * a; q[3] = e - hx * a - hy * b - hz * c; const l = 1 / Math.hypot(q[0], q[1], q[2], q[3]); q[0] *= l; q[1] *= l; q[2] *= l; q[3] *= l; this.matrix();
  }
  // impulse on the body at r (from the centre of gravity, world axes) along n, with friction; J given (soft) or worked out from a bounce
  push(rx, ry, rz, nx, ny, nz, soft, fr, scrape) {
    const S = this.spec, R = this.R, w = this.w, v = this.v, wx = R[0] * w[0] + R[1] * w[1] + R[2] * w[2], wy = R[3] * w[0] + R[4] * w[1] + R[5] * w[2], wz = R[6] * w[0] + R[7] * w[1] + R[8] * w[2], vx = v[0] + wy * rz - wz * ry, vy = v[1] + wz * rx - wx * rz, vz = v[2] + wx * ry - wy * rx, vn = vx * nx + vy * ny + vz * nz; let J = soft; if (scrape) J = Math.max(0, soft - vn * S.mass * .02);
    let tx = vx - vn * nx, ty = vy - vn * ny, tz = vz - vn * nz; const t = Math.hypot(tx, ty, tz); if (t > .02) { const f = Math.min(fr * J, S.mass * .22 * t) / t; tx *= -f; ty *= -f; tz *= -f; } else tx = ty = tz = 0; this.kick(rx, ry, rz, J * nx + tx, J * ny + ty, J * nz + tz); if (scrape) this.scrape = Math.max(this.scrape, t);
  }
  // a knock at r (from the centre of gravity, in the world), pushed along n with v m/s: kept in the car's own frame for the bodywork. Below 1.5 m/s only the paint suffers. The depths are estimates: about 20 cm at 10 m/s
  dent(rx, rz, nx, nz, v, give = 1) {
    if (v < .6 || this.spec.tough) return; const R = this.R, S = this.spec, L = this.dents ||= []; let x = rx * R[0] + rz * R[6], z = rx * R[2] + rz * R[8], a = -(nx * R[0] + nz * R[6]), b = -(nx * R[2] + nz * R[8]); const l = Math.hypot(a, b) || 1; a /= l; b /= l; x = clamp(x, -S.width / 2, S.width / 2); z = clamp(z, -S.length / 2, S.length / 2);
    if (this.frail) this.harm(x, z, a, b, v * give);
    const d = Math.min(.30, Math.max(0, v - 1.5) * .024 * give), k = Math.min(1, .22 + v * .075), r = Math.min(.85, .34 + v * .035), o = L.find(q => q.nx * a + q.nz * b > .85 && Math.hypot(q.x - x, q.z - z) < .75); this.dentN = (this.dentN || 0) + 1;
    if (o) { o.d = Math.min(.34, Math.max(o.d, d) + Math.min(o.d, d) * .35); o.k = Math.min(1, Math.max(o.k, k) + .03); o.r = Math.max(o.r, r); return; } const q = {x, z, y: .52, nx: a, nz: b, d, k, r}; if (L.length < 8) L.push(q); else { let w = 0; L.forEach((p, i) => { if (p.d < L[w].d) w = i; }); if (L[w].d <= d) L[w] = q; }
  }
  // What a hard knock does to the driving; x, z: where on the car, a, b: the side it was hit from. Rubbing and taps below 4 m/s (9 mph) do nothing. All amounts are estimates:
  // the nearest wheels are bent (up to 1.5 degrees out of line, 14 % less grip, more drag), a hit on the nose costs up to 35 % of the power (cooling, wiring) and makes the front drag through the air. The car can always be driven back to the pits
  harm(x, z, a, b, v) {
    const k = clamp((v - 4) / 11, 0, 1); if (!k) return; const more = (o, n) => Math.min(1, Math.max(o, n) + Math.min(o, n) * .35), S = this.spec; this.harmN++;
    for (const w of this.wheels) { const n = k * clamp(1.4 - Math.hypot(x - w.x, z - w.z) / 1.5, 0, 1); if (n < .03) continue; w.bent = more(w.bent, n); const t = clamp(-a * clamp((z - w.z) / .4, -1, 1) + b * w.side * .5, -1, 1); w.bend = clamp(w.bend + (Math.abs(t) < .25 ? (t < 0 ? -.25 : .25) : t) * n * .026, -.026, .026); }
    if (b > .4 && z > S.length * .3) { this.hurtE = more(this.hurtE, Math.max(0, k - .12)); this.hurtA = more(this.hurtA, k); } else if (b < -.4) this.hurtA = more(this.hurtA, k * .35);
  }
  // how bad it is altogether, 0 to 1; and putting right a share of it
  get worst() { let m = this.hurtE; for (const w of this.wheels) m = Math.max(m, w.bent); return m; }
  mend(share = 1) { const q = 1 - share; for (const w of this.wheels) { w.bent *= q; w.bend *= q; } this.hurtE *= q; this.hurtA *= q; if (share >= 1 && this.dents) { this.dents.length = 0; this.dentN = (this.dentN || 0) + 1; } }
  // the pull of bent wheels, as an angle at the steering, for a driver who holds against it
  get pull() { const W = this.wheels; return (W[0].bend + W[1].bend - W[2].bend - W[3].bend) / 2; }
  kick(rx, ry, rz, jx, jy, jz) { const S = this.spec, R = this.R, v = this.v, w = this.w, I = S.inertia; v[0] += jx / S.mass; v[1] += jy / S.mass; v[2] += jz / S.mass; const mx = ry * jz - rz * jy, my = rz * jx - rx * jz, mz = rx * jy - ry * jx; w[0] += (R[0] * mx + R[3] * my + R[6] * mz) / I[0]; w[1] += (R[1] * mx + R[4] * my + R[7] * mz) / I[1]; w[2] += (R[2] * mx + R[5] * my + R[8] * mz) / I[2]; }
  // speed of a point of the body along n, and how light the body is there
  pointV(rx, rz, nx, nz) { const wy = this.w[1]; return (this.v[0] + wy * rz) * nx + (this.v[2] - wy * rx) * nz; }
  soft(rx, rz, nx, nz) { const c = rz * nx - rx * nz; return 1 / this.spec.mass + c * c / this.spec.inertia[1]; }
}
export const mul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
