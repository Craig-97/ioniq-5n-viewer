// Straight-line and grip tests on an endless flat road: node game/test/tests.mjs
import {Car, IONIQ, ASSISTS} from '../js/physics.js';
export const flat = {at(x, z, o) { o.y = 0; o.nx = o.nz = 0; o.ny = 1; o.kind = 0; o.k = 0; return o; }}, DT = 1 / 480, MPH = 2.23694;
export function measure(spec = IONIQ, out = console.log) {
  const mk = a => new Car(spec, flat, a), r = {};
  { const c = mk(ASSISTS.normal).place(0, 0, 0, 1); for (let i = 0; i < 960; i++) c.step(DT, {brake: 1}); let t = 0, roll = 0; c.boost = true; while (t < 30 && c.p[2] < 402.3) { c.step(DT, {throttle: 1, boost: 1}); if (c.p[2] > .305) t += DT; else roll += DT; const v = c.speed * MPH; for (const m of [60, 100]) if (v > m && !r['0-' + m]) r['0-' + m] = t; if (isNaN(c.p[2])) throw Error('nan'); } r.quarter = t; r.trap = c.speed * MPH; }
  for (const [k, a] of [['abs', ASSISTS.normal], ['noabs', ASSISTS.off]]) { const c = mk(a).place(0, 0, 0, 1, 70 / MPH); const z = c.p[2]; let lock = 0; for (let i = 0; i < 4800 && c.speed > .1; i++) { c.step(DT, {brake: 1}); lock += c.wheels.some(w => w.lock) ? DT : 0; } r['stop70' + k] = (c.p[2] - z) * 3.281; r['lock' + k] = lock; }
  { const c = mk({...ASSISTS.off, tc: 1}).place(0, 0, 0, 1, 15); let best = 0, th = .1; for (let i = 0; i < 480 * 60; i++) { const R = 30, want = 15 + i / 480 / 60 * 6; th = Math.max(0, Math.min(1, (want - c.speed) * .5 + .1)); const e = Math.abs(1 / R * 1); const k = c.w[1] / Math.max(c.speed, 1); c.st_ = (c.st_ || .1) + (e - k) * DT * 1.2; c.st_ = Math.min(.5, c.st_); c.step(DT, {steer: c.st_ / spec.steerMax, throttle: th}); best = Math.max(best, i > 960 ? Math.abs(c.gLat) : 0); if (i % 4800 === 0) r.roll = [c.R[3] * 57.3, Math.abs(c.gLat)]; } r.skidpad = best; }
  { const c = mk(ASSISTS.off).place(0, 0, 0, 1, 30); for (let i = 0; i < 480 * 2; i++) c.step(DT, {steer: i < 200 ? 1 : 0, throttle: 1}); r.spinOff = Math.abs(Math.atan2(c.v[0] * c.R[0] + c.v[2] * c.R[6], c.forward)) * 57.3; const e = mk({...ASSISTS.easy}).place(0, 0, 0, 1, 30); let m = 0; for (let i = 0; i < 480 * 2; i++) { e.step(DT, {steer: i < 200 ? 1 : 0, throttle: 1}); m = Math.max(m, Math.abs(Math.atan2(e.v[0] * e.R[0] + e.v[2] * e.R[6], e.forward)) * 57.3); } r.slideEasy = m; }
  { const c = mk(ASSISTS.normal).place(0, 0, 0, 1, 0); for (let i = 0; i < 4800; i++) c.step(DT, {}); r.creep = Math.hypot(c.p[0], c.p[2]); r.rest = c.wheels.map(w => Math.round(w.Fz)); r.y = c.p[1]; }
  return r;
}
if (process.argv[1]?.endsWith('tests.mjs')) console.log(measure());
