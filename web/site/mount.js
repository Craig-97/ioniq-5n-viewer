// The camera mount: real joints, real click sizes, and how the parts come apart.
// Part axes: X outward along the arm, Y rearward along the clamp bolt, Z up, in mm. toThree() maps them to three.js axes in metres.
import {Group, Vector3, Matrix4, Quaternion, Object3D} from './vendor/three.min.js';
const mm = .001, RAD = Math.PI / 180;
export const toThree = (x, y, z) => new Vector3(x * mm, z * mm, -y * mm);

export const JOINTS = {
  height: {min: -9, max: 54, step: 9, unit: '°'},
  length: {min: 0, max: 60, step: 5, unit: ' mm'},
  level: {min: -27, max: 27, step: 9, unit: '°'},
  pan: {min: -90, max: 90, step: 10, unit: '°'},
  tilt: {min: -45, max: 45, step: 1, unit: '°'},
};

// step: when it goes on. part: file it comes from. at/up: place and direction in its parent's axes. out: which way it comes apart, mm.
export const PARTS = [
  {id: 'front_plate', in: 'root', step: 1, out: [0, -120, 0], label: 'Front plate'},
  {id: 'front_pad', in: 'root', step: 1, out: [0, -70, 0], label: 'Front pad'},
  {id: 'front_washer', mesh: 'washer_m8', in: 'root', at: [0, -51, 0], up: [0, -1, 0], step: 1, out: [0, -158, 0]},
  {id: 'clamp_bolt', mesh: 'bolt_m8', in: 'root', at: [0, -52.6, 0], up: [0, -1, 0], step: 1, out: [0, -250, 0], label: 'M8 × 80 clamp bolt'},
  {id: 'rear_pad', in: 'root', step: 2, out: [0, 45, 0], label: 'Rear pad'},
  {id: 'rear_plate', in: 'root', step: 2, out: [0, 95, 0], label: 'Rear plate'},
  {id: 'clamp_nut', mesh: 'nut_m8', in: 'root', at: [0, 1.1, 0], up: [0, 1, 0], step: 2, out: [0, 122, 0], label: 'M8 nut, trapped'},
  {id: 'arm', in: 'arm', step: 3, label: 'Arm'},
  {id: 'lock_washer', mesh: 'washer_m8', in: 'arm', at: [0, 9.5, 0], up: [0, 1, 0], step: 3, out: [0, 38, 0]},
  {id: 'lock_nut', mesh: 'nut_m8', in: 'arm', at: [0, 11.1, 0], up: [0, 1, 0], step: 3, out: [0, 56, 0]},
  {id: 'knob', in: 'arm', at: [0, 11.4, 0], step: 3, out: [0, 78, 0], label: 'Locking knob'},
  {id: 'slider', in: 'slider', step: 4, label: 'Slider'},
  {id: 'clamp_bar', in: 'arm', at: [112, 0, 0], step: 4, out: [30, -66, 0], label: 'Clamp cap'},
  {id: 'arm_nut_1', mesh: 'nut_m5', in: 'arm', at: [112, -3.8, 22.9], up: [0, -1, 0], step: 4, out: [30, -92, 0]},
  {id: 'arm_nut_2', mesh: 'nut_m5', in: 'arm', at: [112, -3.8, -22.9], up: [0, -1, 0], step: 4, out: [30, -92, 0]},
  {id: 'arm_bolt_1', mesh: 'bolt_m5_30', in: 'arm', at: [112, 22, 22.9], up: [0, 1, 0], step: 4, out: [0, 42, 0]},
  {id: 'arm_bolt_2', mesh: 'bolt_m5_30', in: 'arm', at: [112, 22, -22.9], up: [0, 1, 0], step: 4, out: [0, 42, 0], label: 'Two M5 × 30 bolts'},
  {id: 'head', in: 'head', step: 5, label: 'Swivel head'},
  {id: 'wrist_nut', mesh: 'nut_m6', in: 'head', at: [0, -8.25, 0], up: [0, -1, 0], step: 5, out: [42, 0, 0]},
  {id: 'wrist_bolt', mesh: 'bolt_m6', in: 'slider', at: [0, 12.6, 0], up: [0, 1, 0], step: 5, out: [0, 58, 0], label: 'M6 × 30 bolt'},
  {id: 'fork', in: 'fork', step: 6, label: 'Camera fork'},
  {id: 'pan_nut', mesh: 'nut_m5', in: 'fork', at: [0, 0, 4], up: [0, 0, 1], step: 6, out: [0, 36, 0]},
  {id: 'pan_bolt', mesh: 'bolt_m5_30', in: 'head', at: [0, -22.5, 4], up: [0, 0, -1], step: 6, out: [0, 0, -62], label: 'M5 × 30 bolt'},
  {id: 'camera', in: 'camera', step: 7, label: 'Osmo Action 4'},
  {id: 'hinge_nut', mesh: 'nut_m5', in: 'fork', at: [7.4, 8, 22.5], up: [1, 0, 0], step: 7, out: [30, 0, 0]},
  {id: 'thumbscrew', in: 'fork', at: [-7.8, 8, 22.5], up: [-1, 0, 0], step: 7, out: [-44, 0, 0], label: 'Thumbscrew'},
];
// how far each moving section stands off its parent when apart
const APART = {arm: [0, 165, 0], slider: [118, -44, 0], head: [0, -74, 0], fork: [0, 0, 46], camera: [0, 0, 52]};
const SECTION_STEP = {arm: 3, slider: 4, head: 5, fork: 6, camera: 7};
const ROOT = {x: [.972828, .012502, .231193], y: [0, .998541, -.053996], z: [-.23153, .052529, .971408], at: [.121263, .782337, -.232634]};
const UP = new Vector3(0, 1, 0);

