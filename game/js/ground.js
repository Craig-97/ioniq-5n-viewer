// What the tyres touch: height, slope and kind of surface at any point, read from the same triangles that are drawn. No graphics library needed, so it also runs in Node.
export const KIND = {asphalt: 0, kerb: 1, paint: 2, grass: 3, gravel: 4, hard: 5, none: 6, dusty: 7, loose: 8, mud: 9, water: 10};
// grip as a share of dry asphalt; roll: extra rolling resistance (share of the load); rough: height of the bumps, metres
// grip: against dry asphalt; roll: resistance on the wheel; dig: how hard loose ground holds the car, in g. Loose gravel beds slowed cars by .45 g at 40 mph (Laker, road research tests); grass is an estimate
export const SURFACE = [
  {name: 'asphalt', grip: 1, roll: 0, rough: .0006}, {name: 'kerb', grip: .95, roll: .002, rough: .0045}, {name: 'paint', grip: .90, roll: 0, rough: .001},
  {name: 'grass', grip: .42, roll: .03, dig: .055, rough: .011}, {name: 'gravel', grip: .44, roll: .03, dig: .42, rough: .013}, {name: 'hard', grip: .93, roll: .004, rough: .003}, {name: 'none', grip: .4, roll: .1, rough: .01},
  // The rally stage. grip: against the same tyre on dry asphalt. wide: how many times further the tyre slips before it holds best; keep: how much of that is left when it slides freely (on asphalt .77; stones pile up in front of a locked wheel, so loose ground gives hardly any of it back)
  // dig: earth pushed aside, in g; lift: how far stones and mud are thrown. Gravel roads: about .55 to .65 of asphalt in road tests; mud: .3 to .4, estimates; standing water: drag grows with the square of speed (see physics.js)
  {name: 'dusty tarmac', grip: .84, roll: .004, rough: .0045, wide: 1.25, keep: .84, soft: 0}, {name: 'gravel road', grip: .55, roll: .016, dig: .040, rough: .009, wide: 2.3, keep: .95, soft: 1}, {name: 'mud', grip: .33, roll: .045, dig: .070, rough: .013, wide: 2.8, keep: .90, soft: 1}, {name: 'water', grip: .46, roll: .03, dig: .02, rough: .012, wide: 1.7, keep: .86, soft: 1},
];
for (const s of SURFACE) { s.dig ||= 0; s.wide ||= /grass|gravel/.test(s.name) ? 2 : 1; s.keep ||= .77; s.soft ??= /grass|gravel|none/.test(s.name) ? 1 : 0; }
export const loose = k => SURFACE[k].soft === 1;
export const DIP = .13;   // depth of the splash, metres
// on the stage one surface runs into the next: k 20 dusty tarmac, 22 gravel, 24 mud, 26 water. Gives the two and how far between
const blend = {name: 'stage', grip: 1, roll: 0, dig: 0, rough: 0, wide: 1, keep: 1, soft: 0};
export function stageSurface(k, o = blend) { const x = Math.min(2.9999, Math.max(0, (k - 20) / 2)), i = Math.floor(x), f = x - i, a = SURFACE[7 + i], b = SURFACE[8 + i]; for (const n of ['grip', 'roll', 'dig', 'rough', 'wide', 'keep', 'soft']) o[n] = a[n] + (b[n] - a[n]) * f; return o; }
export function readCircuit(buf) {
  const dv = new DataView(buf), jl = dv.getUint32(4, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 12, jl))), base = 12 + jl;
  return {H, arr: (A, [o, n]) => new A(buf, base + o, n)};
}
export class Ground {
  // pix: the picture circuit_class.jpg as RGBA bytes, w points wide (red hard ground, green gravel, blue mown grass)
  constructor(buf, pix, w) {
    const {H, arr} = readCircuit(buf), lo = H.q.lo, ext = H.q.ext, list = H.meshes.filter(m => m.mat === 'road' || m.mat === 'ground');
    let nv = 0, nt = 0; for (const m of list) { nv += m.pos[1] / 3; nt += m.idx[1] / 3; }
    const P = this.P = new Float32Array(nv * 3), K = this.K = new Float32Array(nv), I = this.I = new Uint32Array(nt * 3); let v = 0, t = 0;
    for (const m of list) {
      const n = m.pos[1] / 3, p = m.raw ? arr(Float32Array, m.pos) : arr(Uint16Array, m.pos), k = m.track && arr(Float32Array, m.track), ix = arr(m.i32 ? Uint32Array : Uint16Array, m.idx);
      for (let i = 0; i < n * 3; i++) P[v * 3 + i] = m.raw ? p[i] : lo[i % 3] + p[i] / 65535 * ext[i % 3];
      for (let i = 0; i < n; i++) { const q = k ? k[i * m.trackN + 3] : -1; K[v + i] = q > 9 && q < 19 && k[i * m.trackN + 1] > 4000 ? 9 : q; }   // blue and white in the pit lane is flat paint, not a kerb
      for (let i = 0; i < ix.length; i++) I[t * 3 + i] = ix[i] + v; v += n; t += ix.length / 3;
    }
    // squares of 2 m, each with the triangles that reach into it
    const S = this.S = 2, N = this.N = Math.ceil(Math.max(ext[0], ext[2]) / S), x0 = this.x0 = lo[0], z0 = this.z0 = lo[2], count = new Uint32Array(N * N + 1);
    const each = f => { for (let i = 0; i < nt; i++) {
      const a = I[i * 3] * 3, b = I[i * 3 + 1] * 3, c = I[i * 3 + 2] * 3, ax = P[a], az = P[a + 2], bx = P[b], bz = P[b + 2], cx = P[c], cz = P[c + 2], A = (bx - ax) * (cz - az) - (cx - ax) * (bz - az); if (Math.abs(A) < 1e-9) continue;
      const i0 = Math.max(0, Math.floor((Math.min(ax, bx, cx) - x0) / S)), i1 = Math.min(N - 1, Math.floor((Math.max(ax, bx, cx) - x0) / S)), j0 = Math.max(0, Math.floor((Math.min(az, bz, cz) - z0) / S)), j1 = Math.min(N - 1, Math.floor((Math.max(az, bz, cz) - z0) / S)), g = A > 0 ? 1 : -1;
      for (let j = j0; j <= j1; j++) for (let k = i0; k <= i1; k++) {   // leave out squares that lie wholly beyond one side of the triangle
        const X = x0 + k * S, Z = z0 + j * S, out = (px, pz, qx, qz) => { const ex = (qz - pz) * g, ez = -(qx - px) * g, mx = ex < 0 ? X + S : X, mz = ez < 0 ? Z + S : Z; return ex * (mx - px) + ez * (mz - pz) > 1e-6; };
        if (i1 - i0 + j1 - j0 > 1 && (out(ax, az, bx, bz) || out(bx, bz, cx, cz) || out(cx, cz, ax, az))) continue; f(j * N + k, i);
      } } };
    each(c => count[c + 1]++); for (let i = 0; i < N * N; i++) count[i + 1] += count[i]; const at = count.slice(), L = this.L = new Uint32Array(count[N * N]); each((c, i) => { L[at[c]++] = i; }); this.C = count;
    this.near = H.near; this.w = w; const n = w * w, cls = this.cls = new Uint8Array(n); if (pix) for (let i = 0; i < n; i++) cls[i] = pix[i * 4 + 1] > 127 ? KIND.gravel : pix[i * 4] > 127 ? KIND.hard : KIND.grass; else cls.fill(KIND.grass);
    this.last = new Uint32Array(1);
  }
  // kerbs and paint that are not part of the ground's own mesh, as outlines: kept on a grid of 15 cm
  mark(sets) {
    let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const [, L] of sets) for (const p of L) for (const [x, z] of p) { a = Math.min(a, x); b = Math.min(b, z); c = Math.max(c, x); d = Math.max(d, z); } if (c < a) return; const S = .15, w = Math.ceil((c - a) / S) + 1, h = Math.ceil((d - b) / S) + 1, D = new Uint8Array(w * h);
    for (const [kind, L] of sets) for (const p of L) { let z0 = 1e9, z1 = -1e9; for (const q of p) { z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); } for (let j = Math.floor((z0 - b) / S); j <= (z1 - b) / S; j++) { const z = b + (j + .5) * S, X = []; for (let i = 0; i < p.length; i++) { const u = p[i], v = p[(i + 1) % p.length]; if (u[1] > z !== v[1] > z) X.push(u[0] + (z - u[1]) / (v[1] - u[1]) * (v[0] - u[0])); } X.sort((m, n) => m - n); for (let i = 0; i + 1 < X.length; i += 2) for (let k = Math.max(0, Math.ceil((X[i] - a) / S - .5)); k <= (X[i + 1] - a) / S - .5; k++) D[j * w + k] = kind + 1; } }
    this.extra = {a, b, S, w, h, D};
  }
  // the hillside with the rally stage (STAGE in roads.py): its gravel is a road to drive on, not a trap
  inStage(x, z) { return x < -150 && x > -404 && z > 95 && z < 392 && (x + 262) * 35 < (z - 95) * 47 && (x + 215) * 60 < (z - 130) * 65; }
  // o: {y, nx, ny, nz, kind, k}. from: do not look for ground higher than this (a wall top or the footbridge would be), metres
  at(x, z, o, from = 1e9) {
    const S = this.S, i = Math.floor((x - this.x0) / S), j = Math.floor((z - this.z0) / S), N = this.N; o.y = -1e9; o.kind = KIND.none; o.nx = o.nz = 0; o.ny = 1; o.k = -1;
    if (i < 0 || j < 0 || i >= N || j >= N) { o.y = 0; return o; } const c = j * N + i, P = this.P, I = this.I, L = this.L; let hit = -1, U = 0, V = 0;
    for (let q = this.C[c]; q < this.C[c + 1]; q++) {
      const t = L[q] * 3, a = I[t] * 3, b = I[t + 1] * 3, d = I[t + 2] * 3, ax = P[a], az = P[a + 2], e1x = P[b] - ax, e1z = P[b + 2] - az, e2x = P[d] - ax, e2z = P[d + 2] - az, D = e1x * e2z - e2x * e1z, px = x - ax, pz = z - az, u = (px * e2z - e2x * pz) / D, w = (e1x * pz - px * e1z) / D;
      if (u < -1e-5 || w < -1e-5 || u + w > 1.00001) continue; const y = P[a + 1] + u * (P[b + 1] - P[a + 1]) + w * (P[d + 1] - P[a + 1]); if (y > o.y && y < from) { o.y = y; hit = t; U = u; V = w; }
    }
    if (hit < 0) { o.y = o.last ?? 0; return o; } const a = I[hit] * 3, b = I[hit + 1] * 3, d = I[hit + 2] * 3, e1x = P[b] - P[a], e1y = P[b + 1] - P[a + 1], e1z = P[b + 2] - P[a + 2], e2x = P[d] - P[a], e2y = P[d + 1] - P[a + 1], e2z = P[d + 2] - P[a + 2];
    let nx = e1y * e2z - e1z * e2y, ny = e1z * e2x - e1x * e2z, nz = e1x * e2y - e1y * e2x; const l = (ny < 0 ? -1 : 1) / Math.hypot(nx, ny, nz); o.nx = nx * l; o.ny = ny * l; o.nz = nz * l; o.last = o.y;
    const ka = this.K[I[hit]]; if (ka < 0) { const u = Math.floor((x - this.near[0]) / this.near[2] * this.w), v = Math.floor((z - this.near[1]) / this.near[2] * this.w); o.kind = u < 0 || v < 0 || u >= this.w || v >= this.w ? KIND.grass : this.cls[v * this.w + u]; const e = this.extra; if (e) { const i = Math.floor((x - e.a) / e.S), j = Math.floor((z - e.b) / e.S); if (i >= 0 && j >= 0 && i < e.w && j < e.h) { const q = e.D[j * e.w + i]; if (q) { o.kind = q - 1; if (o.kind === KIND.kerb) o.y += .035; } } } if (o.kind === KIND.gravel && this.inStage(x, z)) o.kind = KIND.loose; }
    else if (ka > 1000) { const k = o.k = ka + U * (this.K[I[hit + 1]] - ka) + V * (this.K[I[hit + 2]] - ka) - 1000; o.kind = Math.min(10, 7 + Math.round((k - 20) / 2)); if (k > 24) { const f = (k - 24) / 2; o.y -= DIP * f * f * (3 - 2 * f); } }
    else { const k = o.k = Math.min(10, ka + U * (this.K[I[hit + 1]] - ka) + V * (this.K[I[hit + 2]] - ka)); o.kind = k < .5 ? KIND.asphalt : k > 9.5 ? KIND.kerb : KIND.paint; }
    return o;
  }
}
// The lap: middle line at every metre with height, width, racing line and speed; and where on it a point lies
// What differs from one lap to another. grip: of the tarmac; bold: where the owner drives closer to the limit; margin: from the edge of the road to the middle of a car; look: how far ahead a driver looks at least
const LAPS = {
  full: {id: 'full', name: 'Knockhill', sectors: [697, 1508], from: 1905, corner: 1560, lane: 5, margin: 1.15, look: 3.5, far: 45, grid: {front: 69.4, row: 8, back: 2, mid: .2, half: 2.35}, grip: s => s < 330 || s > 1800 ? 1.05 : s < 365 ? 1.05 - (s - 330) / 35 * .08 : s > 1770 ? .97 + (s - 1770) / 30 * .08 : .97, bold: s => s < 330 || s > 1800, boost: (s, hunt) => s > 1690 && s < 2030 || s > 790 && s < 900 || hunt && s > 1150 && s < 1400},
};
const rallyGrip = (k, s) => { let g = SURFACE[7].grip; for (const [a, b] of k.gravel) if (s > a - 14 && s < b + 4) g = SURFACE[8].grip; for (const [a, b] of k.mud) if (s > a - 14 && s < b + 4) g = SURFACE[9].grip; return g; };
export class Lap {
  constructor(buf) {
    const {H, arr} = readCircuit(buf); this.lay(arr(Float32Array, H.track.data).slice(), H.length, H.names.map(([name, s]) => ({name, s})), LAPS.full);
  }
  lay(D, length, corners, rules) {
    const n = this.n = D.length / 8; this.D = D; this.length = length; this.corners = corners; this.R = rules; this.id = rules.id; this.ds = length / n; this.tx = new Float32Array(n); this.tz = new Float32Array(n); for (let i = 0; i < n; i++) { const a = ((i + n - 1) % n) * 8, b = ((i + 1) % n) * 8, x = D[b] - D[a], z = D[b + 2] - D[a + 2], l = Math.hypot(x, z); this.tx[i] = x / l; this.tz[i] = z / l; } return this;
  }
  // the same road the other way round. off: its own fastest line, metres left of the middle
  reversed(off) {
    const n = this.n, D = this.D, E = new Float32Array(n * 8), L = this.length, F = this.R; for (let i = 0; i < n; i++) { const a = (n - i) % n * 8, b = i * 8; E[b] = D[a]; E[b + 1] = D[a + 1]; E[b + 2] = D[a + 2]; E[b + 3] = -D[a + 3]; E[b + 4] = off ? off[i] : -D[a + 4]; E[b + 7] = D[a + 7]; }
    return Object.create(Lap.prototype).lay(E, L, this.corners.map(c => ({name: c.name, s: L - c.s})).reverse(), {...F, id: 'reverse', name: 'Knockhill, reverse', reverse: true, sectors: [L - F.sectors[1], L - F.sectors[0]], from: 1810, corner: 330, grip: s => F.grip(L - s), bold: () => false, boost: (s, hunt) => s > L - 330 || s < 150 || s > 1130 && s < 1230 || hunt && s > 640 && s < 860});
  }
  // the kart track, from roam.json
  static kart(k, off) {
    const n = k.p.length, E = new Float32Array(n * 8), at = i => (i % n + n) % n; for (let i = 0; i < n; i++) { const q = k.p[at(i + k.line)]; E.set([q[0], q[1], q[2], q[4], off ? off[at(i + k.line)] : 0, 0, 0, q[3]], i * 8); }
    return Object.create(Lap.prototype).lay(E, k.length, [], {id: 'kart', name: 'Kart track', sectors: [142, 284], from: 385, corner: 385, lane: 9, margin: .8, look: 2.4, far: 14, grid: {front: 93, row: 4, back: 0, mid: 0, half: 1.75}, grip: () => 1, bold: () => true, boost: () => false, kart: true});
  }
  // the rally stage, from roam.json: one loop on the hillside, both ways round
  static rally(k, off, back = false) {
    const n = k.p.length, E = new Float32Array(n * 8), at = i => (i % n + n) % n; for (let i = 0; i < n; i++) { const q = k.p[at(back ? -i : i)]; E.set([q[0], q[1], q[2], back ? -q[4] : q[4], off ? off[i] : 0, 0, 0, q[3]], i * 8); }
    const L = k.length; return Object.create(Lap.prototype).lay(E, L, [], {id: back ? 'rallyback' : 'rally', name: back ? 'Rally stage, reverse' : 'Rally stage', sectors: [350, 700], from: L - 30, corner: L - 30, lane: 9, margin: 1.05, look: 3, far: 26, grid: {front: 0, row: 8, back: 0, mid: 0, half: 0}, grip: s => rallyGrip(k, back ? L - s : s), bold: () => false, boost: () => false, rally: true});
  }
  wrap(s) { return (s % this.length + this.length) % this.length; }
  get(s, c) { const x = this.wrap(s) / this.ds, i = Math.floor(x) % this.n, f = x - Math.floor(x), j = (i + 1) % this.n; return this.D[i * 8 + c] * (1 - f) + this.D[j * 8 + c] * f; }
  // o: {x, z, tx, tz}; lat: metres to the left of the middle line
  point(s, lat, o = {}) { const x = this.wrap(s) / this.ds, i = Math.floor(x) % this.n, f = x - Math.floor(x), j = (i + 1) % this.n, D = this.D; let tx = this.tx[i] * (1 - f) + this.tx[j] * f, tz = this.tz[i] * (1 - f) + this.tz[j] * f; const l = Math.hypot(tx, tz); tx /= l; tz /= l; o.tx = tx; o.tz = tz; o.x = D[i * 8] * (1 - f) + D[j * 8] * f + tz * lat; o.z = D[i * 8 + 2] * (1 - f) + D[j * 8 + 2] * f - tx * lat; o.y = D[i * 8 + 1] * (1 - f) + D[j * 8 + 1] * f; return o; }
  // o keeps the last answer (o.i), so the search starts there. After it: o.s, o.lat, o.d
  find(x, z, o) {
    const D = this.D, n = this.n; let best = 1e18, b = 0; const test = i => { const q = ((i % n) + n) % n, dx = x - D[q * 8], dz = z - D[q * 8 + 2], d = dx * dx + dz * dz; if (d < best) { best = d; b = q; } };
    if (o.i === undefined) for (let i = 0; i < n; i++) test(i); else { for (let i = -12; i <= 12; i++) test(o.i + i); if (best > 900) for (let i = 0; i < n; i += 4) test(i); }
    const dx = x - D[b * 8], dz = z - D[b * 8 + 2], along = dx * this.tx[b] + dz * this.tz[b]; o.i = b; o.s = this.wrap(b * this.ds + along); o.lat = dx * this.tz[b] - dz * this.tx[b]; o.d = Math.sqrt(best); return o;
  }
}
