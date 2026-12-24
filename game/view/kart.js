// The kart's printed and worn skin (assets/kart_c.jpg, kart_p.jpg, drawn by src/cars/kart_print.py), and the player's own kart: drawn with full materials and shadows, with the driver of the car sitting in it.
import * as T from './vendor/three.min.js';
export const KARTPIC = {tKc: {value: null}, tKp: {value: null}}, CELL = k => ({plate: [1732, 4, 308, 292], digits: [4, 772, 1000, 150]}[k].map(x => (x / 2048).toFixed(6)).join());
export async function kartSkin(base, aniso) {
  if (KARTPIC.tKc.value) return KARTPIC; const L = new T.TextureLoader(); const [c, p] = await Promise.all(['kart_c.jpg', 'kart_p.jpg'].map(n => L.loadAsync(base + n))); for (const t of [c, p]) { t.flipY = false; t.anisotropy = aniso; } c.colorSpace = T.SRGBColorSpace; KARTPIC.tKc.value = c; KARTPIC.tKp.value = p; return KARTPIC;
}
// u: place in the print (nothing printed at 0); num: the number on the shield; own: the kart's colour. Gives back how much of the surface is the kart's own colour
export const SKIN = `uniform sampler2D tKc,tKp;uniform float num;
float kartSkin(vec2 u,vec3 own,vec3 P,inout vec3 b,inout float ro,inout vec3 N){if(u.x+u.y<.0004)return 0.;vec3 c=texture2D(tKc,u).rgb,q=texture2D(tKp,u).rgb;const vec4 A=vec4(${CELL('plate')}),D=vec4(${CELL('digits')});
vec2 k=(u-A.xy)/A.zw,gx=dFdx(u)/A.zw,gy=dFdy(u)/A.zw;if(k.x>0.&&k.y>0.&&k.x<1.&&k.y<1.){float two=step(9.5,num);vec2 z=vec2((k.x-.5)/.31+.5+.5*two,(k.y-.20)/.64);if(z.x>0.&&z.x<1.+two&&z.y>0.&&z.y<1.){float d=two>.5?(z.x<1.?floor(num/10.):mod(num,10.)):num,s=fract(z.x);vec2 m=vec2(D.z*.1/.31,D.w/.64);vec3 e=textureGrad(tKc,D.xy+vec2((d+clamp(s,.02,.98))*.1*D.z,z.y*D.w),gx*m,gy*m).rgb;c=mix(c,vec3(.80,.81,.82),smoothstep(.12,.45,e.r));}}
float l=c.g;vec3 t=own*min(1.,l*3.1)+(own*.55+vec3(.10))*max(0.,l-.32)*1.2;b=mix(c,t,q.r);ro=q.g;
vec3 dx=dFdx(P),dy=dFdy(P),r1=cross(dy,N),r2=cross(N,dx);float dt=dot(dx,r1),h=q.b;vec3 g=sign(dt)*(dFdx(h)*r1+dFdy(h)*r2)*.0011;N=normalize(max(abs(dt),1e-12)*N-g);return q.r;}
`;
// steering wheel (and in the simple drawing the driver's hands and forearms) turned about the column. at, HUB in the frame of the kart
export const HUB = [0, .621, .25], AX = [0, .38942, -.92106];
export function buildKart(scene, figure, skin) {
  const root = new T.Group(), part = {}, u = {...skin, num: {value: 1}, own: {value: new T.Color()}, rim: {value: 0}, hub: {value: new T.Vector3()}, k1: {value: 1}}; root.matrixAutoUpdate = false;
  const mat = body => { const m = new T.MeshPhysicalMaterial({color: 0xffffff, roughness: .5, metalness: 0, clearcoat: .5, clearcoatRoughness: .28, side: T.DoubleSide, vertexColors: true}); m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); if (!body) s.uniforms.rim = {value: 0};
    s.vertexShader = 'attribute vec4 mat_;varying vec4 vM_;varying vec2 vU_;varying vec3 vPk_;uniform float rim,k1;uniform vec3 hub;\n' + s.vertexShader.replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
      vec3 q_=position;if(rim!=0.){const vec3 AX=vec3(${AX.map(x => x.toFixed(5))});vec3 at=q_-hub;float h=dot(at,AX)*k1;if(h>-.045&&length(at)*k1<.21){float c=cos(rim),s=sin(rim);q_=hub+at*c+cross(AX,at)*s+AX*dot(at,AX)*(1.-c);objectNormal=objectNormal*c+cross(AX,objectNormal)*s+AX*dot(objectNormal,AX)*(1.-c);}}vM_=mat_;vU_=uv;`).replace('#include <begin_vertex>', 'vec3 transformed=q_;').replace('#include <fog_vertex>', '#include <fog_vertex>\nvPk_=-mvPosition.xyz;');
    s.fragmentShader = 'varying vec4 vM_;varying vec2 vU_;varying vec3 vPk_;uniform vec3 own;' + SKIN + s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb=mix(vColor.rgb*vColor.rgb,own,vM_.x);float pm_=vM_.x;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(vM_.z,.42,vM_.x);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vM_.y;')
      .replace('#include <normal_fragment_maps>', 'pm_=max(pm_,kartSkin(vU_,own,vPk_*-1.,diffuseColor.rgb,roughnessFactor,normal));').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat*=pm_;').replace('#include <aomap_fragment>', '#include <aomap_fragment>\nfloat ao_=clamp(vColor.a*1.1,0.,1.);reflectedLight.indirectDiffuse*=ao_;reflectedLight.indirectSpecular*=ao_*ao_;');
  }; m.customProgramCacheKey = () => 'kart' + body; return m; };
  const body = mat(1), wheel = mat(0), G = {}; scene.updateMatrixWorld(true); scene.traverse(o => { if (o.isMesh) G[o.name || o.parent.name] = o; });
  const mk = (k, m) => { const o = G[k], g = o.geometry; if (g.attributes._mat) { g.setAttribute('mat_', g.attributes._mat); g.deleteAttribute('_mat'); } const n = new T.Mesh(g, m); n.matrixAutoUpdate = false; n.userData.base = o.matrixWorld.clone(); n.matrix.copy(o.matrixWorld); n.castShadow = n.receiveShadow = true; n.frustumCulled = false; root.add(n); return n; };
  part.body = mk('body0', body); part.wheels = [0, 1, 2, 3].map(i => mk(i > 1 ? 'wheelr0_l' : 'wheel0_l', wheel)); const k = part.body.userData.base.elements[0]; u.k1.value = k; u.hub.value.set(...HUB).divideScalar(k); const Y = new T.Matrix4(), X = new T.Matrix4();
  return {root, part, u, materials: [body, wheel], colour(c, n) { u.own.value.set(c.hex); u.num.value = n; },
    sit(on, home, h) { if (on) { root.add(figure.root); figure.root.position.set(0, -.095, -.395); } else { home.add(figure.root); figure.side(h); } },
    set(car, S, steer) { u.rim.value = steer; figure.bend(steer); part.wheels.forEach((o, i) => { const w = car.wheels[i], sd = i % 2 ? -1 : 1; o.matrix.makeTranslation(w.x, (i < 2 ? .127 : .14) + w.travel, (i < 2 ? .5 : -.5) * S.wheelbase).multiply(Y.makeRotationY(w.steer + (sd < 0 ? Math.PI : 0))).multiply(X.makeRotationX(w.turn * sd)).multiply(o.userData.base); o.matrixWorldNeedsUpdate = true; }); },
    show(eyes) { figure.show(true, false); if (figure.part.head) figure.part.head.visible = !eyes; for (const k of ['belt_l', 'belt_r']) if (figure.part[k]) figure.part[k].visible = false; }};
}
