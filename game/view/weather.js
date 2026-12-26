// Weather in the picture: the numbers every outdoor shader reads, and what falls from the sky. The rules are in js/weather.js.
import * as T from './vendor/three.min.js';
// wx: share of direct sun, cloud, thickness of the haze, snow lying; wy: wet, standing water, rain falling, time; wsky: light of the sky against that of the clear day
export const WX = {wxA: {value: new T.Vector4(1, 0, 1, 0)}, wxB: {value: new T.Vector4()}, wsky: {value: new T.Vector3(1, 1, 1)}};
export const WXU = 'uniform vec4 wxA,wxB;uniform vec3 wsky;\n';
// a closed cloud cover: three times as bright overhead as at the horizon would be the standard sky; hills and haze lift the lower part
export const DULL = 'vec3 dull(float y){return vec3(.94,.98,1.05)*mix(.50,.70,sqrt(clamp(y,0.,1.)))*(1.-.26*wxB.z);}\n';
export function setWeather(w, dt = 0) { const l = w.light(); WX.wxA.value.set(l.sun, l.cloud, l.haze, w.snow); WX.wxB.value.set(w.wet, w.pool, w.rain, (WX.wxB.value.w + dt) % 3600); WX.wsky.value.set(...l.sky); return l; }
// Rain and flakes in a box that goes with the camera; each drop has a fixed place in it and only the box's offset changes, so nothing is sent to the graphics card but a few numbers. A drop is drawn as the streak it leaves while a shutter is open, seen from the moving camera.
export function buildFall(parent, max = 7000) {
  const g = new T.InstancedBufferGeometry(), s = new Float32Array(max * 4); for (let i = 0; i < s.length; i++) s[i] = Math.random(); g.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('s', new T.InstancedBufferAttribute(s, 4)); g.instanceCount = 0;
  const u = {...WX, eye: {value: new T.Vector3()}, off: {value: new T.Vector3()}, go: {value: new T.Vector3()}, px: {value: .001}, flake: {value: 0}, k: {value: 1}, cab: {value: 0}}, m = new T.ShaderMaterial({transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: u, vertexShader: WXU + `attribute vec4 s;uniform vec3 eye,off,go;uniform float px,flake,k,cab;varying vec2 q;varying float a;const vec3 B=vec3(22.,13.,22.);
  void main(){vec3 p=mod(s.xyz*B+off*(flake>.5?.75+.5*s.w:.92+.16*s.w)-eye,B)-B*.5;if(flake>.5)p.xz+=vec2(sin(wxB.w*1.3+s.w*40.),cos(wxB.w*1.1+s.x*40.))*.18;p+=eye;vec4 v=modelViewMatrix*vec4(p,1.),e=modelViewMatrix*vec4(p-go,1.);float d=-v.z,fade=smoothstep(.35,1.2,d)*(cab>.5?smoothstep(1.7,2.5,length(v.xyz)):1.)*smoothstep(11.,7.,length(v.xyz));
  vec2 dir=e.xy/max(-e.z,.05)-v.xy/max(d,.05);float l=length(dir);dir=l>1e-5?dir/l:vec2(0.,1.);vec2 n=vec2(-dir.y,dir.x);float r=flake>.5?.0065+.008*s.x:.0011,w=max(r,d*px*.75);q=vec2(position.x,position.y);a=fade*k*(flake>.5?.95*min(1.,r/w*r/w*1.6):.62*min(1.,r/w*2.1));
  vec4 o=mix(v,e,position.y);o.xy+=n*position.x*w;if(flake>.5)o.xy+=dir*(position.y*2.-1.)*w;if(d<.1||e.z>-.1)o=vec4(0.,0.,5.,1.);gl_Position=projectionMatrix*o;}`,
  fragmentShader: WXU + DULL + `uniform float flake;varying vec2 q;varying float a;void main(){float e=flake>.5?smoothstep(1.,.35,length(vec2(q.x,q.y*2.-1.))):(1.-abs(q.x))*smoothstep(0.,.15,q.y)*smoothstep(1.,.85,q.y);gl_FragColor=vec4(dull(.9)*(flake>.5?1.5:1.25),a*e);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`});
  const o = new T.Mesh(g, m), was = new T.Vector3(1e9, 0, 0), go = new T.Vector3(); o.frustumCulled = false; o.renderOrder = 8; parent.add(o); let time = 0;
  return {mesh: o, k: 1, amount: 1,
    // eye in the world; open: 0 under a roof; cab: seen from inside a closed car, where nothing falls nearer than the glass
    step(w, eye, dt, px, open, cab) {
      u.cab.value = cab ? 1 : 0;
      const n = w.flakes > .02 ? w.flakes : w.rain, on = n > .02; o.visible = on; if (!on) { was.copy(eye); return; } const snow = w.flakes > .02; u.flake.value = snow ? 1 : 0; this.k += (open - this.k) * Math.min(1, dt * 6); u.k.value = this.k; g.instanceCount = Math.ceil(max * this.amount * Math.min(1, n * 1.1)); u.px.value = px; u.eye.value.copy(eye); time += dt;
      const V = snow ? [1.1 + .5 * Math.sin(time * .3), -1.5, .5] : [1.9 + .8 * Math.sin(time * .4), -8.6, .7], O = u.off.value; O.x = O.x + V[0] * dt; O.y += V[1] * dt; O.z += V[2] * dt; if (O.y < -13000) O.set(0, 0, 0);
      if (dt > 0) { go.copy(eye).sub(was).divideScalar(Math.max(dt, .004)); if (go.length() > 95 || was.x > 1e8) go.set(0, 0, 0); const open_ = snow ? .010 : .017; u.go.value.set(V[0] - go.x, V[1] - go.y, V[2] - go.z).multiplyScalar(-open_); } was.copy(eye);
    }};
}

