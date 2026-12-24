// Dents and scraped paint. Physics notes each knock (Car.dent); here the graphics card presses the bodywork in as if against a flat wall, crumples it a little and bares the metal.
// Nothing is rebuilt when a car hits something, so a crash cannot make the game stutter.
import * as T from './vendor/three.min.js';
const MAX = 8, DIRS = 48;
export const dentUni = () => ({dentA: {value: Array.from({length: MAX}, () => new T.Vector4(0, 0, 0, 1))}, dentB: {value: Array.from({length: MAX}, () => new T.Vector4(0, 1, 9, 0))}, dents: {value: 0}});
// Layers keep their order (.82, and creases that do not depend on depth), so that a number plate stays on top of the bumper.
// xyz: how far a point p moves, w: how badly it is damaged. dentA: middle across, along, up, and size; dentB: which way it was hit from, where the pressed face now lies, strength
export const CRUSH = `uniform vec4 dentA[${MAX}];uniform vec4 dentB[${MAX}];uniform float dents;
vec4 crush(vec3 p,float amp){vec4 o=vec4(0.);for(int i=0;i<${MAX};i++){if(float(i)>=dents)break;vec4 a=dentA[i],b=dentB[i];float t=dot(p.xz-a.xy,vec2(-b.y,b.x)),h=p.y-a.z,w=exp(-(t*t+h*h*1.5)/(a.w*a.w)),s=dot(p.xz,b.xy)-b.z,c=smoothstep(-.12,.0,s)*w;
float n=sin(t*21.+1.)*sin(p.y*27.-t*9.)+.5*sin(t*47.-p.y*33.)+1.5;o.xz-=b.xy*(max(0.,min(s,.45))*.82*w+c*n*amp*b.w);o.y+=c*(n-1.5)*amp*.5*b.w;o.w=max(o.w,c*b.w);}return o;}`;
// how bare the metal is at p: scratches run along the car
// facet: the way a flat piece faces. Taken for every pixel, as graphics cards want it, and never of length nought: one bad pixel would be spread over the whole picture by the glow
export const SCAR = `vec3 facet(vec3 p,vec3 n){vec3 g=cross(dFdx(p),dFdy(p));float l=dot(g,g);return l>1e-24?g*inversesqrt(l):n;}
float scar(vec3 p,float k){if(k<.02)return 0.;vec2 q=vec2((p.x+p.z)*3.,p.y*70.);vec2 i=floor(q),f=fract(q);float a=fract(sin(dot(i,vec2(12.99,78.23)))*43758.5),b=fract(sin(dot(i+vec2(1.,0.),vec2(12.99,78.23)))*43758.5),l=mix(a,b,f.x);float m=.5+.5*sin(p.x*9.+p.z*7.)*sin(p.y*11.+p.z*3.);return smoothstep(1.02-k*.75,1.12-k*.70,l*.55+m*.45+k*.12);}`;
const wrap = (m, from) => { const f = m.onBeforeCompile, k = m.customProgramCacheKey; m.customProgramCacheKey = function () { return k.call(this) + from; }; return f; };
// bodywork made of three.js materials. The car stands still in its scene, so places there are places on the car
export function dentable(m, u, paint, plate) {   // plate: number plates and badges stay smooth, and so on top of the creases
  const amp = plate ? '0.' : '.018';
  const f = wrap(m, 'dent' + (paint ? 'p' : '') + (plate ? 'n' : '')); m.userData.dents = u.dents; m.onBeforeCompile = (s, r) => {
    f.call(m, s, r); Object.assign(s.uniforms, u); const put = (k, a, b) => { if (!s[k].includes(a)) throw Error('damage: ' + a); s[k] = s[k].replace(a, a + b); };
    s.vertexShader = CRUSH + 'varying vec4 vDent;\n' + s.vertexShader; put('vertexShader', '#include <project_vertex>', `\nvec3 at_=(modelMatrix*vec4(transformed,1.)).xyz;vec4 crush_=dents>.5?crush(at_,${amp}):vec4(0.);vDent=vec4(at_,crush_.w);if(dents>.5){mvPosition=viewMatrix*vec4(at_+crush_.xyz,1.);gl_Position=projectionMatrix*mvPosition;}`);
    s.fragmentShader = SCAR + 'varying vec4 vDent;\n' + s.fragmentShader; put('fragmentShader', '#include <roughnessmap_fragment>', paint ? '\n{float k_=scar(vDent.xyz,vDent.w);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.17,.175),k_*.9);roughnessFactor=mix(roughnessFactor,.55,k_);}' : '\n{float k_=scar(vDent.xyz,vDent.w);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.07),k_*.5);roughnessFactor=mix(roughnessFactor,.8,k_*.7);}');
    // pressed sheet metal: the crumpled facets themselves catch the light
    put('fragmentShader', '#include <normal_fragment_maps>', '\nvec3 bent_=facet(vViewPosition,normal);if(vDent.w>.02){if(dot(bent_,vViewPosition)<0.)bent_=-bent_;normal=normalize(mix(normal,bent_,min(.8,vDent.w*1.2)));}');
    if (s.fragmentShader.includes('#include <clearcoat_normal_fragment_maps>')) put('fragmentShader', '#include <clearcoat_normal_fragment_maps>', '\n#ifdef USE_CLEARCOAT\nif(vDent.w>.02)clearcoatNormal=normalize(mix(clearcoatNormal,bent_,min(.8,vDent.w*1.2)));\n#endif');
  };
}
// the same bodywork as the sun sees it
export const dentShadow = u => new T.ShaderMaterial({uniforms: u, vertexShader: CRUSH + 'void main(){vec3 a=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(a+crush(a,.018).xyz,1.);}', fragmentShader: 'void main(){gl_FragColor=vec4(1.);}'});
// how far the bodywork reaches in each direction, seen from above, without the door mirrors. list: [geometry, its place]; low, high: heights looked at
export function outline(list, low, high) {
  const R = new Float32Array(DIRS).fill(-9), v = new T.Vector3(), c = [], b = [9, -9, 9, -9]; for (let i = 0; i < DIRS; i++) c.push(Math.sin(i / DIRS * 2 * Math.PI), Math.cos(i / DIRS * 2 * Math.PI));
  for (const [g, m] of list) { const p = g.attributes.position; for (let i = 0; i < p.count; i += 2) { v.fromBufferAttribute(p, i).applyMatrix4(m); if (v.y < low || v.y > high) continue; b[0] = Math.min(b[0], v.x); b[1] = Math.max(b[1], v.x); b[2] = Math.min(b[2], v.z); b[3] = Math.max(b[3], v.z); for (let k = 0; k < DIRS; k++) { const d = v.x * c[k * 2] + v.z * c[k * 2 + 1]; if (d > R[k]) R[k] = d; } } }
  return {R, b};
}
// hand the knocks of a car to its materials. L: its outline; floor: height of the road in its frame
export function showDents(u, car, L, floor = 0, on = true) {
  const D = on && car.dents || [], S = car.spec; u.dents.value = Math.min(MAX, D.length); const cx = (L.b[0] + L.b[1]) / 2, cz = (L.b[2] + L.b[3]) / 2, kx = (L.b[1] - L.b[0]) / S.width, kz = (L.b[3] - L.b[2]) / S.length;
  D.forEach((d, i) => { const a = (Math.atan2(d.nx, d.nz) / (2 * Math.PI) * DIRS + DIRS) % DIRS, j = Math.floor(a), f = a - j, far = L.R[j % DIRS] * (1 - f) + L.R[(j + 1) % DIRS] * f; u.dentA.value[i].set(cx + d.x * kx, cz + d.z * kz, floor + d.y, d.r); u.dentB.value[i].set(d.nx, d.nz, far - d.d, d.k); });
}
