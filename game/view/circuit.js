// Knockhill Racing Circuit, Fife: road, land and sky for the view out of the car. Built by web/src/knockhill (sources and licences there).
// Metres, x east, y up, z south; the origin is on the start line. Everything is lit in advance, so no lights are needed in the scene.
import {marks} from './marks.js';
import * as T from './vendor/three.min.js';
const HERE = new URL('../assets/', import.meta.url).href;
import {SUN, SUNC, SKYC, VERT, AIR, OUT, shaders} from './surface.js';
import {buildGrass} from './grass.js';
import {buildDress, loadDress} from './dress.js';
import {buildNearTrees} from './trees.js';
import {buildWeeds} from './weeds.js';
import {WX} from './weather.js';
export {SUN, SUNC, SKYC};
export const MAIN = 4, PLAIN = 9;   // camera layers: the player's own view (as for the grass), and mirrors and reflections
const SKYV = `varying vec3 vD;void main(){vD=position;vec4 v=vec4(mat3(modelViewMatrix)*position,1.);float F=clamp(projectionMatrix[3][2]/(projectionMatrix[2][2]+1.),50.,60000.);v.xyz*=F*.5/length(v.xyz);gl_Position=projectionMatrix*v;}`;
const SKYF = `uniform sampler2D tSky,tGrey;uniform float ready,env;
void main(){vec3 n=normalize(vD);float y=max(n.y,0.),az=atan(n.x,-n.z)/6.28318531,el=asin(clamp(n.y,0.,1.))/1.5707963,v=(-.55+sqrt(.3025+1.8*el))/.9;vec3 hz=horizon(normalize(vec3(n.x,0.,n.z)+1e-5)),o=hz;float sd=max(dot(n,SUND),0.);
if(ready>.5){vec3 c=textureLod(tSky,vec2(az,clamp(v,.001,.999)),0.).rgb;o=c*c*4.;o=mix(hz,o,smoothstep(0.,.085,y));}
if(wxA.y>0.){vec3 k=textureLod(tGrey,vec2(az+wxB.w*.00012,clamp(v,.001,.999)),0.).rgb;k*=k*2.5;float t=dot(k,vec3(.333))-1.;k=mix(vec3(1.),k,(1.15-.35*wxB.z)*smoothstep(0.,.05,y));o=mix(o,dull(y)*max(k,vec3(.25)),smoothstep(0.,1.,wxA.y*1.5-(.5-t)*.5*(1.-wxA.y)));}
if(env<.5)o+=wxA.x*wxA.x*(vec3(46.,41.,33.)*smoothstep(.99982,.99998,sd)+vec3(20.,17.5,13.5)*pow(sd,5200.)+vec3(3.2,2.7,2.)*pow(sd,700.)+vec3(.34,.28,.19)*pow(sd,36.));
if(n.y<0.)o=env>.5?mix(hz*.8,mix(vec3(.135,.165,.085)*(.62*wxA.x+.38*wsky),vec3(.6,.62,.66)*wsky*.75,wxA.w),smoothstep(0.,.10,-n.y)):hz;
gl_FragColor=vec4(o,1.);`;
const skyMat = env => new T.ShaderMaterial({uniforms: {...WX, tSky: {value: null}, tGrey: {value: null}, ready: {value: 0}, env: {value: env ? 1 : 0}}, vertexShader: SKYV, fragmentShader: AIR.replace('vP,vD', 'vD').replace(/vec3 air[^\n]*\n/, '') + SKYF + OUT, side: T.BackSide, depthWrite: false, depthTest: !env});
let skyTex = null, greyTex = null;
export function lightEnv() {
  const s = new T.Scene(), m = skyMat(true), d = new T.Mesh(new T.SphereGeometry(50, 32, 16), m); m.uniforms.tSky.value = skyTex; m.uniforms.tGrey.value = greyTex; m.uniforms.ready.value = skyTex ? 1 : 0; d.frustumCulled = false; s.add(d); return s;
}
async function fetchBin(url, tell) {
  const r = await fetch(url); if (!r.ok) throw Error(url + ' ' + r.status); if (!r.body || !tell) return r.arrayBuffer();
  const size = +r.headers.get('content-length') || 2.4e6, rd = r.body.getReader(), parts = []; let n = 0; for (;;) { const {done, value} = await rd.read(); if (done) break; parts.push(value); n += value.length; tell(Math.min(1, n / size)); }
  const o = new Uint8Array(n); let k = 0; for (const p of parts) { o.set(p, k); k += p.length; } return o.buffer;
}
export async function loadCircuit(onProgress, renderer, circuitFile) {
  const prog = {}, tell = (k, w) => f => { prog[k] = f * w; onProgress && onProgress(Math.min(1, Object.values(prog).reduce((a, b) => a + b, 0))); };
  const loader = new T.TextureLoader(), tex = (name, o = {}) => loader.loadAsync(HERE + `${name}.jpg`).then(t => { t.flipY = false; t.colorSpace = o.srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = o.repeat ? T.RepeatWrapping : T.ClampToEdgeWrapping; t.anisotropy = o.aniso || 1; if (o.flat) { t.generateMipmaps = false; t.minFilter = T.LinearFilter; } tell(name, .035)(1); return t; });
  // six scans in one tall picture each become the layers of one texture
  const stack = async (name, srgb) => { const im = await createImageBitmap(await (await fetch(HERE + name + '.jpg')).blob(), {colorSpaceConversion: 'none'}), n = im.width, k = im.height / n, c = new OffscreenCanvas(n, n).getContext('2d', {willReadFrequently: true}), d = new Uint8Array(n * n * 4 * k); for (let i = 0; i < k; i++) { c.drawImage(im, 0, -i * n); d.set(c.getImageData(0, 0, n, n).data, i * n * n * 4); await 0; } im.close(); const t = new T.DataArrayTexture(d, n, n, k); Object.assign(t, {format: T.RGBAFormat, type: T.UnsignedByteType, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, generateMipmaps: true, anisotropy: 4, colorSpace: srgb ? T.SRGBColorSpace : T.NoColorSpace, needsUpdate: true}); tell(name, .10)(1); return t; };
  const [buf, near, cls, land, road, detail, what, atlas, atlasN, sky, light, geo, fine, tsun, tsky, tcol, tnrm, treeBin, leaf, bark, weedBin, weedMap, things, grey] = await Promise.all([circuitFile || fetchBin(HERE + 'circuit.bin', tell('bin', .40)), tex('circuit_near', {aniso: 4}), tex('circuit_class', {aniso: 8}), tex('circuit_land', {aniso: 4}), tex('circuit_road', {aniso: 8}), tex('circuit_detail', {repeat: 1, aniso: 8}), loader.loadAsync(HERE + 'circuit_what.png').then(t => { t.flipY = false; t.generateMipmaps = false; t.minFilter = t.magFilter = T.NearestFilter; return t; }), tex('circuit_atlas', {srgb: 1, aniso: 8}), tex('gl_atlasn', {aniso: 8}), tex('gs_sky', {flat: 1, repeat: 1}), tex('gl_light'), tex('gl_geo', {aniso: 4}), tex('gl_fine', {aniso: 8}), tex('gl_treesun', {aniso: 2}), tex('gl_treesky', {aniso: 2}), stack('gs_col', true), stack('gs_nrm'), fetchBin(HERE + 'trees.bin'), loader.loadAsync(HERE + 'trees.webp').then(t => { t.flipY = false; t.anisotropy = 4; return t; }), tex('bark', {repeat: 1, aniso: 4}), fetchBin(HERE + 'weeds.bin'), loader.loadAsync(HERE + 'weeds.webp').then(t => { t.flipY = false; t.anisotropy = 4; return t; }), loadDress(fetchBin, stack), tex('gs_grey', {flat: 1, repeat: 1})]);
  const dv = new DataView(buf), jl = dv.getUint32(4, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 12, jl))), base = 12 + jl, arr = (A, [o, n]) => new A(buf, base + o, n);
  const [NX, NZ, NW] = H.near, [LX, LZ, LW] = H.land, u = {lite: 0, blades: 1, nearT: new T.Vector3(), weedT: new T.Vector3(), tCars: null, mCars: new T.Matrix4(), carsOn: new T.Vector3(), tStill: null, mStill: new T.Matrix4(), stillOn: new T.Vector3(), go: new T.Vector2(), qlo: new T.Vector3(...H.q.lo), qext: new T.Vector3(...H.q.ext), near: new Float32Array([NX, NZ, 1 / NW, 0]), land: new Float32Array([LX, LZ, 1 / LW, 0]), lg: H.lg, lap: H.length, rev: 0, cut: .5, tNear: near, tClass: cls, tLand: land, tRoad: road, tDetail: detail, tAtlas: atlas, tWhat: what, tSky: sky, tH: null, tAtlasN: atlasN, tLight: light, tGeo: geo, tFine: fine, tTsun: tsun, tTsky: tsky, tCol: tcol, tNrm: tnrm, ...marks()}, G = H.fine;
  { const d = new Uint8Array(G.cells * G.cells * 4); for (const [x, y, c, r] of G.tiles) d.set([c, r, 255, 255], (y * G.cells + x) * 4); u.tIdx = new T.DataTexture(d, G.cells, G.cells); u.tIdx.needsUpdate = true; }
  { const t = new T.DataTexture(new Float32Array(4), 1, 1, T.RGBAFormat, T.FloatType); t.needsUpdate = true; u.tH = t; }
  const S = shaders(G);
  u.near = {x: NX, y: NZ, z: 1 / NW, w: 0, isVector4: true}; u.land = {x: LX, y: LZ, z: 1 / LW, w: 0, isVector4: true};
  const uni = {...Object.fromEntries(Object.entries(u).map(([k, value]) => [k, {value}])), ...WX}, mats = {};
  for (const k in S) { const [v, f] = S[k]; mats[k] = new T.ShaderMaterial({uniforms: uni, vertexShader: VERT + v, fragmentShader: AIR + f + OUT, side: T.FrontSide}); mats[k].name = 'circuit ' + k; }
  // Leaves: four-sample smoothing where the target has it, a plain cut where it has not. The picture's own alpha is left alone.
  Object.assign(mats.trees, {side: T.DoubleSide, alphaToCoverage: true, blending: 5, blendEquation: 100, blendSrc: 201, blendDst: 200, blendSrcAlpha: 200, blendDstAlpha: 201});
  Object.assign(mats.fence, {side: T.DoubleSide, transparent: true, depthWrite: false});
  let nearR, weedR; const NONE = new T.Vector3(0, 0, 0), crowd = [], rough = [];
  const smooth = (r, sc, cam) => { nearR ||= uni.nearT.value; weedR ||= uni.weedT.value; const own = cam.layers.mask >> MAIN & 1; uni.nearT.value = own ? nearR : NONE; uni.weedT.value = own ? weedR : NONE; const t = r.getRenderTarget(); uni.cut.value = (t ? t.samples > 0 : r.getContextAttributes()?.antialias) ? .06 : .5; };
  const group = new T.Group(), sphere = a => new T.Sphere(new T.Vector3(a[0], a[1], a[2]), a[3]); group.name = 'Knockhill';
  const add = (g, m, o) => { const e = new T.Mesh(g, mats[m]); e.name = m + o.chunk; g.boundingSphere = sphere(o.sphere); e.matrixAutoUpdate = false; e.renderOrder = {props: 0, road: 1, ground: 2, trees: 3, land: 4, fence: 5}[m]; group.add(e); return e; };
  // What stands about is cut into tiles that are only drawn when they are in the picture. Small detail (tyre stacks, vans, rails) also gets a plain version, made by letting corners close to each other run together: used far away, in the mirrors and in reflections
  const tiles = [], CUT = 120, tile = (m, g, lo, ext) => {
    const P = arr(Uint16Array, m.pos), U = arr(Uint16Array, m.uv || m.map), I = g.index.array, n = P.length / 3, X = i => lo[0] + P[i * 3] / 65535 * ext[0], Y_ = i => lo[1] + P[i * 3 + 1] / 65535 * ext[1], Z = i => lo[2] + P[i * 3 + 2] / 65535 * ext[2], rep = new Int32Array(n), seen = new Map(), key = (i, c) => { const k = Math.floor((X(i) + 600) / c) * 2e10 + Math.floor((Z(i) + 600) / c) * 4e6 + Math.floor((Y_(i) + 100) / c) * 1e3 + (U[i * 2] >> 13) * 8 + (U[i * 2 + 1] >> 13); return k; };
    for (let i = 0; i < n; i++) { const k = key(i, .34), r = seen.get(k); if (r === undefined) { seen.set(k, i); rep[i] = i; } else rep[i] = r; }
    const L = new Map(), D = (a, b) => (X(a) - X(b)) ** 2 + (Y_(a) - Y_(b)) ** 2 + (Z(a) - Z(b)) ** 2; for (let j = 0; j < I.length; j += 3) { const a = I[j], b = I[j + 1], c = I[j + 2], k = Math.floor((X(a) + 6000) / CUT) * 1000 + Math.floor((Z(a) + 6000) / CUT); let t = L.get(k); if (!t) L.set(k, t = {near: [], far: [], had: new Set(), lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9]}); t.near.push(a, b, c); for (const i of [a, b, c]) [X(i), Y_(i), Z(i)].forEach((v, q) => { if (v < t.lo[q]) t.lo[q] = v; if (v > t.hi[q]) t.hi[q] = v; });
      if (Math.max(D(a, b), D(b, c), D(a, c)) > .25) { t.far.push(a, b, c); continue; } const x = rep[a], y = rep[b], z = rep[c]; if (x === y || y === z || x === z) continue; const s = [x, y, z].sort((p, q) => p - q), h = s[0] + '_' + s[1] + '_' + s[2]; if (t.had.has(h)) continue; t.had.add(h); t.far.push(x, y, z); }
    const A = n > 65535 ? Uint32Array : Uint16Array; for (const t of L.values()) { const c = t.lo.map((v, q) => (v + t.hi[q]) / 2), s = [...c, Math.hypot(...t.hi.map((v, q) => v - c[q])) + .5], make = ix => { const q = new T.BufferGeometry(); for (const k in g.attributes) q.setAttribute(k, g.attributes[k]); q.setIndex(new T.BufferAttribute(new A(ix), 1)); return add(q, m.mat, {chunk: m.chunk, sphere: s}); }, near = make(t.near), far = make(t.far); near.layers.set(MAIN); far.layers.set(PLAIN); const t_ = {near, far, c, r: s[3], on: true, t: 1, mat: near.material}; for (const o of [near, far]) o.onBeforeRender = (r, q, cam) => { if (o.material !== t_.mat) { grain.uniforms.fade.value = !(cam.layers.mask >> MAIN & 1) ? 1 : (o === near) === t_.on ? Math.max(.002, t_.t) : -Math.max(.002, t_.t); grain.uniformsNeedUpdate = true; } }; tiles.push(t_); }
  };
  // the change from one to the other is a fade of half a second, both drawn, each in the grains the other leaves out; at once after a jump of the camera
  const grain = new T.ShaderMaterial({uniforms: {...uni, fade: {value: 1}}, vertexShader: mats.props.vertexShader, fragmentShader: mats.props.fragmentShader, side: mats.props.side}); grain.fragmentShader = grain.fragmentShader.replace('void main(){float cs=', 'uniform float fade;void main(){float h_=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));if(fade>0.?h_>=fade:h_<-fade)discard;float cs='); grain.name = 'circuit props fading';
  let bx = 1e9, bz = 0; const plain = (x, y, z, dt = .016) => { if (bx === 1e9 && tiles[0]) { const t = tiles[0]; t.t = .5; t.near.frustumCulled = false; } else if (tiles[0]) tiles[0].near.frustumCulled = true; const jump = Math.hypot(x - bx, z - bz) > 6; bx = x; bz = z; for (const t of tiles) { const d = Math.hypot(x - t.c[0], y - t.c[1], z - t.c[2]) - t.r, on = d < (t.on ? 125 : 105); if (t.t >= 1 && on !== t.on) { t.on = on; t.t = jump ? .999 : 0; } if (t.t >= 1) continue; t.t = bx === x && t.t === .5 && t === tiles[0] && !t.near.frustumCulled ? .6 : Math.min(1, t.t + (jump ? 1 : dt / .5)); const mix = t.t < 1; t.near.visible = mix || t.on; if (mix || !t.on) t.far.layers.enable(MAIN); else t.far.layers.disable(MAIN); t.near.material = t.far.material = mix ? grain : t.mat; } };
  for (const m of H.meshes) {
    const g = new T.BufferGeometry(); g.setAttribute('position', m.raw ? new T.BufferAttribute(arr(Float32Array, m.pos), 3) : new T.BufferAttribute(arr(Uint16Array, m.pos), 3, true));
    if (m.nrm) g.setAttribute('nrm', new T.BufferAttribute(arr(Int8Array, m.nrm), 4, true));
    for (const k of ['light', 'tint']) if (m[k]) g.setAttribute(k, new T.BufferAttribute(arr(Uint8Array, m[k]), 4, true));
    for (const k of ['uv', 'map']) if (m[k]) g.setAttribute(k, new T.BufferAttribute(arr(Uint16Array, m[k]), 2, true));
    for (const k of ['track', 'fence']) if (m[k]) g.setAttribute(k, new T.BufferAttribute(arr(Float32Array, m[k]), m[k + 'N']));
    g.setIndex(new T.BufferAttribute(arr(m.i32 ? Uint32Array : Uint16Array, m.idx), 1)); if (m.mat === 'props' && !m.raw) tile(m, g, H.q.lo, H.q.ext); else add(g, m.mat, m);
  }
  for (const t of H.trees) {
    const g = new T.InstancedBufferGeometry(), d = arr(Float32Array, t.data), A = new Float32Array(t.n * 4), B = new Float32Array(t.n * 4); for (let i = 0; i < t.n; i++) { A.set(d.subarray(i * 8, i * 8 + 4), i * 4); B.set(d.subarray(i * 8 + 4, i * 8 + 8), i * 4); }
    { const l = arr(Uint8Array, t.lit); for (let i = 0; i < t.n; i++) if (B[i * 4 + 1] > 5.5 && B[i * 4 + 1] < 6.5) rough.push([A[i * 4], A[i * 4 + 1], A[i * 4 + 2], A[i * 4 + 3]]); else if (B[i * 4 + 1] < 5.5) crowd.push({a: [...A.subarray(i * 4, i * 4 + 4)], b: [...B.subarray(i * 4, i * 4 + 4)], l: [l[i * 4] / 255, l[i * 4 + 1] / 255, l[i * 4 + 2] / 255, l[i * 4 + 3] / 255]}); }
    g.setAttribute('position', new T.Float32BufferAttribute([-.5, 0, 0, .5, 0, 0, .5, 1, 0, -.5, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('a', new T.InstancedBufferAttribute(A, 4)); g.setAttribute('b', new T.InstancedBufferAttribute(B, 4)); g.setAttribute('lit', new T.InstancedBufferAttribute(arr(Uint8Array, t.lit), 4, true)); g.instanceCount = t.n; add(g, 'trees', t).onBeforeRender = smooth;
  }
  skyTex = sky; greyTex = grey; const sm = skyMat(false), dome = new T.Mesh(new T.SphereGeometry(1, 32, 24), sm); sm.uniforms.tSky.value = sky; sm.uniforms.tGrey.value = grey; sm.uniforms.ready.value = 1; dome.frustumCulled = false; dome.renderOrder = -10; dome.name = 'sky';
  const trees = buildNearTrees(treeBin, leaf, bark, uni, crowd, group, smooth);
  const weeds = buildWeeds(weedBin, weedMap, uni, group, G, MAIN, smooth, rough);
  const grass = buildGrass(renderer, group, uni, G), dress = buildDress(things, uni, group, G, MAIN); dress.walls = things.set.walls;
  // The lap: columns x, height, z, camber, racing line (m left of the middle), speed, curvature, half width
  const tk = H.track, D = arr(Float32Array, tk.data), n = tk.n, L = H.length, wrap = i => ((i % n) + n) % n, at = (i, c) => D[wrap(i) * 8 + c];
  const lin = (s, c) => { const x = s / L * n, i = Math.floor(x), f = x - i; return at(i, c) * (1 - f) + at(i + 1, c) * f; };
  // Height of the road under the left and right tyre, and the boost: seconds left (above 0) or until it is ready again (below 0)
  const Y = tk.tyres && arr(Float32Array, tk.tyres), under = (s, c) => { const x = s / L * n, i = Math.floor(x), f = x - i; return Y[wrap(i) * 3 + c] * (1 - f) + Y[wrap(i + 1) * 3 + c] * f; };
  const P = (i, lateral) => { const tx = at(i + 1, 0) - at(i - 1, 0), tz = at(i + 1, 2) - at(i - 1, 2), l = Math.hypot(tx, tz), o = at(i, 4) + lateral; return [at(i, 0) + tz / l * o, at(i, 1) + at(i, 3) * o, at(i, 2) - tx / l * o]; };
  const pose = (s, lateral = 0) => {
    const x = s / L * n, i = Math.floor(x), f = x - i, [a, b, c, d] = [P(i - 1, lateral), P(i, lateral), P(i + 1, lateral), P(i + 2, lateral)], p = [], q = [];
    for (let k = 0; k < 3; k++) { const A = -a[k] + 3 * b[k] - 3 * c[k] + d[k], B = 2 * a[k] - 5 * b[k] + 4 * c[k] - d[k], C = c[k] - a[k]; p.push(b[k] + .5 * f * (C + f * (B + f * A))); q.push(.5 * (C + f * (2 * B + 3 * f * A))); }
    const z = new T.Vector3(...q).normalize(), h = Math.hypot(z.x, z.z), cam = lin(s, 3), left = new T.Vector3(z.z / h, cam, -z.x / h); left.addScaledVector(z, -left.dot(z)).normalize(); const up = new T.Vector3().crossVectors(z, left);
    return {position: new T.Vector3(...p), quaternion: new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(left, up, z))};
  };
  // metres driven on the racing line for each metre of the middle line: shorter inside a corner, longer outside
  const pace = new Float32Array(n); for (let i = 0; i < n; i++) { const a = P(i - 1, 0), b = P(i + 1, 0); pace[i] = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / (2 * L / n); }
  // how much higher or lower than the plane the car stands on the road is, x m to the left and z m ahead of its middle: a wheel climbs a kerb before the body does
  let last = null, lastS = NaN; const spot = new T.Vector3();
  const lift = (s, x, z) => { if (!Y) return 0; if (s !== lastS) { last = pose(s); lastS = s; } spot.set(x, 0, z).applyQuaternion(last.quaternion).add(last.position); return T.MathUtils.clamp(under(s + z / pace[wrap(Math.round(s / L * n))], x > 0 ? 0 : 1) - spot.y, -.06, .08); };
  // share of the four tyres that are on a kerb
  const onKerb = s => { let k = 0; for (const z of [1.38, -1.62]) for (const x of [.82, -.82]) if (Math.abs(lin(s + z, 4) + x) > lin(s + z, 7) + .1) k++; return k / 4; };
  return {plain, tiles, parked: [...H.parked || [], ...(H.fixed || []).map(([k, c, x, y, z, yaw, w, h, ...l]) => [k, c, x, y, z, yaw, 0, 0, ...l, w, h])], imax: G.imax, G, group, sky: dome, dress, grass, trees, weeds, lift, onKerb, boostAt: s => Y ? Y[wrap(Math.floor(s / L * n)) * 3 + 2] : 0, uni, shaded: mats, smear(x, z) { uni.go.value.set(x, z).multiplyScalar(1 / 250); }, set lite(v) { uni.lite.value = v ? 1 : 0; },
    // while driving the shutter is open for 1/250 s: road and grass are smeared by as much as they move in that time
    motion(s, v) { const h = pose(s).position.clone(), k = pose(s + 1).position.sub(h); uni.go.value.set(k.x, k.z).multiplyScalar(v / 250 / (Math.hypot(k.x, k.z) || 1)); }, length: L, startS: 0, corners: H.names.map(([name, s]) => ({name, s})), pose, speedAt: s => lin(s, 5), paceAt: s => pace[wrap(Math.round(s / L * n))], curvatureAt: s => lin(s, 6), widthAt: s => 2 * lin(s, 7), triangles: H.tri,
    credit: 'Circuit: © OpenStreetMap contributors (ODbL) and Overture Maps; circuit map by Will Pittenger (CC BY-SA 3.0); heights and track shape: LiDAR for Scotland, Phase 4: Crown copyright Scottish Government and Fugro (2020), Phase 5: Crown copyright Scottish Government, SEPA and Fugro (2021), Open Government Licence v3.0; far land EU-DEM via Mapzen Terrain Tiles; contains modified Copernicus Sentinel data 2023–2026; surface, tree and sky scans: Poly Haven and ambientCG (CC0)'};
}
