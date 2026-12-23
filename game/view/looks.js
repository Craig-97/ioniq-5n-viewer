// Materials, textures, light and the track outside.
import * as T from './vendor/three.min.js';
import {lightIn} from './light.js';
const BASE = new URL('../assets/', import.meta.url).href;
const lin = (r, g, b) => new T.Color().setRGB(r, g, b, T.LinearSRGBColorSpace);

// Baked occlusion sits in the vertex colour; it dims the room's light fully and lamps a little.
function useAO(m, direct = .3, floor = 0, car = {reach: .07, glow: .4}) {
  return lightIn(m, 'g', {...car, studio: `float seatAO = mix(${floor.toFixed(2)}, 1., near_);
        reflectedLight.indirectDiffuse *= seatAO; reflectedLight.indirectSpecular *= seatAO * seatAO;
        reflectedLight.directDiffuse *= mix(1., seatAO, ${direct.toFixed(2)}); reflectedLight.directSpecular *= mix(1., seatAO, ${direct.toFixed(2)});`});
}

export function seatMaterials(loader, aniso) {
  const tile = (file, size, srgb) => {
    const t = loader.load(BASE + file + '.jpg'); t.wrapS = t.wrapT = T.RepeatWrapping; t.flipY = false;
    // UVs are stored in mm / 2048, so a repeat of 2048 / tile size gives the weave its true scale.
    t.repeat.set(2048 / size[0], 2048 / size[1]); t.anisotropy = aniso; if (srgb) t.colorSpace = T.SRGBColorSpace; return t;
  };
  const L = [80, 80], A = [84, 75], std = (o, tone = 1.6) => useAO(new T.MeshStandardMaterial(o), .3, 0, {reach: .07, glow: .4, tone}), phy = o => useAO(new T.MeshPhysicalMaterial(o), .3, 0, {reach: .07, tone: 1.6});
  const n = k => new T.Vector2(k, k);
  return {
    leather: std({side: T.DoubleSide, map: tile('leather_basecolor', L, true), normalMap: tile('leather_normal', L), normalScale: n(.8), roughnessMap: tile('leather_roughness', L), roughness: 1}, 2.6),
    leather_rear: std({map: tile('leather_rear_basecolor', L, true), normalMap: tile('leather_rear_normal', L), normalScale: n(1), roughnessMap: tile('leather_rear_roughness', L), roughness: 1}, 2.6),
    alcantara: phy({side: T.DoubleSide, map: tile('alcantara_basecolor', A, true), normalMap: tile('alcantara_normal', A), normalScale: n(1), roughness: .95, sheen: .55, sheenRoughness: .4, sheenColor: lin(.30, .32, .36), specularIntensity: .35}),
    alcantara_plain: phy({map: tile('alcantara_plain_basecolor', A, true), normalMap: tile('alcantara_plain_normal', A), roughness: .95, sheen: .55, sheenRoughness: .4, sheenColor: lin(.30, .32, .36), specularIntensity: .35}),
    felt: std({color: lin(.012, .012, .0125), roughness: 1}),
    satin: std({color: lin(.27, .275, .29), metalness: 1, roughness: .33}, 1),
    gloss: std({color: lin(.005, .005, .0056), roughness: .14}),
    plate: std({color: lin(.0075, .0075, .0085), roughness: .2}),
    logo_white: std({color: lin(.6, .6, .6), emissive: lin(.86, .93, 1), emissiveIntensity: 1.5, roughness: .3}, 1),
    logo_red: std({color: lin(.6, .01, .015), emissive: lin(1, .004, .008), emissiveIntensity: .7, roughness: .3}, 1),
    badge: std({color: lin(.74, .75, .77), metalness: .55, roughness: .34}, 1),
    plastic: std({color: lin(.0135, .0137, .0142), roughness: .55}),
    steel: std({color: lin(.028, .028, .03), metalness: .35, roughness: .36}),
    press_red: std({color: lin(.8, .045, .018), roughness: .36}, 1),
    thread_blue: std({color: lin(.27, .52, .8), roughness: .55}, 1),
    thread_dark: std({color: lin(.03, .031, .034), roughness: .6}),
  };
}

