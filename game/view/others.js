// The other cars, tyre marks, smoke and dust: all of it stands in the circuit's own space and is lit the way the circuit is.
import * as T from './vendor/three.min.js';
import {AIR, OUT, GLINT, CARSUN, SUN} from './surface.js';
const M4 = new T.Matrix4(), V3 = new T.Vector3();
const VERT = `attribute vec4 mat_;varying vec4 vC,vM;varying vec3 vN,vP,vD,vO;uniform mat4 carM;uniform vec3 eyeW;uniform vec4 wing;
void main(){vec3 q=position,nq=normal;if(wing.w!=0.&&abs(q.x)>wing.x&&abs(q.z-wing.z)<wing.y){float c=cos(wing.w),s=sin(wing.w);vec3 o=vec3(sign(q.x)*wing.x*1.2,0.,wing.z);mat3 R=mat3(c,0.,-s,0.,1.,0.,s,0.,c);q=o+R*(q-o);nq=R*nq;}   // cycle wings turn with the front wheels
vec4 w=carM*vec4(q,1.);vP=w.xyz;vO=position;vD=vP-eyeW;vN=mat3(carM)*nq;vC=color;vM=mat_;vec4 v=modelViewMatrix*vec4(q,1.);float d=length(v.xyz),F=clamp(projectionMatrix[3][2]/(projectionMatrix[2][2]+1.),50.,60000.),R=F*.55;if(d>R)v.xyz*=(R+(F*.96-R)*(1.-R/d))/d;gl_Position=projectionMatrix*v;}`;
// what a smooth surface mirrors: the photographed sky above, a dark rim of trees and banks, the ground below
const ENV = `uniform sampler2D tSky;uniform vec3 amb;uniform float sunV;
vec3 around(vec3 r,float ro){float y=r.y;vec3 s=skyward(r);if(ro<.45){float az=atan(r.x,-r.z)/6.28318531,el=asin(clamp(y,0.,1.))/1.5707963,v=(-.55+sqrt(.3025+1.8*el))/.9;vec3 c=textureLod(tSky,vec2(fract(az),clamp(v,.002,.998)),0.).rgb;s=mix(c*c*3.4,s,smoothstep(.1,.45,ro));}
float w=.012+ro*.5,h=.055+.03*sin(atan(r.x,r.z)*7.)+.02*sin(atan(r.x,r.z)*17.);s=mix(vec3(.075,.092,.05)*(SKYC+SUNC*.25),s,smoothstep(h-w,h+w,y));return mix(vec3(.085,.085,.082)*(amb+SUNC*.42*sunV),s,smoothstep(-w,w*.6,y));}
`;
const FRAG = AIR.replace('varying vec3 vP,vD;', 'varying vec3 vP,vD,vN,vO;varying vec4 vC,vM;') + GLINT + CARSUN + ENV + `uniform vec3 paint;uniform vec2 finish;uniform vec4 lamps;uniform float decal;uniform sampler2D tDecal;
void main(){vec3 V=normalize(-vD),N=normalize(vN);if(!gl_FrontFacing)N=-N;float ao=vC.a,pm=vM.x,me=mix(vM.y,finish.x,pm),ro=clamp(mix(vM.z,.42,pm),.05,1.);vec3 b=mix(vC.rgb*vC.rgb,paint,pm);float nv=max(dot(N,V),1e-3);
float sh=sunV*carSun(vP+N*.07+SUND*.05),nl=max(dot(N,SUND),0.),f=pow(1.-nv,5.);vec3 E=amb*(.55+.45*N.y)+vec3(.09,.088,.08)*SUNC*.55*sunV*max(0.,.5-.5*N.y);
vec3 F0=mix(vec3(.04),b,me),r=reflect(-V,N);vec3 o=b*(1.-me)*(SUNC*nl*sh+E*ao);o+=glint(N,V,max(ro,.12),1.)*sh*(F0+(1.-F0)*pow(1.-max(dot(V,normalize(V+SUND)),0.),5.));float so=clamp(ao*1.25-.1,0.,1.);
o+=around(r,ro)*(F0+(max(vec3(1.-ro),F0)-F0)*f)*so*(1.-.35*ro);
if(pm>.01){float cc=finish.y*pm,fc=.04+.96*f;o*=1.-fc*cc;o+=around(r,.02)*fc*cc*so+glint(N,V,.10,.04)*sh*cc;}
float l=vM.w;if(l>.1){vec3 e=l<.3?vec3(1.,1.,1.04)*lamps.x:l<.5?vec3(1.,.03,.012)*lamps.y:l<.7?vec3(1.,.03,.012)*lamps.z:l<.9?vec3(1.,.38,.02)*0.:vec3(.9)*lamps.w;o+=e;}
gl_FragColor=vec4(air(o),1.);` + OUT;
const GLASS = AIR.replace('varying vec3 vP,vD;', 'varying vec3 vP,vD,vN,vO;varying vec4 vC,vM;') + GLINT + ENV + `void main(){vec3 V=normalize(-vD),N=normalize(vN);if(dot(N,V)<0.)N=-N;float f=.04+.96*pow(1.-max(dot(N,V),0.),5.);vec3 r=reflect(-V,N),c=around(r,.0)*f+glint(N,V,.06,.04)*sunV;float dark=mix(.42,.86,smoothstep(.2,.02,vC.g));gl_FragColor=vec4(air(c+vec3(.004)*dark),clamp(dark+f*.5,0.,1.));` + OUT;
export function buildOthers(uni, sky, parent, casters) {
  const white = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); white.needsUpdate = true; const shared = {tSky: {value: sky}, tCars: uni.tCars, mCars: uni.mCars, carsOn: uni.carsOn, eyeW: {value: new T.Vector3()}, tDecal: {value: white}}, dark = new T.MeshBasicMaterial({side: T.DoubleSide}), inv = new T.Matrix4();
  // soft dark patch where a car hides the sky from the road
  const patch = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), shade = new T.ShaderMaterial({transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -8, uniforms: {size: {value: new T.Vector2(1.9, 4.4)}}, vertexShader: 'varying vec2 p;uniform vec2 size;void main(){p=position.xz*(size+1.6);gl_Position=projectionMatrix*modelViewMatrix*vec4(p.x,0.,p.y,1.);}', fragmentShader: 'varying vec2 p;uniform vec2 size;void main(){vec2 q=abs(p)-size*.5+.32;float d=length(max(q,0.))+min(max(q.x,q.y),0.);gl_FragColor=vec4(0.,0.,0.,.82*smoothstep(.95,-.42,d));}'});
  const list = [], lod = (g, a) => { const m = {}; g.traverse(o => { if (o.isMesh) { const k = o.name || o.parent.name; o.updateWorldMatrix(true, false); if (o.geometry.attributes._mat && !o.geometry.attributes.mat_) { o.geometry.setAttribute('mat_', o.geometry.attributes._mat); o.geometry.deleteAttribute('_mat'); } if (!o.geometry.attributes.color) o.geometry.setAttribute('color', new T.BufferAttribute(new Uint8Array(o.geometry.attributes.position.count * 4).fill(255), 4, true)); if (!o.geometry.attributes.mat_) o.geometry.setAttribute('mat_', new T.BufferAttribute(new Uint8Array(o.geometry.attributes.position.count * 4).fill(60), 4, true)); m[k] = {g: o.geometry, m: o.matrixWorld.clone()}; } }); void a; return m; };
  const models = new Map();
  class Other {
    constructor(model, info, colour, ghost) {
      const M = models.get(model) || lod(model); models.set(model, M); this.info = info; this.root = new T.Group(); this.root.matrixAutoUpdate = false; this.cast = new T.Group(); this.cast.matrixAutoUpdate = false; this.uni = {...shared, carM: {value: new T.Matrix4()}, paint: {value: new T.Color(.2, .2, .2)}, finish: {value: new T.Vector2(.6, 1)}, lamps: {value: new T.Vector4(2.2, .5, 0, 0)}, amb: {value: new T.Vector3(.5, .6, .8)}, sunV: {value: 1}, eyeW: {value: new T.Vector3()}, decal: {value: 0}, wing: {value: new T.Vector4()}};
      const mk = (fragmentShader, o = {}) => { const u = {...this.uni, carM: {value: new T.Matrix4()}}; return new T.ShaderMaterial({uniforms: u, vertexShader: VERT, fragmentShader, vertexColors: true, ...o}); }; this.mats = [];
      const add = (k, glass, wheel) => { const q = M[k]; if (!q) return null; const m = mk(glass ? GLASS : FRAG, glass ? {transparent: true, depthWrite: false, side: T.DoubleSide} : {side: T.DoubleSide}), o = new T.Mesh(q.g, m); o.name = k; o.matrixAutoUpdate = false; o.userData.base = q.m; o.matrix.copy(q.m); o.frustumCulled = true; o.renderOrder = glass ? 4.5 : .5; o.userData.wheel = wheel; o.onBeforeRender = (r, s, cam) => { m.uniforms.carM.value.copy(inv.copy(parent.matrixWorld).invert()).multiply(o.matrixWorld); m.uniforms.eyeW.value.setFromMatrixPosition(cam.matrixWorld).applyMatrix4(inv); m.uniformsNeedUpdate = true; }; this.root.add(o); this.mats.push(m); return o; };
      this.lods = [0, 1].map(l => { const b = [add('body' + l), add('glass' + l, true)], w = [0, 1, 2, 3].map(i => add((i > 1 && M[`wheelr${l}_l`] ? 'wheelr' : 'wheel') + l + '_l', false, i)); return [...b, ...w].filter(Boolean); });
      for (const k of ['body1', ...[0, 1, 2, 3].map(() => 'wheel1_l')]) { const q = M[k] || M.body0, o = new T.Mesh(q.g, dark); o.matrixAutoUpdate = false; o.matrix.copy(q.m); o.userData.base = q.m; o.frustumCulled = false; this.cast.add(o); }
      this.patch = new T.Mesh(patch, shade.clone()); this.patch.material.uniforms.size.value.set(info.width, info.length); this.patch.matrixAutoUpdate = false; this.patch.renderOrder = 2.6; this.patch.frustumCulled = false; parent.add(this.root, this.patch); casters.add(this.cast); this.setColour(colour); this.level = -1; list.push(this); void ghost;
    }
    setColour(c) { if (!c) return; this.uni.paint.value.set(c.hex); this.uni.finish.value.set(c.metal ?? .55, c.matt ? 0 : 1); }
    // m: place of the centre of gravity in the circuit; car: its physics; eye: where the picture is taken from
    set(m, car, eye, light) {
      const S = car.spec, off = V3.set(0, -S.h + S.mass * 9.81 / 4 / S.tyreRate, car.a - S.wheelbase / 2); this.root.matrix.copy(m).multiply(M4.makeTranslation(off.x, off.y, off.z)); this.root.matrixWorldNeedsUpdate = true; this.cast.matrix.copy(this.root.matrix); this.cast.matrixWorldNeedsUpdate = true;
      const d = Math.hypot(m.elements[12] - eye.x, m.elements[13] - eye.y, m.elements[14] - eye.z), l = d > (this.level === 1 ? 22 : 26) ? 1 : 0; const w = l || d > (this.wheels === 1 ? 9 : 11) ? 1 : 0; if (l !== this.level || w !== this.wheels) { this.level = l; this.wheels = w; this.lods.forEach((q, i) => q.forEach(o => o.visible = i === (o.userData.wheel === undefined ? l : w))); }   // wheels turn plain sooner than the body: they are small, and spin
      const wh = (o, i) => { const w = car.wheels[i], r = this.info.radiusF && i < 2 ? this.info.radiusF : this.info.radiusR || S.radius, sd = i % 2 ? -1 : 1; o.matrix.makeTranslation(w.x, r + w.travel, (i < 2 ? .5 : -.5) * S.wheelbase).multiply(M4.makeRotationY(w.steer + (sd < 0 ? Math.PI : 0))).multiply(M4.makeRotationX(w.turn * sd)).multiply(o.userData.base); };
      if (this.info.id === 'caterham7') { const o = this.lods[l][0], k = 1 / o.userData.base.elements[0]; this.uni.wing.value.set(.53 * k, .24 * k + .1 * k, S.wheelbase / 2 * k, (car.wheels[0].steer + car.wheels[1].steer) / 2); }
      for (const o of this.lods[w]) if (o.userData.wheel !== undefined) wh(o, o.userData.wheel); this.cast.children.forEach((o, i) => { if (i) wh(o, i - 1); });
      const W = car.wheels, y = (W[0].gy + W[1].gy + W[2].gy + W[3].gy) / 4, nx = W[0].nx + W[3].nx, ny = W[0].ny + W[3].ny, nz = W[0].nz + W[3].nz, h = car.heading; this.patch.matrix.lookAt(ZERO, V3.set(0, 0, 0), UP); const u = V3.set(nx, ny, nz).normalize(), f = F.set(Math.sin(h), 0, Math.cos(h)); f.addScaledVector(u, -f.dot(u)).normalize(); const x = X.crossVectors(u, f); this.patch.matrix.makeBasis(x, u, f); this.patch.matrix.setPosition(this.root.matrix.elements[12], y + .012, this.root.matrix.elements[14]); this.patch.matrixWorldNeedsUpdate = true;
      const U = this.uni; if (light) { U.sunV.value += (light.sun - U.sunV.value) * .2; U.amb.value.set(light.r, light.g, light.b); } for (const q of this.mats) { q.uniforms.sunV.value = U.sunV.value; } U.lamps.value.set(2.2, .55, car.brakePedal > .04 ? 7 : .5, car.reverse ? 2 : 0);
    }
    show(v) { this.root.visible = this.patch.visible = this.cast.visible = v; }
    dispose() { parent.remove(this.root, this.patch); casters.remove(this.cast); for (const m of this.mats) m.dispose(); this.patch.material.dispose(); list.splice(list.indexOf(this), 1); }
  }
  return {Other, list, shared, dark, models};
}
const ZERO = new T.Vector3(), UP = new T.Vector3(0, 1, 0), F = new T.Vector3(), X = new T.Vector3();
// Rubber on the road: one long ring of strips
export function buildMarks(parent, max = 6000) {
  const P = new Float32Array(max * 12), A = new Float32Array(max * 8), I = new Uint32Array(max * 6); for (let i = 0; i < max; i++) I.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3], i * 6);
  const g = new T.BufferGeometry(), p = new T.BufferAttribute(P, 3), a = new T.BufferAttribute(A, 2); p.setUsage(T.DynamicDrawUsage); a.setUsage(T.DynamicDrawUsage); g.setAttribute('position', p); g.setAttribute('k', a); g.setIndex(new T.BufferAttribute(I, 1)); g.setDrawRange(0, 0);
  const m = new T.ShaderMaterial({transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -6, vertexShader: 'attribute vec2 k;varying vec2 q;varying vec3 w;void main(){q=k;w=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 q;varying vec3 w;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}void main(){float e=abs(q.x);float a=abs(q.y)*smoothstep(1.,.78,e)*(.55+.45*smoothstep(.15,.4,abs(fract(e*2.2)-.5)))*(.75+.4*h(floor(w.xz*60.)));gl_FragColor=q.y<0.?vec4(.05,.036,.02,min(.75,a)):vec4(.012,.012,.013,min(.82,a));}'});
  const o = new T.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 2.4; parent.add(o); let n = 0, full = false, lo = 1e9, hi = -1, whole = false; const last = new Map(); a.onUpload(() => { whole = false; });
  return {mesh: o, clear() { n = 0; full = false; last.clear(); g.setDrawRange(0, 0); },
    // key: one wheel; strength 0: the mark ends. earth: torn grass instead of rubber
    add(key, x, y, z, sx, sz, half, strength, earth) {
      const s = strength * (earth ? -1 : 1); let l = last.get(key); if (strength < .03) { if (l) l.on = false; return; } if (!l || !l.on) { last.set(key, {on: true, x, y, z, c: null, s: 0}); return; } const dx = x - l.x, dz = z - l.z, d = Math.hypot(dx, dz); if (d < .22) return; if (d > 4) { l.on = false; return; }
      // the strip lies across the way the tyre went, not across the car: as wide as the tyre when it rolls, as its contact patch is long when it slides sideways
      const px = dz / d, pz = -dx / d, a_ = Math.abs(px * sx + pz * sz), w = half * a_ + .085 * Math.sqrt(1 - Math.min(1, a_ * a_)), c = [x + px * w, y, z + pz * w, x - px * w, y, z - pz * w]; l.c ||= [l.x + px * w, l.y, l.z + pz * w, l.x - px * w, l.y, l.z - pz * w];
      P.set([...l.c, ...c], n * 12); A.set([-1, l.s || s * .01, 1, l.s || s * .01, -1, s, 1, s], n * 8); lo = Math.min(lo, n); hi = Math.max(hi, n); n++; if (n >= max) { n = 0; full = true; } l.x = x; l.y = y; l.z = z; l.c = c; l.s = s;
    },
    // parts not sent yet stay on the list: a frame may go by without a picture
    flush() { if (hi < 0) return; if (hi - lo > max / 2 || p.updateRanges.length > 60) whole = true; if (whole) { p.clearUpdateRanges(); a.clearUpdateRanges(); } else { p.addUpdateRange(lo * 12, (hi - lo + 1) * 12); a.addUpdateRange(lo * 8, (hi - lo + 1) * 8); } p.needsUpdate = a.needsUpdate = true; g.setDrawRange(0, (full ? max : n) * 6); lo = 1e9; hi = -1; }};
}
// Tyre smoke, dust and stones
export function buildSmoke(parent, max = 520) {
  const g = new T.InstancedBufferGeometry(), a = new T.InstancedBufferAttribute(new Float32Array(max * 4), 4), b = new T.InstancedBufferAttribute(new Float32Array(max * 4), 4), S = []; g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); a.setUsage(T.DynamicDrawUsage); b.setUsage(T.DynamicDrawUsage); g.setAttribute('a', a); g.setAttribute('b', b); g.instanceCount = 0;
  const m = new T.ShaderMaterial({transparent: true, depthWrite: false, vertexShader: 'attribute vec4 a,b;varying vec2 u;varying vec4 k;varying float H;void main(){u=position.xy;k=b;float c=cos(b.w*6.28),s=sin(b.w*6.28);vec4 v=modelViewMatrix*vec4(a.xyz,1.);vec3 o=vec3(mat2(c,s,-s,c)*position.xy*a.w,a.w*.4);v.xyz+=o;H=a.y-b.z+dot(o,normalize(mat3(modelViewMatrix)*vec3(0.,1.,0.)));gl_Position=projectionMatrix*v;}', fragmentShader: `varying vec2 u;varying vec4 k;varying float H;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+1.),f.x),f.y);}
    void main(){float r=length(u);if(r>1.)discard;float d=n(u*2.1+k.w*37.)*.6+n(u*4.7+k.w*11.)*.4,al=smoothstep(1.,.15,r+d*.35-.1)*k.x*smoothstep(-.02,.42,H);   // thins out towards the ground, or its edge there shows
    if(al<.004)discard;vec3 c=k.y<.5?vec3(.62,.63,.66):k.y<1.5?vec3(.30,.235,.15):vec3(.42,.38,.31);c*=.75+.5*d+u.y*.12;gl_FragColor=vec4(c,al);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }`}), o = new T.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 6; parent.add(o);
  return {mesh: o, amount: 1, clear() { S.length = 0; }, add(x, y, z, vx, vy, vz, size, life, alpha, kind) { if (S.length >= max) S.shift(); S.push({x, y, z, vx, vy, vz, s: size, t: 0, life, alpha, kind, g: y - .12, r: Math.random()}); },
    step(dt, eye) { let n = 0; for (let i = S.length - 1; i >= 0; i--) { const q = S[i]; q.t += dt; if (q.t > q.life) { S.splice(i, 1); continue; } const k = Math.exp(-dt * 1.7); q.x += q.vx * dt; q.y += q.vy * dt; q.z += q.vz * dt; q.vx = q.vx * k + 1.1 * dt; q.vz *= k; q.vy *= k; q.s += dt * (q.kind ? 1.0 : 1.9) * (1 - q.t / q.life * .5); } S.sort((p, q) => (q.x - eye.x) ** 2 + (q.z - eye.z) ** 2 - (p.x - eye.x) ** 2 - (p.z - eye.z) ** 2); for (const q of S) { const f = q.t / q.life; a.array.set([q.x, q.y, q.z, q.s], n * 4); b.array.set([q.alpha * Math.min(1, f * 8) * (1 - f) ** 1.5, q.kind, q.g, q.r + f * .08], n * 4); n++; } g.instanceCount = n; a.needsUpdate = b.needsUpdate = true; }};
}
void SUN;
