// Trees close by: real branches and sprays (src/cars/trees.py, from the same scans as the pictures), in exactly the place of the picture they stand in for. The change from one to the other is dithered over three metres.
import * as T from './vendor/three.min.js';
import {VERT, AIR, OUT} from './surface.js';
import {MAIN} from './circuit.js';
const V = `attribute vec4 a,b,lit,l4;varying vec2 vU,vS;varying vec4 vL;varying vec3 vK;varying float vF,vB;flat varying float vC;uniform vec4 wxB;uniform vec3 nearT;uniform vec4 crop;
void main(){float t=b.y,h=a.w,w=b.x,y0=crop.x;if(t<2.5){y0=fract(b.w*7.31)<.75?.30:.12;w=h*.5*clamp(w/h,.8,1.7)*1.12/(1.-y0);}else if(t<4.5){y0=.13;w=h*1.25*clamp(w/h,.75,1.35);}else{y0=.30;h*=1.15;w*=1.12;}
vec3 q=position*vec3(w,1.,w);q.y=(q.y-y0)*h/(1.-y0);float g=1.-l4.z,s=wxB.w*1.1+a.x*.3+a.z*.2;q.xz+=(vec2(sin(s),cos(s*.83))*.016+vec2(.84,.54)*(.5+.5*sin(wxB.w*.7-a.x*.05-a.z*.03))*(.022+.016*sin(wxB.w*2.3+a.z)))*q.y*q.y/max(h,1.)*.6;q+=g*vec3(sin(s*3.1+position.x*40.),sin(s*3.7+position.z*40.),sin(s*2.9+position.y*40.))*.012;
put(a.xyz+q);float c=clamp(q.y/h,0.,1.);vL=vec4(mix(lit.x,lit.z,smoothstep(.1,.9,c)),mix(lit.y,lit.w,smoothstep(.05,.85,c)),t,b.w);vK=b.z*mix(vec3(.90,1.,.95),vec3(1.16,1.04,.86),fract(b.w*3.7));vU=uv;vS=l4.xy*l4.xy;vB=l4.z;vC=float(gl_VertexID/4%97);vF=smoothstep(nearT.z-3.,nearT.z,distance(a.xz,nearT.xy));}`;
const F = `uniform sampler2D tLeaf,tBark;uniform float cut;uniform vec4 gain;varying vec2 vU,vS;varying vec4 vL;varying vec3 vK;varying float vF,vB;flat varying float vC;
void main(){float ha=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float fd=1.;if(cut>.3){if(ha<=vF)discard;}else{fd=clamp((1.-vF)*2.+(ha-.5)*.12,0.,1.);if(fd<=0.)discard;}vec3 u;float g,al=1.;vec2 dx=dFdx(vU),dy=dFdy(vU);
if(vB>.5){vec3 k=textureGrad(tBark,vU,dx,dy).rgb,px=dFdx(vP),py=dFdy(vP);float dn=(length(dx)+length(dy))/max(length(px)+length(py),1e-6),th=smoothstep(4.5,2.2,dn);
// thick wood stretches its picture: there the bark is laid on in true size from the side it faces, with the relief lit
if(th>.01){vec3 n_=normalize(cross(px,py)),w_=pow(abs(n_),vec3(3.));w_/=w_.x+w_.y+w_.z;vec2 q1=vP.zy*vec2(1.25,1.05)+.3,q2=vP.xy*vec2(1.25,1.05)+.7,q3=vP.xz*1.2;vec3 kk=texture2D(tBark,q1).rgb*w_.x+texture2D(tBark,q3).rgb*w_.y+texture2D(tBark,q2).rgb*w_.z,k2=texture2D(tBark,q1*2.7).rgb*w_.x+texture2D(tBark,q3*2.7).rgb*w_.y+texture2D(tBark,q2*2.7).rgb*w_.z;
vec3 of=SUND*.012;float hr=dot(kk,vec3(.33)),hs=dot(texture2D(tBark,q1+of.zy).rgb*w_.x+texture2D(tBark,q3+of.xz).rgb*w_.y+texture2D(tBark,q2+of.xy).rgb*w_.z,vec3(.33));kk*=mix(1.,k2.g/.42,.45)*clamp(1.+(hr-hs)*2.2,.55,1.6);float ms=texture2D(tBark,vP.xz*.11+vP.y*.17).g;kk=mix(kk,kk*vec3(.78,1.02,.55),smoothstep(.42,.62,ms)*.6);k=mix(k,kk,th);}
k*=k*1.25;u=k*vec3(2.5,2.15,1.65)*vS.x;g=dot(k,vec3(.3,.6,.1))*1.1*vS.y;}
else{vec2 px=max(abs(dx),abs(dy))*vec2(2048.,1536.);float lod=clamp(log2(max(px.x,px.y)),0.,5.),kb=mix(.5,.8,smoothstep(.8,2.4,lod));vec4 s=textureGrad(tLeaf,vU,dx*kb,dy*kb);float raw=s.a,n=fract(52.9829189*fract(dot(gl_FragCoord.xy+vC*vec2(17.,31.),vec2(.06711056,.00583715))))-.5;al=clamp((raw-.40)/max(fwidth(raw),.12)+.5,0.,1.);al=mix(al,clamp((raw-.36+.10*fract(vC*.377))*3.4+.5+n*(cut>.3?.5:.14),0.,1.),smoothstep(1.2,3.4,lod));if(al<cut)discard;vec3 k=s.rgb*s.rgb*mix(.5,1.5,fract(vC*.618))*mix(vec3(1.),smoothstep(vec3(.0),vec3(.42),s.rgb)*1.25,.6);float back=max(dot(normalize(vD),SUND),0.);back*=back*back;u=k*gain.rgb*1.35*vS.x*(1.+vec3(.28,.42,.08)*back);g=dot(k,vec3(.2126,.7152,.0722))*gain.a*1.25*vS.y;}
vec3 tint=vB>.5?vec3(1.):vL.z>2.5?vec3(.86,1.10,.62):vec3(.86,1.06,.86);vec3 c=(u*vL.x*wxA.x+tint*g*vL.y*1.15*wsky*(1.+(vB>.5?0.:.55)*wxA.y))*vK*(1.-.15*wxB.x);c=mix(c,vec3(.72,.75,.80)*(SUNC*.3+SKYC*.9)*(.45+.55*vL.y),wxA.w*.72*smoothstep(.04,.30,g*vL.y+(u.g*vL.x*.25)));gl_FragColor=vec4(air(c),al*fd);`;
export function buildNearTrees(buf, leaf, bark, uni, trees, group, smooth) {
  const n = new DataView(buf).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), at = (A, [o, k]) => new A(buf.slice(4 + n + o, 4 + n + o + k * A.BYTES_PER_ELEMENT)), MOST = 44;
  const sets = H.map((h, r) => {
    const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(Float32Array.from(at(Int16Array, h.pos), v => v / 16000), 3)); g.setAttribute('uv', new T.BufferAttribute(at(Float32Array, h.uv), 2)); g.setAttribute('l4', new T.BufferAttribute(at(Uint8Array, h.lit), 4, true)); g.setIndex(new T.BufferAttribute(at(Uint16Array, h.idx), 1)); for (const k of ['a', 'b', 'lit']) g.setAttribute(k, new T.InstancedBufferAttribute(new Float32Array(MOST * 4), 4)); g.instanceCount = 0;
    const m = new T.ShaderMaterial({uniforms: {...uni, tLeaf: {value: leaf}, tBark: {value: bark}, gain: {value: new T.Vector4(...h.gain)}, crop: {value: new T.Vector4()}}, vertexShader: VERT + V, fragmentShader: AIR + F + OUT, side: T.DoubleSide, alphaToCoverage: true, blending: 5, blendEquation: 100, blendSrc: 201, blendDst: 200, blendSrcAlpha: 200, blendDstAlpha: 201}); m.name = 'tree near';
    const o = new T.Mesh(g, m); o.name = 'tree'; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 2.8; o.visible = false; o.layers.set(MAIN); o.onBeforeRender = smooth; group.add(o); return o;
  });
  // which scan a tree is, as the shader of the pictures chooses it
  const N = trees.length, row = Uint8Array.from(trees, t => { const f = Math.fround(t.b[3] * 7.31), k = f - Math.floor(f), y = t.b[1]; return y < .5 ? 0 : y < 1.5 ? (k < .55 ? 1 : 0) : y < 2.5 ? 2 : k < .5 ? 3 : 4; });
  const S = {r: 0, most: MOST, reach: 27, count: 0, hold: false}; let px = 1e9, pz = 0, near = [], goal = 0;
  S.update = (eye, view) => {
    const jump = Math.hypot(eye.x - px, eye.z - pz) > 8; if (Math.hypot(eye.x - px, eye.z - pz) > 1) { px = eye.x; pz = eye.z; near = []; const R = S.reach + 2; for (let i = 0; i < N; i++) { const a = trees[i].a, x = a[0] - px, z = a[2] - pz; if (x < R && x > -R && z < R && z > -R) { const d = Math.hypot(x, z); if (d < R) near.push([d, i]); } } near.sort((p, q) => p[0] - q[0]); goal = near.length > S.most ? near[S.most][0] : S.reach; }
    if (jump) S.r = goal; S.r += (goal - S.r) * (S.r > goal ? .5 : .06); if (S.r > goal) S.r = goal; uni.nearT.value.set(eye.x, eye.z, S.r);
    const L = [[], [], [], [], []]; let c = 0; const e = view; for (const [, i] of near) { const a = trees[i].a, x = a[0] - eye.x, z = a[2] - eye.z; if (Math.hypot(x, z) > S.r + .1) continue; if (x * e.x + z * e.z < -a[3] * .9) continue; L[row[i]].push(i); if (++c >= S.most) break; }
    sets.forEach((o, r) => { const l = L[r], A = o.geometry.attributes, key = l.join(); if (key === o.key) return; o.key = key; l.forEach((i, j) => { const t = trees[i]; A.a.array.set(t.a, j * 4); A.b.array.set(t.b, j * 4); A.lit.array.set(t.l, j * 4); }); A.a.needsUpdate = A.b.needsUpdate = A.lit.needsUpdate = true; o.geometry.instanceCount = l.length; o.visible = l.length > 0; }); S.count = c;
  };
  S.warm = () => { for (const o of sets) { o.key = 'warm'; o.geometry.instanceCount = 1; o.visible = true; } px = 1e9; };
  S.sets = sets; return S;
}
