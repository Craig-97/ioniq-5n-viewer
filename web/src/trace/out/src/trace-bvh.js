// The search tree over every triangle of the picture. Runs in a worker, or in slices on the page where workers are not allowed; same code, same result.
// in: meshes [{pos, nor, uv, tint, index, count, matrix, uvm, mat, flags, lift}] with attributes {a: typed array, n: size, s: stride, o: offset, k: scale}
// out: nodes (8 uint32 each: two children, each 6 x 16 bit box corners and a link), tris (4 layers of 4 uint32), lo, scale
//   link: bit 31 = leaf, bits 28..30 = triangles in it less one, the rest = where they start; otherwise the number of the child node
//   layer 0: corner, normal  1: edge 1, normal  2: edge 2, normal  3: uv of the corner, the two uv edges as half floats, material | tint << 12
//   normals: two times 15 bits, and in bits 30, 31 of the first: no shadow, clear glass; of the second: one-sided, seen by the camera only
const LEAF = 0x80000000, W = 2048, MAXLEAF = 4, BINS = 16;
const fb = new Float32Array(1), ub = new Uint32Array(fb.buffer);
function half(v) { fb[0] = v; const x = ub[0], s = x >>> 16 & 0x8000, e = (x >>> 23 & 255) - 112; if (e <= 0) { if (e < -10) return s; const m = (x & 0x7fffff | 0x800000) >> 1 - e; return s | (m + 0x1000 >> 13); } if (e >= 31) return s | 0x7bff; const r = (e << 10 | x >>> 13 & 1023) + (x >>> 12 & 1); return s | Math.min(r, 0x7bff); }
function pack(x, y, z) { const l = 1 / (Math.abs(x) + Math.abs(y) + Math.abs(z) || 1); x *= l; y *= l; if (z < 0) { const t = (1 - Math.abs(y)) * (x < 0 ? -1 : 1); y = (1 - Math.abs(x)) * (y < 0 ? -1 : 1); x = t; } return (Math.round((x * .5 + .5) * 32767) | Math.round((y * .5 + .5) * 32767) << 15) >>> 0; }

