// IONIQ 5 N seat and camera mount: scene, light, views and the drawing loop.
import * as T from './vendor/three.min.js';
import {OrbitControls, GLTFLoader} from './vendor/three.min.js';
import {buildMount, JOINTS} from './mount.js';
import {seatMaterials, mountMaterial, studioEnv} from './looks.js';
import {cabinMaterials} from './cabin.js';
import {buildMask} from './mask.js';
import {buildLens, LENSES} from './lens.js';
import {buildOutside} from './outside.js';
import {buildWheels} from './wheels.js';
import {tyreMaps, tyreState} from './tyre.js';
import {plate} from './plate.js';
import {buildDriver} from './parts/driver.js';
import {buildLight, buildPicture, lightState, twin, outdoors} from './light.js';
import {VIEWS, STEPS, PRESETS, say, recipe, panel, dock} from './ui.js';

const $ = id => document.getElementById(id), stage = $('stage'), canvas = $('view'), still = matchMedia('(prefers-reduced-motion:reduce)'), touch = matchMedia('(pointer:coarse)').matches;
const W = (x, y, z) => new T.Vector3(x / 1000, z / 1000, -y / 1000);        // seat axes in mm (x car left, y rearward, z up) to the scene
const SEAT_X = 371, WHEEL_X = 371.6;                                        // seat and steering wheel to car centre, mm, measured from official photos
const state = {mode: 'seat', car: 'right', ...PRESETS.best[1], fitted: true, dims: false, spin: false, seatOn: true, driver: true, lens: 'wide', shape: '16:9', out: '', slide: 0, step: 0, apart: 1, lap: 0};
const hand = () => state.car === 'right' ? -1 : 1, preset = k => { const p = PRESETS[k][1]; return {...p, pan: -hand() * p.pan}; };

// ---------- renderer and scene
const renderer = new T.WebGLRenderer({canvas, antialias: true, alpha: true, powerPreference: 'high-performance'});
renderer.setClearAlpha(0); renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05; renderer.autoClear = false;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.BasicShadowMap;
const LIVE = 2, GLASS = 3;     // layers: what moves while driving, and the mirror glass
const scene = new T.Scene(), camera = new T.PerspectiveCamera(30, 1, .05, 60), farCam = new T.PerspectiveCamera(60, 1, .3, 6000), GRASS = 4, controls = new OrbitControls(camera, canvas);
Object.assign(controls, {enableDamping: true, dampingFactor: .09, minDistance: .16, maxDistance: 5, rotateSpeed: .8, zoomSpeed: .9, panSpeed: .8, maxPolarAngle: 2.4});
const lamp = (c, i, p, box, wide = 1) => {   // wide: how many times the width of the sun
   const l = new T.DirectionalLight(c, i); l.position.set(...p); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); Object.assign(l.shadow.camera, {left: -box, right: box, top: box, bottom: -box, near: 3, far: 9}); l.shadow.bias = -.0006; l.shadow.normalBias = .003; l.shadow.radius = 6 / (2 * box) * wide; l.shadow.autoUpdate = false; l.layers.enable(LIVE); scene.add(l, l.target); return l; };
const key = lamp(0xfff6ea, 2.4, [3.0, 3.9, 3.96], .95, 9), sun = lamp(0xffffff, 0, [3.4, 2.9, 2.0], 1.8);
key.target.position.set(0, .55, 0); sun.target.position.set(0, .5, .4);
const part = {}, spinner = new T.Group(), axle = new T.Vector3(0, Math.sin(23 * Math.PI / 180), -Math.cos(23 * Math.PI / 180));
let studio, seat, mount, cabin, body, figure, block, cabinMat, other, lens, outside, mirrors = [], hole, light_, ext, picture = buildPicture(renderer), mask = buildMask(renderer);

// soft contact shadow under the seat, on a floor that is just the page's own colour
const blob = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 20, 128, 128, 128); g.addColorStop(0, 'rgba(4,10,18,.62)'); g.addColorStop(.55, 'rgba(4,10,18,.26)'); g.addColorStop(1, 'rgba(4,10,18,0)'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); const m = new T.Mesh(new T.PlaneGeometry(1.15, 1.35), new T.MeshBasicMaterial({map: new T.CanvasTexture(c), transparent: true, depthWrite: false, toneMapped: false})); m.rotation.x = -Math.PI / 2; m.position.set(0, -.004, .12); return m; })();
scene.add(blob);


// ---------- loading, with real progress
const FILES = {seat: 'assets/seat.glb', mount: 'assets/mount.glb', car: 'assets/car.glb', cabin: 'assets/cabin.glb', other: 'assets/seat_lo.glb', driver: 'assets/driver.glb'}, SIZE = {seat: 3270956, mount: 833008}, got = {};
const progress = () => { const a = Object.values(got).reduce((p, q) => p + q, 0), b = SIZE.seat + SIZE.mount; $('bar').style.width = Math.min(100, 100 * a / b) + '%'; };
async function load(k, show) {
  const r = await fetch(FILES[k]); if (!r.ok) throw new Error(FILES[k] + ' ' + r.status);
  const parts = [], rd = r.body.getReader(); let n = 0;
  for (;;) { const {done, value} = await rd.read(); if (done) break; parts.push(value); n += value.length; if (show) { got[k] = n; progress(); } }
  return new GLTFLoader().parseAsync(await new Blob(parts).arrayBuffer(), '');
}
const dress = (g, mats) => g.scene.traverse(o => { if (o.isMesh) { const m = mats[o.material.name], out = o.name === 'outer' || o.parent.name === 'outer'; if (m) o.material = o.geometry.attributes._pa ? m : out ? outdoors(m) : twin(m); const plain = m && (m.isMeshBasicMaterial || m.isShaderMaterial); o.receiveShadow = !plain; o.castShadow = !plain && !m?.transparent && !out; } });

// ---------- what is where
let dirty = true, poseDirty = true, lensDirty = true, worldDirty = true, tween = null, ratio = Math.min(devicePixelRatio, 2), sharp = ratio, W0 = 1, H0 = 1, moving = 0, last = 0, avg = 16, slow = 0, running = false, frames = 0;
const drive = {on: false, v: 0, steer: 0, faces: [], cycle: null, fancy: true};
const ask = () => { dirty = true; if (!running) { running = true; last = 0; requestAnimationFrame(frame); } };
function size() { const r = stage.getBoundingClientRect(); W0 = Math.max(1, r.width); H0 = Math.max(1, r.height); renderer.setPixelRatio(ratio); renderer.setSize(W0, H0, false); camera.aspect = W0 / H0; camera.updateProjectionMatrix(); frameInset(); ask(); }
new ResizeObserver(size).observe(stage);
const inCar = () => state.mode === 'lens' || state.mode === 'car', outOf = () => state.mode === 'car' && !!state.out && !!ext;
const apart = s => state.mode !== 'build' ? 0 : state.step ? (s < state.step ? 0 : state.apart) : state.apart;
function pose() {
  if (!mount) return; mount.pose(state, hand(), apart);
  for (const it of Object.values(mount.items)) it.holder.visible = !(state.mode === 'build' && state.step && it.p.step > state.step);
  key.shadow.needsUpdate = true; poseDirty = false;
}
function setCar() {
  if (!cabin) return; const h = hand(), z = -state.slide / 1000; body.scale.x = h; cabinMat.hand(h < 0); sides(h);
  // Drawn left-hand drive. Right-hand drive is its mirror image, except the steering wheel and its stalks, which are only moved. The passenger seat stays put.
  cabin.position.set(h * SEAT_X / 1000, 0, z); part.wheel.position.x = part.wheel.userData.x + h * WHEEL_X / 1000; spinner.position.x = h * WHEEL_X / 1000; other.position.set(h * 2 * SEAT_X / 1000, 0, z + .17); figure.side(h);
  outside.set(at(), h); bend(0); wheel(0); aimMirrors(h); cast = ''; $('map').dataset.side = h < 0 ? 'left' : 'right';   // over the passenger's side, away from the driver
}
const at = () => outside.circuit.startS - 14 + state.lap / 1000 * outside.circuit.length;      // the still picture stands just short of the line