export function mountMaterial() {
  const std = o => useAO(new T.MeshStandardMaterial(o));
  // printed parts get faint layer lines, 0.2 mm apart in real size
  const grey = std({color: lin(.024, .026, .029), roughness: .6}), blue = std({color: lin(.05, .19, .47), roughness: .48});
  const steel = std({color: lin(.55, .56, .58), metalness: 1, roughness: .32}), rubber = std({color: lin(.02, .02, .021), roughness: .95}), cam = std({color: lin(.018, .019, .021), roughness: .5});
  const by = {front_plate: grey, rear_plate: grey, arm: grey, slider: grey, head: grey, front_pad: rubber, rear_pad: rubber, clamp_bar: blue, fork: blue, knob: blue, thumbscrew: blue, camera: cam};
  return name => by[name] || steel;
}

function screen(draw, w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.wrapS = T.RepeatWrapping; t.flipY = false; t.anisotropy = 4; return t; }
export function cabinMaterials() {
  const std = o => useAO(new T.MeshStandardMaterial(o), .2, .34), k = (v, r, o = {}) => std({color: lin(v, v * 1.01, v * 1.05), roughness: r, ...o});
  const gauge = screen((c, w, h) => {
    c.fillStyle = '#04060a'; c.fillRect(0, 0, w, h); c.strokeStyle = '#4fb4ee'; c.lineWidth = 7; c.beginPath(); c.arc(w / 2, h * .62, h * .5, Math.PI * .86, Math.PI * 2.14); c.stroke();
    c.strokeStyle = '#ff4034'; c.beginPath(); c.arc(w / 2, h * .62, h * .5, Math.PI * .86, Math.PI * 1.62); c.stroke();
    c.fillStyle = '#fff'; c.textAlign = 'center'; c.font = '700 120px sans-serif'; c.fillText('128', w / 2, h * .72); c.font = '400 30px sans-serif'; c.fillText('km/h', w / 2, h * .86);
    c.textAlign = 'left'; c.fillStyle = '#dfe9f5'; c.font = '400 26px sans-serif'; c.fillText('Motor temp.', 40, 80); c.font = '600 54px sans-serif'; c.fillText('46°', 40, 140); c.fillText('48°', 40, 210);
    c.strokeStyle = '#5a6675'; c.lineWidth = 3; for (const r of [38, 72]) { c.beginPath(); c.arc(w - 130, h * .5, r, 0, 7); c.stroke(); } c.fillStyle = '#ff4034'; c.beginPath(); c.arc(w - 112, h * .5 + 18, 9, 0, 7); c.fill();
  }, 1024, 386), nav = screen((c, w, h) => {
    c.fillStyle = '#0a0d13'; c.fillRect(0, 0, w, h); c.fillStyle = '#141a24'; c.fillRect(20, 60, 270, h - 120); c.fillRect(310, 60, 400, h - 120); const g = c.createLinearGradient(730, 0, w, h); g.addColorStop(0, '#231019'); g.addColorStop(1, '#8c1a1c'); c.fillStyle = g; c.fillRect(730, 60, w - 750, h - 120);
    c.fillStyle = '#dfe9f5'; c.font = '400 26px sans-serif'; ['Torque split', 'Pedal', 'Race', 'Drift'].forEach((t, i) => { c.fillText(t, 40, 110 + i * 54); c.fillStyle = i ? '#46505f' : '#57a7f0'; c.beginPath(); c.roundRect(222, 90 + i * 54, 50, 26, 13); c.fill(); c.fillStyle = '#dfe9f5'; });
    c.strokeStyle = '#7f8da0'; c.lineWidth = 9; c.beginPath(); c.moveTo(370, 250); c.bezierCurveTo(330, 60, 520, 70, 520, 170); c.bezierCurveTo(520, 250, 690, 60, 670, 220); c.bezierCurveTo(660, 300, 420, 300, 370, 250); c.stroke(); c.fillStyle = '#ff4034'; c.beginPath(); c.arc(520, 170, 13, 0, 7); c.fill();
    c.fillStyle = '#fff'; c.font = '600 44px sans-serif'; c.fillText('1:42.78', 762, 260); c.font = '400 24px sans-serif'; c.fillText('Lap time', 764, 210);
  }, 1024, 386), climate = screen((c, w, h) => {
    c.fillStyle = '#05070a'; c.fillRect(0, 0, w, h); c.fillStyle = '#cfe0f2'; c.font = '600 44px sans-serif'; c.fillText('21.0', 70, 74); c.textAlign = 'right'; c.fillText('21.0', w - 40, 74); c.textAlign = 'center'; c.font = '400 26px sans-serif'; ['Auto', 'A/C', 'Fan', 'Front', 'Rear'].forEach((t, i) => c.fillText(t, 320 + i * 120, 68));
    c.strokeStyle = '#ff4034'; c.lineWidth = 4;
  }, 1024, 112);
  const lit = t => new T.MeshBasicMaterial({map: t, toneMapped: false, color: new T.Color(.8, .8, .8)});
  const m = {
    soft: k(.030, .74), hard: k(.022, .6), gloss: k(.008, .18), carpet: k(.018, 1), doorinsert: k(.040, .85), headliner: k(.075, .98), headliner2: k(.095, .95), pillar: k(.070, .9),
    belt: k(.010, .7), wheel: k(.014, .5), satin: std({color: lin(.32, .33, .35), metalness: 1, roughness: .34}), press_red: std({color: lin(.72, .03, .02), roughness: .4}), pblue: std({color: lin(.12, .36, .74), roughness: .4}),
    logo_white: std({color: lin(.8, .82, .86), roughness: .3}), logo_red: std({color: lin(.7, .01, .02), roughness: .3}),
    suit: std({color: lin(.045, .10, .20), roughness: .85}), glove: k(.02, .8), helmet: std({color: lin(.62, .64, .68), roughness: .22}), visor: k(.004, .06),
    hood: std({color: lin(.20, .40, .66), metalness: .25, roughness: .5}),
    mirror: new T.MeshStandardMaterial({color: lin(.62, .68, .74), metalness: 1, roughness: .05}),
    glass: new T.MeshBasicMaterial({color: 0xbfd6e6, transparent: true, opacity: .05, depthWrite: false, side: T.DoubleSide}),
    screen_gauge: lit(gauge), screen_nav: lit(nav), screen_climate: lit(climate),
  };
  m.gloss_roof = m.gloss.clone(); m.hard_roof = m.hard.clone(); for (const k of ['gloss_roof', 'hard_roof']) useAO(m[k], .2, .34);
  m.flipScreens = f => { for (const t of [gauge, nav, climate]) { t.repeat.x = f ? -1 : 1; t.offset.x = f ? 1 : 0; } };
  return m;
}

