// Light inside the car. What stands round the car is measured where it is parked, and the stored paths in the cabin (web/src/cabin/gi.py) turn that into the light on every surface,
// bounces included. The sun is drawn live. Its shadows soften with distance, as real ones do. Shiny parts mirror the windows and the dark inside of the car.
import {WX} from './weather.js';
import * as T from './vendor/three.min.js';
const TINT = .74;                                                            // what window glass lets through
const SUN = [2.62, 2.24, 1.72];                                              // the same sun as on the circuit: light sent back by a white board facing it
const BOX = [[-.70, .10, -1.45], [.70, 1.20, 1.12]], EYE = [0, .84, -.05];     // the cabin as a plain box from its middle, metres
const U = {car_: {value: 0}, K_: {value: new T.Vector2(3, -.19)}, side_: {value: 1}, sky_: {value: Array.from({length: 12}, () => new T.Vector3())}, mask_: {value: null}, turn_: {value: new T.Matrix3()}, volA_: {value: null}, volB_: {value: null}, mid_: {value: new T.Vector3()}, vlo_: {value: new T.Vector3()}, vst_: {value: new T.Vector3()}, maskOn_: {value: 0}, lifted_: {value: 0}};
export const lightState = U;

// ---------- shadows: the sun is half a degree wide, so an edge 1 m away is 9 mm soft
{
  const c = T.ShaderChunk.shadowmap_pars_fragment, a = c.search(/#else\s+float getShadow\( sampler2D /), b = c.indexOf('float getShadow(', a), e = c.indexOf('#endif', c.indexOf('return mix( 1.0, shadow, shadowIntensity );', b)); if (a < 0 || b < 0 || e < 0) throw Error('shadow code moved');
  T.ShaderChunk.shadowmap_pars_fragment = c.slice(0, b) + `
    float tap_( sampler2D m, vec2 uv, float z, vec2 n ) { vec2 p = uv * n - .5, f = fract( p ); ivec2 i = ivec2( floor( p ) ); return mix( mix( step( z, texelFetch( m, i, 0 ).r ), step( z, texelFetch( m, i + ivec2( 1, 0 ), 0 ).r ), f.x ), mix( step( z, texelFetch( m, i + ivec2( 0, 1 ), 0 ).r ), step( z, texelFetch( m, i + ivec2( 1, 1 ), 0 ).r ), f.x ), f.y ); }
    vec2 disc_( int i, float n, float a ) { float r = sqrt( ( float( i ) + .5 ) / n ), t = float( i ) * 2.39996323 + a; return vec2( cos( t ), sin( t ) ) * r; }
    float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
      vec3 s = shadowCoord.xyz / shadowCoord.w; s.z += shadowBias; if ( s.x < .002 || s.x > .998 || s.y < .002 || s.y > .998 || s.z > 1. ) return 1.;
      // shadowRadius carries the map's depth range over its width: turns a depth difference into a softness on the map
      float a = 6.2831853 * fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( .06711056, .00583715 ) ) ) ), reach = max( 2.5 / shadowMapSize.x, .001 * shadowRadius ), sum = 0., n = 0.;
      for ( int i = 0; i < 10; i ++ ) { float d = texelFetch( shadowMap, ivec2( ( s.xy + disc_( i, 10., a ) * reach ) * shadowMapSize ), 0 ).r; if ( d < s.z ) { sum += d; n += 1.; } }
      if ( n < .5 ) return 1.; if ( n > 9.5 ) return 1. - shadowIntensity;      // nearly every pixel stops here: wholly in the sun or wholly out of it
      float r = clamp( ( s.z - sum / n ) * shadowRadius * .00465, 1.1 / shadowMapSize.x, reach ), l = 0.; for ( int i = 0; i < 14; i ++ ) l += tap_( shadowMap, s.xy + disc_( i, 14., a ) * r, s.z, shadowMapSize );
      return mix( 1., l / 14., shadowIntensity );
    }
  ` + c.slice(e);
}

// ---------- surfaces
const VERT0 = v => `varying vec3 wP_, wN_;${v ? 'attribute vec4 _pa, _pb; attribute float _pd; uniform vec3 sky_[12]; varying vec3 gi_;' : ''}\n`;
const VERT1 = v => `
  wP_ = ( modelMatrix * vec4( transformed, 1. ) ).xyz; wN_ = mat3( modelMatrix ) * objectNormal;
  ${v ? `vec3 t_ = color.gba * color.gba; gi_ = t_.x * max( vec3( 0. ), sky_[0] + _pa.x * sky_[1] + _pa.y * sky_[2] ) + t_.y * max( vec3( 0. ), sky_[3] + _pa.z * sky_[4] + _pa.w * sky_[5] ) + t_.z * max( vec3( 0. ), sky_[6] + _pb.x * sky_[7] + _pb.y * sky_[8] ) + _pd * _pd * .25 * max( vec3( 0. ), sky_[9] + 2. * ( _pb.z * sky_[10] + _pb.w * sky_[11] ) );` : ''}
`;
const FRAG0 = v => `uniform float car_, side_, maskOn_, lifted_; uniform vec2 K_; uniform samplerCube mask_; uniform mat3 turn_; uniform highp sampler3D volA_, volB_; uniform vec3 mid_, vlo_, vst_; varying vec3 wP_, wN_;${v ? 'varying vec3 gi_;' : ''}
  vec3 lit_ = vec3( 0. );
  vec3 seen_( vec3 r, float rough, vec3 gi ) {
    vec3 lo = mid_ + vec3( ${BOX[0]} ), hi = mid_ + vec3( ${BOX[1]} ), q = max( ( hi - wP_ ) / r, ( lo - wP_ ) / r ), e = mid_ + vec3( ${EYE} ); float t = max( .02, min( q.x, min( q.y, q.z ) ) ), lod = roughnessToMip( rough );
    vec2 m = textureLod( mask_, wP_ + r * t - e, lod ).rg; vec3 c = textureLod( envMap, turn_ * r, lod ).rgb * ${TINT} * m.r + m.g * vec3( 1., .985, .96 );
    return mix( c, gi, smoothstep( .5, 1., rough ) ) * maskOn_;
  }
`.replace(/vec3\( (-?[\d.]+),(-?[\d.]+),(-?[\d.]+) \)/g, (_, ...a) => 'vec3( ' + a.slice(0, 3).map(x => (+x).toFixed(3)).join(', ') + ' )');
const LIGHT = v => `
  #ifdef USE_ENVMAP
  if ( car_ > .5 ) {
    const float reach_ = REACH_; vec3 nW_ = normalize( ( vec4( normal, 0. ) * viewMatrix ).xyz ), nG_ = normalize( wN_ ) * ( gl_FrontFacing ? 1. : -1. ), vW_ = normalize( cameraPosition - wP_ ), q_ = ( ( wP_ + nG_ * ${v ? '.02' : 'reach_'} - mid_ ) * vec3( side_, 1., 1. ) - vlo_ ) * vst_, b_ = texture( volB_, q_ ).xyz * vec3( side_, 1., 1. );
    ${v ? 'if ( dot( nG_, nW_ ) < 0. ) nG_ = - nG_; lit_ = max( gi_, vec3( 0. ) ) * clamp( max( .12, 1. + dot( b_, nW_ ) ) / max( .12, 1. + dot( b_, nG_ ) ), .35, 2.6 );' : 'lit_ = max( vec3( 0. ), texture( volA_, q_ ).rgb ) * max( .08, 1. + dot( b_, nW_ ) ) * pow( near_, .3 );'}
    #ifdef USE_NORMALMAP_TANGENTSPACE
    { float g_ = dot( mapN.xy, mapN.xy ), k_ = 1. / ( 1. + 1.6 * g_ ); lit_ *= k_; reflectedLight.directDiffuse *= mix( 1., k_, .6 ); }      // the hollows of the grain hold less light
    #endif
    iblIrradiance += PI * lit_; vec3 r_ = reflect( - vW_, nW_ ); float so_ = mix( near_ * near_, 1., ${v ? '.35' : '.2'} );
    radiance += seen_( normalize( mix( r_, nW_, pow4( material.roughness ) ) ), material.roughness, lit_ ) * so_;
    #ifdef USE_CLEARCOAT
    clearcoatRadiance += seen_( r_, material.clearcoatRoughness, lit_ ) * so_;
    #endif
  } else {
    #include <lights_fragment_maps>
  }
  #endif
`;
// kind: 'v' has its light stored at every corner; 'g' takes it from the air around it (things that move)
export function lightIn(m, kind, {studio, extra = '', tone = 1, glow = 1, reach = .02} = {}) {   // tone, glow: in the car only; reach: how far off the surface its light is read, metres
  const v = kind === 'v', chain = m.userData.look;
  m.onBeforeCompile = s => {
    for (const k in U) s.uniforms[k] = U[k];
    s.vertexShader = VERT0(v) + s.vertexShader.replace('#include <fog_vertex>', '#include <fog_vertex>' + VERT1(v));
    s.fragmentShader = s.fragmentShader.replace('void main() {', FRAG0(v) + 'void main() {\n  float near_ = clamp( vColor.r, 0., 1. );').replace('#include <color_fragment>', '').replace('#include <lights_fragment_maps>', LIGHT(v).replace('REACH_', reach.toFixed(3)))
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + extra + (tone === 1 && glow === 1 ? '' : `if ( car_ > .5 ) { diffuseColor.rgb *= ${tone.toFixed(2)}; totalEmissiveRadiance *= ${glow.toFixed(2)}; }`))
      .replace('#include <aomap_fragment>', `if ( car_ > .5 ) { const vec3 sun_ = vec3( .96, 1.02, 1.12 ) * ${(TINT * .8).toFixed(3)}; reflectedLight.directDiffuse *= sun_; reflectedLight.directSpecular *= sun_ * mix( near_, 1., .5 ); } else { ${studio} }`)
      // a camera with HDR opens up dark corners more than bright spots; this is that, measured from what the surface sends out
      .replace('#include <opaque_fragment>', `if ( car_ > .5 ) { vec3 own_ = outgoingLight - totalEmissiveRadiance; outgoingLight = totalEmissiveRadiance + own_ * K_.x * pow( max( dot( own_, vec3( .2126, .7152, .0722 ) ), 1e-4 ) / .03, K_.y ); }
      #include <opaque_fragment>`);
    chain?.(s);
  };
  m.customProgramCacheKey = () => 'lit' + kind + studio + extra + tone + glow + reach; m.shadowSide = T.DoubleSide; m.vertexColors = true; return m;
}
// The same material for things without stored light. Cloned once, sharing its pictures.
export function twin(m) { if (!m.userData.gi) return m; return m.userData.twin ||= (() => { const c = m.clone(); c.userData = {}; for (const k of ['map', 'normalMap', 'roughnessMap', 'emissiveMap', 'alphaMap']) if (m[k]) c[k] = m[k]; return lightIn(c, 'g', m.userData.gi); })(); }