// The driver's bones are kept for every steering angle; see parts/driver.js.
function bend(a) { drive.steer = a; spinner.position.y = .716; spinner.position.z = .645; spinner.quaternion.setFromAxisAngle(axle, a); spinner.updateMatrix(); figure?.bend(a); }
function show(car) {   // the studio, or the car on the circuit
  const near = state.mode === 'mount' && state.look === 'mcar' && !car, b = state.mode === 'build';
  if (cabin) { cabin.visible = other.visible = car || near; for (const k of ['roof', 'mirror', 'outer']) part[k].visible = car; figure.show(state.driver && car, state.mode === 'car' && !state.out && state.look === 'driver'); }
  blob.visible = !car && !near && (!b || state.seatOn); if (seat) seat.visible = car || !b || state.seatOn;
  if (mount) { mount.outer.visible = b || state.mode === 'lens' || state.fitted; mount.items.camera.holder.visible = !(car && state.mode !== 'car') && !(b && state.step && state.step < 7); }
  if (ext) { const o = outOf(); ext.visible = car; part.outer.visible = false; wheels.show(o); part.x_lamps.visible = o; for (const [g, n] of upper) g.setDrawRange(0, o ? Infinity : n); }
  if (car) { relight(); casting(); } lightState.car_.value = car ? 1 : 0; scene.environment = car && light_ ? light_.env : studio; key.intensity = car ? 0 : 2.4; sun.intensity = car ? Math.PI : 0;
}
// From outside the car's own shadow falls on the road, so the sun's picture has to cover all of it; from a seat a smaller, sharper one is enough.
let cast = '';
function casting() {
  const o = outOf(), k = o ? 'out' + drive.on : 'in'; lightState.K_.value.set(...o ? [1.25, -.08] : LIFT); if (k === cast) return; cast = k; const b = o ? 4.1 : 1.8, c = sun.shadow.camera, n = o ? 1 : 3, f = o ? 12 : 9;
  Object.assign(c, {left: -b, right: b, top: b, bottom: -b, near: n, far: f}); c.updateProjectionMatrix(); Object.assign(sun.shadow, {bias: o ? -.0010 : -.0006, normalBias: o ? .012 : .003, radius: (f - n) / (2 * b)}); sun.target.position.set(o ? hand() * SEAT_X / 1000 : 0, .5, o ? .13 : .4); sun.target.updateMatrixWorld();
  ext?.traverse(n => { if (n.isMesh) n.castShadow = o && !n.material.userData.noShadow; }); if (cabin) for (const g of [cabin, seat, other, mount.outer]) g.traverse(n => { if (n.isMesh && !n.userData.x) { n.userData.cast ??= n.castShadow; n.castShadow = n.userData.cast && !(o && drive.on); } }); shine();
}
// from the seats only the upper part of the body can be seen: its triangles are sorted to the front of the list
const upper = [], topFirst = o => { const g = o.geometry, p = g.attributes.position, i = g.index.array, a = [], b = [], v = new T.Vector3(), h = k => v.fromBufferAttribute(p, k).applyMatrix4(o.matrixWorld).y; for (let t = 0; t < i.length; t += 3) (Math.max(h(i[t]), h(i[t + 1]), h(i[t + 2])) > .45 ? a : b).push(i[t], i[t + 1], i[t + 2]); const n = a.length; for (const q of b) a.push(q); g.setIndex(a); upper.push([g, n]); };
// Door mirrors, set the way a driver sets them: from the driver's eye they show the road behind, with a little of the car. Slightly round, like the real glass.
let doorGlass = [], aimedAt = 0;
// wiper arms and mirror housings change sides with the steering wheel; the rest of the body does not
const sides = h => { const w = part.x_wipers; if (!w) return; w.userData.px ??= w.position.x; w.userData.sx ??= w.scale.x; w.position.x = h * w.userData.px; w.scale.x = h * w.userData.sx; };
function aimMirrors(h) {
  if (aimedAt === h || !doorGlass.length) return; aimedAt = h; const eye = new T.Vector3(h * .371, 1.05, .215), v = new T.Vector3(), c = [new T.Vector3(), new T.Vector3()], N = [new T.Vector3(), new T.Vector3()], n = [0, 0];
  for (const o of doorGlass) { const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.userData.m); v.x *= h; const s = v.x > 0 ? 0 : 1; c[s].add(v); n[s]++; } }
  for (const s of [0, 1]) { c[s].divideScalar(n[s] || 1); N[s].set(s ? -.10 : .10, -.045, -1).normalize().sub(v.copy(c[s]).sub(eye).normalize()).normalize(); }
  for (const o of doorGlass) { const p = o.geometry.attributes.position, a = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.userData.m); v.x *= h; const s = v.x > 0 ? 0 : 1; v.sub(c[s]).multiplyScalar(1 / 1.5).add(N[s]).normalize(); v.x *= h; v.toArray(a, i * 3); } o.geometry.setAttribute('normal', new T.BufferAttribute(a, 3)); }
}
let wheels = null; const Q1 = new T.Quaternion(), onRoad = (x, z) => outside.circuit.lift(outside.s, x, z), wheel = steer => wheels?.set(steer, outside.tilt, outside.centre, cabin.position, onRoad);
function shine() { sun.position.copy(sun.target.position).addScaledVector(outside.sun, 6); sun.shadow.needsUpdate = true; }
let litAt = '', fullAt = '', sliding = 0;
function relight() {   // the light round the car where it stands, and how the inside looks in the shiny parts; measured again only when that changes
  light_.place(cabin.position); const a = [state.car, outside.s.toFixed(2)].join(); if (drive.on ? litAt : a === litAt && (sliding || a === fullAt)) return; litAt = a; light_.now(outside, hand(), !sliding); if (sliding) return; fullAt = a;
  lightState.car_.value = 1; lightState.K_.value.set(1, 0); const keep = [scene.environment, sun.intensity, key.intensity], g = Object.values(mount.items).map(i => i.holder); scene.environment = light_.env; sun.intensity = Math.PI; key.intensity = 0; shine(); glassAs(true); light_.inside(scene, [part.outer, ...ext ? [ext] : [], figure.root, blob, ...g]); glassAs(false); [scene.environment, sun.intensity, key.intensity] = keep; lightState.K_.value.set(...LIFT);
}
farCam.layers.enable(GRASS); const outCam = new T.PerspectiveCamera(30, 1, .12, 6000); outCam.layers.enable(LIVE);
const LIFT = [3.05, -.225], alive = v => { part.rim.visible = v; figure.ghost(!v); };

