// All sound is worked out here, sample by sample: motors, tyres, wind, kerbs, knocks. No recordings. Runs in the browser's sound thread and in Node for tests.
const clamp = (x, a, b) => x < a ? a : x > b ? b : x, TAU = Math.PI * 2;
class Band { constructor() { this.a = this.b = 0; } run(x, f, q) { this.a += f * this.b; const h = x - this.a - q * this.b; this.b += f * h; return this.b; } }      // small state filter; f = 2 sin(pi F / rate)
const N = 1 << 16, NOISE = new Float32Array(N); { let s = 12345; for (let i = 0; i < N; i++) { s = Math.imul(s, 1664525) + 1013904223 | 0; NOISE[i] = s / 2147483648; } }
export const KINDS = {none: 0, ignition: 1, evolution: 2, supersonic: 3, four: 4, three: 5, six: 6, flat6: 7, v8: 8, electric: 9, triple: 10, four_turbo: 11, six_turbo: 12, four_na: 13, four_race: 14, four_small: 15, vtec: 16, six_na: 17, kart: 18};
// firing per turn, main tones of the exhaust, roughness, brightness
const ENGINE = {1: [2, [95, 210, 520, 1450], .5, .8, [1, .86, .97, .9]], 4: [2, [110, 250, 610, 1500], .32, .62, [1, .92, .97, .94]], 5: [1.5, [100, 230, 560, 1350], .4, .6, [1, .8, .92]], 6: [3, [140, 330, 800, 2100], .28, .72, [1, .95, .98, .93, .99, .96]], 7: [3, [150, 390, 960, 2700], .36, .95, [1, .82, .95, .84, .98, .8]], 8: [4, [80, 170, 430, 1200], .5, .75, [1, .7, .95, .9, .72, 1, .85, .78]],
  // cars of the track day. After the cylinders: how much turbo, how many crackles off the throttle, the rpm at which a second cam opens the lungs
  10: [1.5, [105, 215, 540, 1500], .48, .66, [1, .84, .94], {turbo: .8, pop: .8}], 11: [2, [92, 205, 520, 1350], .36, .52, [1, .9, .97, .93], {turbo: 1, pop: .9}], 12: [3, [120, 275, 700, 1750], .34, .62, [1, .93, .98, .92, .99, .95], {turbo: .7, pop: 1}], 13: [2, [115, 270, 680, 1750], .34, .72, [1, .9, .97, .93], {pop: .25}],
  14: [2, [130, 330, 860, 2300], .55, .95, [1, .82, .95, .88], {pop: .7}], 15: [2, [125, 260, 640, 1500], .30, .48, [1, .93, .98, .95], {}], 16: [2, [135, 310, 850, 2500], .42, .74, [1, .9, .97, .92], {cam: 5900}], 17: [3, [125, 340, 900, 2500], .42, .92, [1, .88, .97, .9, .99, .93], {pop: .5}],
  18: [.5, [78, 165, 390, 1050], .34, .5, [1, .96], {pop: .12}]};
