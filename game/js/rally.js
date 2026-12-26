// Knockhill's rally experience: the school's car, the plan of the day, the co-driver's notes, and how a run is marked. No drawing here.
import {carFrom, ASSISTS} from './physics.js';
import {full} from './roster.js';
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
// Published by Knockhill: Ford Fiesta Zetec rally car, 150 bhp, front-wheel drive, five-speed manual, hydraulic handbrake, roll cage, 0-60 in 7.5 s, 130 mph.
// Estimated: weight with cage and co-driver, trim taken out (the road car weighs 1,045 kg), torque curve, short final drive, tyres for gravel and tarmac alike, long soft springs, how hard the handbrake bites; no ABS, as usual in a rally car.
export function rallySpec(line) {
  const c = full({...line, id: 'fiestazetecs'}), s = carFrom({...c, mass: 1110, powerKW: 112, torqueNm: 180, redline: 7000, topSpeedMph: 130, curve: [[1000, 118], [2500, 162], [4300, 180], [5500, 177], [6200, 170], [7000, 150]], lock: .5, shift: .16, launch: 4200, finalDrive: 4.6, g: .92, cg: .52});
  return {...s, id: 'rally', name: 'Ford Fiesta Zetec rally car', rally: true, dirt: .16, noAbs: true, handbrake: 2300, spring: s.spring.map(x => x * .82), bump: s.bump.map(x => x * 1.05), rebound: s.rebound.map(x => x * 1.05), bar: s.bar.map((x, i) => x * (i ? 1.15 : .7)), travel: [.125, .135], steerRatio: 12, steerMax: .66, steerRate: 2.2,
    brake: {...s.brake, torque: s.mass * 9.81 * .98 * s.radius, bias: .70}, use: {side: .80, bold: .85, brake: .62, drive: .62}};
}
// ---- the co-driver's notes, read off the road itself. Corners by number as British co-drivers do: 1 is the slowest, 6 nearly flat, on the scale of this small, tight stage
const GRADE = [[9.5, 'hairpin'], [12.5, 1], [17, 2], [24, 3], [36, 4], [60, 5], [130, 6]], WORD = ['', 'one', 'two', 'three', 'four', 'five', 'six'];
export function notes(lap, zones) {
  const N = [], L = lap.length, n = Math.round(L), K = new Float32Array(n), a = {}, b = {}; for (let i = 0; i < n; i++) { lap.point(i - 7, 0, a); lap.point(i + 7, 0, b); K[i] = Math.atan2(a.tz * b.tx - a.tx * b.tz, a.tx * b.tx + a.tz * b.tz) / 14; }
  for (let i = 0; i < n; i++) { if (Math.abs(K[i]) < 1 / 130) continue; const d = Math.sign(K[i]); let e = i; while (e < n - 1 && K[e] * d > 1 / 160) e++; let turn = 0, m = 0, at = i; for (let j = i; j < e; j++) { turn += Math.abs(K[j]); if (Math.abs(K[j]) > m) { m = Math.abs(K[j]); at = j; } }
    if (turn > .16) { const g = GRADE.find(q => 1 / m < q[0])?.[1] ?? 6, hair = g === 'hairpin' && turn > 2.1, k = g === 'hairpin' ? hair ? 0 : 1 : g, half = (i + e) / 2; let u = 0, w = 0; for (let j = i; j < e; j++) j < half ? u += Math.abs(K[j]) : w += Math.abs(K[j]); N.push({s: i, end: e, apex: at, left: d > 0, k, long: turn > 1.75 && !hair, change: k && k < 6 && e - i > 24 ? w > u * 1.8 ? 'tightens' : u > w * 1.8 ? 'opens' : '' : ''}); } i = e; }
  for (const [name, s, icon] of zones) N.push({s, end: s, name, icon}); N.sort((p, q) => p.s - q.s); N.forEach((q, i) => { const c = N[i + 1]; q.gap = c ? c.s - q.end : 0; q.text = q.name || `${q.left ? 'left' : 'right'} ${q.k || 'hairpin'}`; q.say = q.name ? q.name.toLowerCase() : [q.k ? `${q.left ? 'left' : 'right'} ${WORD[q.k]}` : `hairpin ${q.left ? 'left' : 'right'}`, q.long && 'long', q.change].filter(Boolean).join(', '); q.small = [q.long && 'long', q.change].filter(Boolean).join(', '); q.far = q.gap >= 25 ? Math.round(q.gap / 10) * 10 : 0; }); return N;
}
// where the surface changes, in the direction of travel
export function zones(k, back) { const L = k.length, Z = []; const add = (list, into) => { for (const [a, b] of list) { Z.push([into, back ? L - b : a, 'loose']); Z.push(['Tarmac', back ? L - a : b, 'tar']); } }; add(k.gravel, 'Gravel'); add(k.mud, 'Mud'); const [a, b] = k.splash; Z.push(['Water splash', (back ? L - b : a) - 2, 'water']); return Z.filter(q => q[1] > 5 && q[1] < L - 5); }
// ---- the day as Knockhill sells it: tuition, five runs with the instructor, four the other way round, one assessed run on notes, a ride beside the instructor
export const PARTS = [
  {id: 'learn', name: 'Learning the stage', runs: [5, 2], back: false, text: 'Clockwise, with the instructor beside you.'},
  {id: 'back', name: 'The other way round', runs: [4, 2], back: true, text: 'The same road in reverse. Every corner is new again.'},
  {id: 'mark', name: 'The assessed run', runs: [1, 1], back: false, text: 'One run on the notes. It is marked out of 100, for driver of the day.', mark: true},
  {id: 'ride', name: 'Beside the instructor', runs: [1, 1], back: false, text: 'Sit back. The instructor shows how fast it goes.', ride: true},
];
export const plan = short => PARTS.flatMap(p => Array.from({length: p.runs[short ? 1 : 0]}, (_, i) => ({...p, run: i + 1, of: p.runs[short ? 1 : 0]})));
// what the instructor does in this game's own Fiesta (measured with test/rally.mjs), and how the instructor drives in the passenger ride
export const PAR = {rally: 113, rallyback: 115}, PACE = .9;
const rnd = a => (Math.random() - .5) * a;
// one run: countdown, notes, cones, and what there is to say about it afterwards
export class Run {
  constructor(world, k, opt) {
    const lap = world.lap, back = lap.id === 'rallyback'; Object.assign(this, {world, opt, notes: notes(lap, zones(k, back)), next: 0, t: 0, count: 6, done: null, spin: 0, spins: 0, hits: 0, lock: 0, pull: 0, turns: 0, off: 0, trips: 0, sweep: 0, ev: []}); this.cones = [];
    if (opt.cones) for (const q of this.notes) if (!q.name && q.k <= 3) { const s = q.left ? 1 : -1; for (const [at, side] of [[q.apex, s], [Math.min(q.end + 4, lap.length - 12), -s]]) { const w = lap.get(at, 7) + .22, p = lap.point(at, side * w, {}); if (!this.cones.some(c => Math.hypot(c.x - p.x, c.z - p.z) < 3)) this.cones.push({x: p.x, z: p.z, y: world.ground.at(p.x, p.z, {}, 60).y, a: rnd(6), tilt: 0, vx: 0, vy: 0, vz: 0, spin: 0, dir: 0, hit: false, live: false}); } }
  }
  step(dt) {
    const w = this.world, e = w.me, c = e.car, E = this.ev; this.t += dt; this.fall(dt);
    if (w.state === 'hold') { const n = Math.ceil(6.4 - this.t); if (n < this.count && n >= 0) { this.count = n; if (n > 0 && n < 6) E.push({kind: 'count', n}); if (n === 0) { w.send(); E.push({kind: 'go'}); this.call(E, 1); } } return E.splice(0); }
    if (this.done) return E.splice(0);
    // read each note early enough to use it, the next one with it when they follow close
    const s = e.f.s, q = this.notes[this.next]; if (q && !e.wrong) { const lead = Math.max(22, c.speed * 3.1); if (q.s - s < lead && s < w.lap.length - 4) this.call(E, 1); }
    const beta = Math.abs(Math.atan2(c.v[0] * c.R[0] + c.v[2] * c.R[6], Math.max(.1, Math.abs(c.forward)))); if (c.speed > 3) this.sweep += Math.abs(c.w[1]) * dt; if (beta > .55 && c.speed > 3) this.spin += dt; else if (this.spin) { if (this.spin > .25 && this.t - this.pulled < 2.5) this.turns++; this.spin = 0; }
    if (c.forward < -2.5 && !c.reverse && !this.back) { this.back = true; this.spins++; E.push({kind: 'spun'}); } if (c.forward > 2) this.back = false;
    if (c.brakePedal > .1 && c.speed > 4 && c.wheels.some(o => o.lock)) this.lock += dt; if (c.handbrake > .3 && c.speed > 4) { this.pull += dt; this.pulled = this.t; } if (e.out) { if (!this.wasOut) this.trips++; this.off += dt; } this.wasOut = e.out;
    for (const v of e.timer.laps) if (!this.done) { this.done = {time: v.time, split: v.split.slice(), valid: v.valid, why: v.why}; E.push({kind: 'done'}); }
    return E.splice(0);
  }
  call(E, n) { const L = this.notes.slice(this.next, this.next + n); while (L.length && L.length < 4 && this.notes[this.next + L.length] && L.at(-1).gap < 14) L.push(this.notes[this.next + L.length]); if (!L.length) return; this.next += L.length; E.push({kind: 'note', list: L, soon: this.notes.slice(this.next, this.next + 2), say: L.map((q, i) => (i ? 'into ' : '') + q.say).join(', ') + (L.at(-1).far >= 40 ? ', ' + L.at(-1).far : '')}); }
  // cones: light, knocked away by the car, they tumble and lie where they stop
  fall(dt) {
    const c = this.world.me.car, S = c.spec, R = c.R, off = S.wheelbase / 2 - c.a; for (const o of this.cones) {
      const dx = o.x - c.p[0], dz = o.z - c.p[2]; if (Math.abs(dx) < 4 && Math.abs(dz) < 4 && c.speed > .3) { const x = dx * R[0] + dz * R[6], z = dx * R[2] + dz * R[8] + off * 0, ax = S.width / 2 + .13, az = S.length / 2 + .13; if (Math.abs(x) < ax && Math.abs(z) < az && Math.abs(o.y - c.p[1]) < 1.3) { if (!o.hit) { o.hit = true; this.hits++; this.ev.push({kind: 'cone'}); } o.live = true; const v = c.speed, side = Math.abs(x) / ax > Math.abs(z) / az ? Math.sign(x) : Math.sign(x || 1) * .45; o.vx = c.v[0] * 1.05 + R[0] * side * (1 + v * .13) + rnd(1); o.vz = c.v[2] * 1.05 + R[6] * side * (1 + v * .13) + rnd(1); o.vy = Math.min(4, .8 + v * .12); o.dir = Math.atan2(o.vx, o.vz); o.spin = 4 + v * .5; } }
      if (!o.live) continue; o.vy -= 9.81 * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; const g = this.world.ground.at(o.x, o.z, G, o.y + 2).y, lie = o.tilt > 1.2 ? .13 : 0; o.tilt += o.spin * dt; if (o.y < g + lie) { o.y = g + lie; o.vy = o.vy < -1 ? -o.vy * .3 : 0; const k = Math.exp(-dt * 7); o.vx *= k; o.vz *= k; o.spin *= k; if (Math.hypot(o.vx, o.vz) < .15) { o.live = false; o.tilt = Math.PI / 2 + .18; o.y = g + .13; } }
    }
  }
  // out of 100: 40 for time against the instructor, 20 for the car kept in hand, 20 for the cones, 20 for clean braking. Our own scheme; the school does not publish its own
  marks() { const D = this.done, par = PAR[this.world.lap.id]; if (!D) return null; const pace = Math.round(40 * clamp(1 - (D.time / par - 1.03) / .45, 0, 1)), hand = Math.max(0, 20 - this.spins * 8 - this.trips * 5 - (D.valid ? 0 : 4)), cone = Math.max(0, 20 - this.hits * 4), feet = Math.round(20 * clamp(1 - (this.lock - .6) / 5, 0, 1)); return {pace, hand, cone, feet, all: pace + hand + cone + feet}; }
  // the instructor's words after a run: at most two, the most useful first
  advice() { const L = [], D = this.done, back = this.world.lap.id === 'rallyback'; if (!D) return L; if (this.trips) L.push(`You left the road ${this.trips > 1 ? this.trips + ' times' : 'once'}. Slow in: on the loose stuff the car needs half as long again to stop.`); if (this.spins) L.push('It came right round. Let the handbrake go as soon as the nose points at the way out, then power.'); if (this.lock > 1.6) L.push('The wheels were locked for ' + this.lock.toFixed(0) + ' seconds. A locked wheel does not steer: ease the pedal until they turn.'); if (this.hits > 1) L.push(`${this.hits} cones. Turn in later and the inside one stays up.`); if (this.pull < .15) L.push('Try the handbrake for the hairpin: slow down, turn in, one short pull, and the back comes round.'); if (!L.length) L.push(D.time < PAR[back ? 'rallyback' : 'rally'] ? 'Quicker than I do it. Nothing to add.' : 'Clean and tidy. Now brake a little later into the tarmac corners.'); return L.slice(0, 2); }
}
const G = {};