// ---------- drawing
const aspect = () => state.shape === '4:3' ? 4 / 3 : 16 / 9, bar = () => state.mode === 'lens' ? (W0 < 640 ? 66 : 84) : 0;
const insetBox = () => { const a = aspect(), w = Math.round(W0 < 560 ? 132 : Math.min(300, W0 * .3)); return state.mode === 'mount' && state.fitted && lens ? {w, h: Math.round(w / a), x: W0 <= 860 ? 12 : 24, y: W0 <= 860 ? 72 : 94} : null; };
function frameInset() { const b = insetBox(), f = $('inset'); f.hidden = !b; if (b) { Object.assign(f.style, {width: b.w + 5 + 'px', height: b.h + 5 + 'px', left: b.x - 2.5 + 'px', bottom: b.y - 2.5 + 'px'}); $('insetname').textContent = 'What the camera sees'; } }
// The inside of the car, drawn once into the lens; done again only when something in it moves.
function shootCabin() {
  if (poseDirty) pose(); mount.eye(lens.eye); show(true); shine(); drive.faces = lens.seen(state.lens, aspect()); if (drive.on) alive(false); glassAs(true); lens.cabin(scene, drive.faces); glassAs(false); if (drive.on) alive(true); shootMirror(); lensDirty = false; worldDirty = true;
}
const glassAs = h => { for (const m of mirrors) m.material = h ? hole : m.userData.live; };
let seenIn = '';
function shootMirror() {   // what the cabin mirror shows of the cabin: only when something in it has changed
  const k = [state.car, state.driver, state.fitted, state.slide, state.mode === 'car' && state.look === 'driver'].join(); if (k === seenIn) return; seenIn = k; glassAs(true); outside.inside(scene, part.mirror, [LIVE]); glassAs(false);
}
function shootWorld() { outside.mirrors(); lens.world(outside.scene, drive.faces, scene, GLASS); worldDirty = false; }
function shootLive() { show(true); block.visible = true; lens.live(scene, drive.faces, LIVE); block.visible = false; }
function drawLens(x, y, w, h) { const a = aspect(); let lw = w, lh = w / a; if (lh > h) { lh = h; lw = h * a; } const k = renderer.getPixelRatio(); picture.begin(lw * k, lh * k, 0); lens.draw(state.lens, a); picture.end(() => renderer.setViewport(x + (w - lw) / 2, y + (h - lh) / 2, lw, lh)); }
const ready = () => lens && outside && cabin;
function render() {
  if (poseDirty) pose(); const box = insetBox(), viaLens = ready() && (state.mode === 'lens' || box);
  if (viaLens) { if (lensDirty) shootCabin(); if (worldDirty) shootWorld(); lens.useLive = drive.on; if (drive.on) shootLive(); }
  renderer.setScissorTest(false); renderer.setRenderTarget(null); renderer.setViewport(0, 0, W0, H0); renderer.clear();
  if (state.mode === 'lens') { if (viaLens) drawLens(0, bar(), W0, H0 - bar()); }
  else if (state.mode === 'car' && ready()) {
    if (worldDirty) { outside.mirrors(); worldDirty = false; } show(true); if (lensDirty) { shine(); shootMirror(); lensDirty = false; } farCam.position.copy(camera.position); farCam.quaternion.copy(camera.quaternion); farCam.fov = camera.fov; farCam.aspect = camera.aspect; farCam.updateProjectionMatrix();
    if (outOf()) {   // one depth for the car and the track, so that a kerb or grass in front of the car hides it
      if (state.out === 'chase') chase(); else { Q1.copy(outside.tilt).invert(); outCam.position.copy(camera.position).sub(outside.centre).applyQuaternion(Q1).add(outside.centre); outCam.quaternion.copy(Q1).multiply(camera.quaternion); if (state.out === 'fixed') { outCam.position.copy(camera.position); outCam.quaternion.copy(camera.quaternion); } }
      farCam.near = outCam.near; farCam.position.copy(outCam.position); farCam.quaternion.copy(outCam.quaternion); for (const c of [farCam, outCam]) { c.fov = camera.fov; c.aspect = camera.aspect; c.updateProjectionMatrix(); c.updateMatrixWorld(); }
      const k = renderer.getPixelRatio(); picture.begin(W0 * k, H0 * k); renderer.render(outside.scene, farCam); renderer.render(scene, outCam); picture.end(() => renderer.setViewport(0, 0, W0, H0)); farCam.near = .3; return after(box);
    }
    const k = renderer.getPixelRatio(); picture.begin(W0 * k, H0 * k); camera.layers.enable(LIVE); if (!mask.size) mask.collect(scene); scene.updateMatrixWorld(); camera.updateMatrixWorld(); mask.draw(camera, camera.layers); renderer.render(outside.scene, farCam); mask.end(); renderer.clearDepth(); renderer.render(scene, camera); picture.end(() => renderer.setViewport(0, 0, W0, H0));
  } else { show(false); renderer.render(scene, camera); }
  if (box && viaLens) { renderer.setScissorTest(true); renderer.setScissor(box.x, box.y, box.w, box.h); renderer.clearDepth(); drawLens(box.x, box.y, box.w, box.h); renderer.setScissorTest(false); }
  after(box);
}
function after() {
  frames++; labels(); const d = camera.position.distanceTo(controls.target); document.querySelector('header').classList.toggle('gone', state.mode === 'car' || (state.mode === 'build' && state.step > 0) || (state.mode === 'seat' && state.dims && W0 < 900) || (state.mode === 'mount' && state.look === 'mcar') || d < (state.mode === 'seat' ? 2.2 : state.mode === 'mount' ? 1.45 : .5));
}
// Driving: speed and steering come from the circuit; the car leans and nods a little, and shakes on the kerbs.
function roll(dt) {
  const c = outside.circuit, s0 = outside.s, want = c.speedAt(s0 + drive.v * .03), was = drive.v; drive.v += T.MathUtils.clamp(want - drive.v, -14 * dt, 10 * dt); const s = s0 + drive.v * dt / c.paceAt(s0), k = c.curvatureAt(s + drive.v * .12), g = drive.v * drive.v * k, t = performance.now() / 1000;
  wheels?.roll(drive.v * dt, drive.v); const soft = outOf() ? .7 : 1; drive.kerb = (drive.kerb || 0) + (c.onKerb(s) - (drive.kerb || 0)) * Math.min(1, dt * 18); const shake = drive.kerb * Math.min(1, drive.v / 25);
  outside.set(s, hand(), {lean: soft * T.MathUtils.clamp(g / 9.81 * .026, -.04, .04) + shake * .0022 * Math.sin(t * 61), nod: T.MathUtils.clamp((was - drive.v) / Math.max(dt, .004) / 9.81 * .012, -.014, .014) + Math.sin(t * 13) * .0004 * drive.v / 30 + Math.sin(t * 23.7) * .0003 * drive.v / 30 + shake * .0013 * Math.sin(t * 47), heave: Math.sin(t * 9.1) * .002 * drive.v / 30 + shake * (.004 * Math.sin(t * 73) + .002 * Math.sin(t * 101))});
  const turn = 1.75 * Math.tanh(Math.atan(3 * k) * 12.5 / 1.75); bend(drive.steer + (turn - drive.steer) * Math.min(1, dt * 7)); wheel(drive.steer / 12.5); c.motion(s, drive.v); light_.go(outside, hand(), dt, state.mode === 'lens' && drive.fancy); state.lap = (((s - c.startS + 14) % c.length + c.length) % c.length) / c.length * 1000; worldDirty = true;
  // The light in the cabin follows the car's heading: a new copy is drawn one face at a time, then faded in.
  if (state.mode === 'lens' && drive.fancy) {
    const y = drive.cycle ||= {todo: null, k: 1}; if (y.k < 1) { y.k = Math.min(1, y.k + dt / .5); lens.fade(y.k); } else if (!y.todo) { show(true); shine(); light_.apply(outside, hand()); y.todo = [...drive.faces]; } else if (y.todo.length) { const f = y.todo.pop(); show(true); alive(false); glassAs(true); lens.next(scene, [f]); glassAs(false); alive(true); } else { lens.swap(); lens.fade(0); y.k = 0; y.todo = null; }
  } else if (state.mode === 'car' && frames % 4 === 0) shine();
}
function setDrive(on) {
  if (drive.on === on || !ready()) return; drive.on = on; drive.cycle = null; if (on && !drive.v) drive.v = outside.circuit.speedAt(outside.s) * .8; if (!on) { outside.circuit.motion(0, 0); bend(0); outside.set(outside.s, hand()); wheels?.roll(0, 0); wheel(0); }
  const b = $('play'); if (b) { b.setAttribute('aria-pressed', on); b.querySelector('path').setAttribute('d', on ? 'M6 4.5h4.2v15H6zM13.8 4.5H18v15h-4.2z' : 'M7 4.5v15l12.5-7.5z'); b.querySelector('span').textContent = on ? 'Pause' : 'Drive a lap'; } stage.classList.toggle('driving', on); lensDirty = true; mapAt(); ask();
}
function frame(t) {
  const dt = last ? t - last : 16.7; last = t; let more = false;
  if (tween) { tween.t = Math.min(1, tween.t + dt / tween.ms); tween.go(1 - (1 - tween.t) ** 3); more = true; if (tween.t === 1) { const e = tween.end; tween = null; e?.(); } }
  if (state.spin && state.mode === 'seat') { const p = camera.position.clone().sub(controls.target); p.applyAxisAngle(new T.Vector3(0, 1, 0), dt / 1000 * .5); camera.position.copy(controls.target).add(p); more = true; }
  if (drive.on && inCar()) { roll(Math.min(dt, 60) / 1000); more = true; if (frames % 6 === 0) mapAt(); }
  if (state.out === 'orbit' && state.mode === 'car') { const p = camera.position, t = controls.target; controls.minDistance = room(p.x - t.x, p.y - t.y, p.z - t.z); }
  if (state.out === 'chase' && outOf()) { if (drive.on) more = true; } else if (controls.update()) more = true;
  // Keep 60 frames a second: when a device falls behind, draw fewer pixels while things move, and all of them once they stop.
  if (more || dirty) {
    if (moving > 3 && dt < 200) { avg += (dt - avg) * .12; slow = avg > 17.6 ? slow + 1 : Math.max(0, slow - 1); if (slow > 14) { slow = 0; avg = 16.7; if (drive.on && drive.fancy) { drive.fancy = false; lens.fade(1); drive.cycle = null; lensDirty = true; } else if (inCar() && outside?.circuit.grass?.amount > .5) outside.circuit.grass.amount *= .6; else if (drive.on && lens.outsideSize > 512) lens.setOutside(lens.outsideSize > 768 ? 768 : 512); else if (ratio > .7) { ratio = Math.max(.7, ratio * .85); renderer.setPixelRatio(ratio); } } if (frames % 12 === 0) $('fps').textContent = Math.round(1000 / avg) + ' frames a second'; }
    dirty = false; render(); moving = more ? moving + 1 : 0;
  }
  if (more || dirty) requestAnimationFrame(frame);
  else { running = false; if (ratio !== sharp) { clearTimeout(frame.id); frame.id = setTimeout(() => { if (!running) { renderer.setPixelRatio(sharp); render(); needRatio = true; } }, 160); } }
}
let needRatio = false; controls.addEventListener('start', () => { if (needRatio) { renderer.setPixelRatio(ratio); needRatio = false; } hint(''); if (state.out === 'chase' && outOf()) { state.out = 'orbit'; camera.position.copy(outCam.position); controls.target.copy(MID()); aim(); } if (state.spin) { state.spin = false; readouts(); } pressed(null); ask(); }); controls.addEventListener('change', ask);
canvas.addEventListener('keydown', e => { const k = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[e.key]; if (!k || (inCar() && state.out !== 'orbit')) return; e.preventDefault(); const p = camera.position.clone().sub(controls.target); p.applyAxisAngle(new T.Vector3(0, 1, 0), k[0] * .12); const side = new T.Vector3(p.z, 0, -p.x).normalize(); const q = p.clone().applyAxisAngle(side, k[1] * .1); if (Math.abs(q.y / q.length()) < .97) p.copy(q); camera.position.copy(controls.target).add(p);  ask(); });


