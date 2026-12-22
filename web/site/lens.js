// What the Osmo Action 4 would record. The car's inside and the world outside are drawn in every direction from the lens,
// each into its own cube, then put together and bent the way the lens bends them. The camera is bolted to the car, so while
// driving only the outside has to be drawn again.
import * as T from './vendor/three.min.js';
export const LENSES = {
  wide: {label: 'Full 155°', half: 77.5, flat: 0, note: 'Everything the lens can see, curved edges and all.'},
  standard: {label: 'Standard, dewarped', half: 55, flat: 1, note: 'Straighter and narrower. DJI does not publish this angle, so it is an estimate.'},
};
const cube = n => new T.WebGLCubeRenderTarget(n, {type: T.HalfFloatType, generateMipmaps: false, minFilter: T.LinearFilter});
// A cube cannot be drawn with smooth edges directly, so each face is drawn flat with four samples a pixel and then copied in.
function smoother(renderer) {
  const pads = {}, scene = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), mat = new T.ShaderMaterial({depthTest: false, depthWrite: false, blending: T.NoBlending, toneMapped: false, uniforms: {t: {value: null}}, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'uniform sampler2D t;varying vec2 v;void main(){gl_FragColor=texture2D(t,v);}'}), quad = new T.Mesh(new T.PlaneGeometry(2, 2), mat); quad.frustumCulled = false; scene.add(quad);
  return {pad: n => pads[n] ||= new T.WebGLRenderTarget(n, n, {type: T.HalfFloatType, samples: 4, minFilter: T.NearestFilter, magFilter: T.NearestFilter, generateMipmaps: false}), copy(pad, target, face) { mat.uniforms.t.value = pad.texture; renderer.setRenderTarget(target, face); renderer.render(scene, cam); }, drop(n) { pads[n]?.dispose(); delete pads[n]; }};
}
export function buildLens(renderer, size) {
  const eye = new T.Object3D(), inside = [cube(size), cube(size)], live = cube(Math.min(size, 1024)); let outside = cube(Math.min(size, 1024)), front = 0;
  const smooth = smoother(renderer), near = new T.CubeCamera(.012, 12, inside[0]), far = new T.CubeCamera(.3, 6000, outside);
  const mat = new T.ShaderMaterial({depthTest: false, depthWrite: false, uniforms: {inA: {value: inside[0].texture}, inB: {value: inside[1].texture}, fade: {value: 0}, outC: {value: outside.texture}, liveC: {value: live.texture}, useLive: {value: 0}, turn: {value: new T.Matrix4()}, aspect: {value: 16 / 9}, half_: {value: 1.35}, flat_: {value: 0}},
    vertexShader: 'varying vec2 p;void main(){p=position.xy;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `uniform samplerCube inA,inB,outC,liveC;uniform mat4 turn;uniform float aspect,half_,flat_,fade,useLive;varying vec2 p;
      void main(){vec2 q=vec2(p.x*aspect,p.y)/sqrt(aspect*aspect+1.);float r=length(q);float a=flat_>.5?atan(r*tan(half_)):r*half_;
      vec3 d=vec3(r>1e-5?q/r*sin(a):vec2(0.),-cos(a));d=(turn*vec4(d,0.)).xyz;
      vec4 c=textureCube(inA,d);if(fade>0.)c=mix(c,textureCube(inB,d),fade);if(useLive>.5){vec4 l=textureCube(liveC,d);c=l+c*(1.-l.a);}
      vec3 k=c.rgb+textureCube(outC,d).rgb*(1.-clamp(c.a,0.,1.));k*=mix(1.,.80,smoothstep(.55,1.05,r));gl_FragColor=vec4(k,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`});
  // where the inside of the car fills the view, the world behind it need not be drawn
  const gate = new T.Mesh(new T.BoxGeometry(2, 2, 2), new T.ShaderMaterial({side: T.BackSide, colorWrite: false, depthFunc: T.AlwaysDepth, uniforms: {a: mat.uniforms.inA, b: mat.uniforms.inB, fade: mat.uniforms.fade, e: {value: 3 / size}}, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position.z=-.9999*gl_Position.w;}',
    fragmentShader: `uniform samplerCube a,b;uniform float fade,e;varying vec3 d;float m(vec3 q){return min(textureCube(a,q).a,fade>0.?textureCube(b,q).a:1.);}
      void main(){vec3 n=abs(d),x=n.x>.99?vec3(0.,e,0.):vec3(e,0.,0.),y=n.z>.99?vec3(0.,e,0.):vec3(0.,0.,e);if(min(m(d),min(min(m(d+x),m(d-x)),min(m(d+y),m(d-y))))<.999)discard;gl_FragColor=vec4(0.);}`})), gates = new T.Scene(); gate.frustumCulled = false; gates.add(gate);
  const quad = new T.Mesh(new T.PlaneGeometry(2, 2), mat); quad.frustumCulled = false; const scene = new T.Scene(); scene.add(quad); const cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  // which of the six faces this lens can see at all
  const seen = (lens, aspect) => { const L = LENSES[lens], h = L.half * Math.PI / 180, on = new Set(), d = new T.Vector3(); for (let i = -12; i <= 12; i++) for (let j = -8; j <= 8; j++) { const x = i / 12 * aspect, y = j / 8, k = Math.hypot(aspect, 1), r = Math.hypot(x, y) / k, a = L.flat ? Math.atan(r * Math.tan(h)) : r * h, s = r ? Math.sin(a) / (r * k) : 0; d.set(x * s, y * s, -Math.cos(a)).applyQuaternion(eye.quaternion); const m = [Math.abs(d.x), Math.abs(d.y), Math.abs(d.z)], t = Math.max(...m) * .985; if (m[0] >= t) on.add(d.x > 0 ? 0 : 1); if (m[1] >= t) on.add(d.y > 0 ? 2 : 3); if (m[2] >= t) on.add(d.z > 0 ? 4 : 5); } return [...on]; };
  const shoot = (rig, target, world, faces, layer = 0, extra) => { rig.position.copy(eye.position); if (rig.coordinateSystem !== renderer.coordinateSystem) { rig.coordinateSystem = renderer.coordinateSystem; rig.updateCoordinateSystem(); } rig.updateMatrixWorld(true); for (const f of faces) { const c = rig.children[f]; const pad = smooth.pad(target.width); renderer.setRenderTarget(pad); renderer.clear(); c.layers.set(layer); if (extra) { c.layers.set(0); renderer.render(gates, c); c.layers.enable(4); } renderer.render(world, c); if (extra) { renderer.clearDepth(); c.layers.set(extra[1]); renderer.render(extra[0], c); } smooth.copy(pad, target, f); } renderer.setRenderTarget(null); };
  return {
    eye, seen, get outsideSize() { return outside.width; },
    setOutside(n) { if (n === outside.width) return; outside.dispose(); outside = cube(n); mat.uniforms.outC.value = outside.texture; },
    cabin(world, faces) { shoot(near, inside[front], world, faces); mat.uniforms.fade.value = front; },               // at once
    next(world, faces) { shoot(near, inside[1 - front], world, faces); }, swap() { front = 1 - front; }, fade(k) { mat.uniforms.fade.value = front ? k : 1 - k; },   // k: 0 old .. 1 the newly drawn one
    world(outer, faces, car, layer) { shoot(far, outside, outer, faces, 0, [car, layer]); },
    live(world, faces, layer) { shoot(near, live, world, faces, layer); }, set useLive(v) { mat.uniforms.useLive.value = v ? 1 : 0; },
    draw(lens, aspect) { const u = mat.uniforms, L = LENSES[lens]; u.turn.value.makeRotationFromQuaternion(eye.quaternion); u.aspect.value = aspect; u.half_.value = L.half * Math.PI / 180; u.flat_.value = L.flat; renderer.render(scene, cam); },
  };
}