export function buildMount(gltf, material) {
  const mesh = {}; gltf.scene.traverse(o => { if (o.isMesh) mesh[o.name] = o; });
  const outer = new Group(), node = {root: new Group()};
  node.root.matrixAutoUpdate = false;
  node.root.matrix.makeBasis(new Vector3(...ROOT.x), new Vector3(...ROOT.y), new Vector3(...ROOT.z)).setPosition(...ROOT.at);
  outer.add(node.root);
  let parent = node.root;
  for (const k of ['arm', 'slider', 'head', 'fork', 'camera']) { node[k] = new Group(); parent.add(node[k]); parent = node[k]; }
  const items = {};
  for (const p of PARTS) {
    const src = mesh[p.mesh || p.id], holder = new Group(), flip = new Group(), m = src.clone();
    m.material = material(p.mesh || p.id); m.castShadow = m.receiveShadow = true;
    flip.add(m); holder.add(flip); node[p.in].add(holder);
    if (p.up && p.mesh || p.id === 'thumbscrew') flip.quaternion.setFromUnitVectors(UP, toThree(...p.up).normalize());
    items[p.id] = {p, holder, flip, mesh: m, base: toThree(...(p.at || [0, 0, 0])), out: toThree(...(p.out || [0, 0, 0]))};
  }
  const lens = new Object3D(); lens.position.copy(toThree(18.5, -20.5, 45)); lens.rotation.y = Math.PI; node.camera.add(lens);
  const base = {arm: [0, 9.5, 0], slider: [175, 0, 0], head: [0, -1.5, 0], fork: [0, -22.5, 23.3], camera: [0, 8, 22.5]};

  // hand: +1 opening on the car's left side of the seat (left-hand drive), -1 on its right (right-hand drive).
  // The whole mount is mirrored, then every part that is really the same part in both cars is mirrored back.
  function pose(s, hand, apart) {
    outer.scale.x = hand;
    const level = s.height + s.level * hand;
    const put = (k, extra = [0, 0, 0]) => { const a = apart(SECTION_STEP[k]); node[k].position.copy(toThree(...base[k].map((v, i) => v + extra[i] + APART[k][i] * a))); };
    put('arm'); put('slider', [s.length, 0, 0]); put('head'); put('fork'); put('camera');
    node.arm.rotation.z = s.height * RAD; node.head.rotation.z = -level * RAD;
    node.fork.rotation.y = -s.pan * hand * RAD; node.camera.rotation.x = -s.tilt * RAD;   // + is right, and up
    for (const it of Object.values(items)) {
      it.holder.position.copy(it.base).addScaledVector(it.out, apart(it.p.step));
      const k = it.p.id;
      if (hand < 0) it.holder.scale.set(...(k === 'arm' || k === 'slider' ? [1, -1, 1] : ['head', 'fork', 'camera'].includes(k) ? [-1, 1, 1] : [1, 1, 1]));
      else it.holder.scale.set(1, 1, 1);
      if (k === 'thumbscrew' || k === 'hinge_nut') { const q = hand; it.holder.position.x = (it.base.x + it.out.x * apart(it.p.step)) * q; it.flip.quaternion.setFromUnitVectors(UP, new Vector3(Math.sign(it.p.up[0]) * q, 0, 0)); }
    }
    lens.position.x = 18.5 * mm * hand;
  }
  // The lens as a proper (unmirrored) viewpoint in the world.
  function eye(out) {
    outer.updateWorldMatrix(true, true);
    const p = new Vector3().setFromMatrixPosition(lens.matrixWorld), q = new Matrix4().copy(lens.matrixWorld).elements;
    const f = new Vector3(-q[8], -q[9], -q[10]).normalize(), u = new Vector3(q[4], q[5], q[6]).normalize();
    const r = new Vector3().crossVectors(f, u).normalize(); u.crossVectors(r, f);
    out.position.copy(p); out.quaternion.setFromRotationMatrix(new Matrix4().makeBasis(r, u, f.negate())); return out;
  }
  return {outer, node, items, pose, eye, lens};
}