const box = (g, c, i, s, p, look) => { const m = new T.Mesh(g, new T.MeshBasicMaterial({color: new T.Color(...c).multiplyScalar(i), side: T.DoubleSide})); m.scale.set(...s, 1); m.position.set(...p); m.lookAt(...look); return m; };
// The studio: the same softboxes as the Blender renders, baked into one reflection map.
export function studioEnv(renderer) {
  const s = new T.Scene(), g = new T.PlaneGeometry(1, 1); s.background = new T.Color(.12, .125, .135);
  s.add(box(g, [1, .985, .96], 9, [2.4, 1.7], [2.2, 2.8, 2.8], [0, .5, 0]), box(g, [.92, .96, 1], 4.2, [2.6, 2.6], [-3.2, 1.6, 1.9], [0, .6, 0]), box(g, [1, 1, 1], 9, [.8, 3.2], [0, 3.6, -.4], [0, 0, 0]),
    box(g, [.9, .95, 1], 7, [1.1, 2.6], [-2.4, 1.6, -2.7], [0, .7, 0]), box(g, [1, .98, .95], 6, [1.1, 2.4], [2.6, 1.4, -2.6], [0, .7, 0]), box(g, [.5, .52, .56], 1, [9, 9], [0, -.4, 0], [0, 5, .001]));
  const p = new T.PMREMGenerator(renderer), t = p.fromScene(s, .02, .1, 30).texture; p.dispose(); return t;
}