// Bodywork outside the glass: open sky and sun, no stored light
export function outdoors(m) { if (!m.userData.gi) return m; return m.userData.out ||= (() => { const c = m.clone(); c.userData = {}; c.vertexColors = true; c.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', '').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= vColor.r; reflectedLight.indirectSpecular *= vColor.r;'); }; c.customProgramCacheKey = () => 'out'; return c; })(); }

// ---------- what stands round the car
const rad = Math.PI / 180;
export function buildLight(renderer, data) {
  const dv = new DataView(data), dim = [0, 4, 8].map(o => dv.getInt32(o, true)), lo = [16, 20, 24].map(o => dv.getFloat32(o, true)), step = dv.getFloat32(28, true), N = dim[0] * dim[1] * dim[2], c0 = new Uint8Array(data, 32, N * 12), c1 = new Int8Array(data, 32 + N * 12, N * 36), H = T.DataUtils.toHalfFloat;
  const base = new Float32Array(N * 12); for (let i = 0; i < N * 12; i++) base[i] = (c0[i] / 255) ** 2;
  const vol = () => { const t = new T.Data3DTexture(new Uint16Array(N * 4), ...dim); return Object.assign(t, {format: T.RGBAFormat, type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, needsUpdate: true}); }, A = vol(), B = vol();
  U.volA_.value = A; U.volB_.value = B; U.vlo_.value.set(...lo).addScalar(-step / 2); U.vst_.value.set(1 / dim[0], 1 / dim[1], 1 / dim[2]).multiplyScalar(1 / step);
  const cube = new T.WebGLCubeRenderTarget(128, {type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter}), eye = new T.CubeCamera(.3, 6000, cube), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), flat = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false; flat.add(quad);
  const inner = new T.WebGLCubeRenderTarget(128, {type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter}), look = new T.CubeCamera(.02, 12, inner), pm = new T.PMREMGenerator(renderer); let env = null, mask = null;
  // nine numbers for the outside: three bands of height, each with its mean and which way it leans
  const nine = new T.WebGLRenderTarget(9, 1, {depthBuffer: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter}), sum = new T.ShaderMaterial({toneMapped: false, depthTest: false, uniforms: {t: {value: cube.texture}}, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform samplerCube t;
    void main(){int k=int(gl_FragCoord.x),b=k/3,m=k-3*b;vec3 s=vec3(0.);float n=0.;for(int i=0;i<900;i++){float y=1.-(2.*float(i)+1.)/900.;int c=y<${Math.sin(-1.5 * rad).toFixed(5)}?0:y<${Math.sin(18 * rad).toFixed(5)}?1:2;if(c!=b)continue;float a=float(i)*2.39996323,r=sqrt(1.-y*y);vec3 d=vec3(sin(a)*r,y,cos(a)*r),q=textureLod(t,d,2.5).rgb;float l=dot(q,vec3(.2126,.7152,.0722));q=mix(q,vec3(1.03,1.,.95)*l,.5);s+=q*(m==0?1.:m==1?2.*cos(a):2.*sin(a));n+=1.;}
    s/=n;gl_FragColor=m==0?vec4(sqrt(s*.5),1.):vec4(s*.25+.5,1.);}`});
  const soft = new T.ShaderMaterial({side: T.BackSide, toneMapped: false, depthWrite: false, uniforms: {t: {value: null}, m: {value: 0}}, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform samplerCube t;uniform float m;varying vec3 d;void main(){vec3 n=normalize(d);vec4 c=textureCube(t,n);float l=dot(c.rgb,vec3(.2126,.7152,.0722));gl_FragColor=m>.5?vec4(1.-clamp(c.a,0.,1.),l,0.,1.):vec4(mix(c.rgb,vec3(1.03,1.,.95)*l,.5),1.);}'});
  const ball = new T.Scene(); { const o = new T.Mesh(new T.SphereGeometry(5, 32, 16), soft); o.frustumCulled = false; ball.add(o); }
  const L = new Float32Array(27), want = new Float32Array(27), px = new Uint8Array(36), at = new T.Quaternion(), now = new T.Quaternion(), q = new T.Quaternion(), M4 = new T.Matrix4(); let busy = false, face = 0, fresh = false;
  const read = p => { for (let k = 0; k < 9; k++) for (let c = 0; c < 3; c++) { const v = p[k * 4 + c] / 255; want[k * 3 + c] = k % 3 ? (v - .5) * 4 : v * v * 2; } };
  const sync = c => { if (c.coordinateSystem !== renderer.coordinateSystem) { c.coordinateSystem = renderer.coordinateSystem; c.updateCoordinateSystem(); } c.updateMatrixWorld(true); };
  const one = (o, f) => { const w = o.circuit.sky.material.uniforms.env; w.value = 1; renderer.setRenderTarget(cube, f); renderer.clear(); renderer.render(o.scene, eye.children[f]); w.value = 0; };
  for (const c of eye.children) c.layers.enable(9);   // the plain versions of things, see circuit.js
  const measure = () => { quad.material = sum; renderer.setRenderTarget(nine); renderer.render(flat, cam); };
  // Turns the nine numbers and the sun into light on every stored point.
  function spread(o, side) {
    const W = U.sky_.value, s = o.sun, h = Math.hypot(s.x, s.z) || 1, up = Math.max(0, s.y) / .48481; U.side_.value = side;
    for (let k = 0; k < 9; k++) W[k].set(L[k * 3], L[k * 3 + 1], L[k * 3 + 2]).multiplyScalar(TINT * (k % 3 === 2 ? side : 1));
    for (let k = 0; k < 3; k++) W[9 + k].set(...SUN).multiplyScalar(TINT * WX.wxA.value.x * Math.min(1.2, up) * (k === 0 ? 1 : k === 1 ? s.z / h : side * s.x / h));
    const w = new Float32Array(48), a = A.image.data, b = B.image.data; W.forEach((v, k) => { w[k * 4] = v.x; w[k * 4 + 1] = v.y; w[k * 4 + 2] = v.z; w[k * 4 + 3] = (.2126 * v.x + .7152 * v.y + .0722 * v.z) * 3 / 127; });
    const [nx, ny, nz] = dim; for (let x = 0, i = 0; x < nx; x++) for (let y = 0; y < ny; y++) for (let z = 0; z < nz; z++, i++) {
      let R = 0, G = 0, Bl = 0, X = 0, Y = 0, Z = 0; for (let k = 0, j = i * 12, m = i * 36; k < 12; k++, j++) { const c = base[j], u = k * 4, l = c * w[u + 3]; R += c * w[u]; G += c * w[u + 1]; Bl += c * w[u + 2]; X += l * c1[m + k]; Y += l * c1[m + 12 + k]; Z += l * c1[m + 24 + k]; }
      const o4 = (x + nx * (y + ny * z)) * 4, l = .2126 * R + .7152 * G + .0722 * Bl, g = 2 / 3 / Math.max(l, 1e-5); a[o4] = H(Math.max(0, R)); a[o4 + 1] = H(Math.max(0, G)); a[o4 + 2] = H(Math.max(0, Bl)); b[o4] = H(X * g); b[o4 + 1] = H(Y * g); b[o4 + 2] = H(Z * g);
    }
    A.needsUpdate = B.needsUpdate = true;
  }
  const api = {
    U, get env() { return env.texture; }, get numbers() { return L; }, tint: TINT, sun: SUN,
    place(centre) { U.mid_.value.copy(centre); eye.position.set(centre.x, .95, -.3); look.position.set(centre.x + EYE[0], EYE[1], centre.z + EYE[2]); },
    // parked: everything at once; without 'full' the reflections are only turned, for while a slider moves
    now(o, side, full = true) { const r = renderer.getRenderTarget(); sync(eye); for (let f = 0; f < 6; f++) one(o, f); measure(); renderer.readRenderTargetPixels(nine, 0, 0, 9, 1, px); read(px); L.set(want); spread(o, side); if (full || !env) { soft.uniforms.t.value = cube.texture; soft.uniforms.m.value = 0; env?.dispose(); env = pm.fromScene(ball, 0, .1, 20, {size: 256}); at.copy(o.circuit.sky.quaternion); } api.turn(o); face = 0; fresh = false; renderer.setRenderTarget(r); },
    // the sky has changed while driving: reflections anew from the picture that go() keeps up to date, without waiting for the graphics card
    renew(o) { const r = renderer.getRenderTarget(), old = env; soft.uniforms.t.value = cube.texture; soft.uniforms.m.value = 0; env = pm.fromScene(ball, 0, .1, 20, {size: 256}); at.copy(o.circuit.sky.quaternion); api.turn(o); renderer.setRenderTarget(r); old?.dispose(); return env.texture; },
    turn(o) { q.copy(at).multiply(now.copy(o.circuit.sky.quaternion).invert()); U.turn_.value.setFromMatrix4(M4.makeRotationFromQuaternion(q)); },   // the car has turned since the picture was taken
    // driving: one side of the picture for each frame, then the numbers a little later, without waiting for them
    apply(o, side) { api.turn(o); spread(o, side); },
    async go(o, side, dt, hold) { if (fresh) { const k = Math.min(1, dt * 6); for (let i = 0; i < 27; i++) L[i] += (want[i] - L[i]) * k; } if (!hold) { api.turn(o); if (++api.n % 3 === 0) spread(o, side); } if (busy) return; const r = renderer.getRenderTarget(); if (face < 6) { sync(eye); one(o, face++); renderer.setRenderTarget(r); return; } busy = true; measure(); renderer.setRenderTarget(r); try { await renderer.readRenderTargetPixelsAsync(nine, 0, 0, 9, 1, px); read(px); fresh = true; } catch (e) { } face = 0; busy = false; }, n: 0,
    // the inside of the car seen from its middle: where the windows are, and how bright the rest is
    inside(world, off) { const r = renderer.getRenderTarget(), v = off.map(x => x.visible); off.forEach(x => x.visible = false); sync(look); for (let f = 0; f < 6; f++) { renderer.setRenderTarget(inner, f); renderer.clear(); renderer.render(world, look.children[f]); } off.forEach((x, i) => x.visible = v[i]); soft.uniforms.t.value = inner.texture; soft.uniforms.m.value = 1; mask?.dispose(); mask = pm.fromScene(ball, 0, .1, 20, {size: 256}); U.mask_.value = mask.texture; U.maskOn_.value = 1; renderer.setRenderTarget(r); },
  };
  U.mask_.value = cube.texture; return api;
}

// ---------- the picture: bright things spill a little light round them, then the film curve
export function buildPicture(renderer) {
  const RT = (w, h, o) => new T.WebGLRenderTarget(w, h, {type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, ...o}), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), scene = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false; scene.add(quad);
  const V = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', pass = (u, f, o = {}) => new T.ShaderMaterial({uniforms: u, vertexShader: V, fragmentShader: f, depthTest: false, depthWrite: false, toneMapped: false, blending: T.NoBlending, ...o});
  const down = pass({t: {value: null}, p: {value: new T.Vector2()}, first: {value: 0}}, `uniform sampler2D t;uniform vec2 p;uniform float first;varying vec2 v;vec3 g(vec2 o){vec3 c=texture2D(t,v+o*p).rgb;if(any(isnan(c))||any(isinf(c)))c=vec3(0.);c=clamp(c,0.,40.);return first>.5?c/(1.+max(c.r,max(c.g,c.b))*.35):c;}
    void main(){vec3 a=g(vec2(-1.,-1.))+g(vec2(1.,-1.))+g(vec2(-1.,1.))+g(vec2(1.,1.)),b=g(vec2(-2.,0.))+g(vec2(2.,0.))+g(vec2(0.,-2.))+g(vec2(0.,2.)),c=g(vec2(-2.,-2.))+g(vec2(2.,-2.))+g(vec2(-2.,2.))+g(vec2(2.,2.));gl_FragColor=vec4(a*.125+b*.0625+c*.03125+g(vec2(0.))*.125,1.);}`);
  const up = pass({t: {value: null}, p: {value: new T.Vector2()}, k: {value: 1}}, 'uniform sampler2D t;uniform vec2 p;uniform float k;varying vec2 v;vec3 g(float x,float y){return texture2D(t,v+vec2(x,y)*p).rgb;}void main(){gl_FragColor=vec4(k*(g(0.,0.)*4.+(g(1.,0.)+g(-1.,0.)+g(0.,1.)+g(0.,-1.))*2.+g(1.,1.)+g(1.,-1.)+g(-1.,1.)+g(-1.,-1.))/16.,1.);}', {blending: T.AdditiveBlending, transparent: true});

  // Shade where things meet, from the depth of the picture: how much of the sky each point is cut off from by what is near it (two slices of horizon search, after Jimenez et al. 2016), and short sun shadows of small things the shadow maps are too coarse for
  const LENS = 'uniform highp sampler2D z;uniform mat4 inv;uniform vec4 lens;varying vec2 v;float dep(ivec2 p){return texelFetch(z,clamp(p,ivec2(0),ivec2(lens.xy)-1),0).r;}vec3 at(vec2 u,float d){vec4 q=inv*vec4(u*2.-1.,(d-lens.z)/(1.-lens.z)*2.-1.,1.);return q.xyz/q.w;}float noise(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}';
  const lensU = {z: {value: null}, inv: {value: new T.Matrix4()}, lens: {value: new T.Vector4(1, 1, 0, 0)}, prj: {value: new T.Matrix4()}, sunV: {value: new T.Vector3()}, sunS: {value: new T.Vector4()}};
  // grass is left out: every blade is an edge to it, and patches of it flickered as the wind moved them. It marks itself in the picture's alpha, from 1 to 2
  const occl = pass({...lensU, tC: {value: null}, steps: {value: 5}}, LENS + `uniform sampler2D tC;uniform mat4 prj;uniform vec3 sunV;uniform float steps;
    void main(){ivec2 p=ivec2(v*lens.xy);float d=dep(p);if(d>=.999999||d<lens.z){gl_FragColor=vec4(1.,1.,6e4,1.);return;}vec2 px=1./lens.xy,u=(vec2(p)+.5)*px;vec3 P=at(u,d);float dist=-P.z;if(dist>170.||texelFetch(tC,p,0).a>1.5){gl_FragColor=vec4(1.,1.,dist,1.);return;}
     float l=dep(p-ivec2(1,0)),r=dep(p+ivec2(1,0)),b=dep(p-ivec2(0,1)),t=dep(p+ivec2(0,1));vec3 dx=abs(r-d)<abs(l-d)?at(u+vec2(px.x,0.),r)-P:P-at(u-vec2(px.x,0.),l),dy=abs(t-d)<abs(b-d)?at(u+vec2(0.,px.y),t)-P:P-at(u-vec2(0.,px.y),b);vec3 N=normalize(cross(dx,dy)),V=normalize(-P);if(dot(N,V)<0.)N=-N;
     float R=mix(.9,2.4,smoothstep(3.,40.,dist)),rp=min(R*prj[1][1]*.5*lens.y/dist,lens.y*.16),n1=noise(gl_FragCoord.xy),n2=noise(gl_FragCoord.yx+31.7),vis=0.;P+=N*dist*.0012;
     if(rp<2.)vis=1.;else for(int s=0;s<2;s++){float f=(float(s)+n1)*1.5707963;vec2 o=vec2(cos(f),sin(f));vec3 D=vec3(o,0.),Od=D-dot(D,V)*V,A=normalize(cross(D,V)),Np=N-A*dot(N,A);float ln=length(Np)+1e-5,n=sign(dot(Od,Np))*acos(clamp(dot(Np,V)/ln,-1.,1.));
      for(int k=0;k<2;k++){float sg=k==0?-1.:1.,h=-1.;for(float i=0.;i<steps;i++){float q=(i+n2)/steps;vec2 uu=u+sg*o*px*max(q*q*rp,1.5);if(uu.x<0.||uu.y<0.||uu.x>1.||uu.y>1.)break;float e=dep(ivec2(uu*lens.xy));if(e<lens.z)continue;vec3 S=at(uu,e)-P;float ls=length(S),w=smoothstep(R*1.1,R*.35,ls);h=max(h,mix(-1.,dot(S/ls,V),w));}
       float a=n+clamp(sg*acos(clamp(h,-1.,1.))-n,-1.5707963,1.5707963);vis+=ln*.25*(-cos(2.*a-n)+cos(n)+2.*a*sin(n));}}
     vis=clamp(rp<2.?1.:vis*.5,0.,1.);
     float sh=1.;if(sunV.z<9.&&dist<60.&&dot(N,sunV)>.02){float len=.10+.022*dist;vec3 a=P+N*(.004+.0012*dist);for(float i=0.;i<9.;i++){vec3 q=a+sunV*len*(i+.3+.7*n2)/9.;vec4 c=prj*vec4(q,1.);vec2 uu=c.xy/c.w*.5+.5;if(uu.x<0.||uu.y<0.||uu.x>1.||uu.y>1.)break;float e=dep(ivec2(uu*lens.xy));if(e<lens.z)break;float g=at(uu,e).z-q.z;if(g>.004+.0016*dist&&g<.10+.02*dist){sh=mix(0.,.7,i/9.);break;}}sh=mix(sh,1.,smoothstep(35.,60.,dist));}
     vis=mix(vis,1.,smoothstep(90.,170.,dist));gl_FragColor=vec4(vis,sh,dist,1.);}`);
  const calm = pass({t: {value: null}}, 'uniform sampler2D t;varying vec2 v;void main(){ivec2 p=ivec2(gl_FragCoord.xy),m=textureSize(t,0)-1;vec4 c=texelFetch(t,p,0);if(c.b>5e4){gl_FragColor=c;return;}vec2 s=vec2(0.);float w=0.;for(int i=-2;i<2;i++)for(int j=-2;j<2;j++){vec3 q=texelFetch(t,clamp(p+ivec2(i,j),ivec2(0),m),0).rgb;float k=exp(-abs(q.b-c.b)/(.02+.025*c.b));s+=q.rg*k;w+=k;}gl_FragColor=vec4(s/max(w,1e-4),c.b,1.);}');
  // light that streams past what stands before the sun
  const rays = pass({...lensU, t: {value: null}}, LENS + `uniform vec4 sunS;void main(){vec2 o=(sunS.xy-v)*.72;float s=0.,n=noise(gl_FragCoord.xy);for(float i=0.;i<20.;i++){vec2 u=v+o*(i+n)/20.;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)continue;float d=dep(ivec2(u*lens.xy));s+=step(.99999,d)*(1.-i/26.);}vec2 a=(v-sunS.xy)*vec2(lens.x/lens.y,1.);gl_FragColor=vec4(vec3(s/12.*sunS.z*exp(-dot(a,a)*3.1)),1.);}`);
  // what stands beyond wet ground, seen in it: the picture itself is searched along the mirrored ray. How much a surface mirrors is left in the picture's alpha by the ground and the road
  const wet = pass({...lensU, t: {value: null}, upV: {value: new T.Vector3()}, time: {value: 0}}, LENS + `uniform sampler2D t;uniform mat4 prj;uniform vec3 upV;uniform float time;void main(){gl_FragColor=vec4(0.);ivec2 p=min(ivec2(gl_FragCoord.xy)*2,ivec2(lens.xy)-1);vec2 v=(vec2(p)+.5)/lens.xy;float m=1.-texelFetch(t,p,0).a;if(m<.012)return;float d=dep(p);if(d>=.999999||d<lens.z)return;vec2 px=1./lens.xy;vec3 P=at(v,d);float dist=-P.z;if(dist>160.)return;
    vec3 dx=dFdx(P),dy=dFdy(P),G=normalize(cross(dx,dy));if(G.z<0.)G=-G;vec3 N=dot(G,upV)>.95?normalize(mix(G,upV,smoothstep(12.,40.,dist))):upV;float n=noise(gl_FragCoord.xy),n2=noise(gl_FragCoord.yx+17.3);N=normalize(N+(vec3(n,n2,n)-.5)*.012);vec3 V=normalize(P),R=reflect(V,N);if(R.z>.3)return;float s=(.06+.007*dist)*pow(1.24,n),hit=0.;vec3 a=P+N*(.01+.001*dist);vec2 uu=v;
    for(int i=0;i<32;i++){float len=s*.24;vec3 q=a+R*s;if(q.z>-.05)break;vec4 c=prj*vec4(q,1.);uu=c.xy/c.w*.5+.5;if(uu.x<0.||uu.y<0.||uu.x>1.||uu.y>1.)break;float e=dep(ivec2(uu*lens.xy));if(e>=lens.z&&e<.999999){float g=at(uu,e).z-q.z;if(g>0.&&g<len*2.+.35+.03*s){float lo=s/1.24,hi=s;for(int j=0;j<5;j++){float k=(lo+hi)*.5;vec3 w=a+R*k;vec4 b=prj*vec4(w,1.);vec2 z2=b.xy/b.w*.5+.5;if(at(z2,dep(ivec2(z2*lens.xy))).z>w.z){hi=k;uu=z2;}else lo=k;}hit=1.;break;}}s*=1.24;}
    if(hit<.5)return;vec2 f=smoothstep(vec2(0.),vec2(.06),uu)*smoothstep(vec2(0.),vec2(.06),1.-uu);vec3 g=textureLod(t,uu,0.).rgb;if(!(g.r>=0.&&g.g>=0.&&g.b>=0.&&g.r+g.g+g.b<1e5))return;gl_FragColor=vec4(min(g,vec3(8.)),f.x*f.y*smoothstep(160.,110.,dist));}`);
  // the eye gets used to the light, slowly
  const adapt = pass({t: {value: null}, b: {value: null}, k: {value: 1}}, 'uniform sampler2D t,b;uniform float k;varying vec2 v;void main(){float s=0.,w=0.;for(int i=0;i<7;i++)for(int j=0;j<5;j++){vec2 u=(vec2(i,j)+.5)/vec2(7.,5.),e=u-vec2(.5,.45);float g=exp(-dot(e,e)*5.);s+=g*log2(dot(texture2D(b,u).rgb,vec3(.2126,.7152,.0722))+.002);w+=g;}gl_FragColor=vec4(mix(texture2D(t,vec2(.5)).r,s/w,k));}');
  const eyes = [0, 1].map(() => RT(1, 1, {minFilter: T.NearestFilter, magFilter: T.NearestFilter})); let turn = 0, fresh = true;
  const film = pass({...lensU, ex: {value: null}, wt: {value: null}, wetOn: {value: 0}, sh: {value: null}, ry: {value: null}, on: {value: new T.Vector3()}, t: {value: null}, b: {value: null}, glow: {value: .03}, gain: {value: 1.52}, look: {value: new T.Vector4(1.42, 1.36, .20, .011)}, size: {value: new T.Vector2()}, time: {value: 0}, crisp: {value: .30}, fx: {value: 0}, soft: {value: 0}}, `uniform sampler2D t,b,sh,ry,ex,wt;uniform float wetOn;uniform highp sampler2D z;uniform mat4 inv;uniform vec4 lens;uniform vec3 on;uniform float glow,gain,time,crisp,fx,soft;uniform vec4 look;uniform vec2 size;varying vec2 v;
    float n1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    // without several samples a pixel, stairs along edges are smoothed here: along the edge, found from the brightness of the corners
    vec3 sq(vec2 u){vec3 c=min(texture2D(t,u).rgb,vec3(12.));return c/(1.+max(c.r,max(c.g,c.b)));}
    vec3 smoothed(vec2 p){const vec3 L=vec3(.2126,.7152,.0722);vec3 M=sq(v);float a=sqrt(dot(sq(v-p),L)),b=sqrt(dot(sq(v+vec2(p.x,-p.y)),L)),c=sqrt(dot(sq(v+vec2(-p.x,p.y)),L)),d=sqrt(dot(sq(v+p),L)),m=sqrt(dot(M,L)),lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));if(hi-lo<max(.03,hi*.10))return texture2D(t,v).rgb;
     vec2 D=vec2(-((a+b)-(c+d)),(a+c)-(b+d));D=clamp(D/(min(abs(D.x),abs(D.y))+max((a+b+c+d)*.03,.004)),-8.,8.)*p;vec3 A=.5*(sq(v-D/6.)+sq(v+D/6.)),B=A*.5+.25*(sq(v-D*.5)+sq(v+D*.5));float l=sqrt(dot(B,L));vec3 r=l<lo||l>hi?A:B;return r/max(1.-max(r.r,max(r.g,r.b)),.05);}
    void main(){vec4 c0=texture2D(t,v);const vec3 L=vec3(.2126,.7152,.0722);vec2 p=1./size;if(fx>.5)c0.rgb=smoothed(p);
    // a lens focused on the car: what lies far behind is a little out of focus. Only for the menu
    if(soft>0.){float d=texture2D(z,v).r;vec4 q=inv*vec4(v*2.-1.,clamp((d-lens.z)/(1.-lens.z),0.,1.)*2.-1.,1.);float D=-q.z/q.w,R=soft*size.y*.0052*smoothstep(9.,55.,d>=.999999?1e4:D);if(R>.6){vec3 s=min(c0.rgb,vec3(9.));float w=1.;for(float i=1.;i<22.;i++){float a=i*2.399963,l=sqrt(i/21.);vec2 u=v+vec2(cos(a),sin(a))*l*R*p;float e=texture2D(z,u).r;if(e<.999999){vec4 h=inv*vec4(u*2.-1.,(e-lens.z)/(1.-lens.z)*2.-1.,1.);if(-h.z/h.w<9.)continue;}s+=min(texture2D(t,u).rgb,vec3(9.));w++;}c0.rgb=s/w;}}vec3 c=c0.rgb,g=texture2D(b,v).rgb;float m=log2(max(dot(c,L),0.)+.004),q=.25*(log2(dot(texture2D(t,v+vec2(p.x,0.)).rgb,L)+.004)+log2(dot(texture2D(t,v-vec2(p.x,0.)).rgb,L)+.004)+log2(dot(texture2D(t,v+vec2(0.,p.y)).rgb,L)+.004)+log2(dot(texture2D(t,v-vec2(0.,p.y)).rgb,L)+.004));
    c*=exp2(clamp((m-q)*crisp,-.30,.30));if(wetOn>.5&&c0.a<.988){vec2 j=1.4/vec2(textureSize(wt,0));vec4 w=(texture2D(wt,v+j*vec2(.3,1.))+texture2D(wt,v+j*vec2(-1.,.3))+texture2D(wt,v+j*vec2(1.,-.3))+texture2D(wt,v-j*vec2(.3,1.))+texture2D(wt,v))*.2;float mi=1.-c0.a;if(w.a>.01)c=mix(c,w.rgb*mi+c*(1.-mi)*.62,w.a);}if(on.x>.5){float d=texture2D(z,v).r;if(d<.999999&&d>=lens.z){vec4 q=inv*vec4(v*2.-1.,(d-lens.z)/(1.-lens.z)*2.-1.,1.);float D=-q.z/q.w;vec2 S=vec2(textureSize(sh,0)),u=v*S-.5,f=fract(u);ivec2 i=ivec2(floor(u));vec2 s=vec2(0.);float w=0.;for(int k=0;k<4;k++){ivec2 e=ivec2(k&1,k>>1);vec3 a=texelFetch(sh,clamp(i+e,ivec2(0),ivec2(S)-1),0).rgb;float j=mix(1.-f.x,f.x,float(e.x))*mix(1.-f.y,f.y,float(e.y))*exp(-abs(a.b-D)/(.02+.02*D))+1e-5;s+=a.rg*j;w+=j;}s/=w;s=mix(s,vec2(1.),clamp(c0.a-1.,0.,1.));
      float bright=smoothstep(.25,1.6,dot(c,L)),k=mix(s.x,1.,.42*bright);vec3 al=clamp(c*1.2,0.,.75);c*=max(vec3(k),vec3(k)/(1.-al*(1.-k)))*mix(1.,s.y,on.y*mix(.35,.62,bright));}}
    c=mix(c,g,glow)*gain*exp2(clamp((-1.25-texture2D(ex,vec2(.5)).r)*.34,-.42,.62));if(on.z>0.)c+=texture2D(ry,v).rgb*vec3(1.,.86,.66)*on.z;      // a camera's own sharpening
vec2 e=(v-.5)*vec2(size.x/size.y,1.);c*=1.-look.z*smoothstep(.35,1.15,length(e));
    c=AgXToneMapping(c*vec3(.965,1.,1.055));float l=dot(c,vec3(.2126,.7152,.0722));c=max(vec3(0.),mix(vec3(l),c,look.y));{float bl=max(0.,c.b-max(c.r,c.g));c.rg+=bl*vec2(.10,.13);c.b-=bl*.10;}c=pow(c,vec3(look.x))*mix(vec3(1.),mix(vec3(.955,1.,1.06),vec3(1.03,1.,.955),smoothstep(0.,.55,l)),mix(.35,1.,on.y));vec4 o=sRGBTransferOETF(vec4(c,1.));
    float s=n1(gl_FragCoord.xy+fract(time*7.13)*517.)-.5;o.rgb+=s*(1./255.+look.w*(1.-.6*l));gl_FragColor=o;}`, {toneMapped: true});
  let rt = null, half = null, half2 = null, half3 = null, quart = null, chain = [], W = 0, H = 0, S = -1;
  const fit = (w, h, s) => { if (w === W && h === H && s === S) return; W = w; H = h; S = s; rt?.dispose(); chain.forEach(c => c.dispose()); half?.dispose(); half2?.dispose(); half3?.dispose(); quart?.dispose(); rt = RT(w, h, {samples: s, depthBuffer: true}); rt.depthTexture = new T.DepthTexture(w, h, T.UnsignedIntType); rt.depthTexture.minFilter = rt.depthTexture.magFilter = T.NearestFilter; half = RT(w >> 1, h >> 1, {minFilter: T.NearestFilter, magFilter: T.NearestFilter}); half2 = half.clone(); half3 = RT(w >> 1, h >> 1); quart = RT(w >> 2, h >> 2); chain = []; for (let i = 0, a = w, b = h; i < 6 && Math.min(a, b) > 12; i++) { a = Math.max(1, a >> 1); b = Math.max(1, b >> 1); chain.push(RT(a, b)); } };
  const run = (m, target) => { quad.material = m; renderer.setRenderTarget(target); renderer.render(scene, cam); };
  return {
    film: film.uniforms, glow: true, shade: true, shafts: true, mirror: true, steps: 5, dt: 1, cut() { fresh = true; },
    // the camera of the picture, the share of the depth kept for the cabin, and where the sun is
    lens(cam, near, sun, k) { const U = lensU; U.inv.value.copy(cam.projectionMatrixInverse); U.prj.value.copy(cam.projectionMatrix); U.lens.value.set(W, H, near, 0); const s = U.sunV.value.copy(sun).transformDirection(cam.matrixWorldInverse), p = U.sunS.value; if (s.z < -.05) { const e = new T.Vector3().copy(s).multiplyScalar(100).applyMatrix4(cam.projectionMatrix); p.set(e.x * .5 + .5, e.y * .5 + .5, k * Math.min(1, (-s.z - .05) * 4), 0); if (Math.max(Math.abs(e.x), Math.abs(e.y)) > 2.2) p.z = 0; } else p.set(0, 0, 0, 0); wet.uniforms.upV.value.set(0, 1, 0).transformDirection(cam.matrixWorldInverse); this.sunny = k; },
    begin(w, h, samples = 4) { fit(Math.max(2, Math.round(w)), Math.max(2, Math.round(h)), samples); renderer.setRenderTarget(rt); renderer.clear(); return rt; },
    end(view) {      // view(): sets where on the page it goes
      if (this.glow) { let src = rt.texture, w = W, h = H; chain.forEach((c, i) => { down.uniforms.t.value = src; down.uniforms.p.value.set(1 / w, 1 / h); down.uniforms.first.value = i ? 0 : 1; run(down, c); src = c.texture; w = c.width; h = c.height; }); for (let i = chain.length - 2; i >= 0; i--) { up.uniforms.t.value = chain[i + 1].texture; up.uniforms.p.value.set(1 / chain[i + 1].width, 1 / chain[i + 1].height); run(up, chain[i]); } }
      const on = film.uniforms.on.value.set(this.shade ? 1 : 0, this.sunny || 0, 0); lensU.z.value = rt.depthTexture; if (this.shade) { occl.uniforms.steps.value = this.steps; occl.uniforms.tC.value = rt.texture; run(occl, half); calm.uniforms.t.value = half.texture; run(calm, half2); film.uniforms.sh.value = half2.texture; } if (this.shafts && lensU.sunS.value.z > .01) { run(rays, quart); film.uniforms.ry.value = quart.texture; on.z = .12; }
      film.uniforms.wetOn.value = this.mirror ? 1 : 0; if (this.mirror) { wet.uniforms.t.value = rt.texture; run(wet, half3); film.uniforms.wt.value = half3.texture; }
      { const a = eyes[turn], b = eyes[turn ^= 1]; adapt.uniforms.t.value = a.texture; adapt.uniforms.b.value = this.glow ? chain[Math.min(3, chain.length - 1)].texture : rt.texture; adapt.uniforms.k.value = fresh ? 1 : 1 - Math.exp(-this.dt * 1.6); fresh = false; run(adapt, b); film.uniforms.ex.value = b.texture; this.eye = b; }
      film.uniforms.fx.value = S ? 0 : 1; film.uniforms.t.value = rt.texture; film.uniforms.b.value = this.glow ? chain[0].texture : rt.texture; film.uniforms.size.value.set(W, H); quad.material = film; renderer.setRenderTarget(null); view?.(); renderer.render(scene, cam);
    },
  };
}