// The windscreen of the car in the rain, seen from its seats: drops land, stay, and are taken by the wipers. In the car's own frame, metres; x to the left, driver on the right.
const PIV = [[-.70, -.02, .89], [.03, -.02, .79]], ARC = 1.74;   // wipers: across, up the glass, length; angle swept. Places judged by eye
export function buildScreen(parent) {
  const lo = [.77, 1.62], hi = [1.50, .38], up = Math.hypot(hi[0] - lo[0], hi[1] - lo[1]), P = [], U = []; for (const [x, k] of [[-.98, 0], [.98, 0], [.72, 1], [-.72, 1]]) { P.push(x, lo[0] + (hi[0] - lo[0]) * k, lo[1] + (hi[1] - lo[1]) * k); U.push(x, up * k); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const u = {...WX, t: {value: 0}, gap: {value: 1.1}, n: {value: 0}, k: {value: 1}, pvA: {value: new T.Vector3(...PIV[0])}, pvB: {value: new T.Vector3(...PIV[1])}}, own = g, m = new T.ShaderMaterial({transparent: true, depthWrite: false, depthTest: false, side: T.DoubleSide, uniforms: u, vertexShader: 'varying vec2 q;void main(){q=uv;vec4 v=modelViewMatrix*vec4(position,1.),g=projectionMatrix*v,h=projectionMatrix*vec4(v.xyz*1.13,1.);g.z=h.z/h.w*g.w;gl_Position=g;}', fragmentShader: WXU + DULL + `uniform float t,gap,n,k;uniform vec3 pvA,pvB;varying vec2 q;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  // seconds since a blade last went over this place, and how near the blade is now
  vec2 wiped(vec3 P){vec2 d=q-P.xy;float l=length(d),a=atan(d.y,d.x),s=mod(t,gap),A=${ARC.toFixed(3)};float now=s<1.?A*(.5-.5*cos(6.2831853*s)):0.,bl=l>P.z||l<.02?1.:abs(sin(a-now-.03))*l+step(cos(a-now-.03),0.);if(a<0.||a>A||l>P.z||l<.12)return vec2(9.,bl);float c=acos(1.-2.*a/A)/6.2831853,e=1.-c,b=s-c;float g=s>=e?s-e:s>=c?s-c:s+gap-e;return vec2(g,bl);}
  void main(){vec2 A=wiped(pvA),B=wiped(pvB);float age=min(A.x,B.x),fw=length(fwidth(q));vec4 o=vec4(0.);
   for(int i=0;i<3;i++){float c=i==0?.0085:i==1?.0145:.023;vec2 p=q/c+float(i)*vec2(13.7,5.1),j=floor(p),f=p-j;float r=h(j+float(i)*31.),r2=h(j.yx+7.7),r3=h(j*1.7+2.3),born=r/(n*(i==2?.35:.8)+.02)*(1.1+.9*r3);float on=step(born,age)*step(.30,h(j*2.3+float(i)));if(on<.5)continue;vec2 d=f-(.24+.52*vec2(r2,r3));float R=mix(.13,.29,r2*r2)*smoothstep(0.,.05,age-born+.02);d.x*=1.+.35*r3;float l=length(d)/R,al=smoothstep(1.+fw/c/R,.92-fw/c/R*.3,l);if(al<=0.)continue;
    // a drop turns the view upside down: dark ground above, sky below, a dark rim
    vec2 e=d/R;float s=smoothstep(-.35,.55,-e.y+.25*e.x);vec3 col=mix(vec3(.13,.15,.13),dull(.8)*1.25,s)*(1.-.55*smoothstep(.7,1.,l));al*=.80*min(1.,c*R/fw*.9);o=vec4(mix(o.rgb,col,al/max(al+o.a*(1.-al),1e-3)),al+o.a*(1.-al));}
   float w=min(A.y,B.y),bd=smoothstep(.0075+fw,.006,w);o=mix(o,vec4(.012,.012,.013,1.),bd);o.a*=k;if(o.a<.01)discard;gl_FragColor=o;
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`}), o = new T.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 9; o.visible = false; parent.add(o);
  return {mesh: o,
    // the glass of another car, from the measured edge of its windscreen (berth.js: up the pillar, then along the top to the middle); null: the IONIQ's again
    shape(b) {
      if (!b?.rim?.length) { o.geometry = own; m.depthTest = false; u.pvA.value.set(...PIV[0]); u.pvB.value.set(...PIV[1]); return; }
      if (!b.pane) { const R = b.rim, end = R[R.length - 1], most = Math.max(...R.map(p => p[1])), side = [R[0]]; for (const p of R) if (p[1] > side[side.length - 1][1] + 1e-4 && Math.abs(p[0]) > Math.abs(R[0][0]) * .55) side.push(p); const s0 = side[0], s1 = side[side.length - 1], at = y => { let i = 1; while (i < side.length - 1 && side[i][1] < y) i++; const a = side[i - 1], c = side[i], f = Math.max(0, Math.min(1, (y - a[1]) / (c[1] - a[1] || 1))); return [Math.abs(a[0] + (c[0] - a[0]) * f), a[2] + (c[2] - a[2]) * f]; }, y0 = b.low, P = [], U = [], I = [], N = 12, M_ = 10, tall = Math.hypot(end[1] - y0, end[2] - b.foot); void most;
        for (let j = 0; j <= M_; j++) { const v = j / M_, ye = s0[1] + (s1[1] - s0[1]) * v, yc = y0 + (end[1] - y0) * v, zc = b.glassAt(yc), [X, ze] = at(ye); for (let i = 0; i <= N; i++) { const t = i / N * 2 - 1, k = t * t; P.push(X * t, yc + (ye - yc) * k, zc + (ze - zc) * k - .006); U.push(X * t, tall * v); if (i < N && j < M_) { const q = j * (N + 1) + i; I.push(q, q + 1, q + N + 2, q, q + N + 2, q + N + 1); } } }
        const h = b.pane = new T.BufferGeometry(), len = Math.min(.62, tall * .86); h.setAttribute('position', new T.Float32BufferAttribute(P, 3)); h.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); h.setIndex(I); h.wipe = [[-Math.abs(s0[0]) * .80, -.02, len], [Math.abs(s0[0]) * .06, -.02, len]]; }
      o.geometry = b.pane; m.depthTest = true; u.pvA.value.set(...b.pane.wipe[0]); u.pvB.value.set(...b.pane.wipe[1]);
    },
    step(w, dt, open, inside) { const n = Math.max(w.rain, w.flakes * .35); u.n.value = n * open; if (n > .03) this.last = 6; else this.last = (this.last || 0) - dt; o.visible = inside && this.last > 0; if (!o.visible) return; u.t.value += dt; if (u.t.value % u.gap.value > 1.02 || n <= .03) u.gap.value = n > .5 ? 1.05 : n > .15 ? 2.4 : 5; if (u.t.value > 5e3) u.t.value = 0; }};
}

