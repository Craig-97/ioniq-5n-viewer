// The four wheels: they roll, steer and stay on the road while the body leans over them. At speed the spokes melt into a see-through disc, as they do to the eye;
// drawn sharp they would seem to stand still or turn backwards.
import * as T from './vendor/three.min.js';
import {tyreGeometry, tyreState, AXIS} from './tyre.js';
const RADIUS = .363, X = new T.Vector3(1, 0, 0), Y = new T.Vector3(0, 1, 0), Q1 = new T.Quaternion(), Q2 = new T.Quaternion();
// radius, share of the circle covered by spokes, share of machined metal, how far out they stand (all metres), measured on the wheel model
const DISC = [[.055, .98, .32, .094], [.07, .75, .22, .092], [.08, .63, .19, .091], [.09, .30, .18, .106], [.11, .23, .14, .112], [.13, .19, .12, .116], [.15, .17, .11, .120], [.17, .15, .10, .124], [.18, .16, .11, .125], [.19, .27, .18, .126], [.21, .39, .19, .124], [.22, .46, .18, .123], [.23, .70, .17, .122], [.245, .84, .16, .121], [.25, 1, .17, .122], [.265, 1, .13, .1215], [.272, 1, .10, .122], [.281, 1, .20, .1345], [.2845, 1, .16, .1345]];
export function buildWheels(parts, rubber) {
  const tyres = [true, false].map(tyreGeometry);
  const list = [], blur = new T.MeshStandardMaterial({vertexColors: true, transparent: true, depthWrite: false, metalness: 0, roughness: .85, envMapIntensity: .6, side: T.DoubleSide}), v = new T.Vector3(), m = new T.Matrix4(); let turned = 0, fast = false;
  const disc = s => {
    const N = 48, P = [], C = [], A = [], I = []; DISC.forEach(([r, cov, cut, x], i) => { const c = (cut * .30 + (cov - cut) * .03) / cov; for (let k = 0; k <= N; k++) { const a = k / N * Math.PI * 2; P.push(s * x, Math.cos(a) * r, Math.sin(a) * r); A.push(s, 0, 0); C.push(c, c, c * 1.02, cov); if (i && k < N) { const q = i * (N + 1) + k, p = q - N - 1; I.push(p, q, p + 1, q, q + 1, p + 1); } } });
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(A, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C, 4)); g.setIndex(I); const o = new T.Mesh(g, blur); o.visible = false; o.receiveShadow = true; o.userData.x = 1; return o; };
  const shared = new Map();      // both wheels of a side use the same geometry
  const split = (o, n) => {      // [everything but the spokes, the spokes]
    if (shared.has(o.geometry.uuid)) return shared.get(o.geometry.uuid); const g = o.geometry, p = g.attributes.position, cut = /cut/.test(o.material.name), i = g.index.array, a = [], b = []; m.copy(n.matrixWorld).invert().multiply(o.matrixWorld);
    const in_ = k => { v.fromBufferAttribute(p, k).applyMatrix4(m); const r = Math.hypot(v.y, v.z); return r > .052 && (cut || r < .2475 || Math.abs(v.x) > .104) && Math.abs(v.x) > .05; };
    for (let t = 0; t < i.length; t += 3) (in_(i[t]) && in_(i[t + 1]) && in_(i[t + 2]) ? b : a).push(i[t], i[t + 1], i[t + 2]);
    const r = [a, b].map(q => { const h = new T.BufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(q); h.boundingSphere = g.boundingSphere?.clone() || null; return h; }); shared.set(g.uuid, r); return r; };
  for (const k of ['fl', 'fr', 'rl', 'rr']) {
    const n = parts['x_wheel_' + k]; if (!n) continue; n.updateMatrixWorld(true); const left = k[1] === 'l', tyre = new T.Mesh(tyres[left ? 0 : 1], rubber), axis = AXIS[left ? 0 : 1], sharp = [], d = disc(k[1] === 'l' ? 1 : -1), rims = []; n.traverse(o => { if (o.isMesh && /x_(rim|cut)$/.test(o.material.name)) rims.push(o); });
    for (const o of rims) { const [a, b] = split(o, n), q = new T.Mesh(b, o.material); q.position.copy(o.position); q.quaternion.copy(o.quaternion); q.scale.copy(o.scale); q.castShadow = o.castShadow; q.receiveShadow = o.receiveShadow; q.userData.x = 1; q.layers.mask = o.layers.mask; o.geometry = a; o.parent.add(q); sharp.push(q); }
    n.traverse(o => { if (o.isMesh && o.material.name === 'x_tyre') o.visible = false; }); tyre.castShadow = tyre.receiveShadow = true; tyre.userData.x = 1; n.add(tyre, d); list.push({n, p: n.position.clone(), front: k[0] === 'f', sharp, d, tyre, axis});
  }
  return {
    show(on) { for (const w of list) w.n.visible = on; },
    roll(metres, speed) { turned = (turned + metres / RADIUS) % (Math.PI * 2); const f = speed > 9; if (f !== fast) { fast = f; tyreState.fast_.value = f ? 1 : 0; for (const w of list) { w.d.visible = f; for (const o of w.sharp) o.visible = !f; } } },
    // tilt: the lean of the body over the road; centre: the point it leans about; at: where the car stands in the scene;
    // lift(x, z): how much higher the road is there than the plane the car stands on
    set(steer, tilt, centre, at, lift) { Q1.copy(tilt).invert(); for (const w of list) { w.n.position.copy(w.p).add(at).sub(centre); w.n.position.y += lift ? lift(w.n.position.x, w.n.position.z) : 0; w.n.position.applyQuaternion(Q1).add(centre).sub(at); w.n.quaternion.copy(Q1); if (w.front) w.n.quaternion.multiply(Q2.setFromAxisAngle(Y, steer)); w.n.quaternion.multiply(Q2.setFromAxisAngle(w.axis, turned)); w.tyre.quaternion.copy(Q2).invert(); } tyreState.turn_.value = turned / (Math.PI * 2); },
  };
}