canvas.addEventListener('wheel', e => { if (state.mode !== 'car' || state.out === 'orbit') return; e.preventDefault(); zoom(e.deltaY * .03); }, {passive: false});
const fingers = new Map(); let pinch = 0;
canvas.addEventListener('pointermove', e => { if (state.mode !== 'car' || state.out === 'orbit' || !fingers.has(e.pointerId)) return; fingers.set(e.pointerId, [e.clientX, e.clientY]); if (fingers.size === 2) { const [a, b] = [...fingers.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoom((pinch - d) * .12); pinch = d; } });
canvas.addEventListener('pointerdown', e => fingers.set(e.pointerId, [e.clientX, e.clientY])); for (const k of ['pointerup', 'pointercancel']) canvas.addEventListener(k, e => { fingers.delete(e.pointerId); pinch = 0; });
const zoom = d => { camera.fov = T.MathUtils.clamp(camera.fov + d, 28, 92); camera.updateProjectionMatrix(); ask(); };

// ---------- viewpoints
const fit = (p, t) => { const k = camera.aspect < 1 ? 1 + (1 / camera.aspect - 1) * .75 : camera.aspect < 1.25 ? 1.08 : 1; return t.clone().add(p.clone().sub(t).multiplyScalar(k)); };
function go(pos, tgt, now, exact) {
  const p1 = exact ? pos.clone() : fit(pos, tgt), a = camera.position.clone().sub(controls.target), b = p1.clone().sub(tgt), t0 = controls.target.clone(); 
  const s0 = new T.Vector3(a.length(), Math.acos(T.MathUtils.clamp(a.y / a.length(), -1, 1)), Math.atan2(a.x, a.z)), s1 = new T.Vector3(b.length(), Math.acos(b.y / b.length()), Math.atan2(b.x, b.z)); let d = s1.z - s0.z; d -= Math.round(d / 6.28319) * 6.28319;
  const set = k => { const r = s0.x * (s1.x / s0.x) ** k, f = s0.y + (s1.y - s0.y) * k, h = s0.z + d * k; controls.target.lerpVectors(t0, tgt, k); camera.position.set(r * Math.sin(f) * Math.sin(h), r * Math.cos(f), r * Math.sin(f) * Math.cos(h)).add(controls.target); };
  if (now || still.matches) { set(1); controls.update(); ask(); } else { tween = {t: 0, ms: 750, go: set}; ask(); }
}

const pressed = k => { state.look = k; document.querySelectorAll('[data-view]').forEach(b => b.setAttribute('aria-pressed', b.dataset.view === k)); };
const MID = () => W(hand() * SEAT_X, -133 + state.slide, 420);
// how near the middle of the car one can come before touching it
const room = (x, y, z) => { const l = Math.hypot(x, y, z) || 1, e = (Math.abs(x / l / 1.05) ** 4 + Math.abs(y / l / .95) ** 4 + Math.abs(z / l / 2.42) ** 4) ** -.25; return Math.max(.7, e + .38); };
// The camera car: on the racing line behind, so it swings through the corners like the car did a moment ago.
const F1 = new T.Vector3(), F2 = new T.Vector3(), F3 = new T.Vector3(), F4 = new T.Matrix4(), F5 = new T.Quaternion();
function chase() {
  const c = outside.circuit, s = outside.s, a = c.pose(s - 6.6), b = c.pose(s + 5), up = F3.set(0, 1, 0); F1.copy(a.position).addScaledVector(up, 1.95); F2.copy(b.position).addScaledVector(up, .55);
  F4.lookAt(F1, F2, up); outCam.quaternion.setFromRotationMatrix(F4); outCam.position.copy(F1).applyMatrix4(outside.place); outCam.quaternion.premultiply(F5.setFromRotationMatrix(outside.place)); camera.position.copy(outCam.position); camera.quaternion.copy(outCam.quaternion);
}
// how the mouse works: turning round a thing, or turning one's head
function aim() {
  const m = state.mode, o = m === 'car' && state.out === 'orbit', head = m === 'car' && !o;
  Object.assign(controls, head ? {rotateSpeed: -.36, enableZoom: false, enablePan: false, minDistance: .01, maxDistance: 5, minPolarAngle: .5, maxPolarAngle: 2.5, enabled: true} : o ? {rotateSpeed: .7, enableZoom: true, enablePan: false, minDistance: .7, maxDistance: 15, minPolarAngle: .12, maxPolarAngle: 1.60, enabled: true} : {rotateSpeed: .8, enableZoom: true, enablePan: true, minDistance: .16, maxDistance: 5, minPolarAngle: 0, maxPolarAngle: 2.4, enabled: m !== 'lens'});
}
const where = out => { if (!!state.out !== out) view(out ? 'around' : 'passenger', true); };
function view(k, now) {
  const m = state.mode, out = m === 'car' && !!VIEWS.out[k], v = out ? VIEWS.out[k] : VIEWS[m]?.[k]; if (!v) return;
  if (m === 'car') {
    const was = state.out, sw = document.querySelector('[data-where=out]'); state.out = out ? v[3] : ''; if (sw && (sw.getAttribute('aria-pressed') === 'true') !== out) { $('dock').innerHTML = dock('car', out); if (drive.on) { drive.on = false; setDrive(true); } mapAt(); } aim(); lensDirty = true;
    if (state.out === 'chase') { camera.fov = W0 < H0 ? 64 : 46; camera.updateProjectionMatrix(); tween = null; pressed(k); return ask(); }
    if (state.out === 'orbit') { const P = p => W(hand() * SEAT_X + p[0], p[1] + state.slide, p[2]); camera.fov = 32; camera.updateProjectionMatrix(); const e = P(v[1]), c = P(v[2]); go(e.sub(c).multiplyScalar(T.MathUtils.clamp(1.6 / camera.aspect, 1, 2.05)).add(c), c, now || was !== 'orbit', true); pressed(k); return ask(); }
  } const flip = m === 'seat' ? 1 : hand(), P = p => W(p[0] * flip, p[1], p[2]);
  if (m === 'seat' && k.startsWith('opening') && state.fitted) { state.fitted = false; changed(); }
  if (m === 'car') { const e = P(v[1]), t = P(v[2]); camera.fov = W0 < H0 ? 78 : 66; camera.updateProjectionMatrix(); tween = null; camera.position.copy(e); controls.target.copy(e).addScaledVector(t.sub(e).normalize(), .04); controls.update(); camera.position.copy(e); }
  else go(P(v[1]), P(v[2]), now);
  pressed(k); ask();
}
// Frames whatever parts are showing, in the direction given, clear of the title.
function frameMount(dir, now, only) {
  pose(); mount.outer.updateWorldMatrix(true, true); const b = new T.Box3(), one = new T.Box3(), c = new T.Vector3();
  for (const it of Object.values(mount.items)) if (it.holder.visible && (!only || only(it.p))) b.union(one.setFromObject(it.holder)); b.getCenter(c);
  const f = dir.clone().normalize(), rt = new T.Vector3().crossVectors(new T.Vector3(0, 1, 0), f).normalize(), up = new T.Vector3().crossVectors(f, rt), tan = Math.tan(camera.fov * Math.PI / 360); let need = only ? .42 : .1;
  const free = Math.max(.55, 1 - 190 / H0), wide = Math.max(.5, 1 - 230 / W0);
  for (let i = 0; i < 8; i++) { const p = new T.Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).sub(c), d = p.dot(f); need = Math.max(need, d + Math.abs(p.dot(up)) / (tan * free), d + Math.abs(p.dot(rt)) / (tan * camera.aspect * wide)); }
  const tgt = c.addScaledVector(up, need * tan * (1 - free) * .72); go(tgt.clone().addScaledVector(f, need), tgt, now, true);
}

