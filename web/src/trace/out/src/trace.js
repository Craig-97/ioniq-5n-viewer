// The path-traced picture: takes over when asked, follows real light paths through the model the page is showing, and hands the page back untouched.
// Loaded only when somebody presses the button. Everything it needs to know about the page comes in through `page` (see REPORT.md).
import * as T from './vendor/three.min.js';
import {grow} from './trace-bvh.js';
import * as S from './glsl.js';
const TW = 512, TH = 256, ROUNDS = 9, SHEET = 2048;      // light table; rounds per sample; size of the picture sheets
const TRUE = {roof_cloth: 1 / 1.8, visor_cloth: 1 / 1.8, hard_roof: 1 / 1.8};   // colours that cabin.js brightens to make up for missing light: here the light is not missing
const MATT = {suit: 1, glove: 1, kit: 1};                                                 // cloth that stays as dull as it is written; the rest gets the sheen the page gives it in the studio
const now = () => performance.now(), nap = (ms = 0) => new Promise(r => setTimeout(r, ms)), paint = () => new Promise(r => { let k = 0; const go = () => { if (!k++) r(); }; requestAnimationFrame(go); setTimeout(go, 120); });

export function buildTrace(page, opt = {}) {
  const {renderer} = page, gl = renderer.getContext(), O = {ms: 12, samples: 320, seconds: 60, pixels: 2.1e6, tile: 1 << 19, bounces: 5, clamp: 3, force: false, worker: true, filter: true, ...opt};
  const linear = gl.getExtension('EXT_color_buffer_float'), blend32 = gl.getExtension('EXT_float_blend'), par = gl.getExtension('KHR_parallel_shader_compile'), clock = gl.getExtension('EXT_disjoint_timer_query_webgl2');
  let P = null, tree = null, sheet = null, mats = null, treeKey = '', run = null, vao = null;

  // ---------- can this card do it?
  function trouble() {
    if (!(gl instanceof WebGL2RenderingContext) || !linear) return 'This graphics card or browser cannot store the light precisely enough for a path-traced picture.';
    if (gl.getParameter(gl.MAX_TEXTURE_SIZE) < 4096 || gl.getParameter(gl.MAX_DRAW_BUFFERS) < 4 || gl.getParameter(gl.MAX_ARRAY_TEXTURE_LAYERS) < 32) return 'This graphics card is too small for a path-traced picture.';
    if (O.force) return ''; const i = gl.getExtension('WEBGL_debug_renderer_info'), n = String(gl.getParameter(i ? i.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
    if (/swiftshader|llvmpipe|basic render|software/i.test(n)) return 'The browser is drawing without a graphics card here, so a path-traced picture would take far too long. Turning on hardware acceleration in the browser settings helps.';
    if (matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) < 700) return 'A path-traced picture needs a computer with a graphics card. Phones run out of memory.';
    return '';
  }

  // ---------- small layer over WebGL. three.js keeps notes on the state it left behind, so every visit ends with free().
  const bind = () => { vao ||= gl.createVertexArray(); gl.bindVertexArray(vao); for (const k of [gl.BLEND, gl.DEPTH_TEST, gl.CULL_FACE, gl.SCISSOR_TEST, gl.STENCIL_TEST, gl.SAMPLE_ALPHA_TO_COVERAGE]) gl.disable(k); gl.colorMask(true, true, true, true); gl.depthMask(false); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.bindBuffer(gl.PIXEL_UNPACK_BUFFER, null); };
  const free = () => { gl.bindVertexArray(null); gl.depthMask(true); renderer.resetState(); };
  const FMT = {u4: [gl.RGBA32UI, gl.RGBA_INTEGER, gl.UNSIGNED_INT], f4: [gl.RGBA32F, gl.RGBA, gl.FLOAT], h4: [gl.RGBA16F, gl.RGBA, gl.HALF_FLOAT], b4: [gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE]};
  function tex(w, h, f, {data = null, smooth = false, layers = 0} = {}) {
    const t = gl.createTexture(), k = layers ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, [i, a, b] = FMT[f]; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(k, t); if (layers) gl.texStorage3D(k, 1, i, w, h, layers); else gl.texStorage2D(k, 1, i, w, h); if (data) gl.texSubImage2D(k, 0, 0, 0, w, h, a, b, data);
    for (const p of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(k, p, smooth ? gl.LINEAR : gl.NEAREST); for (const p of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(k, p, gl.CLAMP_TO_EDGE); return Object.assign(t, {w, h, k});
  }
  function fbo(...ts) { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); ts.forEach((t, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0)); gl.drawBuffers(ts.map((_, i) => gl.COLOR_ATTACHMENT0 + i)); const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; if (!ok) throw Error('This graphics card cannot draw into the pictures a path-traced view needs.'); return Object.assign(f, {ts}); }
  const drop = (...x) => x.flat(3).forEach(t => { if (!t) return; if (t.ts) { gl.deleteFramebuffer(t); } else gl.deleteTexture(t); });
  function draw(p, f, u, w, h, x = 0, y = 0) {     // one program over one rectangle. u: numbers, arrays, or [texture] for pictures
    gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.viewport(x, y, w, h); gl.useProgram(p.p); let n = 0;
    for (const k in p.u) { const [l, t] = p.u[k], v = u[k]; if (v === undefined) throw Error('no value for ' + k);
      if (t === gl.FLOAT) gl.uniform1f(l, v); else if (t === gl.FLOAT_VEC2) gl.uniform2fv(l, v); else if (t === gl.FLOAT_VEC3) gl.uniform3fv(l, v); else if (t === gl.FLOAT_VEC4) gl.uniform4fv(l, v); else if (t === gl.FLOAT_MAT4) gl.uniformMatrix4fv(l, false, v);
      else { gl.activeTexture(gl.TEXTURE0 + n); gl.bindTexture(t === gl.SAMPLER_CUBE ? gl.TEXTURE_CUBE_MAP : t === gl.SAMPLER_2D_ARRAY || t === gl.UNSIGNED_INT_SAMPLER_2D_ARRAY ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, v); gl.bindSampler(n, null); gl.uniform1i(l, n++); } }
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  // Compiling runs beside the page where the browser allows it; the page is asked now and then whether it is done.
  async function compile(tell) {
    if (P) return; const names = ['START', 'TRACE', 'SHADE', 'KEEP', 'KEEP2', 'PREP', 'FILTER', 'MERGE', 'SHOW', 'COPY', 'FACE', 'BEND', 'LOOK', 'SUM', 'LUMA'], L = [], mk = (t, s) => { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); return h; };
    for (const n of names) { const p = gl.createProgram(), v = mk(gl.VERTEX_SHADER, S.VERT), f = mk(gl.FRAGMENT_SHADER, O.edit ? O.edit(n, S[n]) : S[n]); gl.attachShader(p, v); gl.attachShader(p, f); gl.linkProgram(p); L.push({n, p, v, f}); if (!par) { gl.getProgramParameter(p, gl.LINK_STATUS); tell(L.length / names.length); await paint(); } }
    if (par) for (;;) { const k = L.filter(q => gl.getProgramParameter(q.p, par.COMPLETION_STATUS_KHR)).length; tell(k / L.length); if (k === L.length) break; await nap(30); if (!run) throw Error('stopped'); }
    const out = {}; for (const {n, p, v, f} of L) { if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error('shader ' + n + ': ' + (gl.getShaderInfoLog(f) || gl.getProgramInfoLog(p) || 'lost')); gl.deleteShader(v); gl.deleteShader(f); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const a = gl.getActiveUniform(p, i); u[a.name] = [gl.getUniformLocation(p, a.name), a.type]; } out[n] = {p, u}; }
    P = out;
  }

  // ---------- the model as the page shows it now
  // What the page's own shader code adds to a material is read from that code: how much brighter it is in the car, and whether the corners carry a share of colour.
  const asked = new WeakMap();
  function extras(m) {
    if (asked.has(m)) return asked.get(m); const s = {uniforms: {}, vertexShader: '#include <fog_vertex>', fragmentShader: 'void main() {\n' + ['color', 'roughnessmap', 'normal_fragment_maps', 'lights_physical', 'lights_fragment_maps', 'aomap', 'opaque'].map(k => `#include <${k.includes('_f') ? k : k + '_fragment'}>`).join('\n'), defines: {}}; try { m.onBeforeCompile?.(s, renderer); } catch { /* not that kind of material */ }
    const r = /car_ > \.5 \) \{ diffuseColor\.rgb \*= ([\d.]+); totalEmissiveRadiance \*= ([\d.]+)/.exec(s.fragmentShader), e = {tone: r ? +r[1] : 1, glow: r ? +r[2] : 1, share: /diffuseColor\.rgb \*= vColor\.g/.test(s.fragmentShader), sleek: /roughnessFactor > \.4 \? \.4 \+ \(roughnessFactor - \.4\) \* \.65/.test(s.fragmentShader), lift: /own_ \* K_\.x/.test(s.fragmentShader), blue: /roughnessFactor = max\( [\d.]+, texture2D\( normalMap, vNormalMapUv \)\.b \)/.test(s.fragmentShader), cloth: /material\.specularF90 \*= 1\. - \.85 \* c_/.test(s.fragmentShader), quilt: /\/ \.0092/.test(s.fragmentShader), back: /! gl_FrontFacing \) outgoingLight/.test(s.fragmentShader), pearl: /vec3\( \.74, \.84, \.90 \)/.test(s.fragmentShader), tyre: s.uniforms.tread_?.value && s.uniforms.side_?.value ? s.uniforms : null}; if (!s.uniforms.tread_ || e.tyre) asked.set(m, e); return e;
  }
  function names() { const o = new Map(), M = page.mat || {}; for (const k in M) { const m = M[k]; if (m && m.isMaterial) for (const q of [m, m.userData?.twin, m.userData?.out]) if (q) o.set(q, k); } return o; }
  function read(car, out) {      // materials, pictures and meshes, from whatever is visible in the scene
    const list = [], rows = [], pics = [], at = new Map(), pat = new Map(), who = names(); let ground = null;
    const rect = t => { if (!t || !t.image || !(t.image.width || t.image.videoWidth)) return -1; const src = t.source?.uuid || t.uuid; if (!pat.has(src)) { pat.set(src, pics.length); pics.push({t, w: t.image.width, h: t.image.height, srgb: t.colorSpace === T.SRGBColorSpace}); } return pat.get(src); };
    const row = m => {
      if (at.has(m)) return at.get(m); const u = m.userData?.trace || {}, x = extras(m), n = who.get(m) || m.name || '', c = m.color, q = {type: 0, col: c ? [c.r, c.g, c.b] : [.5, .5, .5], met: m.metalness ?? 0, ro: m.roughness ?? 1, em: [0, 0, 0], ns: 0, spec: m.specularIntensity ?? 1, al: m.opacity ?? 1, map: -1, nor: -1, rou: -1, emi: -1, cc: m.clearcoat || 0, cr: m.clearcoatRoughness || 0, sh: m.sheen || 0, sr: m.sheenRoughness ?? 1, sc: m.sheenColor ? [m.sheenColor.r, m.sheenColor.g, m.sheenColor.b] : [0, 0, 0], share: x.share, sleek: x.sleek && !MATT[n], bits: (x.blue ? 8 : 0) + (x.cloth ? 16 : 0) + (x.quilt ? 32 : 0) + (x.back ? 64 : 0) + (x.pearl ? 256 : 0) + (x.lift ? 512 : 0), uv: null, one: m.side === T.FrontSide};
      if (m.isShaderMaterial) { if (m.uniforms?.rear || u.mirror) Object.assign(q, {col: [.80, .84, .86], met: 1, ro: 0}); else q.type = -1; }
      else if (m.isShadowMaterial || n === 'x_shade') q.type = 4;
      else if (m.isMeshBasicMaterial) { if (m.transparent) q.type = -1; else { q.type = 3; q.em = q.col; if (m.map) { q.map = rect(m.map); q.emi = q.map; q.uv = m.map; } } }
      else if (m.transparent && !m.map && !m.alphaMap && m.opacity < .9) { q.type = 2; const t = u.glass ?? (/^(x_)?glass(_\w)?$/.test(n) ? page.tint ?? .74 : Math.max(.05, 1 - m.opacity)); q.col = [t, t, t].map(v => Math.min(1, v / (1 - .0769))); q.em = m.premultipliedAlpha ? [1 - m.opacity, 0, 0] : [1, 0, 0]; }      // what comes through for light: the same for every window, as in the stored light of the live view; and what the eye sees through it
      else {
        const k = (car ? x.tone : 1) * (TRUE[n] ?? 1); q.col = q.col.map(v => v * k); q.uv = m.map || m.normalMap || m.roughnessMap || m.emissiveMap; q.map = rect(m.map); q.nor = rect(m.normalMap); q.rou = rect(m.roughnessMap); q.ns = q.nor < 0 ? 0 : m.normalScale.x;
        if (m.emissive && m.emissiveIntensity) { const e = m.emissiveIntensity * (car ? x.glow : 1); q.em = [m.emissive.r * e, m.emissive.g * e, m.emissive.b * e]; if (m.emissiveMap) q.emi = rect(m.emissiveMap); if (!Math.max(...q.em)) q.emi = -1; }
        if (x.tyre) { q.tyre = x.tyre.turn_.value; q.bits += 128; q.map = rect(x.tyre.tread_.value); q.rou = rect(x.tyre.side_.value); q.uv = {matrix: new T.Matrix3()}; q.share = true; } else if (x.blue && q.rou < 0) q.rou = q.nor;
        if (m.transparent) q.type = 1;
      }
      const r = q.type < 0 ? -1 : rows.push(q) - 1; at.set(m, r); return r;
    };
    const attr = (g, k) => { const a = g.attributes[k]; if (!a) return null; const i = a.isInterleavedBufferAttribute, arr = i ? a.data.array : a.array, max = {Int8Array: 127, Uint8Array: 255, Uint8ClampedArray: 255, Int16Array: 32767, Uint16Array: 65535}[arr.constructor.name] || 1; return {a: arr, n: a.itemSize, s: i ? a.data.stride : a.itemSize, o: i ? a.offset : 0, k: a.normalized ? 1 / max : 1}; };
    const round = (g, turn) => {      // a tyre's picture places: outer and inner side, tread, and grooves without any
      const a = g.attributes.uv, o = new Float32Array(a.count * 2); for (let i = 0; i < a.count; i++) { let v = a.getY(i), s = 1; if (v > 5) { v -= 10; s = -1; } o[i * 2] = a.getX(i) + s * turn; o[i * 2 + 1] = v < -.5 ? .005 : .05 + .9 * v; } return {a: o, n: 2, s: 2, o: 0, k: 1}; };
    const bent = o => {    // bones and shape keys, as they stand
      const g = o.geometry, n = g.attributes.position.count, p = new Float32Array(n * 3), q = new Float32Array(n * 3), v = new T.Vector3(), w = new T.Vector3(), N = g.attributes.normal, e = 1e-3; o.skeleton?.update();
      for (let i = 0; i < n; i++) { o.getVertexPosition(i, v); p[i * 3] = v.x; p[i * 3 + 1] = v.y; p[i * 3 + 2] = v.z; if (N) { if (o.isSkinnedMesh) { w.fromBufferAttribute(g.attributes.position, i); w.x += N.getX(i) * e; w.y += N.getY(i) * e; w.z += N.getZ(i) * e; const u = w.clone(); o.applyBoneTransform(i, u); w.fromBufferAttribute(g.attributes.position, i); o.applyBoneTransform(i, w); u.sub(w).normalize(); q[i * 3] = u.x; q[i * 3 + 1] = u.y; q[i * 3 + 2] = u.z; } else { q[i * 3] = N.getX(i); q[i * 3 + 1] = N.getY(i); q[i * 3 + 2] = N.getZ(i); } } }
      return {pos: {a: p, n: 3, s: 3, o: 0, k: 1}, nor: N ? {a: q, n: 3, s: 3, o: 0, k: 1} : null};
    };
    const above = (g, m, a, n) => {     // prints float a little over what they are printed on, so that it does not show through: large stickers up to 1.5 mm, small letters .12
      const p = g.attributes.position, x = g.index, v = [0, 1, 2].map(() => new T.Vector3()); let s = 0, c = 0; for (let i = a, d = Math.max(3, Math.ceil(n / 300) * 3); i < a + n; i += d) { v.forEach((w, k) => w.fromBufferAttribute(p, x ? x.getX(i + k) : i + k).applyMatrix4(m)); s += Math.max(v[0].distanceTo(v[1]), v[1].distanceTo(v[2]), v[2].distanceTo(v[0])); c++; } return Math.min(1.5e-3, Math.max(1.2e-4, .0125 * s / c)); };
    const add = (o, matrix, key) => {
      const g = o.geometry, ma = Array.isArray(o.material) ? o.material : [o.material], groups = ma.length > 1 && g.groups.length ? g.groups : [{start: 0, count: Infinity, materialIndex: 0}], total = g.index ? g.index.count : g.attributes.position.count, soft = (o.isSkinnedMesh || g.morphAttributes.position?.length) ? bent(o) : null;
      for (const p of groups) { const m = ma[p.materialIndex]; if (!m || m.visible === false || m.colorWrite === false) continue; const r = row(m); if (r < 0) continue; const eye = o.name === 'camera' && !!g.attributes.color; if (eye) rows[r].share = true;     // the action camera is one plain colour; its lens is told apart by how deep it lies in stored shade
        const q = rows[r], a = Math.max(0, p.start, g.drawRange.start), b = Math.min(total, p.start + p.count, g.drawRange.start + g.drawRange.count), n = Math.floor((b - a) / 3) * 3; if (n <= 0) continue; if (q.uv) q.uv.updateMatrix?.();
        list.push({pos: soft?.pos || attr(g, 'position'), nor: soft ? soft.nor : attr(g, 'normal'), uv: q.tyre !== undefined ? round(g, q.tyre) : q.uv ? attr(g, 'uv') : null, tint: eye ? {...attr(g, 'color'), step: .42, low: .25} : (q.share || q.bits & 32) && g.attributes.color ? (c => ({...c, o: c.o + 1}))(attr(g, 'color')) : null, index: g.index ? g.index.array.subarray(a, a + n) : a ? Uint32Array.from({length: n}, (_, i) => a + i) : null, count: n, verts: g.attributes.position.count, matrix: [...matrix.elements], uvm: q.uv ? [...q.uv.matrix.elements] : null, mat: r, lift: q.type === 1 ? above(g, matrix, a, n) : 0, flags: (q.type === 1 || q.type === 4 && !out ? 1 : 0) | (q.type === 2 ? 2 : 0) | (q.one ? 4 : 0) | (q.type === 4 && !out ? 8 : 0), key: [g.uuid, out && q.type === 4, q.tyre, a, n, g.attributes.position.version, r, key, soft ? page.stamp?.() ?? now() : ''].join()}); }
    };
    const M = new T.Matrix4(), I = new T.Matrix4(); page.scene.updateMatrixWorld(true);
    const walk = o => { if (!o.visible) return; if (o.isMesh && o.geometry?.attributes.position) { const m = o.material; if (m.isMeshBasicMaterial && m.transparent && o.parent === page.scene) ground = {y: o.position.y}; else if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, I); M.multiplyMatrices(o.matrixWorld, I); add(o, M, M.elements.map(v => v.toFixed(6)).join(' ')); } else add(o, o.matrixWorld, o.matrixWorld.elements.map(v => v.toFixed(6)).join(' ')); } for (const c of o.children) walk(c); };
    walk(page.scene); return {list, rows, pics, ground};
  }

  // ---------- pictures: all of them on a few large sheets
  function layout(pics) {
    const max = SHEET - 4, order = pics.map((p, i) => i).sort((a, b) => pics[b].h - pics[a].h); let l = 0, x = 0, y = 0, tall = 0;
    for (const i of order) { const p = pics[i], k = Math.min(1, max / p.w, max / p.h), w = Math.max(1, Math.round(p.w * k)), h = Math.max(1, Math.round(p.h * k)); if (x + w + 4 > SHEET) { x = 0; y += tall; tall = 0; } if (y + h + 4 > SHEET) { l++; x = y = tall = 0; } p.at = [x + 2, y + 2, w, h, l]; x += w + 4; tall = Math.max(tall, h + 4); }
    return l + 1;
  }
  async function sheets(pics) {
    const n = layout(pics), key = pics.map(p => p.t.uuid + p.t.version + p.t.source?.version).join(); if (sheet?.key === key) return; drop(sheet?.t); bind(); const t = tex(SHEET, SHEET, 'b4', {layers: n, smooth: true}), f = gl.createFramebuffer(); free(); let px = 0;
    for (const p of pics) { renderer.initTexture(p.t); const g = renderer.properties.get(p.t).__webglTexture; if (!g) continue; bind(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, t, 0, p.at[4]); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, g); const was = gl.getTexParameter(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S), wt = gl.getTexParameter(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT);
      draw(P.COPY, f, {t: g, to: [p.at[0], p.at[1], p.at[2], p.at[3]], srgb: p.srgb ? 1 : 0}, p.at[2] + 4, p.at[3] + 4, p.at[0] - 2, p.at[1] - 2); gl.bindTexture(gl.TEXTURE_2D, g); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, was); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wt); free(); if ((px += p.w * p.h) > 2e6) { px = 0; await paint(); if (!run) return; } }
    gl.deleteFramebuffer(f); sheet = {t, key, n};
  }
  function table(rows, pics) {
    const w = 9, d = new Float32Array(w * 4 * Math.max(1, rows.length)), R = i => i < 0 ? [0, 0, 0, 0] : [pics[i].at[0] + 4096 * pics[i].at[4], pics[i].at[1], pics[i].at[2], pics[i].at[3]];
    rows.forEach((q, i) => { const same = q.emi >= 0 && q.emi === q.map; d.set([...q.col, q.met, ...q.em, q.ro, q.ns, q.spec, q.al, q.type, ...R(q.map), ...R(q.nor), ...R(q.rou), ...(same ? [0, 0, 0, 1] : R(q.emi)), q.cc, q.cr, q.sh, Math.max(.07, q.sr * q.sr), ...q.sc.map(v => v * q.sh), (q.share ? 1 : 0) + (q.map >= 0 && !pics[q.map].srgb ? 2 : 0) + (q.sleek ? 4 : 0) + (q.bits || 0)], i * w * 4); });
    bind(); drop(mats); mats = tex(w, Math.max(1, rows.length), 'f4', {data: d}); free();
  }

  // ---------- the search tree: in a worker if the page may have one, otherwise a little at a time
  async function plant(list, tell) {
    const key = list.map(m => m.key).join('|'); if (tree?.key === key) return tree; let r = null; const t0 = now();
    if (O.worker) try {
      r = await new Promise((ok, no) => { const w = new Worker(new URL('./trace-bvh.js', import.meta.url), {type: 'module'}), quit = setTimeout(() => no(Error('silent')), 8000); run.worker = w; w.onerror = e => { e.preventDefault?.(); clearTimeout(quit); no(Error('worker')); }; w.onmessage = e => { clearTimeout(quit); const d = e.data; if (d.p !== undefined) tell(d.p); else { w.terminate(); d.error ? no(Error(d.error)) : ok(d); } }; w.postMessage(list.map(({key, ...m}) => m)); });
      r.how = 'worker';
    } catch (e) { run?.worker?.terminate(); if (!run) return; }
    if (!r) { const g = grow(list); let s = g.next(), t = now(); while (!s.done) { if (now() - t > 7) { tell(s.value); await paint(); if (!run) return; t = now(); } s = g.next(); } r = s.value; r.how = 'slices'; }
    if (!run) return; const t1 = now(); bind(); drop(tree?.t, tree?.n); tree = null; const n = tex(2048, r.nodeH, 'u4'), t = tex(2048, r.triH, 'u4', {layers: 4}); free(); const step = 256, L = 2048 * r.triH * 4;
    const put = (k, z, y, h, d) => { bind(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(k, k === gl.TEXTURE_2D ? n : t); if (k === gl.TEXTURE_2D) gl.texSubImage2D(k, 0, 0, y, 2048, h, gl.RGBA_INTEGER, gl.UNSIGNED_INT, d); else gl.texSubImage3D(k, 0, 0, y, z, 2048, h, 1, gl.RGBA_INTEGER, gl.UNSIGNED_INT, d); free(); };
    for (let y = 0; y < r.nodeH; y += step) { const h = Math.min(step, r.nodeH - y); put(gl.TEXTURE_2D, 0, y, h, r.nodes.subarray(y * 8192, (y + h) * 8192)); await paint(); if (!run) return drop(n, t); }
    for (let z = 0; z < 4; z++) for (let y = 0; y < r.triH; y += step) { const h = Math.min(step, r.triH - y); put(gl.TEXTURE_2D_ARRAY, z, y, h, r.tris.subarray(z * L + y * 8192, z * L + (y + h) * 8192)); await paint(); if (!run) return drop(n, t); }
    return tree = {key, n, t, lo: r.lo, sc: r.sc, count: r.count, depth: r.depth, how: r.how, ms: Math.round(t1 - t0), up: Math.round(now() - t1), mb: Math.round((r.nodes.byteLength + r.tris.byteLength) / 1e6)};
  }

  // ---------- what stands round it
  const one = {cam: new T.PerspectiveCamera(90, 1, .3, 6000)}, GRASS = 4, hole = new T.MeshBasicMaterial({color: 0, opacity: 0, transparent: true, blending: 0, side: T.DoubleSide});
  const DIR = [[1, 0, 0, 0, -1, 0], [-1, 0, 0, 0, -1, 0], [0, 1, 0, 0, 0, 1], [0, -1, 0, 0, 0, -1], [0, 0, 1, 0, -1, 0], [0, 0, -1, 0, -1, 0]];   // cube sides: looking along, up
  async function around(n, from, draws, sides = [0, 1, 2, 3, 4, 5], mips = false, layers = 1) {     // six smooth pictures as one cube, half floats
    const pad = new T.WebGLRenderTarget(n, n, {type: T.HalfFloatType, samples: 4, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false}); bind(); const c = gl.createTexture(), f = gl.createFramebuffer(), lv = mips ? Math.log2(n) + 1 : 1; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_CUBE_MAP, c); gl.texStorage2D(gl.TEXTURE_CUBE_MAP, lv, gl.RGBA16F, n, n);
    gl.texParameteri(gl.TEXTURE_CUBE_MAP, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); gl.texParameteri(gl.TEXTURE_CUBE_MAP, gl.TEXTURE_MAG_FILTER, gl.LINEAR); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_CUBE_MAP, k, gl.CLAMP_TO_EDGE); free();
    for (const s of sides) { const [x, y, z, u, v, w] = DIR[s], q = one.cam; q.layers.mask = layers; q.fov = 90; q.aspect = 1; q.near = .3; q.far = 6000; q.up.set(u, v, w); q.position.copy(from); q.lookAt(from.x + x, from.y + y, from.z + z); q.updateProjectionMatrix(); q.updateMatrixWorld(true); const was = renderer.getRenderTarget(), ac = renderer.autoClear; renderer.autoClear = false; renderer.setRenderTarget(pad); renderer.clear(); draws(q); renderer.setRenderTarget(was); renderer.autoClear = ac;
      const g = renderer.properties.get(pad.texture).__webglTexture; bind(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_CUBE_MAP_POSITIVE_X + s, c, 0); draw(P.FACE, f, {t: g, k: [n, n, 60, 1]}, n, n); free(); await paint(); if (!run) break; }
    bind(); gl.deleteFramebuffer(f); if (mips) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_CUBE_MAP, c); gl.generateMipmap(gl.TEXTURE_CUBE_MAP); } free(); pad.dispose(); return Object.assign(c, {n});
  }
  const studio = env => { const s = new T.Scene(); s.background = env; return s; };     // the page keeps its studio light folded into one flat picture; as a background it unfolds
  async function getBack(f, w, h) { const b = gl.createBuffer(), a = new Float32Array(w * h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, b); gl.bufferData(gl.PIXEL_PACK_BUFFER, a.byteLength, gl.STREAM_READ); gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, 0); const s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); free(); while (gl.clientWaitSync(s, 0, 0) === gl.TIMEOUT_EXPIRED) { await nap(4); if (gl.isContextLost()) throw Error('lost'); } gl.deleteSync(s); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, b); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, a); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); gl.deleteBuffer(b); return a; }
  // Bright directions are asked for more often, and those that reach what the camera sees most of all. Alias table: any direction in one look-up.
  function alias(a, guided) {
    const N = TW * TH, w = new Float64Array(N), out = new Float32Array(N * 4); let top = 0, sum = 0, catchE = 0; for (let i = 0; i < N; i++) top = Math.max(top, a[i * 4 + 1]);
    for (let i = 0; i < N; i++) { const c = a[i * 4 + 3], l = a[i * 4]; w[i] = (l + 1e-4) * c * (guided && top > 0 ? .02 + a[i * 4 + 1] / top : 1); sum += w[i]; catchE += l * c * Math.max(0, a[i * 4 + 2]); }
    const K = N / (2 * Math.PI * Math.PI), small = [], large = [], p = w.map(v => v * N / sum); p.forEach((v, i) => (v < 1 ? small : large).push(i)); const q = p.slice(), al = new Uint32Array(N).map((_, i) => i); while (small.length && large.length) { const s = small.pop(), l = large[large.length - 1]; al[s] = l; q[l] -= 1 - q[s]; if (q[l] < 1) { large.pop(); small.push(l); } } for (const i of small) q[i] = 1; for (const i of large) q[i] = 1;
    for (let i = 0; i < N; i++) { out[i * 4] = q[i]; out[i * 4 + 1] = al[i]; out[i * 4 + 2] = p[i] / N * K; out[i * 4 + 3] = p[al[i]] / N * K; } return {out, catchE: catchE * 2 * Math.PI * Math.PI / N};
  }

  // ---------- one picture
  const api = {
    get on() { return !!run; }, get view() { return run?.view; }, get info() { return run && {n: run.n, big: run.big, part: run.part, shown: run.shown, goal: run.goal, seconds: run.spent / 1000, w: run.w, h: run.h, tile: run.tiles, rate: run.rate, tree: {...tree, key: undefined, n: undefined, t: undefined}, times: run.times, state: run.state, sheets: sheet?.n}; }, O,
    trouble, stop, start, draw: present, save,
  };
  const fail = (e, r) => { if (run !== r) return; console.warn('path-traced picture:', e.message); const lost = gl.isContextLost(); stop(); page.told?.(/stopped|lost/.test(e.message) || lost ? 'The graphics card stopped answering, so the picture was given up. The live view is back.' : e.message.startsWith('This') ? e.message : 'The path-traced picture did not work on this computer. The live view is back.'); };
  function release() { if (run) return; if (!gl.isContextLost()) { bind(); drop(tree?.t, tree?.n, sheet?.t, mats); free(); } tree = sheet = mats = null; }
  let idle = 0; renderer.domElement.addEventListener('webglcontextlost', () => { P = tree = sheet = mats = vao = null; if (run) fail(Error('lost'), run); });
  function stop(quiet) { const r = run; if (!r) return; run = null; clearTimeout(idle); idle = setTimeout(release, 90000);     // the big tables stay a while, in case the next picture is of the same thing
     r.worker?.terminate(); if (!gl.isContextLost()) { bind(); drop(r.trash); free(); } if (quiet !== true) page.ended?.(); }
  async function start(more = {}) {
    clearTimeout(idle); if (run) stop(true); const why = trouble(); if (why) { page.told?.(why); return false; }
    const r = run = {n: 0, m: 0, turn: 0, spent: 0, state: 'Getting ready', trash: [], times: {}, rate: {}, at: 0, goal: O.samples, tiles: 0, scale: 1, ...more}, step = (s, p) => { if (run === r) { r.state = s; r.part = p; page.progress?.(r); } }, own = (...x) => { r.trash.push(...x); return x[0]; }, live = () => { if (run !== r) throw Error('stopped'); };
    try {
      const v = r.view = page.view(r.big || 1), T0 = now(); r.sign = v.sign; step('Reading the model', 0); await paint(); live();
      const {list, rows, pics, ground} = read(v.car, v.out); r.times.read = Math.round(now() - T0); r.rows = rows; if (!list.length) throw Error('nothing to show');
      let t = now(); const [_, tr] = await Promise.all([compile(p => { r.pc = p; step('Preparing', ((r.pc || 0) + (r.pb || 0)) / 2); }), plant(list, p => { r.pb = p; step('Preparing', ((r.pc || 0) + (r.pb || 0)) / 2); })]); live(); r.times.prepare = Math.round(now() - t); t = now(); step('Preparing', 1);
      await sheets(pics); live(); table(rows, pics);
      // light: the circuit from where the car stands, or the studio
      const E = v.light(), sc = E.scene || studio(E.env), set = E.set; r.sky = own(await around(v.car ? 1024 : 256, E.from, c => { set?.(1); renderer.render(sc, c); set?.(0); }, undefined, true)); live();
      const s = E.sun, sd = [s.dir.x, s.dir.y, s.dir.z, s.on ? Math.cos(s.half) : 1];
      const scale = (r.big ? 1 : Math.min(1, Math.sqrt(O.pixels / (v.pw * v.ph)))) * (r.low || 1), w = r.w = Math.max(8, Math.round(v.pw * scale)), h = r.h = Math.max(8, Math.round(v.ph * scale)); if (Math.max(w, h) > gl.getParameter(gl.MAX_TEXTURE_SIZE)) throw Error('This picture is larger than the graphics card allows.');
      const near = v.near, cam = v.cam.elements, fov = v.lens ? [0, 0] : v.fov, lens = v.lens || [0, 0, 1]; r.c = {near, cam: new Float32Array(cam), view: [w, h, ...fov], lens};
      r.back = v.outside ? own(await outside(r, v)) : null; live();
      bind(); const sw = r.sw = Math.max(TW, Math.min(w, 1024)), sh = r.sh = Math.max(TH, Math.min(h, Math.max(64, Math.floor(O.tile / sw)))), mk = (n, k, a, b) => Array.from({length: n}, () => own(tex(a, b, k)));
      r.st = [0, 1].map(() => own(fbo(...mk(4, 'u4', sw, sh)))); r.hit = own(fbo(...mk(1, 'u4', sw, sh))); const deep = blend32 && w * h < 4.5e6 ? 'f4' : 'h4'; r.acc = own(fbo(...mk(4, deep, w, h))); gl.clearColor(0, 0, 0, 0); for (let i = 0; i < 4; i++) gl.clearBufferfv(gl.COLOR, i, [0, 0, 0, 0]);
      r.fa = own(fbo(...mk(2, 'h4', w, h))); r.fb = own(fbo(...mk(1, 'h4', w, h))); r.fc = own(fbo(r.fa.ts[0])); if (rows.some(q => q.type === 2)) r.w1 = own(fbo(...mk(1, deep, w, h))), gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]); if (ground || r.w1) { r.ga = own(fbo(...mk(2, 'h4', w, h))); r.gb = own(fbo(...mk(1, 'h4', w, h))); r.gc = own(fbo(r.ga.ts[0])); } if (r.w1 && rows.some(q => q.type === 4)) { r.sa = own(fbo(...mk(2, 'h4', w, h))); r.sb = own(fbo(...mk(1, 'h4', w, h))); r.sc = own(fbo(r.sa.ts[0])); } r.out = own(fbo(own(tex(w, h, 'h4', {smooth: true}))));
      // the common values
      const flat = E.white ? O.white ?? .5 : 0; Object.assign(r.c, {tTree: tree.n, tTri: tree.t, tMat: mats, tPic: sheet.t, lo: tree.lo, sc: tree.sc, sky: r.sky, cubeN: r.sky.n, white: [flat, 2, 0], sunD: sd, sunE: s.on ? s.e : [0, 0, 0], size: [TW, TH], floorY: ground ? [ground.y, 14, 0, 1] : [0, 0, 0, 0], clampI: O.clamp, maxB: O.bounces, catchE: 1});
      const lt = own(fbo(...mk(1, 'f4', TW, TH))), vis = own(fbo(...mk(1, 'h4', TW, TH))); gl.clearBufferfv(gl.COLOR, 0, [0, 0, 0, 0]);
      draw(P.LUMA, lt, {...r.c, t: vis.ts[0]}, TW, TH); let a = alias(await getBack(lt, TW, TH), false); live(); bind(); r.c.tSky = own(tex(TW, TH, 'f4', {data: a.out})); r.c.catchE = Math.max(1e-6, a.catchE + (s.on ? (s.e[0] * .2126 + s.e[1] * .7152 + s.e[2] * .0722) * Math.max(0, s.dir.y) : 0)); free();
      if (v.car) await guide(r, vis, lt, own, live); live(); r.times.light = Math.round(now() - t); r.times.ready = Math.round(now() - T0); step('Rendering', 0);
      r.last = 0; loop(r); return true;
    } catch (e) { fail(e, r); return false; }
  }
  // The circuit itself, as the live view draws it, with finer edges
  async function outside(r, v) {
    const W = v.pw, H = v.ph, t = (bind(), tex(W, H, 'h4', {smooth: true})), f = fbo(t); free();
    if (v.lens) { const n = Math.min(2048, Math.max(768, 2 ** Math.round(Math.log2(W)))), c = await around(n, v.at, q => renderer.render(v.outside, q), v.sides, false, 1 | 1 << GRASS); if (run !== r) { drop(c, f, t); return null; } bind(); draw(P.BEND, f, {t: c, cam: r.c.cam, lens: v.lens, view: [W, H]}, W, H); drop(c, f); free(); return t; }
    const pad = new T.WebGLRenderTarget(W, H, {type: T.HalfFloatType, samples: 4, minFilter: T.LinearFilter, magFilter: T.LinearFilter, generateMipmaps: false}), q = one.cam, N = 8; q.layers.mask = 1 | 1 << GRASS; q.fov = v.far.fov; q.aspect = v.far.aspect; q.near = v.out ? v.near : .3; q.far = 6000; q.position.copy(v.far.position); q.quaternion.copy(v.far.quaternion);
    for (let i = 0; i < N && run === r; i++) { q.setViewOffset(W, H, (i * .7548777 + .5) % 1 - .5, (i * .5698403 + .5) % 1 - .5, W, H); q.updateProjectionMatrix(); q.updateMatrixWorld(true); const ac = renderer.autoClear; renderer.autoClear = false; renderer.setRenderTarget(pad); renderer.clear(); renderer.render(v.outside, q); renderer.setRenderTarget(null); renderer.autoClear = ac; const g = renderer.properties.get(pad.texture).__webglTexture; bind(); gl.enable(gl.BLEND); gl.blendColor(0, 0, 0, 1 / (i + 1)); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA); gl.blendEquation(gl.FUNC_ADD); draw(P.FACE, f, {t: g, k: [W, H, 200, 1]}, W, H); free();
      if (v.out) { const s = page.scene, was = s.overrideMaterial, bg = s.background, off = []; s.traverse(m => { if (m.isMesh && m.visible && m.material.name === 'x_shade') { m.visible = false; off.push(m); } }); s.overrideMaterial = hole; s.background = null; renderer.autoClear = false; q.layers.mask = v.far.layers.mask; renderer.setRenderTarget(pad); renderer.render(s, q); renderer.setRenderTarget(null); s.overrideMaterial = was; s.background = bg; off.forEach(m => m.visible = true); renderer.autoClear = ac; q.layers.mask = 1 | 1 << GRASS;       // where nothing on the track stands in front of the car
        bind(); gl.enable(gl.BLEND); gl.blendColor(0, 0, 0, 1 / (i + 1)); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA); gl.blendEquation(gl.FUNC_ADD); gl.colorMask(false, false, false, true); draw(P.FACE, f, {t: g, k: [W, H, 200, -1]}, W, H); free(); }
      await paint(); }
    q.clearViewOffset(); pad.dispose(); bind(); drop(f); free(); return t;
  }
  const state = (r, i) => ({tA: r.st[i].ts[0], tB: r.st[i].ts[1], tC: r.st[i].ts[2], tG: r.st[i].ts[3], tH: r.hit.ts[0]});
  function sample(r, x, y, w, h, no, part = 0, rounds = ROUNDS, stride = 1) {     // one more light path for every point of a rectangle; leaves the result in st[r.i]
    const c = r.c, rect = [x, y, stride, stride > 1 ? stride : 0]; let i = 0; draw(P.START, r.st[0], {...c, rect, no}, w, h);
    for (let k = 0; k < rounds; k++) { draw(P.TRACE, r.hit, {...c, ...state(r, i)}, w, h); draw(P.SHADE, r.st[1 - i], {...c, ...state(r, i), rect, no, part, round_: k, last: k === rounds - 1 ? 1 : 0}, w, h); i = 1 - i; } r.i = i;
  }
  async function guide(r, vis, lt, own, live) {
    const gw = 128, gh = Math.max(16, Math.min(128, Math.round(128 * r.h / r.w))), k = Math.max(r.w / gw, r.h / gh), a = Math.floor(r.w / k), b = Math.floor(r.h / k), hits = [1, 2].map(() => own(fbo(own(tex(gw, 128, 'u4')), own(tex(gw, 128, 'u4'))))), c = r.c;
    const keep = (f, i) => { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, r.st[i]); gl.readBuffer(gl.COLOR_ATTACHMENT0); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, f.ts[0]); gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, a, b); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, r.hit); gl.bindTexture(gl.TEXTURE_2D, f.ts[1]); gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, a, b); };
    bind(); const rect = [0, 0, k, k]; draw(P.START, r.st[0], {...c, rect, no: 0}, a, b); draw(P.TRACE, r.hit, {...c, ...state(r, 0)}, a, b); keep(hits[0], 0); draw(P.SHADE, r.st[1], {...c, ...state(r, 0), rect, no: 0, part: 0, round_: 0, last: 0}, a, b); draw(P.TRACE, r.hit, {...c, ...state(r, 1)}, a, b); keep(hits[1], 1); free();
    for (let i = 0; i < 32; i++) { const f = hits[i % 4 === 3 ? 1 : 0]; bind(); draw(P.LOOK, r.st[0], {tA: f.ts[0], tH: f.ts[1], tTri: c.tTri, size: [TW, TH], from: [a, b], no: i}, TW, TH); draw(P.TRACE, r.hit, {...c, ...state(r, 0)}, TW, TH); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.blendEquation(gl.FUNC_ADD); draw(P.SUM, vis, state(r, 0), TW, TH); free(); gl.flush(); if (i % 4 === 3) { await paint(); live(); } }
    bind(); draw(P.LUMA, lt, {...c, t: vis.ts[0]}, TW, TH); const d = await getBack(lt, TW, TH); live(); const s = new Float32Array(d); for (let y = 1; y < TH - 1; y++) for (let x = 0; x < TW; x++) { let q = 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) q += d[((y + j) * TW + (x + i + TW) % TW) * 4 + 1]; s[(y * TW + x) * 4 + 1] = q / 9; }
    const t = alias(s, true); bind(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, c.tSky); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, TW, TH, gl.RGBA, gl.FLOAT, t.out); free();
  }

  // ---------- the clock. Work goes out in pieces the card finishes in a few thousandths of a second; the next piece's size follows from how long the last one took.
  function loop(r) {
    let q = null, tq = null, x = 0, y = 0, rowH = 0, shownN = 0, shownAt = 0, jobs = []; r.rate = {tile: O.first || 20, pass: 4000};   // points per ms, a careful guess to start with
    const chunk = () => {     // the next rectangle of the sample now under way
      const area = Math.min(r.sw * r.sh, Math.max(1024, r.rate.tile * O.ms)); if (!x) { rowH = Math.min(r.h - y, r.sh, Math.max(16, area >= Math.min(r.w, r.sw) * 16 ? Math.ceil(area / Math.min(r.w, r.sw)) : Math.round(Math.sqrt(area)))); if (r.h - y - rowH < 12) rowH = Math.min(r.sh, r.h - y); } const w = Math.min(r.sw, r.w - x, Math.max(16, Math.round(area / rowH))), h = rowH; bind(); const side = r.w1 && r.turn % 4 === 1, no = side ? r.m : r.n; sample(r, x, y, w, h, no, side ? 1 : 0);     // one in four gathers what the windows reflect: short work everywhere else
      gl.enable(gl.BLEND); gl.blendColor(0, 0, 0, 1 / (no + 1)); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA); gl.blendEquation(gl.FUNC_ADD); draw(side ? P.KEEP2 : P.KEEP, side ? r.w1 : r.acc, {...state(r, r.i), off: [x, y]}, w, h, x, y); free(); r.tiles = w * h; x += w; if (x >= r.w) { x = 0; y += h; if (y >= r.h) { y = 0; r.turn++; if (side) r.m++; else r.n++; } } return w * h;
    };
    const filter = () => {     // light evened out along the surfaces, then shown
      const n = r.n, u = {...r.c, t0: r.acc.ts[0], t1: r.acc.ts[1], t2: r.acc.ts[2], t3: r.acc.ts[3], n}, L = [], its = O.filter ? n < 16 ? 5 : n < 100 ? 4 : 3 : 0, job = f => L.push(() => { bind(); f(); free(); });
      const smooth = (first, a, b, ground, t1 = u.t1) => { job(() => draw(P.PREP, first, {...u, t1, ground}, r.w, r.h)); for (let i = 0; i < its; i++) { const src = a, dst = b; job(() => draw(P.FILTER, dst, {t0: src.ts[0], t1: first.ts[1], step_: 1 << i, sig: ground ? 2 : 3}, r.w, r.h)); a = dst; b = src; } return a.ts[0]; };
      const F = smooth(r.fa, r.fc, r.fb, 0), S = r.ga ? r.w1 ? r.m ? smooth(r.ga, r.gc, r.gb, 2, r.w1.ts[0]) : F : smooth(r.ga, r.gc, r.gb, 1) : F, D = r.sa ? smooth(r.sa, r.sc, r.sb, 1) : S;
      job(() => draw(P.MERGE, r.out, {...u, tF: F, tS: D, tW: S, ground: (r.sa || r.ga && !r.w1) && its ? 1 : 0, panes: r.w1 && r.m ? 1 : 0, lift: (O.lift ?? 1) && r.view.lift || [0, 0], raw: O.filter ? Math.min(1, Math.max(0, (n - 48) / 400)) : 1, gain: 1, tO: r.back || u.t0, behind: r.view.out && r.back ? 1 : 0}, r.w, r.h)); L.push(() => { r.shown = n; shownN = n; shownAt = now(); page.redraw(); r.first ||= (page.fade?.(), now()); }); return L;
    };
    const tick = () => {
      if (run !== r) return; const t = now(); if (gl.isContextLost()) return fail(Error('lost'), r);
      try {
        if (q) { const st = gl.clientWaitSync(q.s, 0, 0); if (st === gl.TIMEOUT_EXPIRED) { if (t - q.t > 20000) return fail(Error('This graphics card is too slow for a path-traced picture.'), r); return again(); } gl.deleteSync(q.s); let ms = Math.max(.3, (q.done || t) - q.t); if (tq) { tq.wait = q; } const k = q.kind; if (!clock) r.rate[k] += (Math.min(r.rate[k] * 2, Math.max(r.rate[k] / 4, q.px / ms)) - r.rate[k]) * .6; r.ms = ms; q = null; }
        if (tq) { if (gl.getQueryParameter(tq.q, gl.QUERY_RESULT_AVAILABLE)) { const ms = Math.max(.05, gl.getQueryParameter(tq.q, gl.QUERY_RESULT) / 1e6), k = tq.kind; if (!gl.getParameter(clock.GPU_DISJOINT_EXT) && ms > .04) { r.rate[k] += (Math.min(r.rate[k] * 2, Math.max(r.rate[k] / 4, tq.px / ms)) - r.rate[k]) * .6; r.gpu = ms; } gl.deleteQuery(tq.q); tq = null; } else if (t - tq.t > 400) { gl.deleteQuery(tq.q); tq = null; } }
        r.spent += Math.min(1000, t - (r.last || t)); r.last = t; const late = r.spent > O.seconds * 1000 && r.n >= 24, full = r.n >= r.goal || late;     // enough light gathered: one last look, then rest
        if (r.n === 1 && !r.low && !r.big && !O.force && r.w * r.h > 3e5) { const all = r.w * r.h / r.rate.tile * 64, k = Math.sqrt(O.seconds * 800 / all); r.low = 1; if (k < 1) return again.go(Math.max(.5, k)); }     // a slow card: fewer points, so that each still gets enough light
        if (!jobs.length) { if (full && shownN === r.n) { r.state = 'Done'; r.part = 1; r.done = true; page.finished?.(r); return; } if (r.n > shownN && (full || r.n === 1 || t - shownAt > (O.show || 220))) jobs = filter(); }
        const kind = jobs.length ? 'pass' : 'tile'; let px = 0, est = 0; if (clock && !tq) { tq = {q: gl.createQuery(), kind, t}; gl.beginQuery(clock.TIME_ELAPSED_EXT, tq.q); tq.open = true; }
        if (jobs.length) do { const j = jobs.shift(); j(); px += r.w * r.h; est = px / r.rate.pass; } while (jobs.length && est + r.w * r.h / r.rate.pass < O.ms); else { const s = r.turn; do { px += chunk(); est = px / r.rate.tile; } while (est < O.ms * .75 && r.turn === s); }
        if (tq?.open) { gl.endQuery(clock.TIME_ELAPSED_EXT); tq.open = false; tq.px = px; } q = {s: gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), t: now(), px, kind}; gl.flush();
        page.progress?.(r);
      } catch (e) { return fail(e, r); }
      again();
    };
    const again = () => { if (q && !clock) setTimeout(() => { if (run !== r) return; if (q && gl.clientWaitSync(q.s, 0, 0) !== gl.TIMEOUT_EXPIRED) { q.done = now(); requestAnimationFrame(tick); } else again(); }, 2); else requestAnimationFrame(tick); };
    again.go = low => start({low}); again();
  }
  // Called by the page whenever it would draw its live view. Says false when the view has changed, and lets go.
  function present(at = null) {     // at: where the picture's corner goes and how large it is, for saving; otherwise as on the page
    const r = run; if (!r) return false; if (page.sign() !== r.sign) { stop(); return false; } if (!r.shown) return false; const v = r.view, b = at || v.box;
    if (v.studio) { bind(); draw(P.SHOW, null, {tM: r.out.ts[0], tO: r.out.ts[0], box: [b.x, b.y, b.w, b.h], mode: [1, 0, renderer.toneMappingExposure, 0]}, b.w, b.h, b.x, b.y); free(); return true; }
    page.picture.begin(v.pw, v.ph, 0); bind(); const f = gl.getParameter(gl.DRAW_FRAMEBUFFER_BINDING); draw(P.SHOW, f, {tM: r.out.ts[0], tO: r.back, box: [0, 0, v.pw, v.ph], mode: [0, v.lens ? v.lens[2] : 0, 1, 0]}, v.pw, v.ph); free(); page.picture.end(() => renderer.setViewport(b.x / v.k, b.y / v.k, b.w / v.k, b.h / v.k)); return true;
  }
  // A PNG of the picture on show, without the letterbox. Larger than the page: drawn in pieces, so nothing on the page has to grow.
  async function save() {
    const r = run; if (!r?.shown) return null; const v = r.view, W = v.pw, H = v.ph, c = document.createElement('canvas'), x = c.getContext('2d'), src = renderer.domElement; c.width = W; c.height = H; if (v.studio) { x.fillStyle = page.ground(); x.fillRect(0, 0, W, H); }
    const cw = src.width, ch = src.height; for (let j = 0; j < H; j += ch) for (let i = 0; i < W; i += cw) { renderer.setRenderTarget(null); renderer.setScissorTest(false); renderer.clear(); present({x: -i, y: -j, w: W, h: H}); const w = Math.min(cw, W - i), h = Math.min(ch, H - j); x.drawImage(src, 0, ch - h, w, h, i, H - j - h, w, h); }
    page.redraw(); return new Promise(ok => c.toBlob(b => ok({blob: b, w: W, h: H}), 'image/png'));
  }
  api.linear = async () => { const r = run; bind(); return {w: r.w, h: r.h, px: await getBack(r.out, r.w, r.h)}; };     // the numbers behind the picture, for checking against a reference
  return api;
}