export function* grow(meshes) {      // yields how far it is, 0..1, several thousand times
  let T = 0; for (const m of meshes) T += m.count / 3; T |= 0;
  const V = new Float32Array(T * 9), N = new Uint32Array(T * 3), UV = new Uint32Array(T * 4), box = new Float32Array(T * 8), id = new Uint32Array(box.buffer); let t = 0, w = 0;
  const all = [1e30, 1e30, 1e30, -1e30, -1e30, -1e30];
  for (const m of meshes) {
    const e = m.matrix, det = e[0] * (e[5] * e[10] - e[9] * e[6]) - e[4] * (e[1] * e[10] - e[9] * e[2]) + e[8] * (e[1] * e[6] - e[5] * e[2]), flip = det < 0, nv = m.verts, P = new Float32Array(nv * 3), Q = new Uint32Array(nv);
    // cofactors turn normals the right way under any scale
    const c = [e[5] * e[10] - e[9] * e[6], e[8] * e[6] - e[4] * e[10], e[4] * e[9] - e[8] * e[5], e[9] * e[2] - e[1] * e[10], e[0] * e[10] - e[8] * e[2], e[8] * e[1] - e[0] * e[9], e[1] * e[6] - e[5] * e[2], e[4] * e[2] - e[0] * e[6], e[0] * e[5] - e[4] * e[1]], sg = flip ? -1 : 1;
    const {a: pa, s: ps, o: po, k: pk} = m.pos, no = m.nor, W = no && m.flags & 4 ? new Float32Array(nv * 3) : null;
    for (let i = 0; i < nv; i++) {
      const j = po + i * ps, x = pa[j] * pk, y = pa[j + 1] * pk, z = pa[j + 2] * pk; let X = e[0] * x + e[4] * y + e[8] * z + e[12], Y = e[1] * x + e[5] * y + e[9] * z + e[13], Z = e[2] * x + e[6] * y + e[10] * z + e[14];
      if (no) { const q = no.o + i * no.s, a = no.a[q], b = no.a[q + 1], d = no.a[q + 2]; let nx = (c[0] * a + c[3] * b + c[6] * d) * sg, ny = (c[1] * a + c[4] * b + c[7] * d) * sg, nz = (c[2] * a + c[5] * b + c[8] * d) * sg; const l = 1 / (Math.hypot(nx, ny, nz) || 1); nx *= l; ny *= l; nz *= l; Q[i] = pack(nx, ny, nz); if (W) { W[i * 3] = nx; W[i * 3 + 1] = ny; W[i * 3 + 2] = nz; } if (m.lift) { X += nx * m.lift; Y += ny * m.lift; Z += nz * m.lift; } }
      P[i * 3] = X; P[i * 3 + 1] = Y; P[i * 3 + 2] = Z;
    }
    const u = m.uvm, ua = m.uv, ix = m.index, tn = m.tint, n = m.count, fl = m.flags, f0 = ((fl & 3) << 30) >>> 0, f1 = ((fl >> 2 & 3) << 30) >>> 0;
    // Small closed one-sided pieces with a negative volume have been stored inside out (stitches, belt buckles): the live view shows the inside of their far wall, here they are turned round.
    let bad = null; if (fl & 4 && n) {
      const F = new Int32Array(nv), S = new Map(), find = i => { while (F[i] !== i) i = F[i] = F[F[i]]; return i; }, ix_ = i => ix ? ix[i] : i;
      for (let i = 0; i < nv; i++) { const k = (Math.round(P[i * 3] * 2e4) * 73856093 ^ Math.round(P[i * 3 + 1] * 2e4) * 19349663 ^ Math.round(P[i * 3 + 2] * 2e4) * 83492791) | 0, o = S.get(k); if (o !== undefined && Math.abs(P[o * 3] - P[i * 3]) + Math.abs(P[o * 3 + 1] - P[i * 3 + 1]) + Math.abs(P[o * 3 + 2] - P[i * 3 + 2]) < 1e-4) F[i] = o; else { F[i] = i; S.set(k, i); } }
      for (let i = 0; i + 2 < n; i += 3) { const a = find(ix_(i)); F[find(ix_(i + 1))] = a; F[find(ix_(i + 2))] = a; }
      const at = new Map(); for (let i = 0; i + 2 < n; i += 3) { const r = find(ix_(i)), a = ix_(i) * 3, b = ix_(i + 1) * 3, d = ix_(i + 2) * 3; let c = at.get(r); if (!c) at.set(r, c = [0, 0, 0, 0, 0, P[a], P[a + 1], P[a + 2], 0]);
        const x = P[a] - c[5], y = P[a + 1] - c[6], z = P[a + 2] - c[7], x1 = P[b] - P[a], y1 = P[b + 1] - P[a + 1], z1 = P[b + 2] - P[a + 2], x2 = P[d] - P[a], y2 = P[d + 1] - P[a + 1], z2 = P[d + 2] - P[a + 2], u = y1 * z2 - z1 * y2, v = z1 * x2 - x1 * z2, s = x1 * y2 - y1 * x2; c[0] += u; c[1] += v; c[2] += s; c[3] += Math.sqrt(u * u + v * v + s * s); c[4] += x * u + y * v + z * s; c[8] = Math.max(c[8], Math.abs(x), Math.abs(y), Math.abs(z)); }
      for (const [r, c] of at) if (c[8] < .2 && Math.hypot(c[0], c[1], c[2]) < .1 * c[3] && (flip ? -c[4] : c[4]) < 0) (bad ||= new Uint8Array(nv))[r] = 1;
      if (bad) for (let i = 0; i < nv; i++) if (bad[find(i)]) { bad[i] = 1; if (W) { const k = i * 3; Q[i] = pack(W[k] = -W[k], W[k + 1] = -W[k + 1], W[k + 2] = -W[k + 2]); } }
    }
    const cu = i => { const j = ua.o + i * ua.s, x = ua.a[j] * ua.k, y = ua.a[j + 1] * ua.k; return u[0] * x + u[3] * y + u[6]; }, cv = i => { const j = ua.o + i * ua.s, x = ua.a[j] * ua.k, y = ua.a[j + 1] * ua.k; return u[1] * x + u[4] * y + u[7]; };
    for (let i = 0; i + 2 < n; i += 3, t++) {
      let a = ix ? ix[i] : i, b = ix ? ix[i + 1] : i + 1, d = ix ? ix[i + 2] : i + 2; if (flip !== !!(bad && bad[a])) { const q = b; b = d; d = q; }
      a *= 3; b *= 3; d *= 3; if (W) {     // a one-sided triangle that is wound against its own normals: the normals are right
        const x1 = P[b] - P[a], y1 = P[b + 1] - P[a + 1], z1 = P[b + 2] - P[a + 2], x2 = P[d] - P[a], y2 = P[d + 1] - P[a + 1], z2 = P[d + 2] - P[a + 2]; if ((y1 * z2 - z1 * y2) * (W[a] + W[b] + W[d]) + (z1 * x2 - x1 * z2) * (W[a + 1] + W[b + 1] + W[d + 1]) + (x1 * y2 - y1 * x2) * (W[a + 2] + W[b + 2] + W[d + 2]) < 0) { const q = b; b = d; d = q; } }
      const o = t * 9, q = t * 8, r = t * 4;
      for (let k = 0; k < 3; k++) { const x = P[a + k], y = P[b + k], z = P[d + k]; V[o + k] = x; V[o + 3 + k] = y; V[o + 6 + k] = z; const l = x < y ? (x < z ? x : z) : (y < z ? y : z), h = x > y ? (x > z ? x : z) : (y > z ? y : z); box[q + k] = l; box[q + 4 + k] = h; if (l < all[k]) all[k] = l; if (h > all[3 + k]) all[3 + k] = h; }
      id[q + 3] = t; a /= 3; b /= 3; d /= 3;
      if (no) { N[t * 3] = Q[a] | f0; N[t * 3 + 1] = Q[b] | f1; N[t * 3 + 2] = Q[d]; }
      else { const x1 = V[o + 3] - V[o], y1 = V[o + 4] - V[o + 1], z1 = V[o + 5] - V[o + 2], x2 = V[o + 6] - V[o], y2 = V[o + 7] - V[o + 1], z2 = V[o + 8] - V[o + 2], g = pack(y1 * z2 - z1 * y2, z1 * x2 - x1 * z2, x1 * y2 - y1 * x2); N[t * 3] = g | f0; N[t * 3 + 1] = g | f1; N[t * 3 + 2] = g; }
      let sh = 255; if (tn) sh = Math.max(0, Math.min(255, Math.round((tn.a[tn.o + a * tn.s] + tn.a[tn.o + b * tn.s] + tn.a[tn.o + d * tn.s]) * tn.k * 85))); if (tn && tn.step) sh = sh < tn.step * 255 ? tn.low * 255 : 255;
      if (ua) { const x = cu(a), y = cv(a); UV[r] = (Math.min(65535, (x - Math.floor(x)) * 65536) | Math.min(65535, (y - Math.floor(y)) * 65536) << 16) >>> 0; UV[r + 1] = (half(cu(b) - x) | half(cv(b) - y) << 16) >>> 0; UV[r + 2] = (half(cu(d) - x) | half(cv(d) - y) << 16) >>> 0; }
      UV[r + 3] = (m.mat | sh << 12) >>> 0;
      if (++w > 12000) { w = 0; yield .25 * t / T; }
    }
  }
  T = t; const lo = all.slice(0, 3), sc = [0, 1, 2].map(k => 65000 / Math.max(1e-3, all[3 + k] - all[k])); for (let k = 0; k < 3; k++) lo[k] -= 200 / sc[k];
  // ---- split from the top, always where the expected cost of a ray is lowest
  const nodes = new Uint32Array(Math.max(1, T) * 8), order = new Uint32Array(T), tmp = new Float32Array(8), cnt = new Uint32Array(BINS), bb = new Float32Array(BINS * 6), ra = new Float32Array(BINS); let nn = 1, done = 0, depth = 0;
  const area = (a, b, c, d, e, f) => { const x = d - a, y = e - b, z = f - c; return x < 0 ? 0 : x * y + y * z + z * x; };
  const swap = (i, j) => { i *= 8; j *= 8; for (let k = 0; k < 8; k++) { const q = id[i + k]; id[i + k] = id[j + k]; id[j + k] = q; } };
  const bound = (a, b, o) => { let x0 = 1e30, y0 = 1e30, z0 = 1e30, x1 = -1e30, y1 = -1e30, z1 = -1e30; for (let i = a * 8, e = b * 8; i < e; i += 8) { if (box[i] < x0) x0 = box[i]; if (box[i + 1] < y0) y0 = box[i + 1]; if (box[i + 2] < z0) z0 = box[i + 2]; if (box[i + 4] > x1) x1 = box[i + 4]; if (box[i + 5] > y1) y1 = box[i + 5]; if (box[i + 6] > z1) z1 = box[i + 6]; } o[0] = x0; o[1] = y0; o[2] = z0; o[3] = x1; o[4] = y1; o[5] = z1; return o; };
  const stack = [[0, T, 0, 1]], B = new Float64Array(6), put = (n, side, link) => { const o = n * 8 + side * 4; for (let k = 0; k < 3; k++) nodes[o + k] = (Math.max(0, Math.floor((B[k] - lo[k]) * sc[k]) - 1) | Math.min(65535, Math.ceil((B[k + 3] - lo[k]) * sc[k]) + 1) << 16) >>> 0; nodes[o + 3] = link; };
  while (stack.length && T) {
    const [a, b, n, dep] = stack.pop(), len = b - a; if (dep > depth) depth = dep;
    // where the middles of the triangles lie
    let x0 = 1e30, y0 = 1e30, z0 = 1e30, x1 = -1e30, y1 = -1e30, z1 = -1e30; for (let i = a * 8, e = b * 8; i < e; i += 8) { const x = box[i] + box[i + 4], y = box[i + 1] + box[i + 5], z = box[i + 2] + box[i + 6]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    const c0 = [x0, y0, z0], ext = [x1 - x0, y1 - y0, z1 - z0]; let best = 1e30, ax = -1, cut = 0; const big = Math.max(...ext);
    for (let k = 0; k < 3; k++) {
      if (ext[k] < 1e-7 || (len > 60000 && ext[k] < big * .5)) continue; const f = BINS * .99999 / ext[k], l = c0[k]; cnt.fill(0); for (let i = 0; i < BINS; i++) { const o = i * 6; bb[o] = bb[o + 1] = bb[o + 2] = 1e30; bb[o + 3] = bb[o + 4] = bb[o + 5] = -1e30; }
      for (let i = a * 8, e = b * 8; i < e; i += 8) { const q = (box[i + k] + box[i + 4 + k] - l) * f | 0, o = q * 6; cnt[q]++; if (box[i] < bb[o]) bb[o] = box[i]; if (box[i + 1] < bb[o + 1]) bb[o + 1] = box[i + 1]; if (box[i + 2] < bb[o + 2]) bb[o + 2] = box[i + 2]; if (box[i + 4] > bb[o + 3]) bb[o + 3] = box[i + 4]; if (box[i + 5] > bb[o + 4]) bb[o + 4] = box[i + 5]; if (box[i + 6] > bb[o + 5]) bb[o + 5] = box[i + 6]; }
      let p = 1e30, q = 1e30, r = 1e30, s = -1e30, u = -1e30, v = -1e30, m = 0; for (let i = BINS - 1; i > 0; i--) { const o = i * 6; if (cnt[i]) { p = Math.min(p, bb[o]); q = Math.min(q, bb[o + 1]); r = Math.min(r, bb[o + 2]); s = Math.max(s, bb[o + 3]); u = Math.max(u, bb[o + 4]); v = Math.max(v, bb[o + 5]); m += cnt[i]; } ra[i] = m ? area(p, q, r, s, u, v) * m : 0; }
      p = q = r = 1e30; s = u = v = -1e30; m = 0; for (let i = 0; i < BINS - 1; i++) { const o = i * 6; if (cnt[i]) { p = Math.min(p, bb[o]); q = Math.min(q, bb[o + 1]); r = Math.min(r, bb[o + 2]); s = Math.max(s, bb[o + 3]); u = Math.max(u, bb[o + 4]); v = Math.max(v, bb[o + 5]); m += cnt[i]; } if (m && m < len) { const c = area(p, q, r, s, u, v) * m + ra[i + 1]; if (c < best) { best = c; ax = k; cut = i; } } }
    }
    let mid = a; if (ax >= 0 && dep + Math.log2(b - a) < 30) { const f = BINS * .99999 / ext[ax], l = c0[ax]; let i = a, j = b - 1; while (i <= j) { if (((box[i * 8 + ax] + box[i * 8 + 4 + ax] - l) * f | 0) <= cut) i++; else { swap(i, j); j--; } } mid = i; } if (mid === a || mid === b) mid = a + b >> 1;
    for (let side = 0; side < 2; side++) {
      const p = side ? mid : a, q = side ? b : mid, k = q - p; bound(p, q, B);
      let leaf = k <= 2; if (!leaf && k <= MAXLEAF) { const s = area(B[0], B[1], B[2], B[3], B[4], B[5]); let sum = 0; for (let i = p * 8; i < q * 8; i += 8) sum += area(box[i], box[i + 1], box[i + 2], box[i + 4], box[i + 5], box[i + 6]); leaf = k * s < 1.2 * s + sum; }   // a few big ones side by side stay together
      if (leaf) { put(n, side, k ? (LEAF | k - 1 << 28 | p) >>> 0 : LEAF); for (let i = p; i < q; i++) order[i] = id[i * 8 + 3]; done += k; } else { const c = nn++; put(n, side, c); stack.push([p, q, c, dep + 1]); }
    }
    w += len; if (w > 20000) { w = 0; yield .25 + .7 * Math.min(1, done / T); }
  }
  if (!T) { nodes[3] = nodes[7] = LEAF; nodes[0] = nodes[1] = nodes[2] = nodes[4] = nodes[5] = nodes[6] = 65535; }
  // ---- triangles in the order of the tree, as four layers of a picture
  const H = Math.max(1, Math.ceil(T / W)), L = W * H * 4, tris = new Uint32Array(L * 4), tf = new Float32Array(tris.buffer);
  for (let i = 0; i < T; i++) {
    const s = order[i], v = s * 9, o = i * 4; tf[o] = V[v]; tf[o + 1] = V[v + 1]; tf[o + 2] = V[v + 2]; tris[o + 3] = N[s * 3]; for (let k = 0; k < 3; k++) { tf[o + L + k] = V[v + 3 + k] - V[v + k]; tf[o + 2 * L + k] = V[v + 6 + k] - V[v + k]; } tris[o + L + 3] = N[s * 3 + 1]; tris[o + 2 * L + 3] = N[s * 3 + 2];
    tris[o + 3 * L] = UV[s * 4]; tris[o + 3 * L + 1] = UV[s * 4 + 1]; tris[o + 3 * L + 2] = UV[s * 4 + 2]; tris[o + 3 * L + 3] = UV[s * 4 + 3]; if (++w > 30000) { w = 0; yield .95 + .05 * i / T; }
  }
  const nh = Math.max(1, Math.ceil(nn * 2 / W)), full = new Uint32Array(W * nh * 4); full.set(nodes.subarray(0, nn * 8));
  return {nodes: full, nodeH: nh, tris, triH: H, lo, sc, count: T, nn, depth};
}

if (typeof WorkerGlobalScope !== 'undefined' && self instanceof WorkerGlobalScope) self.onmessage = e => { try { const g = grow(e.data); let s = g.next(), p = -1; while (!s.done) { if (s.value - p > .02) { p = s.value; postMessage({p}); } s = g.next(); } postMessage(s.value, [s.value.nodes.buffer, s.value.tris.buffer]); } catch (x) { postMessage({error: String(x && x.message || x)}); } };
