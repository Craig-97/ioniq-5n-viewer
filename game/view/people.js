// People: 16 avatars of the Microsoft Rocketbox library (MIT; src/people) in three levels of detail. Points, triangles and movements lie in textures, so everybody at one level is drawn in one go, whoever they are and whatever they do.
import * as T from './vendor/three.min.js';
import {VERT, AIR, OUT, GLINT, CARSUN} from './surface.js';
import {MAIN, PLAIN} from './circuit.js';
const REACH = [13, 42, 380], MOST = [18, 60, 640], SPARE = 26, FADE = .35, HOLD = {drink: 1, phone: 1, photo: 1}, W = 2048;
const BODY = `precision highp usampler2D;uniform highp usampler2D tGeoP,tTri;uniform highp sampler2D tMove;uniform ivec3 lods[WHO];
attribute vec4 a0,a1,a2,a3,a4,a5,a6;flat varying vec4 fTint;flat varying float fFade,fKind,fLum;varying vec2 vU;varying vec3 vN,vLit;varying float vSun,vAo;
uvec4 rd(int i){return texelFetch(tGeoP,ivec2(i&2047,i>>11),0);}
vec3 part(int b,int row,vec4 q){b*=3;return vec3(dot(texelFetch(tMove,ivec2(b,row),0),q),dot(texelFetch(tMove,ivec2(b+1,row),0),q),dot(texelFetch(tMove,ivec2(b+2,row),0),q));}
void pose(uvec3 B,vec3 w,vec4 clip,vec4 p,vec4 n,out vec3 P,out vec3 N){int f=int(clip.z),r=int(clip.x),g=r+(f+1)%int(clip.y);r+=f;float k=fract(clip.z);P=N=vec3(0.);for(int i=0;i<BONES;i++){int b=int(B[i]);P+=w[i]*mix(part(b,r,p),part(b,g,p),k);N+=w[i]*mix(part(b,r,n),part(b,g,n),k);}}
bool person(out vec3 P,out vec3 N,out uvec4 t1,out uvec4 t0){int who=int(a1.x),id=gl_VertexID;ivec3 L=lods[who];if(id>=L.y){gl_Position=vec4(2.,2.,2.,1.);return false;}int at=L.x+id,k=(L.z+int(texelFetch(tTri,ivec2(at&2047,at>>11),0).r))*3;t0=rd(k);t1=rd(k+1);uvec4 t2=rd(k+2);
vec4 p=vec4(vec3(t0.xyz)/65535.*3.4-1.2,1.);vec2 o=vec2(t1.zw)/65535.*2.-1.;vec3 n=vec3(o,1.-abs(o.x)-abs(o.y));if(n.z<0.)n.xy=(1.-abs(n.yx))*vec2(n.x<0.?-1.:1.,n.y<0.?-1.:1.);
uvec3 B=uvec3(t2.x&255u,t2.x>>8,t2.y&255u);vec3 w=vec3(t2.y>>8,t2.z&255u,t2.z>>8)/255.;
#if BONES<3
w.z=0.;
#endif
#if BONES<2
w.y=0.;
#endif
w/=w.x+w.y+w.z;pose(B,w,a2,p,vec4(normalize(n),0.),P,N);if(a3.w>0.){vec3 P2,N2;pose(B,w,vec4(a3.xyz,0.),p,vec4(normalize(n),0.),P2,N2);P=mix(P,P2,a3.w);N=mix(N,N2,a3.w);}
P.y=max(P.y,a2.w);P*=a1.y;if(a6.w!=0.||dot(a6.xyz,a6.xyz)>0.){P+=2.*cross(a6.xyz,cross(a6.xyz,P)+a6.w*P)+a0.xyz;N=normalize(N+2.*cross(a6.xyz,cross(a6.xyz,N)+a6.w*N));vAo=float(t2.w)/255.;if(t0.w==2u)vAo=max(vAo,.82);return true;}float c=cos(a0.w),s=sin(a0.w);P=vec3(c*P.x+s*P.z,P.y,c*P.z-s*P.x)+a0.xyz;N=normalize(vec3(c*N.x+s*N.z,N.y,c*N.z-s*N.x));vAo=float(t2.w)/255.;if(t0.w==2u)vAo=max(vAo,.82);return true;}
`;
const DRAW = `void main(){vec3 P,N;uvec4 t0,t1;if(!person(P,N,t1,t0))return;vN=N;int who=int(a1.x);fKind=float(t0.w);vec2 u=vec2(t1.xy)/65535.;vec4 r=t0.w==0u?vec4(0.,0.,.5,1.):t0.w==1u?vec4(.5,0.,.5,.625):vec4(.5,.625,.5,.375);u=clamp(u,.004,.996);vU=(vec2(who&3,who>>2)+r.xy+u*r.zw)*.25;fTint=a5;fFade=a1.z;fLum=a1.w;vLit=a4.rgb;vSun=a4.w;put(P);}`;
const SKIN = `uniform sampler2D tWho,tFold,tDetail;flat varying vec4 fTint;flat varying float fFade,fKind,fLum;varying vec2 vU;varying vec3 vN,vLit;varying float vSun,vAo;
void main(){if(fFade<.999){float h=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));if(fFade>0.?h>=fFade:h<-fFade)discard;}
vec4 t=texture2D(tWho,vU);if(fKind>1.5&&fKind<2.5&&t.a<.36)discard;vec3 V=normalize(-vD),N=normalize(vN);if(dot(N,V)<0.&&fKind>1.5)N=-N;vec3 b=t.rgb*t.rgb;
#ifdef FINE
if(fKind<1.5){vec3 q=texture2D(tFold,vU).rgb*2.-1.;vec3 px=dFdx(vP),py=dFdy(vP);vec2 ux=dFdx(vU),uy=dFdy(vU);vec3 a=cross(py,N),c=cross(N,px),X=a*ux.x+c*uy.x,Y=a*ux.y+c*uy.y;float m=inversesqrt(max(max(dot(X,X),dot(Y,Y)),1e-12));N=normalize(N*max(q.z,.2)+(X*q.x-Y*q.y)*m*1.25);
// weave of the cloth and pores of the skin, for whoever stands right in front of you
float near_=smoothstep(7.,2.,length(vD));if(near_>0.){vec2 w=vU*(fKind<.5?95.:140.);float a0_=texture2D(tDetail,w).r,d1=texture2D(tDetail,w+vec2(.012,0.)).r-a0_,d2=texture2D(tDetail,w+vec2(0.,.012)).r-a0_;N=normalize(N+(X*d1-Y*d2)*m*near_*(fKind<.5?1.5:.5));b*=1.+(a0_-.5)*near_*(fKind<.5?.35:.12);}}
#endif
if(fKind>3.5)b=fKind<4.5?vec3(.62,.60,.56):fKind<5.5?vec3(.03):fKind<6.5?vec3(.022,.023,.026):fTint.rgb;float cloth=fKind<.5?t.a:0.,skin=fKind>.5&&fKind<1.5?1.:0.;b=mix(b,fTint.rgb*min(dot(b,vec3(.3,.6,.1))/fLum,2.6),cloth*fTint.a);
float ao=mix(1.,vAo*vAo*.35+vAo*.65,.9),sh=stillSun(vP+N*.04,vSun)*carSun(vP+N*.05+SUND*.04)*smoothstep(.05,.45,vAo),nl=dot(N,SUND);vec3 sk=skin*vec3(.30,.10,.05),wrap=max(vec3(0.),(nl+sk)/(1.+sk));wrap=mix(wrap,wrap*wrap*(3.-2.*wrap),skin*.35);wrap+=skin*vec3(.35,.07,.03)*pow(max(dot(-V,SUND),0.),3.)*pow(1.-max(dot(N,V),0.),2.);
vec3 E=vLit*wsky*(.55+.45*N.y)+vec3(.075,.085,.055)*SUNC*.55*vSun*max(0.,.55-.45*N.y);vec3 c=b*(SUNC*wrap*sh+E*ao);float ro=skin>.5?.52:fKind>3.5?.42:fKind>1.5?.66:.82;c+=glint(N,V,ro,.04)*sh*(skin>.5?.6:1.);if(skin>.5)c+=glint(N,V,.34,.028)*sh*.45;if(cloth>.5||fKind<.5){float fz=1.-max(dot(N,V),0.);c+=b*(SUNC*sh*max(nl+.35,0.)*.22+E*ao*.45)*fz*fz*fz;}float f=pow(1.-max(dot(N,V),0.),4.);c+=skyward(reflect(-V,N))*f*.05*ao*(1.-ro*.6);
gl_FragColor=vec4(air(c),1.);`;
// under the feet: a small dark patch, and where no moving shadows are drawn a long soft one away from the sun
const FOOT = `attribute vec4 a0,a1,a4;varying vec2 q;varying vec2 k;void main(){vec2 d=-SUND.xz/length(SUND.xz);float l=1.72/SUND.y*length(SUND.xz)*a1.y,far=a1.z;vec2 p=position.xz;q=vec2(p.x,p.y);k=vec2(far*a4.w,1.);vec2 at=vec2(d.y,-d.x)*p.x*.42+d*(p.y*(l*.5*far+.42*(1.-far)+.1)+l*.45*far);put(vec3(a0.x+at.x,a0.y+a4.x*at.x+a4.y*at.y+.02,a0.z+at.y));gl_Position.z-=.0006*gl_Position.w;}`;
const FOOTF = `varying vec2 q;varying vec2 k;void main(){float w=1.-length(vec2(q.x*(1.+.5*q.y),q.y));float a=smoothstep(0.,.7,w)*mix(.34,.50*wxA.x,k.x);gl_FragColor=vec4(0.,0.,0.,a);}`;
export async function buildPeople(buf, map, fold, circuit, parent, casters) {
  const n = new DataView(buf).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), part = ([o, l]) => new Uint16Array(buf.slice(4 + n + o, 4 + n + o + l * 2)), tex = (d, w, h, f, type, i) => { const t = new T.DataTexture(d, w, h, f, type); if (i) t.internalFormat = i; t.unpackAlignment = 2; t.needsUpdate = true; return t; };
  const geoA = part(H.geo), U = circuit.uni, own = {tGeoP: {value: tex(geoA, W, geoA.length / 4 / W, 1033, 1012, 'RGBA16UI')}, tTri: {value: tex(part(H.idx), W, H.idx[1] / W, 1029, 1012, 'R16UI')}, tMove: {value: tex(part(H.move), H.bones * 3, H.rows, 1023, 1016, 'RGBA16F')}, tWho: {value: map}, tFold: {value: fold}};
  const most = [0, 1, 2].map(l => Math.max(...H.people.map(p => p.lods[l][1]))), ball = (() => { const p = new T.PlaneGeometry(4, 4); p.computeBoundingSphere(); return p.boundingSphere; })(), KEYS = ['a0', 'a1', 'a2', 'a3', 'a4', 'a5', 'a6'];
  const make = (l, count, layer, dark) => {
    const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Uint8Array(most[l]), 1)); for (const k of KEYS) { const a = new T.InstancedBufferAttribute(new Float32Array(count * 4), 4); a.setUsage(35048); g.setAttribute(k, a); } g.instanceCount = 0; g.boundingSphere = ball;
    const m = new T.ShaderMaterial({uniforms: {...U, ...own, lods: {value: Int32Array.from([...H.people, ...H.things].flatMap(p => p.lods[l]))}}, defines: {WHO: H.people.length + H.things.length, BONES: 3 - l, ...(l < 1 ? {FINE: 1} : {})}, vertexShader: VERT + BODY + (dark ? 'void main(){vec3 P,N;uvec4 a,b;if(person(P,N,a,b))gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}' : DRAW), fragmentShader: dark ? 'void main(){gl_FragColor=vec4(1.);}' : AIR + GLINT + CARSUN + SKIN + OUT, side: T.DoubleSide}); m.name = dark ? 'people shade' : 'people ' + l;
    const o = new T.Mesh(g, m); o.name = 'people'; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = .45; o.visible = false; if (layer !== undefined) o.layers.set(layer); o.max = count; (dark ? casters : parent).add(o); return o; };
  const sets = [0, 1, 2].map(l => make(l, MOST[l] + SPARE, MAIN)), plain = make(2, 60, PLAIN), shade = make(2, 110, undefined, true);
  const foot = (() => { const g = new T.InstancedBufferGeometry(), p = new T.PlaneGeometry(2, 2, 1, 4).rotateX(-Math.PI / 2); g.setAttribute('position', p.attributes.position); g.setIndex(p.index); for (const k of ['a0', 'a1', 'a4']) g.setAttribute(k, new T.InstancedBufferAttribute(new Float32Array(400 * 4), 4)); g.instanceCount = 0; g.boundingSphere = ball; const m = new T.ShaderMaterial({uniforms: {...U}, transparent: true, depthWrite: false, side: T.DoubleSide, vertexShader: VERT + AIR.replace('varying vec3 vP,vD;', '') + FOOT, fragmentShader: AIR + FOOTF}), o = new T.Mesh(g, m); m.name = 'people feet'; o.name = 'people'; o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 2.55; o.visible = false; o.layers.set(MAIN); o.max = 400; parent.add(o); return o; })();
  const M = new T.Matrix4(); let on = true, px = 1e9, pz = 0;
  const put = (o, L, fade) => { const c = Math.min(L.length, o.max), A = o.geometry.attributes; o.geometry.instanceCount = c; o.visible = c > 0; for (let i = 0; i < c; i++) { const p = L[i], j = i * 4, f = !fade || p.t_ >= 1 ? 1 : p.at === fade.l ? Math.max(.002, p.t_) : -Math.max(.002, p.t_); A.a0.array.set([p.x, p.y, p.z, p.yaw], j); A.a1.array.set([p.who, p.size, f, H.people[p.who]?.lum || 1], j); A.a2.array.set([p.row, p.n, p.f, p.helmet ? .53 : 0], j); A.a3.array.set([p.row2, p.n2, p.f2, p.mix], j); A.a4.array.set(p.lit, j); A.a5.array.set(p.tint, j); if (p.turn) A.a6.array.set(p.turn, j); else A.a6.array.fill(0, j, j + 4); } if (c) for (const k of KEYS) { const a = A[k]; a.clearUpdateRanges(); a.addUpdateRange(0, c * 4); a.needsUpdate = true; } };
  return {acts: H.acts, sexes: H.people.map(p => p.sex), sets, get list() { return on; },
    // L: the people (see js/crowd.js), eye: where the picture is taken from, view: its camera, at: the middle of the moving shadows
    update(L, eye, view, at, dt) {
      if (!on) return; view.updateMatrixWorld(); M.multiplyMatrices(view.projectionMatrix, view.matrixWorldInverse).multiply(parent.matrixWorld); const e = M.elements, PL = [1, -1].flatMap(k => [0, 1].map(r => { const v = [0, 1, 2, 3].map(q => e[q * 4 + 3] + k * e[q * 4 + r]), l = Math.hypot(v[0], v[1], v[2]); return v.map(x => x / l); })), jump = Math.hypot(eye.x - px, eye.z - pz) > 6; px = eye.x; pz = eye.z;
      const seen = [], cast = [], back = [], out = [[], [], []], c = [0, 0, 0]; for (const p of L) { p.d = Math.hypot(p.x - eye.x, p.y + 1 - eye.y, p.z - eye.z); const was = p.see; p.see = p.d < REACH[2] && PL.every(q => q[0] * p.x + q[1] * (p.y + .9) + q[2] * p.z + q[3] > -1.3); p.snap = jump || !was || p.at === undefined; p.t_ = Math.min(1, (p.t_ ?? 1) + dt / FADE); if (p.see) seen.push(p); if (!p.helmet && Math.abs(p.x - at.x) < 42 && Math.abs(p.z - at.z) < 42) cast.push(p); if (p.d < 70) back.push(p); }
      seen.sort((a, b) => a.d * (a.at < 2 ? .88 : 1) - b.d * (b.at < 2 ? .88 : 1)); const feet = []; for (const p of seen) { let l = 0; while (l < 2 && (p.d > REACH[l] * (p.at <= l ? 1.12 : 1) || c[l] >= MOST[l])) l++; c[l]++; if (p.snap) { p.at = l; p.from = -1; p.t_ = 1; } else if (l !== p.at && p.t_ >= 1) { p.from = p.at; p.at = l; p.t_ = 0; } out[p.at].push(p); if (p.t_ < 1 && p.from >= 0) out[p.from].push(p); if (p.d < 160 && !p.helmet && feet.length < 400) feet.push(p); }
      for (const l of [0, 1, 2]) for (const p of out[l].slice()) if (l < 2 || p.helmet) { const k = HOLD[p.act] || p.helmet; if (k && p.mix < .5) { const e = p.held ||= Object.create(p); e.who = H.people.length + H.things.findIndex(t => t.name === (p.helmet ? 'helmet' : p.act) && t.sex === H.people[p.who].sex); if (p.helmet) e.tint = p.helmet; out[l].push(e); } }
      for (let l = 0; l < 3; l++) put(sets[l], out[l], {l}); put(plain, back); put(shade, cast);
      const A = foot.geometry.attributes; foot.geometry.instanceCount = feet.length; foot.visible = feet.length > 0; feet.forEach((p, i) => { const f = Math.min(1, Math.max(0, (Math.max(Math.abs(p.x - at.x), Math.abs(p.z - at.z)) - 30) / 6)) * (p.sits ? 0 : 1); A.a0.array.set([p.x, p.y + (p.sits ? p.drop : 0), p.z, 0], i * 4); A.a1.array.set([0, p.size, f, 0], i * 4); A.a4.array.set([p.gx, p.gz, 0, p.lit[3]], i * 4); }); if (feet.length) for (const k of ['a0', 'a1', 'a4']) { A[k].clearUpdateRanges(); A[k].addUpdateRange(0, feet.length * 4); A[k].needsUpdate = true; }
    },
    show(v) { on = v; if (!v) for (const o of [...sets, plain, shade, foot]) o.visible = false; },
    // everything once, so that shaders and textures are ready before the picture moves
    warm(L) { if (!L.length) return; for (const o of [...sets, plain, shade]) put(o, L.slice(0, 1)); foot.geometry.instanceCount = 1; foot.visible = true; }};
}