const DIMS = [
  {a: [-330, -100, 0], b: [-330, -100, 1072], t: '1,076 mm tall'}, {a: [-259, 100, 1115], b: [259, 100, 1115], t: '519 mm across the shoulders'}, {a: [340, -489, 20], b: [340, 249, 20], t: '738 mm deep'},
  {a: [-182, 135, 838], b: [182, 135, 838], t: 'Ring 364 mm wide', near: 1}, {a: [194, 132, 742], b: [194, 127, 814], t: '72 mm high', near: 1, at: 0}, {a: [63, 130, 780], b: [165, 130, 780], t: 'Clear gap 101 mm', near: 1},
];
const MAIN = new Set(['camera', 'fork', 'head', 'slider', 'arm', 'knob', 'rear_plate', 'front_plate']);   // the names a phone has room for
function labels() {
  const box = $('labels'), list = [], cam = camera, P = (v, o) => { const q = v.clone().project(cam); return {x: (q.x + 1) / 2 * W0, y: (1 - q.y) / 2 * H0, ok: q.z < 1, ...o}; };
  if (state.mode === 'seat' && state.dims) { const near = cam.position.distanceTo(controls.target) < 1.3; for (const d of DIMS) { if (!!d.near !== near) continue; const m = d.near && hand() > 0 ? -1 : 1, a = P(W(d.a[0] * m, d.a[1], d.a[2])), b = P(W(d.b[0] * m, d.b[1], d.b[2])); list.push({t: d.t, x: a.x + (b.x - a.x) * (d.at ?? .5), y: a.y + (b.y - a.y) * (d.at ?? .5), line: [a, b], mid: true}); } }
  if (state.mode === 'build' && mount) for (const it of Object.values(mount.items)) {
    if (!it.p.label || !it.holder.visible || (!state.step && (W0 < 560 || H0 < 620) && !MAIN.has(it.p.id)) || (state.step && it.p.step !== state.step)) continue; const c = it.mesh.geometry.boundingSphere || (it.mesh.geometry.computeBoundingSphere(), it.mesh.geometry.boundingSphere); it.mesh.updateWorldMatrix(true, false);
    const a = P(c.center.clone().applyMatrix4(it.mesh.matrixWorld)); list.push({t: it.p.label, x: a.x, y: a.y, line: [a], side: 1});
  }
  const tags = list.filter(l => l.side); if (tags.length) {   // names stand in two columns beside the parts, in the parts' own order, never on top of each other
    const xs = tags.map(l => l.x), x0 = Math.min(...xs), x1 = Math.max(...xs), mid = (x0 + x1) / 2, gap = W0 < 560 ? 26 : 30, top = W0 < 560 ? 84 : 128, low = H0 - (W0 < 560 ? 92 : 118);
    for (const l of tags) l.side = l.x > mid && tags.length > 1 ? 1 : -1;
    for (const s of [-1, 1]) {
      const L = tags.filter(l => l.side === s).sort((a, b) => a.y - b.y), runs = [];
      L.forEach((l, i) => { l.x = s > 0 ? Math.min(W0 - 8, x1 + W0 * .07) : Math.max(8, x0 - W0 * .07); let q = {sum: l.y - i * gap, n: 1}; while (runs.length && runs.at(-1).sum / runs.at(-1).n > q.sum / q.n) { const p = runs.pop(); q = {sum: p.sum + q.sum, n: p.n + q.n}; } runs.push(q); });
      let i = 0; for (const q of runs) for (let k = 0; k < q.n; k++, i++) L[i].y = Math.max(top, Math.min(low - (L.length - 1) * gap, q.sum / q.n)) + i * gap;
    }
  }
  if (!list.length && !box.firstChild) return;
  let svg = box.querySelector('svg'); if (!svg) { svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); box.append(svg); }
  while (box.children.length - 1 < list.length) box.append(document.createElement('span')); const spans = [...box.children].slice(1), seg = [];
  spans.forEach((e, i) => { const l = list[i]; e.hidden = !l; if (!l) return; if (e.textContent !== l.t) e.textContent = l.t; const w = e.offsetWidth, h = e.offsetHeight; let x = l.mid ? l.x - w / 2 : l.side > 0 ? l.x : l.x - w; x = Math.max(6, Math.min(W0 - w - 6, x)); const y = Math.max(4, Math.min(H0 - h - 4, l.y - h / 2)); e.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; seg.push(l.mid ? [l.line[0], l.line[1]] : [l.line[0], {x: l.side > 0 ? x : x + w, y: y + h / 2}]); });
  while (svg.children.length < seg.length) svg.append(document.createElementNS('http://www.w3.org/2000/svg', 'line'));
  [...svg.children].forEach((e, i) => { const s = seg[i]; e.style.display = s ? '' : 'none'; if (s) { e.setAttribute('x1', s[0].x); e.setAttribute('y1', s[0].y); e.setAttribute('x2', s[1].x); e.setAttribute('y2', s[1].y); } });
}