// Drops that burst on the ground round the camera: a low crown that opens, and a few beads thrown up. They are set down one by one where the ground is, which is asked of the same surface the tyres touch
export function buildSplash(parent, layer, max = 420) {
  const g = new T.InstancedBufferGeometry(), at = new T.InstancedBufferAttribute(new Float32Array(max * 4), 4), P = [...Array(max)].map(() => ({t: Math.random() * .22})), u = {...WX, k: {value: 1}}; at.setUsage(T.DynamicDrawUsage); g.setAttribute('position', new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('at', at); g.instanceCount = 0;
  const m = new T.ShaderMaterial({transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: u, vertexShader: 'attribute vec4 at;varying vec2 q;varying float t,d,r;void main(){t=at.w;r=fract(at.x*17.3+at.z*9.1);q=position.xy;vec4 v=modelViewMatrix*vec4(at.xyz,1.);d=-v.z;vec3 up=mat3(viewMatrix)*vec3(0.,1.,0.);float s=.010+.017*r*r;v.xyz+=vec3(1.,0.,0.)*q.x*s*1.25+up*q.y*s*1.5;gl_Position=t<0.?vec4(2.,2.,2.,1.):projectionMatrix*v;}',
    fragmentShader: WXU + DULL + `uniform float k;varying vec2 q;varying float t,d,r;float h(float n){return fract(sin(n*91.7+r*317.)*43758.5);}void main(){float x=q.x,y=q.y,R=.22+.70*sqrt(t),hi=(1.-t)*t*3.4,w=fwidth(x)*1.5+.10,j=floor((x/R+1.)*4.5),up=hi*(.25+.75*h(j)),wall=smoothstep(R+w,R-.1,abs(x))*smoothstep(up+.10,up-.18,y)*(.30+.70*smoothstep(R*.35,R,abs(x))),foot=smoothstep(.30,.0,y)*smoothstep(R*1.15+w,R*.8,abs(x))*(1.-t),a=wall*.40+foot*.28;
     for(int i=0;i<3;i++){float f=float(i),e=h(f+20.),z=t*(1.2+.8*e);vec2 b=vec2((h(f+30.)-.5)*1.7*(.4+t),max(0.,z*(1.35-z))*(1.1+.8*e));a+=smoothstep(.05+w*.6,.0,length(q-b))*.5*(1.-t);}
     a*=k*(1.-t*t)*smoothstep(.4,1.4,d)*smoothstep(10.,4.,d)*.62;if(a<.01)discard;gl_FragColor=vec4(dull(.9)*1.15,min(a,.5));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`}), o = new T.Mesh(g, m), G = {}; o.name = 'splashes'; o.frustumCulled = false; o.renderOrder = 7.9; o.visible = false; o.layers.set(layer); parent.add(o);
  // eye and view in the circuit's frame; ground: js/ground.js
  return {mesh: o, amount: 1, step(w, eye, ahead, ground, dt, open) {
    const n = Math.floor(max * this.amount * Math.min(1, w.rain * 1.1) * open); o.visible = n > 5 && w.flakes < .02; g.instanceCount = n; if (!o.visible) return; u.k.value = open; const A = at.array, a0 = Math.atan2(ahead.x, ahead.z);
    for (let i = 0; i < n; i++) { const p = P[i]; p.t += dt / (.14 + .1 * (i % 7) / 6); if (p.t >= 1) { p.t = p.t < 2 ? p.t - 1 : Math.random() * .5; const a = a0 + (Math.random() - .5) * 1.9, d = 1.1 + 9 * Math.random() ** .7, x = eye.x + Math.sin(a) * d, z = eye.z + Math.cos(a) * d; ground.at(x, z, G, eye.y + 1); A[i * 4] = x; A[i * 4 + 1] = Number.isFinite(G.y) && G.kind !== 3 ? G.y + .004 : -999; A[i * 4 + 2] = z; } A[i * 4 + 3] = p.t; } at.clearUpdateRanges(); at.addUpdateRange(0, n * 4); at.needsUpdate = true; }};
}
