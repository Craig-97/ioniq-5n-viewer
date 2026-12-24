// Sends the sound thread what the cars are doing.
import {KINDS} from './synth.js';
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
export class Sound {
  constructor(set) { this.set = set; this.ok = false; }
  // browsers only allow sound after a click or key
  async start() { if (this.ctx) { this.ctx.resume?.(); return; } try { const C = window.AudioContext || window.webkitAudioContext; this.ctx = new C({latencyHint: 'interactive'}); await this.ctx.audioWorklet.addModule(new URL('./worklet.js', import.meta.url)); this.node = new AudioWorkletNode(this.ctx, 'drive', {numberOfInputs: 0, outputChannelCount: [2]}); this.node.connect(this.ctx.destination); this.ok = true; this.ctx.resume?.(); this.send({volume: 0}); } catch (e) { console.warn('No sound:', e.message); } }
  send(m) { if (this.ok) this.node.port.postMessage(m); }
  tone(f, t, a) { this.send({tone: [f, t, a]}); } click() { this.tone(1150, .035, .05); }
  silence() { this.send({volume: this.set.volume * .0}); this.quiet = true; }
  play(kind, rpm, load, sh) { this.quiet = false; this.send({volume: this.set.volume, inside: .4, speed: 0, sqF: 0, sqR: 0, lock: 0, soft: 0, kerb: 0, scrape: 0, others: [], ev: {vol: 0}, main: {kind: KINDS[kind], rpm, load, vol: .5 * this.set.motor, dull: .65, cut: 0}, ...(sh ? {shift: sh} : {})}); }
  frame(w, view, eye) {
    if (!this.ok) return; const e = w.me, c = e.car, W = c.wheels, still = c.spec.mass * 2.45, S = this.set, inside = view === 'driver' || view === 'passenger', v = c.speed; let sqF = 0, sqR = 0, lock = 0, soft = 0, kerb = 0, side = 0;
    for (const o of W) { if (o.Fz < still * .04) continue; const loose = o.kind === 3 || o.kind === 4, hard = !loose, load = clamp(o.Fz / still, .2, 1.4), s = clamp((o.slip - .72) * 1.5, 0, 1.2) * clamp(o.slide / 3.5, 0, 1) * load; if (hard) { if (o.front) sqF += s * .5; else sqR += s * .5; if (o.lock) lock += .3 * clamp(v / 12, 0, 1); } if (o.kind === 1) { kerb += .32 * clamp(v / 18, 0, 1); side += o.side; } if (loose) soft += (o.kind === 4 ? .34 : .2) * clamp(v / 16, 0, 1); }
    const kart = c.spec.kart, mode = kart ? 'kart' : S.engine, rpm = kart ? c.rpm : c.eshift ? c.rpm : mode === 'ignition' ? 900 + v * 92 : v * 95; this.cut = c.eshift && c.limit ? .16 : Math.max(0, (this.cut || 0) - .016); const m = {volume: S.volume, inside: inside ? 1 : 0, speed: v, sqF: Math.min(1.2, sqF), sqR: Math.min(1.2, sqR), lock, soft, kerb, pan: clamp(side, -1, 1), kerbHz: clamp(v / .5, 8, 110), scrape: clamp((c.scrape || 0) / 12 + (c.rub || 0) / 20, 0, 1), rough: 0,
      main: {kind: KINDS[mode] ?? 1, rpm, load: c.throttle , vol: mode === 'none' ? 0 : (.34 + .16 * c.throttle) * S.motor, dull: inside ? .5 : .8, cut: this.cut > 0 ? 1 : 0}, ev: {rpm: c.avgOm() * (c.spec.drive.ratio || 10) * 9.55, load: clamp(Math.abs(c.power) / 4e5 + (c.boost ? .3 : 0), 0, 1), vol: kart ? 0 : .16, dull: .9}};
    if (c.shiftN !== this.shiftN) { if (c.eshift && this.shiftN !== undefined) m.shift = c.shifted; this.shiftN = c.shiftN; } if (c.hit > .4) { m.hit = c.hit; } c.rub = 0;
    // the nearest others, with the change of pitch as they pass
    this.wasN ||= {}; const R = eye.right, list = []; for (const o of w.cars) if (!o.human && !o.ghost && !o.parked) { const dx = o.car.p[0] - eye.x, dy = o.car.p[1] - eye.y, dz = o.car.p[2] - eye.z, d = Math.hypot(dx, dy, dz); if (d < 160) list.push([d, o, dx, dy, dz]); } list.sort((a, b) => a[0] - b[0]);
    // a car keeps its voice for as long as it is among the nearest or not much further away: handing voices round makes them cut in and out
    const V = this.voices ||= Array(6).fill(null), far = (list[5]?.[0] ?? 1e9) * 1.25 + 4, near = new Map(list.map(q => [q[1].i, q])); for (let i = 0; i < 6; i++) if (V[i] !== null && !(near.get(V[i])?.[0] < far)) V[i] = null; for (const q of list.slice(0, 6)) if (!V.includes(q[1].i)) { const i = V.indexOf(null); if (i >= 0) V[i] = q[1].i; }
    m.others = V.map(id => { if (id === null) return null; const [d, o, dx, dy, dz] = near.get(id); const u = ((o.car.v[0] - c.v[0]) * dx + (o.car.v[2] - c.v[2]) * dz) / Math.max(d, 1), dop = 343 / (343 + u), ev = o.spec.drive.kind === 'ev'; const n = o.car.shiftN || 0, sh = this.wasN[o.i] !== undefined && n !== this.wasN[o.i] ? o.car.shifted : 0; this.wasN[o.i] = n; return {id: o.i, sh, cut: !ev && o.car.limit ? 1 : 0, kind: ev ? (o.spec.id === 'ioniq' ? 1 : 9) : KINDS[o.spec.sound] || 4, rpm: (ev ? 900 + o.v * 92 : o.car.rpm) * dop, load: o.car.throttle, vol: (ev ? .5 : 1.25) * S.motor / (1 + (d / 6) ** 1.35), pan: clamp(-(dx * R[0] + dz * R[1]) / Math.max(d, 3), -.9, .9), dull: clamp(.8 - d / 220, .12, .8)}; });
    this.node.port.postMessage(m); this.quiet = false;
  }
}