function hint(t) { const h = $('hint'); clearTimeout(hint.id); h.textContent = t || h.textContent; h.classList.toggle('gone', !t); if (t) hint.id = setTimeout(() => h.classList.add('gone'), 6000); }
const line = [];
function map() { if (line.length || !outside) return; const c = outside.circuit, n = 160; for (let i = 0; i < n; i++) { const p = c.pose(c.length * i / n).position; line.push([p.x, p.z]); } const xs = line.map(p => p[0]), ys = line.map(p => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), k = 100 / Math.max(Math.max(...xs) - x0, (Math.max(...ys) - y0) * 1.0); map.to = p => [(p.x - x0) * k, (p.z - y0) * k]; $('map').firstElementChild.setAttribute('viewBox', `-5 -5 110 ${(Math.max(...ys) - y0) * k + 10}`); $('map').firstElementChild.style.aspectRatio = `110/${(Math.max(...ys) - y0) * k + 10}`; $('mapline').setAttribute('d', 'M' + line.map(p => map.to({x: p[0], z: p[1]}).map(v => v.toFixed(1)).join(' ')).join('L') + 'Z'); }
function mapAt() {
  if (!outside || !map.to) return; const c = outside.circuit, s = outside.s, [x, y] = map.to(c.pose(s).position); $('mapcar').setAttribute('cx', x); $('mapcar').setAttribute('cy', y);
  let name = '', best = 1e9; for (const q of c.corners) { const d = Math.abs(((s - q.s + c.length * 1.5) % c.length) - c.length / 2); if (d < best) { best = d; name = q.name; } } if (Math.min(Math.abs(s - c.startS), c.length - Math.abs(s - c.startS)) < 60) name = 'Start line'; $('corner').textContent = best < 75 || name === 'Start line' ? name : 'Knockhill'; const v = drive.on ? drive.v : 0; $('speed').textContent = state.car === 'right' ? Math.round(v * 2.237) + ' mph' : Math.round(v * 3.6) + ' km/h'; const b = c.boostAt(s), e = $('ngb'); e.hidden = !drive.on; e.dataset.on = b > 0 ? 'yes' : b < 0 ? 'cooling' : 'ready'; e.firstElementChild.textContent = b > 0 ? `NGB ${Math.ceil(b)} s` : b < 0 ? `NGB in ${Math.ceil(-b)} s` : 'NGB ready'; e.style.setProperty('--full', b > 0 ? b / 10 : b < 0 ? 1 + b / 10 : 1); const r = $('s-lap'); if (r && document.activeElement !== r || drive.on) if (r) r.value = state.lap;
}