function rnd(seed) { return () => (seed = (seed * 16807) % 2147483647) / 2147483647; }
// A generic race track seen through the windows. Car faces +z; y = 0 is the cabin floor.
export function track(forLight = false) {   // forLight: a plainer copy that only lights the cabin
  const g = new T.Group(), GY = -.34, r = rnd(7);
  const sky = new T.Mesh(new T.SphereGeometry(900, 32, 16), new T.ShaderMaterial({side: T.BackSide, depthWrite: false, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 d;void main(){vec3 n=normalize(d);float h=max(n.y,0.);vec3 c=mix(vec3(.62,.76,.90),vec3(.10,.27,.60),pow(h,.5));c+=vec3(1.,.9,.7)*(pow(max(dot(n,normalize(vec3(.85,.62,.50))),0.),1800.)*9.+pow(max(dot(n,normalize(vec3(.85,.62,.50))),0.),40.)*.16);c=n.y<0.?vec3(.09,.12,.05):c;gl_FragColor=vec4(c*1.15,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}'}));
  g.add(sky);
  const noise = (a, b, n, w = 256) => { const c = document.createElement('canvas'); c.width = c.height = w; const x = c.getContext('2d'); x.fillStyle = a; x.fillRect(0, 0, w, w); for (let i = 0; i < n; i++) { x.fillStyle = b[i % b.length]; x.globalAlpha = .12 + r() * .25; x.fillRect(r() * w, r() * w, 1 + r() * 3, 1 + r() * 5); } const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
  const grass = new T.MeshBasicMaterial({map: noise('#5d7a37', ['#3f5a24', '#7d9447', '#8c9a52'], 5000)}); grass.map.repeat.set(160, 160);
  const ground = new T.Mesh(new T.CircleGeometry(880, 48), grass); ground.rotation.x = -Math.PI / 2; ground.position.y = GY - .05; g.add(ground);
  if (forLight) { ground.material = new T.MeshBasicMaterial({color: 0x6c6d68}); sky.material = new T.ShaderMaterial({side: T.BackSide, vertexShader: sky.material.vertexShader, fragmentShader: 'varying vec3 d;void main(){vec3 n=normalize(d);float h=max(n.y,0.);vec3 c=mix(vec3(.95,.97,1.),vec3(.62,.72,.88),pow(h,.6));gl_FragColor=vec4(c*1.1,1.);}'}); g.traverse(o => o.frustumCulled = false); return g; }
  // centre line of the road: straight, then a long right-hand bend
  const line = []; for (let i = -10; i <= 120; i++) { const s = i * 3, t = Math.max(0, s - 45); line.push([-(t * t) / 520, s, Math.atan2(-2 * t / 520, 1)]); }
  const strip = (a, b, y, mat, uv) => { const p = [], u = [], x = []; line.forEach(([cx, cz, an], i) => { for (const o of [a, b]) { p.push(cx + Math.cos(an) * o, y, cz - Math.sin(an) * o); u.push(uv === 'k' ? (o === a ? 0 : 1) : o / 6, i * 3 / (uv === 'k' ? 4 : 6)); } if (i) { const q = i * 2; x.push(q - 2, q, q - 1, q - 1, q, q + 1); } }); const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(p, 3)); G.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); G.setIndex(x); mat.side = T.DoubleSide; g.add(new T.Mesh(G, mat)); };
  strip(-6, 6, GY, new T.MeshBasicMaterial({map: noise('#6d7075', ['#55585d', '#84878c', '#4a4c50'], 6000)}));
  strip(5.4, 5.55, GY + .012, new T.MeshBasicMaterial({color: 0xe9ebee})); strip(-5.55, -5.4, GY + .012, new T.MeshBasicMaterial({color: 0xe9ebee}));
  const kc = document.createElement('canvas'); kc.width = 4; kc.height = 64; const kx = kc.getContext('2d'); kx.fillStyle = '#e8e9ea'; kx.fillRect(0, 0, 4, 64); kx.fillStyle = '#c4242b'; kx.fillRect(0, 0, 4, 32); const kt = new T.CanvasTexture(kc); kt.wrapT = T.RepeatWrapping; kt.colorSpace = T.SRGBColorSpace; kt.anisotropy = 8; const km = new T.MeshBasicMaterial({map: kt});
  strip(6, 7.1, GY + .02, km, 'k'); strip(-7.1, -6, GY + .02, km, 'k');
  // barrier and trees
  const steel = new T.MeshBasicMaterial({color: 0xaab2ba}), dark = new T.MeshBasicMaterial({color: 0x7f868e});
  for (const [a, y0, y1, m] of [[17, .35, .62, steel], [17.03, .62, .72, dark], [-17, .35, .62, steel], [-17.03, .62, .72, dark]]) { const p = [], x = []; line.forEach(([cx, cz, an], i) => { for (const y of [y0, y1]) p.push(cx + Math.cos(an) * a, GY + y, cz - Math.sin(an) * a); if (i) { const q = i * 2; x.push(q - 2, q, q - 1, q - 1, q, q + 1); } }); const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(p, 3)); G.setIndex(x); m.side = T.DoubleSide; g.add(new T.Mesh(G, m)); }
  const crown = new T.SphereGeometry(1, 14, 10), cp = crown.attributes.position, cc = [];
  for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), y = cp.getY(i), z = cp.getZ(i), n = 1 + .13 * Math.sin(x * 7 + z * 5) * Math.sin(y * 6 + 1) + .09 * Math.sin(x * 15 + y * 11) * Math.sin(z * 14); cp.setXYZ(i, x * n, y * n * (y < 0 ? .75 : 1.1), z * n); const s = .55 + .45 * Math.max(0, .5 + y * .6 + x * .25) + (n - 1) * 1.6; cc.push(s, s, s * .92); }
  crown.setAttribute('color', new T.Float32BufferAttribute(cc, 3));
  const tree = new T.InstancedMesh(crown, new T.MeshBasicMaterial({vertexColors: true}), 420), M = new T.Matrix4(), q = new T.Quaternion(), C = new T.Color();
  for (let i = 0; i < 420; i++) { const l = line[Math.floor(r() * line.length)], side = r() < .5 ? -1 : 1, o = side * (24 + r() * 46), h = 2.4 + r() * 3.4; M.compose(new T.Vector3(l[0] + Math.cos(l[2]) * o + (r() - .5) * 8, GY + h * .75, l[1] - Math.sin(l[2]) * o + (r() - .5) * 20), q, new T.Vector3(h * (.55 + r() * .35), h, h * (.55 + r() * .35))); tree.setMatrixAt(i, M); C.setHSL(.22 + r() * .08, .28 + r() * .18, .15 + r() * .12); tree.setColorAt(i, C); }
  g.add(tree);
  const hill = new T.InstancedMesh(new T.SphereGeometry(1, 24, 12), new T.MeshBasicMaterial(), 16); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, R = 620 + r() * 120; M.compose(new T.Vector3(Math.sin(a) * R, GY - 20, Math.cos(a) * R), q, new T.Vector3(170 + r() * 90, 60 + r() * 60, 170)); hill.setMatrixAt(i, M); C.setHSL(.40 + r() * .1, .16, .46 + r() * .08); hill.setColorAt(i, C); } g.add(hill);
  g.traverse(o => o.frustumCulled = false); return g;
}
