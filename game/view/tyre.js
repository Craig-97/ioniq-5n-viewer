// Continental SportContact 7, 275/35 R21: cross-section with the four grooves, standing on the road (flat below, bulged beside it). The tyre itself does not turn: its relief runs round it, so the flat stays at the bottom.
// Slots, cuts and lettering come from two relief pictures (web/src/tyre/tyre_tex.py). Sizes in mm: a = outwards from the middle of the wheel, r = radius.
import * as T from './vendor/three.min.js';
const R0 = 361, RL = 344.5, CAMBER = 1.3 * Math.PI / 180, LEN = 93, DEEP = 7, N = 144, HERE = new URL('../assets/', import.meta.url).href;
export const AXIS = [1, -1].map(s => new T.Vector3(s * Math.cos(CAMBER), Math.sin(CAMBER), 0).multiplyScalar(s));   // the line a leaning wheel turns about: left, right
const crown = a => R0 - 4 * (Math.abs(a) / 105) ** 2.4;
const SIDE = [[284.4, 118.4], [287.4, 124.4], [290, 128.4], [293, 129.4], [296, 131], [298.6, 131.8], [301.2, 131.5], [303.6, 130.2], [307, 131], [314, 133.6], [322, 135], [330, 134.6], [338, 131.6], [345, 126.4], [350.5, 120], [354.5, 112.8], [357, 105]];
const GROOVE = [[34, 5.6], [-8, 10.5], [-48, 11], [-82, 8.6]];
// [a, r, place across the picture, share of light] in runs; a new run starts at every sharp edge
function section() {
  const runs = [], side = s => { let l = 0; const q = SIDE.map(([r, a], i) => { if (i) l += Math.hypot(r - SIDE[i - 1][0], a - SIDE[i - 1][1]); return [s * a, r, l]; }), k = LEN / l; return q.map(([a, r, l], i) => [a, r, s > 0 ? .3 * l * k / LEN : 1 - .3 * l * k / LEN, 1]); };
  const v = a => .3 + .4 * (118 - a) / 236; let from = 105; const top = (a0, a1) => { const n = Math.max(1, Math.round((a0 - a1) / 15)); return Array.from({length: n + 1}, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [a, crown(a), v(a), 1]; }); };
  const outer = side(1), inner = side(-1).reverse(); outer[outer.length - 1][2] = .3; runs.push(outer);
  for (const [m, w] of GROOVE) { const a = m + w / 2, b = m - w / 2; runs.push(top(from, a)); const f = a => crown(a) - DEEP; runs.push([[a, crown(a), -1, .75], [a - .5, f(a) + .8, -1, .3]], [[a - .5, f(a) + .8, -1, .3], [a - 1.6, f(a), -1, .22], [b + 1.6, f(b), -1, .22], [b + .5, f(b) + .8, -1, .3]], [[b + .5, f(b) + .8, -1, .3], [b, crown(b), -1, .75]]); from = b; }
  runs.push(top(from, -105)); inner[0][2] = .7; runs.push(inner); return runs;
}
export function tyreGeometry(left) {
  const s = left ? 1 : -1, P = [], U = [], C = [], I = [], cs = Math.cos(CAMBER), sn = Math.sin(CAMBER), parts = [];
  for (const run of section()) {
    const o = P.length / 3;
    for (const [a, r, v, g] of run) for (let k = 0; k <= N; k++) {
      const f = k / N * 2 * Math.PI, down = Math.abs(f - Math.PI), H = (RL + a * sn) / cs, lim = down < 1.2 ? H / Math.max(Math.cos(down), .3) : 1e9, d = Math.log1p(Math.exp(Math.max(-40, Math.min(40, (R0 - lim) / 6)))) * 6, t = Math.max(0, Math.min(1.02, (r - 292) / (R0 - 292)));
      const w = Math.min(1, d / (R0 - RL)) * 4 * t * (1 - Math.min(1, t)), x = a + Math.sign(a) * 8 * w, q = r - d * t, y = Math.cos(f) * q, z = -Math.sin(f) * q * s;    // f runs clockwise as seen from outside
      P.push(s * (cs * x - sn * y) / 1e3, (sn * x + cs * y) / 1e3, z / 1e3); U.push(k / N, (v < 0 ? -1 : v) + (left ? 0 : 10));
      const up = Math.max(0, Math.cos(f)), low = Math.max(0, -Math.cos(f)), tread = r > 352 && Math.abs(a) < 112; C.push((tread ? .82 - .62 * up ** .7 - .55 * low ** 8 : (a > 0 ? 1 : .3) * (1 - .30 * up ** 2 - .34 * low ** 5)) * (g < 1 ? .3 + .7 * g : 1), g, 1);
    }
    for (let i = 0; i < run.length - 1; i++) for (let k = 0; k < N; k++) { const a = o + i * (N + 1) + k, b = a + N + 1; left ? I.push(a, a + 1, b, a + 1, b + 1, b) : I.push(a, b, a + 1, a + 1, b, b + 1); }
    parts.push([o, run.length]);
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals();
  const n = g.attributes.normal, p = g.attributes.position, e = new T.Vector3(), h = new T.Vector3(); let out = 0; const mid = new T.Vector3(); for (let i = 0; i < (N + 1) * 8; i++) { mid.fromBufferAttribute(p, i); out += n.getX(i) * s; }
  if (out < 0) { for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]]; g.setIndex(I); g.computeVertexNormals(); }
  for (const [o, m] of parts) for (let i = 0; i < m; i++) { const a = o + i * (N + 1), b = a + N; e.fromBufferAttribute(n, a).add(h.fromBufferAttribute(n, b)).normalize(); n.setXYZ(a, e.x, e.y, e.z); n.setXYZ(b, e.x, e.y, e.z); }
  g.computeBoundingSphere(); return g;
}
// what the material needs (used by parts/exterior.js)
export const tyreState = {turn_: {value: 0}, fast_: {value: 0}, side_: {value: null}, tread_: {value: null}};
export function tyreMaps(aniso) {
  const L = new T.TextureLoader(), get = f => { const t = L.load(HERE + f, () => tyreState.ready?.()); t.wrapS = T.RepeatWrapping; t.wrapT = T.ClampToEdgeWrapping; t.anisotropy = aniso; t.colorSpace = T.NoColorSpace; return t; };
  tyreState.side_.value ??= get('tyre_side.jpg'); tyreState.tread_.value ??= get('tyre_tread.jpg');
}
export const TYRE = {
  decl: `varying vec2 ty_; uniform float turn_, fast_; uniform sampler2D side_, tread_; vec3 relief_; vec2 slope_; float tall_;
    vec3 look_( sampler2D t, vec2 p, vec2 dx, vec2 dy ) {
      vec3 a = textureGrad( t, p, dx, dy ).rgb; if ( fast_ < .01 ) return a;
      vec3 b = vec3( 0. ); for ( int i = 0; i < 8; i ++ ) b += textureLod( t, vec2( p.x + ( float( i ) + .5 ) / 8., p.y ), 3. ).rgb; return mix( a, b / 8., fast_ ); }
    void tyre_() {
      float v = ty_.y, s = 1.; if ( v > 5. ) { v -= 10.; s = -1.; } float u = ty_.x + s * turn_; bool wall = v < .3 || v > .7; vec2 p, dx, dy, du = vec2( dFdx( ty_.x ), dFdy( ty_.x ) ), dv = vec2( dFdx( ty_.y ), dFdy( ty_.y ) );
      if ( v < -.5 ) { relief_ = vec3( 1., .5, 1. ); slope_ = vec2( 0. ); tall_ = 0.; return; }
      if ( wall ) { float w = v < .3 ? v : 1. - v, f = v < .3 ? 1. : -1.; p = vec2( u * 2., w / .3 ); dx = vec2( du.x * 2., f * dv.x / .3 ); dy = vec2( du.y * 2., f * dv.y / .3 ); }
      else { p = vec2( u * 5., 1. - ( v - .3 ) / .4 ); dx = vec2( du.x * 5., - dv.x / .4 ); dy = vec2( du.y * 5., - dv.y / .4 ); }
      if ( wall ) { relief_ = look_( side_, p, dx, dy ); slope_ = vec2( look_( side_, p + dx, dx, dy ).r, look_( side_, p + dy, dx, dy ).r ) - relief_.r; tall_ = .0016; }
      else { relief_ = look_( tread_, p, dx, dy ); slope_ = vec2( look_( tread_, p + dx, dx, dy ).r, look_( tread_, p + dy, dx, dy ).r ) - relief_.r; tall_ = .0062; }
      if ( ! wall ) relief_.g = .5 + ( relief_.g - .5 ) * ( 1. - fast_ ); else relief_.g += 2.;
    }\n`,
  colour: `tyre_(); { bool wall = relief_.g > 1.5; float g = wall ? relief_.g - 2. : relief_.g;
      diffuseColor.rgb = wall ? mix( vec3( .0082, .0088, .0100 ), vec3( .0026, .0027, .0030 ), g ) : mix( vec3( .0105, .0107, .0113 ), vec3( .0180, .0178, .0180 ), g );
      diffuseColor.rgb *= vColor.g; occ_ = relief_.b; diffuseColor.rgb *= mix( .35, 1., relief_.b ); }`,
  rough: 'roughnessFactor = relief_.g > 1.5 ? mix( .58, .93, relief_.g - 2. ) : .93;',
  normal: `{ vec3 p_ = - vViewPosition, x_ = dFdx( p_ ), y_ = dFdy( p_ ), a_ = cross( y_, normal ), b_ = cross( normal, x_ ); float d_ = dot( x_, a_ ) * ( gl_FrontFacing ? 1. : -1. ); vec2 g_ = slope_ * tall_ * ( 1. - fast_ );
      normal = normalize( abs( d_ ) * normal - sign( d_ ) * ( g_.x * a_ + g_.y * b_ ) ); }`,
};