// ---------- the panel
const LIT = {height: ['arm', 'knob'], length: ['slider'], level: ['head'], pan: ['fork'], tilt: ['camera', 'thumbscrew']}; let litNow = '';
function light(k) { if (!mount || k === litNow) return; litNow = k; for (const [id, it] of Object.entries(mount.items)) { const on = LIT[k]?.includes(id); it.plain ||= it.mesh.material; if (on && !it.lit) { it.lit = it.plain.clone(); it.lit.onBeforeCompile = it.plain.onBeforeCompile; it.lit.customProgramCacheKey = it.plain.customProgramCacheKey; it.lit.emissive.setRGB(.02, .16, .55); } it.mesh.material = on ? it.lit : it.plain; } ask(); }
function readouts() {
  for (const k of Object.keys(JOINTS)) { const o = $('o-' + k), i = $('s-' + k); if (o) { o.textContent = say(k, state[k]); if (+i.value !== state[k]) i.value = state[k]; i.setAttribute('aria-valuetext', o.textContent); } }
  if ($('o-slide')) { $('o-slide').textContent = state.slide ? `${-state.slide} mm forward` : 'Right back'; $('s-slide').value = state.slide; }
  if ($('o-apart')) { $('o-apart').textContent = Math.round(state.apart * 100) + '%'; $('s-apart').value = state.apart; }
  if ($('lensnote')) $('lensnote').textContent = LENSES[state.lens].note;
  if ($('recipe')) $('recipe').innerHTML = recipe(state, hand()).map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('');
  if ($('r-past') && mount) { const o = new T.Object3D(); mount.pose(state, hand(), apart); mount.eye(o); $('r-past').textContent = Math.round(Math.abs(o.position.x) * 1000 - 259) + ' mm'; $('r-up').textContent = Math.round(o.position.y * 1000 - 783) + ' mm'; }
  document.querySelectorAll('[data-preset]').forEach(b => { const p = preset(b.dataset.preset); b.setAttribute('aria-pressed', Object.keys(p).every(k => p[k] === state[k])); });
  document.querySelectorAll('[data-flag]').forEach(e => e.checked = state[e.dataset.flag]); document.querySelectorAll('.seg input').forEach(e => e.checked = state[e.name] === e.value); document.querySelectorAll('ol [data-step]').forEach(e => e.setAttribute('aria-pressed', +e.dataset.step === state.step));
  if ($('stepname')) { $('stepname').textContent = state.step ? STEPS[state.step - 1][0] : 'All the parts'; $('stepcount').textContent = state.step ? `Step ${state.step} of ${STEPS.length}` : 'Press the right arrow to start'; }
  document.querySelector('main').style.setProperty('--shape', 1 / aspect()); frameInset();
}
function changed(what) { if (what !== 'view') poseDirty = lensDirty = true; readouts(); ask(); window.claude?.hot?.snapshot(() => state); }
const HINTS = {seat: touch ? 'Drag to turn, pinch to zoom' : 'Drag to turn, scroll to zoom', mount: '', lens: '', car: touch ? 'Drag to look round, pinch to zoom' : 'Drag to look round, scroll to zoom', build: ''}, seenHint = new Set();
function setMode(m, now) {
  if (!['seat', 'mount', 'lens', 'car', 'build'].includes(m)) m = 'seat'; const was = state.mode; if (was !== m && !(m === 'lens' && was === 'car') && !(m === 'car' && was === 'lens')) setDrive(false); state.mode = m; if (m === 'mount') state.fitted = true;
  document.querySelector('main').dataset.mode = m; $('body').innerHTML = panel(m); $('body').scrollTop = 0; $('dock').innerHTML = dock(m, state.out); light(''); if (drive.on) { drive.on = false; setDrive(true); }
  document.querySelectorAll('#tabs a').forEach(a => a.hash === '#' + m ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  aim(); camera.near = m === 'car' ? .03 : .05; if (m !== 'car') camera.fov = 30; camera.updateProjectionMatrix();
  $('lead').textContent = {seat: 'Full size, taken from photographs.', mount: 'Clamped in the shoulder opening, with the camera out past the seat.', build: 'Ten printed parts and ordinary bolts.'}[m] || ''; $('map').hidden = !(m === 'lens' || m === 'car') || !outside;
  if (m === 'build' && was !== m) { state.step = 0; state.apart = 1; } if ($('credit') && outside) $('credit').textContent = outside.circuit.credit || '';
  if (mount && (was !== m || now)) { if (m === 'build') frameMount(BUILD(), now); else if (m !== 'lens') view({seat: 'threequarter', mount: 'mfront', car: state.out ? state.look in VIEWS.out ? state.look : 'around' : 'passenger'}[m], now || was === 'car' || was === 'lens'); }
  if (HINTS[m] && !seenHint.has(m) && mount) { seenHint.add(m); hint(HINTS[m]); } else hint(''); mapAt(); changed();
}
const BUILD = () => new T.Vector3(hand() * .52, .30, .80);
function playStep(k) { state.step = k; state.apart = 1; pose(); frameMount([2, 4, 5].includes(k) ? new T.Vector3(hand() * .75, .32, -.7) : BUILD(), false, k ? p => p.step === k || p.step === k - 1 : null); changed(); if (still.matches) { state.apart = k ? 0 : 1; return changed(); } if (k) setTimeout(() => { if (state.step !== k) return; tween = {t: 0, ms: 1300, go: e => { state.apart = 1 - e; poseDirty = true; readouts(); }, end: () => changed()}; ask(); }, 800); }
const setValue = (k, v) => { state[k] = v; if (k === 'slide' || k === 'lap') setCar(); if (k === 'lap') { drive.v = 0; mapAt(); } changed(); };
document.addEventListener('input', e => { const k = e.target.dataset?.value; if (!k) return; if (k === 'lap') { setDrive(false); clearTimeout(sliding); sliding = setTimeout(() => { sliding = 0; lensDirty = true; ask(); }, 220); } if (JOINTS[k]) light(k); setValue(k, +e.target.value); });
document.addEventListener('change', e => { const t = e.target; if (t.dataset.flag) { state[t.dataset.flag] = t.checked; hint(''); changed(); } else if (t.type === 'radio') { const was = state[t.name]; state[t.name] = t.value; if (t.name === 'car' && was !== t.value) { state.pan = -state.pan; setCar(); if (state.mode !== 'lens') view(state.look || {mount: 'mfront', car: state.out ? 'around' : 'passenger'}[state.mode], true); mapAt(); } if (t.name === 'shape') size(); changed(); } });
document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return; const d = b.dataset; if (d.where) where(d.where === 'out'); if (d.view) view(d.view); if (d.preset) { Object.assign(state, preset(d.preset)); light(''); changed(); }
  if (d.nudge) { const i = $('s-' + d.nudge), v = Math.min(+i.max, Math.max(+i.min, +(state[d.nudge] + +d.by).toFixed(2))); if (JOINTS[d.nudge]) light(d.nudge); setValue(d.nudge, v); }
  if (d.step) playStep(+d.step === state.step ? 0 : +d.step); if (d.stepby) { const k = (state.step + +d.stepby + STEPS.length + 1) % (STEPS.length + 1); playStep(k); document.querySelector(`[data-step="${k}"]`)?.scrollIntoView({block: 'nearest', behavior: still.matches ? 'auto' : 'smooth'}); } if (b.id === 'play') setDrive(!drive.on); if (b.id === 'inset') location.hash = 'lens';
});
$('body').addEventListener('pointerover', e => { if (touch) return; const k = e.target.closest('.slide')?.dataset.k; light(JOINTS[k] ? k : ''); }); $('body').addEventListener('focusin', e => { const k = e.target.closest('.slide')?.dataset.k; if (JOINTS[k]) light(k); });
addEventListener('hashchange', () => setMode(location.hash.slice(1)));
document.addEventListener('visibilitychange', () => { if (document.hidden) setDrive(false); });

