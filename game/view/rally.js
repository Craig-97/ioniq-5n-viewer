// The rally school's cars: stripes and stickers laid on the paint, from two pictures drawn by src/cars/rally_print.py.
import * as T from './vendor/three.min.js';
import {VERT, AIR, OUT, lightGLSL, SUN, SUNC as SC} from './surface.js';
export const RALLYPIC = {tRs: {value: null}, tRm: {value: null}};
// paint, wide stripe, thin stripe, as on the school's own cars
const RED = '#b4101c', WHITE = '#eceae4', YELLOW = '#f2c40c';
export const RALLYCARS = [
  {id: 'white', name: 'White', num: 5, hex: WHITE, a: RED, b: YELLOW, metal: 0}, {id: 'red', name: 'Red', num: 7, hex: RED, a: WHITE, b: YELLOW, metal: 0}, {id: 'blue', name: 'Blue', num: 3, hex: '#1b4fa8', a: YELLOW, b: RED, metal: .1}, {id: 'black', name: 'Black', num: 1, hex: '#0b0b0d', a: YELLOW, b: RED, metal: 0},
];
export async function rallyPics(base, aniso) {
  if (RALLYPIC.tRs.value) return; const L = new T.TextureLoader(), [s, m] = await Promise.all(['rally_s.webp', 'rally_m.png'].map(n => L.loadAsync(base + n))); for (const t of [s, m]) { t.flipY = false; t.anisotropy = aniso; } s.colorSpace = T.SRGBColorSpace; RALLYPIC.tRs.value = s; RALLYPIC.tRm.value = m;
}
// q: place on the car in metres (x left, y up, z ahead, from the middle between the wheels on the road), g: which way the surface faces, u: place in the print for the pieces that carry their own
export const LIVERY = `uniform sampler2D tRs,tRm;uniform vec3 sA,sB;uniform float num;
vec4 cellAt(vec2 p,vec4 c,vec2 dx,vec2 dy){if(p.x<0.||p.y<0.||p.x>1.||p.y>1.)return vec4(0.);return textureGrad(tRs,c.xy+p*c.zw,dx*c.zw,dy*c.zw);}
bool livery(vec2 u,vec3 q,vec3 g,inout vec3 b,inout float pm,inout float me,inout float ro){const vec2 S=vec2(2048.,1024.);
if(u.x+u.y>.0004){vec2 gx=dFdx(u),gy=dFdy(u);if(u.y>564./S.y&&u.x>716./S.x)u.x+=(num-1.)*140./S.x;vec4 t=textureGrad(tRs,u,gx,gy);if(t.a<.5)return false;b=t.rgb;pm=0.;me=0.;ro=.35;return true;}
if(pm<.5)return true;vec3 a=abs(g);vec2 m,p;vec4 c;const vec4 LF=vec4(0.,0.,1000./2048.,417./1024.),RF=vec4(1034./2048.,0.,980./2048.,417./1024.);float s=sign(q.x);
if(a.x>a.y*.75&&a.x>a.z*.9){m=vec2((q.z+2.)*256.,(1.3-q.y)*256.);p=vec2(s>0.?(.80-q.z)/1.15:(q.z+.35)/1.15,(.865-q.y)/.48);c=s>0.?LF:RF;}
else if(a.y>a.z*.62){if(q.y<.72)return true;m=vec2((q.z+2.)*256.,285.+(q.x+.8)*256.);p=vec2(q.x/.98+.5,(q.z-1.02)/.46);c=LF;}
else if(g.z>0.){m=vec2((q.x+.9)*256.,705.+(1.3-q.y)*256.);p=vec2(-1.);c=LF;}
else{m=vec2((q.x+.9)*256.+470.,705.+(1.3-q.y)*256.);p=vec2(.5-q.x/.62,(.672-q.y)/.215);c=LF;}
vec2 k=texture2D(tRm,m/1024.).rg;b=mix(b,sA,k.r);b=mix(b,sB,k.g);vec4 t=cellAt(p,c,dFdx(p),dFdy(p));b=mix(b,t.rgb,t.a);me*=1.-max(max(k.r,k.g),t.a);return true;}
`;
// traffic cones beside the stage, knocked about by js/rally.js
export function buildCones(uni, G, max = 64) {
  const P = [], N = [], C = [], I = [], OR = [.80, .115, .012], WH = [.72, .72, .70], n = 14; const ring = (r, y, c, ny) => { const b = P.length / 3; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2; P.push(Math.cos(a) * r, y, Math.sin(a) * r); N.push(Math.cos(a) * Math.sqrt(1 - ny * ny), ny, Math.sin(a) * Math.sqrt(1 - ny * ny)); C.push(...c); } return b; }, join = (a, b) => { for (let i = 0; i < n; i++) I.push(a + i, b + i, a + i + 1, b + i, b + i + 1, a + i + 1); };
  const R = y => .125 - (y - .03) * .205; for (const [a, b, c] of [[.03, .19, OR], [.19, .33, WH], [.33, .50, OR]]) join(ring(R(a), a, c, .2), ring(R(b), b, c, .2)); join(ring(R(.5), .5, OR, .98), ring(.012, .492, [.02, .02, .02], .98));
  const box = (w, h) => { for (const [ax, s] of [[0, 1], [0, -1], [1, 1], [2, 1], [2, -1]]) { const b = P.length / 3, u = (ax + 1) % 3, v = (ax + 2) % 3, e = [w, h, w]; for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const k = [0, 0, 0]; k[ax] = s * e[ax]; k[u] = p * e[u] * s; k[v] = q * e[v]; P.push(k[0], k[1] + (k[1] < 0 ? h : 0), k[2]); const m = [0, 0, 0]; m[ax] = s; N.push(...m); C.push(...OR.map(x => x * .8)); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); } }; box(.18, .03);
  const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('col', new T.Float32BufferAttribute(C, 3)); g.setIndex(I); const at = new T.InstancedBufferAttribute(new Float32Array(max * 4), 4), tip = new T.InstancedBufferAttribute(new Float32Array(max * 2), 2); at.setUsage(T.DynamicDrawUsage); tip.setUsage(T.DynamicDrawUsage); g.setAttribute('at', at); g.setAttribute('tip', tip); g.instanceCount = 0;
  const m = new T.ShaderMaterial({uniforms: uni, side: T.DoubleSide, vertexShader: VERT + `uniform vec4 wxA,wxB;uniform vec3 wsky;uniform sampler2D tNear;const vec3 SUND=vec3(${[SUN.x, SUN.y, SUN.z].map(x => x.toFixed(5)).join()});const vec3 SUN0=vec3(${[...SC].map(x => x.toFixed(5)).join()});
#define SUNC (SUN0*wxA.x)
` + lightGLSL(G) + `attribute vec3 col;attribute vec4 at;attribute vec2 tip;varying vec3 vN,vC,vS,vE;
vec3 turn(vec3 p){float c=cos(tip.x),s=sin(tip.x);p.yz=vec2(c*p.y-s*p.z,s*p.y+c*p.z);c=cos(at.w);s=sin(at.w);return vec3(c*p.x+s*p.z,p.y,c*p.z-s*p.x);}
void main(){vec3 q=position;q.y-=tip.y;q=turn(q);vN=turn(normal);vC=col;Lit L=lightAt(at.xz,vec2(0.),vec2(0.));vS=vec3(L.sun);vE=L.E;put(at.xyz+q+vec3(0.,tip.y,0.));}`,
    fragmentShader: AIR + 'varying vec3 vN,vC,vS,vE;void main(){vec3 n=normalize(vN);vec3 c=vC*(SUNC*vS*max(dot(n,SUND),0.)+vE*(.62+.38*n.y));gl_FragColor=vec4(air(c),1.);' + OUT});
  const o = new T.Mesh(g, m); o.frustumCulled = false; return {mesh: o, set(L) { const n = Math.min(max, L?.length || 0); g.instanceCount = n; o.visible = n > 0; for (let i = 0; i < n; i++) { const c = L[i]; at.setXYZW(i, c.x, c.y, c.z, c.tilt ? c.dir : c.a); tip.setXY(i, c.tilt, c.tilt ? .1 : 0); } at.needsUpdate = tip.needsUpdate = true; }};
}