ENGINE[1][5] = {turbo: 1, pop: 1}; ENGINE[4][5] = {turbo: .6}; ENGINE[7][5] = {pop: .5};
class Motor {
  constructor(sr) { this.sr = sr; this.ph = 0; this.n = 0; this.amp = 1; this.t = 1; this.bands = [0, 0, 0, 0].map(() => new Band()); this.rpm = 900; this.load = 0; this.vol = 0; this.pan = 0; this.kind = 0; this.w = [0, 0, 0, 0, 0]; this.lp = 0; this.dc = 0; this.pop = 0; this.k = 0; this.dull = 1; this.to = {rpm: 900, load: 0, vol: 0, pan: 0, dull: 1}; this.jit = 0; this.brap = 0; this.gap = 0; this.other = false; this.over = 0; this.wasP = 0; this.chop = 0; this.blow = 0; this.wasL = 0; this.sh = 0; this.B = [0, 0, 0].map(() => new Band()); }
  // a change of gear: up is a gap and a crack, down a blip
  shift(d) { this.sh = d; this.gap = 1; this.brap = d > 0 ? .55 + .45 * this.load : .35; }
  sample(i) {
    const T = this.to, a = 220 / this.sr; this.rpm += (T.rpm - this.rpm) * a * 1.4; this.load += (T.load - this.load) * a; this.vol += (T.vol - this.vol) * a * .5; this.pan += (T.pan - this.pan) * a * .4; this.dull += (T.dull - this.dull) * a * .4; if (this.vol < 2e-4 && T.vol < 2e-4) return 0; const nz = NOISE[(i * 7 + this.k) & N - 1], E = ENGINE[this.kind], sr = this.sr; let y = 0;
    if (E) {
      const [per, F, rough, br0, cyl, X = {}] = E, cam = X.cam ? clamp((this.rpm - X.cam) / 350, 0, 1) * this.load : 0, bright = br0 * (1 + .75 * cam); this.ph += this.rpm / 60 * per / sr * (1 + this.jit); if (this.ph >= 1) { this.ph -= 1; this.n = (this.n + 1) % cyl.length; this.k = (this.k + 9973) & N - 1; const r = NOISE[this.k & N - 1]; this.amp = cyl[this.n] * (1 + r * rough * .22); this.jit = r * .012 * rough; if (X.pop && this.load < .08 && this.rpm > 3200 && r > 1 - .18 * X.pop * (this.other ? .5 * this.over : 1)) this.pop = X.pop; }
      // other cars crackle only for a moment after a lift, and deeply: a steady crackle of bright noise sounds like gravel under one's own wheels
      if (this.other) { if (this.wasP - T.load > .4) this.over = 1; this.wasP += (T.load - this.wasP) * 8 / sr; this.over *= 1 - 3 / sr; }
      if (X.turbo) { if (this.wasL - T.load > .5 && this.rpm > 2800) this.blow = 1; this.wasL += (T.load - this.wasL) * 40 / sr; }
      const L = .22 + .78 * this.load, e = Math.exp(-this.ph * (5 + 7 * (1 - this.load))), x = (e - .16) * this.amp * L + nz * e * .30 * this.load * rough; const up = .72 + .28 * this.rpm / 6000; for (let j = 0; j < 4; j++) y += this.bands[j].run(x, 2 * Math.sin(Math.PI * Math.min(.16, F[j] * up / sr)), j < 2 ? .42 : .5) * [1.15, 1.05, .72 * bright * (.5 + .5 * this.load), .42 * bright * this.load][j]; if (this.pop > .001) { y += this.other ? this.B[2].run(nz, 2 * Math.sin(Math.PI * 330 / sr), .5) * this.pop * 1.5 : nz * this.pop * 1.3; this.pop *= 1 - 90 / sr; } { const tu = X.turbo || 0; // turbo whistle under load, its breath when the foot comes off, the bark of a shift, the stutter at the limiter
        const w = this.w; w[4] += (2600 + this.rpm * .62) / sr; if (w[4] > 1) w[4] -= 1; y += Math.sin(TAU * w[4]) * .016 * tu * this.load * clamp(this.rpm / 5000, 0, 1); if (this.blow > .002) { y += this.B[0].run(nz, 2 * Math.sin(Math.PI * Math.min(.16, (1500 + 2600 * this.blow) / sr)), .5) * this.blow * .34 * tu; this.blow *= 1 - 9 / sr; }
        if (this.gap > .002) { if (this.sh > 0) y *= 1 - .8 * this.gap; this.gap *= 1 - 26 / sr; } if (this.brap > .002) { y += (this.B[1].run(nz, 2 * Math.sin(Math.PI * 210 / sr), .28) * 2.6 + nz * .35) * this.brap; this.brap *= 1 - (this.sh > 0 ? 24 : 15) / sr; } }
      y = Math.tanh(y * 1.9) * .62;
    } else if (this.kind === 2) { // rising electric chord
      const f = 46 + this.rpm * .034, w = this.w; let s = 0; for (let j = 0; j < 4; j++) { w[j] += f * [1, 1.5, 2.006, 3.01][j] / sr; if (w[j] > 1) w[j] -= 1; s += (Math.sin(TAU * w[j] + 1.6 * this.load * Math.sin(TAU * w[(j + 1) % 4])) + .3 * (w[j] * 2 - 1)) * [.5, .32, .28, .18][j]; } if (this.gap > .002) { s *= 1 - .6 * this.gap * (this.sh > 0 ? 1 : .4); this.gap *= 1 - 20 / sr; } if (this.brap > .002) { const u = w[4] = (w[4] + (140 + 900 * this.brap) / sr) % 1; s += Math.sin(TAU * u) * this.brap * 1.1 + nz * this.brap * .25; this.brap *= 1 - 16 / sr; } y = Math.tanh(s * (.45 + .75 * this.load)) * .55;
    } else if (this.kind === 3) { // jet
      const f = 170 + this.rpm * .16, w = this.w; w[0] += f / sr; if (w[0] > 1) w[0] -= 1; w[1] += f * 1.003 * 2 / sr; if (w[1] > 1) w[1] -= 1; y = this.bands[0].run(nz, 2 * Math.sin(Math.PI * Math.min(.16, f * 1.7 / sr)), .35) * (.35 + .75 * this.load) + this.bands[1].run(nz, 2 * Math.sin(Math.PI * 190 / sr), .5) * .5 * this.load + (Math.sin(TAU * w[0]) * .22 + Math.sin(TAU * w[1]) * .13) * (.4 + .6 * this.load); if (this.gap > .002) { y *= 1 - .5 * this.gap; this.gap *= 1 - 14 / sr; } if (this.brap > .002) { y += this.B[0].run(nz, 2 * Math.sin(Math.PI * Math.min(.16, (260 + 1500 * (1 - this.brap)) / sr)), .3) * this.brap * 1.5 + this.B[1].run(nz, 2 * Math.sin(Math.PI * 85 / sr), .3) * this.brap * 1.6; this.brap *= 1 - 7 / sr; } y = Math.tanh(y) * .6;
    } else if (this.kind === 9) y = this.whine(nz) * 2.2;
    if (T.cut) { this.chop += 19 / sr; if (this.chop > 1) this.chop -= 1; if (this.chop < .45) y *= .22; } this.lp += (y - this.lp) * this.dull; return this.lp * this.vol;
  }
  // the car's own motors: orders of the pole passing, and the gear teeth
  whine() { const w = this.w, h = this.rpm / 60, sr = this.sr; let y = 0; for (let j = 0; j < 3; j++) { const f = h * [8, 24, 31][j]; w[j] += f / sr; w[j] -= Math.floor(w[j]); const fade = clamp(1 - f / 9500, 0, 1) * clamp(f / 260, 0, 1); y += Math.sin(TAU * w[j]) * [.5, .22, .16][j] * fade; } return y * (.12 + .3 * this.load); }
}
export class Synth {
  constructor(sr) {
    this.sr = sr; this.i = 0; this.main = new Motor(sr); this.main.kind = 1; this.ev = new Motor(sr); this.ev.kind = 9; this.others = Array.from({length: 6}, () => Object.assign(new Motor(sr), {other: true})); this.p = {sqF: 0, sqR: 0, lock: 0, speed: 0, rough: 0, kerb: 0, soft: 0, scrape: 0, inside: 1, pan: 0, volume: 1, alarm: 0, kerbHz: 20}; this.s = {...this.p}; this.b = Array.from({length: 15}, () => new Band()); this.sq = [0, 0, 0, 0]; this.knock = []; this.lpW = 0; this.lpL = this.lpR = 0; this.kp = 0; this.wob = [0, 0]; this.beep = null; this.gain = 0; this.limit = 1;
  }
  hit(v) { this.knock.push({t: 0, a: clamp(v / 9, .04, 1.1)}); if (this.knock.length > 6) this.knock.shift(); }
  tone(f, t, a = .16) { this.beep = {f, t, a, x: 0}; }
  set(m) { for (const k in m) if (k in this.p) this.p[k] = m[k]; if (m.main) { this.main.kind = m.main.kind; Object.assign(this.main.to, m.main); } if (m.ev) Object.assign(this.ev.to, m.ev); if (m.others) this.others.forEach((o, i) => { const q = m.others[i]; if (q) { if (o.kind !== q.kind || o.id !== q.id) { o.kind = q.kind; o.id = q.id; o.vol = 0; o.rpm = q.rpm; } Object.assign(o.to, q); if (q.sh) o.shift(q.sh); } else o.to.vol = 0; }); if (m.shift) this.main.shift(m.shift); if (m.hit) this.hit(m.hit); if (m.tone) this.tone(...m.tone); }
  render(L, R, n) {
    const sr = this.sr, s = this.s, p = this.p, ka = 60 / sr, F = f => 2 * Math.sin(Math.PI * Math.min(.16, f / sr));
    for (const k in p) if (typeof p[k] === 'number') s[k] += (p[k] - s[k]) * Math.min(1, ka * n * (k === 'sqF' || k === 'sqR' || k === 'kerb' ? .45 : .2)); const v = s.speed, fw = F(180 + v * 9), fw2 = F(700 + v * 22), fr = F(90 + v * 2.2), fr2 = F(420 + v * 6), sf = [640 + v * 3.2 + s.sqF * 120, 560 + v * 3.0 + s.sqR * 150], fs = sf.map(f => [F(f), F(f * 2.02), F(f * 3.1)]), g5 = F(1900), g6 = F(320), g7 = F(95), inn = s.inside;
    for (let k = 0; k < n; k++) {
      const i = ++this.i, n1 = NOISE[i & N - 1], n2 = NOISE[(i * 3 + 7919) & N - 1], b = this.b; let l = 0, r = 0;
      const m = this.main.sample(i) + this.ev.sample(i); l += m; r += m;
      // wind and rolling
      const wind = b[0].run(n1, fw, .8) * .36 * (v / 60) ** 2 + b[1].run(n2, fw2, .9) * .09 * (v / 60) ** 2, roll = (b[2].run(n2, fr, .5) * .30 + b[3].run(n1, fr2, .9) * .055) * Math.min(1.2, v / 45) * (1 + s.rough * 2); l += wind + roll; r += wind * .92 + roll;
      // tyres: rubber that sticks and lets go, with a wandering pitch
      for (let q = 0; q < 2; q++) { const a = q ? s.sqR : s.sqF; if (a < .004) continue; this.wob[q] += (NOISE[(i >> 7) + q * 911 & N - 1] - this.wob[q]) * 30 / sr; const f = sf[q] * (1 + this.wob[q] * .16); this.sq[q] += f / sr; if (this.sq[q] > 1) this.sq[q] -= 1; const x = (this.sq[q] < .22 + .1 * this.wob[q] ? .75 : -.21) + n1 * .55, y = b[4 + q * 3].run(x, fs[q][0], .16) * .34 + b[5 + q * 3].run(x, fs[q][1], .2) * .20 + b[6 + q * 3].run(x, fs[q][2], .3) * .09, e = y * a * (.75 + .25 * this.wob[q] * 2) * .36; l += e; r += e * .9; }
      if (s.lock > .004) { const x = b[10].run(n2, g5 * .55, .5) * .22 * s.lock; l += x; r += x; }
      if (s.soft > .004) { const x = (b[11].run(n1 * (n2 > .3 ? 1.6 : .4), g6, .7) * .6 + n2 * (n1 > .93 ? .3 : .02)) * s.soft * 1.25; l += x; r += x * .95; }
      if (s.kerb > .004) { this.kp += s.kerbHz / sr; if (this.kp > 1) this.kp -= 1; const e = Math.exp(-this.kp * 5.5) * (this.kp < .04 ? this.kp * 25 : 1), x = e * (n1 * 1.5 + Math.sin(TAU * this.kp * 2.5)), y = (b[12].run(x, g6 * .75, .45) * 1.1 + b[14].run(x, g6 * 2.6, .8) * .38 + e * Math.sin(TAU * this.kp) * .5) * s.kerb * 1.15; l += y * (1 + s.pan * .5); r += y * (1 - s.pan * .5); }
      if (s.scrape > .004) { const x = (b[13].run(n1, g5, .28) * .5 + n2 * .1) * s.scrape * .5; l += x; r += x; }
      for (const h of this.knock) { h.t += 1 / sr; const e = Math.exp(-h.t * 13), x = (Math.sin(TAU * 62 * h.t * (1 - h.t * .4)) * .9 + n1 * Math.exp(-h.t * 45) * .8 + Math.sin(TAU * 231 * h.t) * .25 * Math.exp(-h.t * 22)) * e * h.a * .8; l += x; r += x; }
      for (const o of this.others) if (o.vol > 1e-4 || o.to.vol > 1e-4) { const x = o.sample(i + o.k); l += x * Math.min(1, 1 + o.pan) * .9; r += x * Math.min(1, 1 - o.pan) * .9; }
      if (inn > .02) { const a = 1 - inn * .55; this.lpL += (l - this.lpL) * a; this.lpR += (r - this.lpR) * a; l = this.lpL; r = this.lpR; }
      if (this.beep) { const B = this.beep; B.x += 1 / sr; if (B.x > B.t) this.beep = null; else { const x = Math.sin(TAU * B.f * B.x) * B.a * Math.min(1, (B.t - B.x) * 60, B.x * 200); l += x; r += x; } }
      const top = Math.max(Math.abs(l), Math.abs(r)); this.limit += (Math.min(1, .8 / Math.max(top, 1e-3)) - this.limit) * (top * this.limit > .8 ? .02 : .00004); this.gain += (p.volume - this.gain) * .0004; const g = this.gain * this.limit; L[k] = Math.tanh(l * g); R[k] = Math.tanh(r * g);
    }
    this.knock = this.knock.filter(h => h.t < .6);
  }
}