// ---------- start
async function start(saved) {
  if (saved && saved.mode) Object.assign(state, saved, {spin: false});
  setMode(location.hash.slice(1) || state.mode, true);
  try {
    const tex = new T.TextureLoader(), aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy()), mats = seatMaterials(tex, aniso);
    studio = studioEnv(renderer);
    const [g, m] = await Promise.all([load('seat', true), load('mount', true)]);
    dress(g, mats); seat = g.scene; scene.add(seat); mount = buildMount(m, mountMaterial()); scene.add(mount.outer);
    pose(); show(false); await renderer.compileAsync(scene, camera); $('wait').remove(); if (!inCar()) setMode(state.mode, true); else { $('stage').insertAdjacentHTML('beforeend', '<div id="wait"><p>Loading the car and the circuit</p></div>'); }
    document.documentElement.dataset.seat = '1'; changed();
    const [c, o, dr, out, gi] = await Promise.all([load('cabin'), load('other'), load('driver'), buildOutside(renderer), fetch('assets/light.bin').then(r => { if (!r.ok) throw Error('light ' + r.status); return r.arrayBuffer(); }), ...['500 24px Figtree', '600 24px Figtree', 'italic 700 24px Saira'].map(f => document.fonts.load(f).catch(() => 0))]);
    outside = out;
    cabinMat = cabinMaterials(tex, aniso); dress(c, cabinMat); for (const n of [...c.scene.children]) part[n.name] = n; cabin = new T.Group(); body = new T.Group();
    for (const k of ['cabin', 'roof', 'rear', 'outer', 'mirror']) body.add(part[k]); part.wheel.userData.x = part.wheel.position.x; part.rim.position.sub(new T.Vector3(0, .716, .645)); spinner.add(part.rim); figure = await buildDriver(dr, {aniso, belt: twin(cabinMat.belt), live: LIVE});
    if (part.centre) cabin.add(part.centre); cabin.add(body, part.wheel, spinner, figure.root);
    dress(o, mats); other = o.scene; scene.add(cabin, other); drive.parts = [part.rim, figure.root]; part.rim.traverse(n => n.layers.enable(LIVE)); block = figure.hide([other, part.centre, part.cabin, part.wheel]); scene.add(block);
    hole = new T.MeshBasicMaterial({color: 0, opacity: 0, transparent: true, blending: 0}); body.traverse(n => { if (n.isMesh && n.material === cabinMat.mirror) { n.material = n.userData.live = n.parent === part.mirror || n === part.mirror ? outside.inner : outside.door; n.castShadow = false; n.layers.enable(GLASS); mirrors.push(n); } });
    light_ = buildLight(renderer, gi); sun.color.setRGB(...light_.sun, T.LinearSRGBColorSpace); lightState.K_.value.set(...LIFT); lens = buildLens(renderer, W0 * sharp > 1500 ? 1536 : W0 < 640 ? 768 : 1024); map(); $('wait')?.remove(); setCar(); $('map').hidden = !inCar(); if ($('credit')) $('credit').textContent = outside.circuit.credit || ''; if (inCar()) setMode(state.mode, true); mapAt(); changed(); document.documentElement.dataset.ready = '1';
    load('car').then(e => {   // the bodywork comes last: nothing else waits for it
      for (const [k, rear] of [['x_plate_f', 0], ['x_plate_r', 1]]) if (cabinMat[k]) { cabinMat[k].map = plate(rear, aniso); cabinMat[k].color.setScalar(1); }
      const sh = cabinMat.x_shade, sb = sh.onBeforeCompile; sh.onBeforeCompile = s => { sb(s); s.vertexShader = s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  { float q_ = mvPosition.z + min( .10, - mvPosition.z * .02 ); gl_Position.z = ( projectionMatrix[2][2] * q_ + projectionMatrix[3][2] ) * gl_Position.w / - q_; }'); };      // the road is not quite flat: the shadow lies on its bumps, not under them
      dress(e, cabinMat); const g = new T.Group(); for (const n of [...e.scene.children]) { if (/^wheel_[lr]$/.test(n.name)) continue; g.add(n); part['x_' + n.name] = n; }
      g.traverse(n => { if (!n.isMesh) return; n.userData.x = 1; n.receiveShadow = !n.material.userData.noShadow || n.material.name === 'x_shade'; if (n.material === cabinMat.x_mirror) { n.material = n.userData.live = outside.door; n.castShadow = false; n.layers.enable(GLASS); mirrors.push(n); n.updateWorldMatrix(true, false); n.userData.m = n.matrixWorld.clone(); doorGlass.push(n); } });
      g.updateMatrixWorld(true); part.x_shell.traverse(n => n.isMesh && n.material !== cabinMat.x_void && topFirst(n)); cabin.add(g); part.rear?.traverse(n => { if (n.isMesh && n.material === cabinMat.glass) n.visible = false; }); wheels = buildWheels(part, cabinMat.x_tyre); tyreMaps(aniso); tyreState.ready = () => ask(); ext = g; mask.collect(scene); fullAt = cast = ''; sides(hand()); wheel(0); aimMirrors(hand()); if (state.mode === 'car' && state.out) view(state.look || 'around', true); changed(); document.documentElement.dataset.car = '1';
    }).catch(e => console.error(e));
  } catch (e) { console.error(e); const w = $('wait'); if (w) w.innerHTML = '<p>The 3D model could not load. Reload the page to try again.</p>'; }
}
canvas.addEventListener('webglcontextrestored', () => { poseDirty = lensDirty = true; ask(); });
window.viewer = {get ext() { return ext; }, get wheels() { return wheels; }, outCam, sun, state, renderer, scene, camera, controls, part, drive, changed, setMode, view, render, ask, setDrive, roll, pose, show, get frames() { return frames; }, get mount() { return mount; }, get lens() { return lens; }, get outside() { return outside; }, get mat() { return cabinMat; }, get seats() { return [seat, other]; }, set(o) { Object.assign(state, o); setCar(); changed(); },
  peek(e, t, f, h) { state.car = h; setCar(); pose(); show(true); shine(); shootMirror(); outside.mirrors(); const c = new T.PerspectiveCamera(f, W0 / H0, .02, 30), d = new T.PerspectiveCamera(f, W0 / H0, .3, 6000); for (const q of [c, d]) { q.position.copy(W(...e)); q.lookAt(W(...t)); q.updateMatrixWorld(); } c.layers.enable(LIVE); d.layers.enable(GRASS); renderer.setScissorTest(false); const k = renderer.getPixelRatio(); picture.begin(W0 * k, H0 * k); renderer.render(outside.scene, d); renderer.clearDepth(); renderer.render(scene, c); picture.end(() => renderer.setViewport(0, 0, W0, H0)); }, get light() { return light_; }, picture, U: lightState};
if (window.claude?.hot?.ready) window.claude.hot.ready(start); else start(window.claude?.hot?.data);
