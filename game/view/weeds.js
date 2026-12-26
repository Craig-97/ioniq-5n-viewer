// Weeds where the mower cannot reach: nettles, docks and dandelions at the foot of barriers and fences, dandelions in the verge (src/cars/weeds.py). Sown once behind the loading screen; only the nearest are drawn.
// Colour of the light and shadow come from the same maps as the ground they stand on; they grow out of the ground over the last metres of the reach, so none pops up.
import * as T from './vendor/three.min.js';
import {VERT, AIR, OUT, lightGLSL, SUN, SUNC as SC} from './surface.js';
const CELL = 16, MOST = 150, TUFTS = 420, f5 = v => v.map(x => x.toFixed(5)).join(',');
export function buildWeeds(buf, map, uni, group, G, layer, smooth, rough) {
  const n = new DataView(buf).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), at = (A, [o, k]) => new A(buf.slice(4 + n + o, 4 + n + o + k * A.BYTES_PER_ELEMENT));
  const eye = {value: new T.Vector4()}, mat = new T.ShaderMaterial({side: T.DoubleSide, alphaToCoverage: true, blending: 5, blendEquation: 100, blendSrc: 201, blendDst: 200, blendSrcAlpha: 200, blendDstAlpha: 201, uniforms: {...uni, tWeed: {value: map}, eyeR: eye}, vertexShader: VERT + `uniform vec4 wxA,wxB;uniform vec3 wsky;
attribute vec3 nor;attribute vec4 a,b;uniform sampler2D tNear;uniform vec4 eyeR;varying vec2 vU;varying vec3 vN,vS,vE;varying float vK;const vec3 SUND=vec3(${f5([SUN.x, SUN.y, SUN.z])});const vec3 SUN0=vec3(${f5([...SC])});
#define SUNC (SUN0*wxA.x)
` + lightGLSL(G) + `
void main(){float c=cos(b.x),s=sin(b.x),k=a.w*smoothstep(eyeR.w,eyeR.w-6.,distance(a.xyz,eyeR.xyz));vec3 q=position*k;q=vec3(q.x*c+q.z*s,q.y,q.z*c-q.x*s);vN=vec3(nor.x*c+nor.z*s,nor.y,nor.z*c-nor.x*s);float h=clamp(position.y/b.z,0.,1.),w=wxB.w*1.4+a.x*.7+a.z*.5;
q.xz+=(vec2(sin(w),cos(w*.83))*.05+vec2(sin(w*3.3+b.y*40.),cos(w*2.9))*.02)*q.y*h;q.y*=1.-.45*wxA.w;vec3 p=a.xyz+q;vec4 mv=modelViewMatrix*vec4(p,1.);vP=p;vD=back_()*mv.xyz;gl_Position=projectionMatrix*mv;
Lit L=lightAt(a.xz,vec2(0.),vec2(0.));vS=SUNC*L.sun*mix(.45,1.,smoothstep(.0,.7,h));vE=L.E*mix(.42,1.05,h);vU=uv;vK=b.y;}`,
  fragmentShader: AIR + `uniform sampler2D tWeed;uniform float cut;varying vec2 vU;varying vec3 vN,vS,vE;varying float vK;
void main(){vec4 s=texture2D(tWeed,vU);float al=clamp((s.a-.42)/max(fwidth(s.a),.08)+.5,0.,1.);if(al<cut)discard;vec3 V=-normalize(vD),N=normalize(vN);if(dot(N,V)<0.)N=-N;vec3 t=min(s.rgb*s.rgb*mix(vec3(1.05,1.40,.95),vec3(1.65,1.62,1.05),vK),vec3(.78,.60,.30))*(1.-.18*wxB.x);t=mix(t,vec3(.72,.75,.80),wxA.w*clamp(.45+.6*N.y,0.,.95));
float nl=dot(N,SUND),bk=max(dot(-V,SUND),0.);vec3 o=t*(vS*max(nl,0.)+vE*(.72+.28*N.y))+t*vec3(1.25,1.35,.45)*vS*max(-nl,0.)*(.45+.5*bk*bk);o+=vS*.035*pow(max(dot(normalize(V+SUND),N),0.),24.)*(1.+2.*wxB.x);gl_FragColor=vec4(air(o),al);` + OUT}); mat.name = 'weeds';
  const sets = H.map((h, i) => { const most = i > 5 ? TUFTS : MOST, g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(Float32Array.from(at(Int16Array, h.pos), v => v / 20000), 3)); g.setAttribute('uv', new T.BufferAttribute(at(Float32Array, h.uv), 2)); g.setAttribute('nor', new T.BufferAttribute(at(Int8Array, h.nor), 4, true)); g.setIndex(new T.BufferAttribute(at(Uint16Array, h.idx), 1)); for (const k of ['a', 'b']) g.setAttribute(k, new T.InstancedBufferAttribute(new Float32Array(most * 4), 4)); g.instanceCount = 0;
    const o = new T.Mesh(g, mat); o.name = 'weeds'; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 1.6; o.visible = false; o.layers.set(layer); o.onBeforeRender = smooth; o.high = h.h; o.most = most; group.add(o); return o; });
  const cells = new Map(), key = (x, z) => (Math.floor(x / CELL) + 500) * 1000 + Math.floor(z / CELL) + 500, S = {sets, cells, on: true, reach: 26, total: 0, count: 0}; let px = 1e9, pz = 0, warm = false;
  S.sow = (ground, walls, lap, thick) => {
    let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, o = {}, wave = (x, z) => Math.sin(x * .21 + 1.3) * Math.cos(z * .17) + .6 * Math.sin(x * .073 - z * .091 + 2.);
    const put = (kind, x, z, size) => { const g = ground.at(x, z, o); if (g.kind !== 3 || !Number.isFinite(g.y)) return; const k = key(x, z); if (!cells.has(k)) cells.set(k, []); if (kind < 6 && cells.get(k).length > 130) return; cells.get(k).push([kind, x, g.y - .01, z, size, rnd() * 6.283, rnd()]); S.total++; };
    for (const w of walls) for (let i = 1; i < w.p.length; i++) { let far = 0; const [ax, az] = w.p[i - 1], [bx, bz] = w.p[i], l = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / l, uz = (bz - az) / l; if (thick.includes(w)) { let b = 1e9; for (let k = 0; k < lap.n; k += 4) { const dx = lap.D[k * 8] - ax, dz = lap.D[k * 8 + 2] - az, q = dx * dx + dz * dz; if (q < b) { b = q; far = -uz * dx + ux * dz > 0 ? -1 : 1; } } }      // tyres are stacked on the side away from the track
      for (let d = rnd() * .5; d < l; d += .16 + rnd() * .30) { const x = ax + ux * d, z = az + uz * d, v = wave(x, z), r = rnd(), side = rnd() < .5 ? -1 : 1, off = side * ((side === far ? 1.3 : .62) + rnd() * rnd() * .8), X = x - uz * off, Z = z + ux * off;
        if (v > .35 && (!far || side === far || r < .22)) for (let c = 0; c < 3; c++) { const k = rnd(); put(k < .4 ? 0 : k < .7 ? 1 : 2, X + (rnd() - .5) * .16 + ux * (rnd() - .5) * .5, Z + (rnd() - .5) * .16 + uz * (rnd() - .5) * .5, (.6 + rnd() * .6) * Math.min(1, .55 + v)); } else if (r < .30) put(5, X, Z, .6 + rnd() * .7); else if (r < .48) put(rnd() < .5 ? 3 : 4, X, Z, .8 + rnd() * .5); } }
    // long grass, in the places of the pictures of it that are seen from further away (a: middle, foot and height)
    for (const [x, y, z, h] of rough) { const k = key(x, z); if (!cells.has(k)) cells.set(k, []); cells.get(k).push([6, x, y - .02, z, Math.min(.95, h * 1.25), rnd() * 6.283, rnd()]); }
    // the verge: dandelions in patches between the road and the barrier
    const D = lap.D, m = lap.n; for (let i = 0; i < m; i++) for (const s of [-1, 1]) for (let q = 0; q < 2; q++) { const w = 6 + rnd() * 11, x = D[i * 8] - lap.tz[i] * s * w, z = D[i * 8 + 2] + lap.tx[i] * s * w; if (wave(z * 1.7, x * 1.7) > .35) put(rnd() < .35 ? 3 : 4, x, z, .55 + rnd() * .4); }
  };
  S.update = (e, view) => {
    if (!S.on) { for (const o of sets) o.visible = false; px = 1e9; uni.weedT.value.set(0, 0, -9); return; } eye.value.set(e.x, e.y, e.z, S.reach); uni.weedT.value.set(e.x, e.z, S.reach); if (!warm && Math.hypot(e.x - px, e.z - pz) < .7 && view.x * S.vx + view.z * S.vz > .97) return; warm = false; px = e.x; pz = e.z; S.vx = view.x; S.vz = view.z;
    const near = [], R = S.reach, c = Math.ceil(R / CELL), X = Math.floor(px / CELL), Z = Math.floor(pz / CELL); for (let i = X - c; i <= X + c; i++) for (let j = Z - c; j <= Z + c; j++) for (const t of cells.get((i + 500) * 1000 + j + 500) || []) { const x = t[1] - px, z = t[3] - pz, d = x * x + z * z; if (d < R * R && x * view.x + z * view.z > -2) near.push([d, t]); }
    near.sort((p, q) => p[0] - q[0]); const k = sets.map(() => 0); S.count = 0; for (const [, t] of near) { const o = sets[t[0]], i = k[t[0]]; if (i >= o.most) continue; k[t[0]]++; S.count++; o.geometry.attributes.a.array.set([t[1], t[2], t[3], t[4]], i * 4); o.geometry.attributes.b.array.set([t[5], t[6], o.high, 0], i * 4); }
    sets.forEach((o, i) => { o.geometry.instanceCount = k[i]; o.visible = k[i] > 0; o.geometry.attributes.a.needsUpdate = o.geometry.attributes.b.needsUpdate = true; });
  };
  S.warm = () => { for (const o of sets) { o.geometry.instanceCount = 1; o.visible = true; } warm = true; };
  return S;
}
