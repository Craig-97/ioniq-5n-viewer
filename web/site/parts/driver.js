// The driver: a person in a race suit at the wheel. One skinned figure; the places of the bones for every steering angle were worked out beforehand (web/src/driver/figure.py),
// and shapes from the cloth simulation set the folds right at each angle in between. Nothing is solved while driving.
// Use: const d = await buildDriver(gltf, {aniso, belt}); cabin.add(d.root); d.side(h); d.bend(angle); d.show(on, fromTheEyes)
import * as T from '../vendor/three.min.js';
import {lightIn} from '../light.js';

const picture = async (g, i, srgb, aniso) => {
  const b = await createImageBitmap(new Blob([await g.parser.getDependency('bufferView', i)], {type: 'image/jpeg'}), {colorSpaceConversion: 'none'}), t = new T.CanvasTexture(b);
  t.flipY = false; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = aniso; return t;
};
// Both materials keep the slope of the surface in red and green. In blue: the kit's roughness.
const normals = extra => `
  vec3 px_ = texture2D( normalMap, vNormalMapUv ).xyz, mapN = vec3( px_.xy * 2. - 1., 0. ); ${extra}
  mapN.xy *= normalScale; mapN.z = sqrt( max( .04, 1. - dot( mapN.xy, mapN.xy ) ) ); normal = normalize( tbn * mapN );`;
// Cloth close up: stitched diamonds 9 mm apart in the padding and the weave itself; both fade out before they would flicker. At a flat angle the fibres catch a little light.
const CLOTH = `
  { vec2 q_ = vNormalMapUv * vColor.g * 4. / .0092, a_ = vec2( q_.x + q_.y, q_.x - q_.y ), w_ = fwidth( a_ ), s_ = fract( a_ ) * 2. - 1.; float f_ = 1. - smoothstep( .16, .5, max( w_.x, w_.y ) ); vec2 k_ = s_ * s_ * s_ * s_ * s_ * s_ * s_ * .11 * f_; mapN.xy += vec2( k_.x + k_.y, k_.x - k_.y );
    vec2 r_ = q_ * 9.2 / 1.1; float g_ = 1. - smoothstep( .12, .42, max( fwidth( r_.x ), fwidth( r_.y ) ) ); mapN.xy += .09 * g_ * vec2( sin( 6.2832 * ( r_.x + .5 * floor( r_.y ) ) ), sin( 6.2832 * r_.y ) ); }`;
const SHEEN = ` { float e_ = 1. - abs( dot( normal, normalize( vViewPosition ) ) ); diffuseColor.rgb *= 1. + .3 * e_ * e_ * e_; }`;