// ---------- the page's side: which view is showing, the button's plate, saving
const css = `#plate{position:absolute;right:20px;top:14px;max-width:min(470px,calc(100% - 28px));padding:10px 12px 12px;border-radius:14px;background:var(--panel);color:var(--ink);box-shadow:0 1px 3px rgb(0 20 40/.25);z-index:3}#map:not([hidden])[data-side=right]~#plate{right:auto;left:20px}#plate b{font-weight:600;font-size:16px;line-height:1.3;margin-right:10px}#plate p{margin:0;font-size:15px;line-height:1.35;color:var(--soft);font-variant-numeric:tabular-nums}#plate b+p{display:inline}#plate i{display:block;height:4px;margin:8px 0 0;border-radius:2px;background:var(--wash);overflow:hidden}#plate i::after{content:"";display:block;height:100%;width:calc(100%*var(--part,0));background:var(--blue)}#plate div{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}#plate div button{flex:1 1 auto;padding:6px 12px;min-height:40px}#plate figure{display:grid;grid-template-columns:96px minmax(0,1fr);gap:12px;align-items:center;margin:10px 0 0}#plate img{display:block;width:96px;border-radius:6px}#plate [hidden]{display:none}
.before{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;transition:opacity .7s}
@media(max-width:900px){#plate{right:12px;top:10px;max-width:calc(100% - 24px)}}`;
export function attach(v, opt = {}) {
  const {renderer, stage} = v, u = v.U, el = (t, o = {}) => Object.assign(document.createElement(t), o), V3 = () => new T.Vector3(); let plate, veil = null, note = '', shot;
  if (!document.getElementById('platecss')) document.head.append(el('style', {id: 'platecss', textContent: css}));
  const words = {n: 0}, say = () => {
    if (!plate) { plate = el('section', {id: 'plate'}); plate.setAttribute('aria-label', 'Path-traced picture'); plate.innerHTML = '<b role="status"></b><p></p><i></i><div><button data-t="stop">Stop</button><button data-t="save">Save picture</button><button data-t="big"></button></div><figure hidden><img alt="The saved picture"><p>Saved as PNG. If no file arrived, right-click this small picture and choose Save image.</p></figure>'; stage.append(plate); plate.addEventListener('click', click); }
    const r = shot.info, [b, p, i] = plate.children, [x, y, z] = plate.children[3].children, v2 = r && shot.view; plate.hidden = !r && !note; v.pressed?.(!!r); if (plate.hidden) return;
    const done = r?.state === 'Done', on = r?.state === 'Rendering', set = (e, t) => { if (e.textContent !== t) e.textContent = t; }; if (!r) { set(b, 'No picture this time'); set(p, note); i.hidden = y.hidden = z.hidden = true; set(x, 'Close'); return; }
    set(b, done ? 'Finished' : on ? (r.big ? 'Drawing it at double size' : 'Following the light') : r.state); set(p, on || done ? `${r.n} light paths a point, ${Math.round(r.seconds)} s` : 'The view stays as it is until the first light arrives.'); i.hidden = done; i.style.setProperty('--part', Math.max(.02, on ? Math.max(r.n / r.goal, r.seconds / shot.O.seconds) : r.part || 0).toFixed(3)); set(x, done ? 'Back to live view' : 'Stop'); y.hidden = !r.shown; z.hidden = !done || r.big > 1; const s = twice(v2); set(z, `Save at ${s.w} × ${s.h}`);
  };
  const twice = q => { const k = q ? Math.min(2, Math.sqrt(8.3e6 / (q.pw * q.ph)), 8192 / Math.max(q.pw, q.ph)) : 2; return {k, w: q ? Math.round(q.pw * k) : 0, h: q ? Math.round(q.ph * k) : 0}; };
  async function click(e) {
    const t = e.target.closest('button')?.dataset.t; if (t === 'stop') { note = ''; if (shot.on) shot.stop(); else say(); } if (t === 'save') keep(await shot.save()); if (t === 'big') { const k = twice(shot.view).k; cover(); shot.stop(true); go({big: k}); }
  }
  function keep(q) { if (!q) return; const a = el('a', {href: URL.createObjectURL(q.blob), download: `ioniq5n-${v.state.mode}-${q.w}x${q.h}.png`}), m = plate.querySelector('img'), g = m.parentNode; if (m.src) URL.revokeObjectURL(m.src); m.src = a.href; g.hidden = false; a.click(); }
  function cover() { const c = renderer.domElement, o = el('canvas', {className: 'before'}); o.width = c.width; o.height = c.height; v.render(); o.getContext('2d').drawImage(c, 0, 0); veil?.remove(); c.after(o); veil = o; }     // the picture of a moment ago lies on top and fades
  const uncover = () => { const o = veil; if (!o) return; veil = null; o.style.opacity = 0; setTimeout(() => o.remove(), 800); };
  const page = {
    renderer, scene: v.scene, picture: v.picture, get mat() { return v.mat; }, tint: v.light?.tint,
    sign: () => v.sign(), redraw: () => v.render(), ground: () => getComputedStyle(stage).backgroundColor, stamp: () => v.drive.steer,
    progress() { const t = now(); if (t - words.n > 120 || shot.info?.state !== 'Rendering') { words.n = t; say(); } }, finished(r) { say(); if (r.big > 1) shot.save().then(keep); }, fade: uncover, ended() { uncover(); say(); v.ask(); }, told(t) { note = t; say(); },
    view(big) {      // what is on show, in numbers
      const s = v.state, f = v.frame(), k = renderer.getPixelRatio(), car = s.mode === 'car' || s.mode === 'lens', o = v.outside, out = s.mode === 'car' && !!v.outOf?.(), h = s.car === 'right' ? -1 : 1, base = {sign: v.sign(), car, out, k, lift: car ? [u.K_.value.x, u.K_.value.y] : null}, size = (x, y, w, h) => ({box: {x: x * k, y: y * k, w: w * k, h: h * k}, pw: Math.round(w * k * big), ph: Math.round(h * k * big)}), rad = Math.PI / 180;
      if (s.mode === 'lens') { const a = f.aspect; let w = f.w, q = w / a; if (q > f.h) { q = f.h; w = q * a; } const L = v.lenses[s.lens], e = v.lens.eye; e.updateMatrixWorld(true); Object.assign(base, size((f.w - w) / 2, f.bar + (f.h - q) / 2, w, q), {cam: e.matrixWorld, lens: [L.half * rad, L.flat, a], near: .012, at: e.position.clone(), sides: v.lens.seen(s.lens, a)}); }
      else { const c = out ? v.outCam : v.camera; c.updateMatrixWorld(true); const y = Math.tan(c.fov * rad / 2) / c.zoom; Object.assign(base, size(0, 0, f.w, f.h), {cam: c.matrixWorld.clone(), fov: [y * c.aspect, y], near: c.near, far: c, studio: !car}); }
      base.outside = car ? o.scene : null; const kLamp = v.key, dir = V3();
      base.light = () => car ? {scene: o.scene, white: true, from: V3().set(h * .371, .95, -.3), set: q => { const e = o.circuit.sky?.material?.uniforms?.env; if (e) e.value = q; }, sun: {on: o.sun.y > 0, dir: o.sun.clone().normalize(), half: .265 * rad, e: v.light.sun.map(q => q * Math.PI)}}
        : {env: v.scene.environment, from: V3(), sun: {on: kLamp.intensity > 0, dir: dir.copy(kLamp.position).sub(kLamp.target.position).normalize(), half: Math.atan(.00465 * kLamp.shadow.radius * (kLamp.shadow.camera.right - kLamp.shadow.camera.left) / (kLamp.shadow.camera.far - kLamp.shadow.camera.near)), e: [kLamp.color.r, kLamp.color.g, kLamp.color.b].map(q => q * kLamp.intensity)}};
      return base;
    },
  };
  shot = buildTrace(page, opt);
  async function go(more) { note = ''; const g = plate?.querySelector('figure'); if (g) g.hidden = true; if (!more) { v.rest(); cover(); } if (!await shot.start(more)) { uncover(); say(); } }
  return {shot, get on() { return shot.on; }, get shown() { return !!shot.info?.shown; }, draw: () => shot.draw(), stop: () => shot.stop(), async toggle() { if (shot.on) return shot.stop(); if (note) { note = ''; } await go(); }};
}