export async function buildDriver(g, {aniso = 4, belt, live = 2} = {}) {
  const X = g.parser.json.extras, root = new T.Group(), M = {}, pic = {}, bones = [];
  await Promise.all(Object.entries(X.pictures).map(async ([k, i]) => { pic[k] = await picture(g, i, k.endsWith('_c'), aniso); }));
  // cloth has no skin that shines: what is rough gives back little more than its own colour
  const make = (n, o, frag) => { const m = new T.MeshStandardMaterial({map: pic[n + '_c'], normalMap: pic[n + '_n'], side: T.DoubleSide, ...o}); m.name = n; m.userData.look = s => { s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_maps>', frag).replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n' + `{ float c_ = ${n === 'suit' ? '1.' : 'smoothstep( .6, .8, roughnessFactor )'}; material.specularColor *= 1. - .75 * c_; material.specularColorBlended *= 1. - .75 * c_; material.specularF90 *= 1. - .85 * c_; }`); }; return m; };
  M.suit = lightIn(make('suit', {roughness: .86, normalScale: new T.Vector2(1.45, 1.45)}, normals(CLOTH) + SHEEN), 'g', {studio: '', reach: .03});
  if (pic.kit_n) M.kit = lightIn(make('kit', {roughness: 1}, normals('')), 'g', {studio: '', reach: .03, extra: 'roughnessFactor = max( .045, texture2D( normalMap, vNormalMapUv ).b );'});
  for (const k in M) M[k].shadowSide = T.BackSide;      // closed forms: their far side throws the shadow, so that no step of the shadow picture shows on the lit side
  if (belt) M.belt = belt;
  const part = {}, skin = []; g.scene.updateMatrixWorld(true);
  g.scene.traverse(o => { if (o.isSkinnedMesh) skin.push(o); if (o.isBone) bones.push(o); });
  for (const o of skin) {
    part[o.name] = o; o.material = M[o.material.name] || M.suit; o.receiveShadow = true; o.castShadow = !o.name.startsWith('belt');      // webbing 1 mm thick would only darken itself
    o.layers.enable(live);
    o.boundingSphere = new T.Sphere(new T.Vector3(0, .55, .5), .95); if (o.name === 'head') o.boundingSphere.set(new T.Vector3(0, .98, .2), .3); root.add(o);
  }
  const order = skin[0].skeleton.bones; for (const b of order) root.add(b);
  const tab = (await g.parser.getDependency('accessor', X.table)).array, [a0, da, na] = X.angles, nb = X.bones, q = new T.Quaternion(), suit = part.suit, keys = X.shapes, inf = suit.morphTargetInfluences, whole = suit.geometry.index.count;
  // steering angle in radians as the page's bend() gets it: more than nothing = to the left
  function bend(a) {
    a = Math.min(Math.max(a, a0), a0 + da * (na - 1)); const f = (a - a0) / da, i = Math.min(na - 2, Math.floor(f)), t = f - i;
    for (let b = 0; b < nb; b++) {
      const p = (i * nb + b) * 7, r = p + nb * 7, o = order[b]; o.position.set(tab[p] + (tab[r] - tab[p]) * t, tab[p + 1] + (tab[r + 1] - tab[p + 1]) * t, tab[p + 2] + (tab[r + 2] - tab[p + 2]) * t);
      o.quaternion.set(tab[p + 3], tab[p + 4], tab[p + 5], tab[p + 6]).slerp(q.set(tab[r + 3], tab[r + 4], tab[r + 5], tab[r + 6]), t);
    }
    // between which two of the kept shapes: the one with the wheel straight is the mesh itself
    let lo = -9, hi = 9; for (const k of [...keys, 0]) { if (k <= a && k > lo) lo = k; if (k > a && k < hi) hi = k; } if (hi > 8) hi = lo; const u = hi > lo ? (a - lo) / (hi - lo) : 0;
    for (let k = 0; k < keys.length; k++) inf[k] = keys[k] === lo ? 1 - u : keys[k] === hi ? u : 0;
  }
  let hand = 1;
  const on = (k, v) => { if (part[k]) part[k].visible = v; };
  const me = {root, part, parts: skin, materials: M, bend,
    side(h) { hand = h; root.position.x = h * me.x; on('belt_l', h > 0); on('belt_r', h < 0); }, x: .3716,
    // eyes: seen from the driver's own eyes, only sleeves and gloves are left
    show(v, eyes) { root.visible = v; for (const k of ['head', 'boots']) on(k, !eyes); on('belt_l', !eyes && hand > 0); on('belt_r', !eyes && hand < 0); suit.geometry.setDrawRange(0, eyes ? X.arms : whole); },
    // unseen, but still throwing its shadow: while the still parts of the cabin are being stored
    ghost(v) { for (const p of skin) p.material.colorWrite = p.material.depthWrite = !v; },
    // While driving, the moving things are drawn over a stored picture of the cabin. What stands in front of the driver must cut them off there: it is drawn along without colour, only its depth.
    // list: the solid things of the car, each becomes one mesh that follows it. Kept is only what can stand between a passenger's camera and the driver, on a grid of 3 mm.
    hide(list, grid = .003) {
      const all = new T.Group(), m = new T.MeshBasicMaterial({colorWrite: false}); m.side = T.DoubleSide; all.visible = false; me.blocked = 0;
      for (const top of list) {
        const at = new Map(), pos = [], ix = [], w = new T.Matrix4(), v = new T.Vector3(); top.updateWorldMatrix(true, true); const back = new T.Matrix4().copy(top.matrixWorld).invert();
        top.traverse(n => {
          if (!n.isMesh || n.material.transparent) return; const p = n.geometry.attributes.position, x = n.geometry.index; w.multiplyMatrices(back, n.matrixWorld); const id = new Int32Array(p.count);
          for (let i = 0; i < p.count; i++) {
            v.fromBufferAttribute(p, i).applyMatrix4(w); if (v.y > 1.08 || v.y < .1 || v.z < -.5 || v.z > 1.25 || Math.abs(v.x) > .64) { id[i] = -1; continue; }
            const a = Math.round(v.x / grid), b = Math.round(v.y / grid), c = Math.round(v.z / grid), k = ((a + 512) * 1024 + b + 256) * 1024 + c + 256; let q = at.get(k); if (q === undefined) { q = pos.length / 3; at.set(k, q); pos.push(v.x, v.y, v.z); } id[i] = q;
          }
          for (let i = 0; i < x.count; i += 3) { const a = id[x.getX(i)], b = id[x.getX(i + 1)], c = id[x.getX(i + 2)]; if (a >= 0 && b >= 0 && c >= 0 && a !== b && b !== c && c !== a) ix.push(a, b, c); }
        });
        if (!ix.length) continue; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(pos), 3)); g.setIndex(ix); g.computeBoundingSphere();
        const c = new T.Mesh(g, m); c.layers.set(live); c.renderOrder = -9; c.matrixAutoUpdate = false; c.userData.of = top; all.add(c); me.blocked += ix.length / 3;
      }
      all.updateMatrixWorld = () => { for (const c of all.children) c.matrixWorld.copy(c.userData.of.matrixWorld); }; return all;
    }};
  bend(0); return me;
}
