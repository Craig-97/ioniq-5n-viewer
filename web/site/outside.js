// The world outside the car: places the circuit round the car, moves it while driving, and feeds the mirrors.
import * as T from './vendor/three.min.js';
import {loadCircuit, SUN} from './circuit.js';
const GROUND = -.265;       // road below the cabin floor, metres: from the wheels and the car's height, over the photos of the outside
export async function buildOutside(renderer, progress) {
  const c = await loadCircuit(progress, renderer), scene = new T.Scene(), place = new T.Group(), m = new T.Matrix4(), q = new T.Quaternion(), centre = new T.Vector3(), sun = new T.Vector3(), tilt = new T.Quaternion(), turn = new T.Euler();
  place.matrixAutoUpdate = false; place.add(c.group); scene.add(c.sky, place); scene.onBeforeRender = (r, s, cam) => { c.lite = !(cam.layers.mask >> 4 & 1); c.grass?.update(cam); };      // mirrors and the light probe do without the finest grain
  const rear = new T.WebGLRenderTarget(768, 256, {type: T.HalfFloatType, minFilter: T.LinearFilter, samples: 4}), back = new T.PerspectiveCamera(42, 3, .5, 5000), tan = Math.tan(21 * Math.PI / 180);
  const behind = new T.WebGLCubeRenderTarget(512, {type: T.HalfFloatType, generateMipmaps: false, minFilter: T.LinearFilter}), look = new T.CubeCamera(.03, 9, behind);
  // Mirror glass: looks the reflected way into a picture taken out of the back of the car. The cabin mirror sees the seats and the driver too, drawn once, with the moving picture in the windows.
  const glass = inner => new T.ShaderMaterial({uniforms: {rear: {value: rear.texture}, t: {value: new T.Vector2(tan * 3, tan)}, inner: {value: inner ? 1 : 0}, cab: {value: behind.texture}}, vertexShader: 'varying vec3 w,n;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*p;}',
    fragmentShader: `uniform sampler2D rear;uniform samplerCube cab;uniform vec2 t;uniform float inner;varying vec3 w,n;
      void main(){vec3 N=normalize(n),V=normalize(w-cameraPosition),r=reflect(V,N);vec2 s=r.xy/max(.12,-r.z)/t*.5+.5;s=1.-abs(1.-mod(s,2.));   // past the edge of the picture it folds back rather than smearing
      vec3 c=texture2D(rear,s).rgb;if(inner>.5){vec4 k=textureCube(cab,r);c=k.rgb*1.15+c*(1.-clamp(k.a,0.,1.));}c*=vec3(.80,.84,.86);
      gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }`});
  let at = c.startS, hand = 1;
  const api = {
    circuit: c, scene, rear, sun, tilt, centre, place: place.matrix, inner: glass(true), door: glass(false), get s() { return at; },
    set(s, h = hand, body) { hand = h; at = ((s % c.length) + c.length) % c.length; const p = c.pose(at); q.copy(p.quaternion); if (body) q.multiply(tilt.setFromEuler(turn.set(body.nod, 0, body.lean))); else tilt.identity(); q.invert(); centre.set(hand * .371, GROUND + (body ? body.heave : 0), .25); m.makeTranslation(-p.position.x, -p.position.y, -p.position.z).premultiply(new T.Matrix4().makeRotationFromQuaternion(q)); m.elements[12] += centre.x; m.elements[13] += centre.y; m.elements[14] += centre.z; place.matrix.copy(m); place.matrixWorldNeedsUpdate = true; c.sky.quaternion.copy(q); sun.copy(SUN).applyQuaternion(q).normalize(); },
    inside(world, mirror, layers) { mirror.getWorldPosition(look.position); if (look.coordinateSystem !== renderer.coordinateSystem) { look.coordinateSystem = renderer.coordinateSystem; look.updateCoordinateSystem(); } look.updateMatrixWorld(true); const v = mirror.visible; mirror.visible = false;
      for (const f of [0, 1, 5]) { const e = look.children[f]; e.layers.set(0); for (const l of layers) e.layers.enable(l); renderer.setRenderTarget(behind, f); renderer.clear(); renderer.render(world, e); } renderer.setRenderTarget(null); mirror.visible = v; },
    mirrors() { back.position.set(hand * .371, .98, -1.2); back.rotation.set(0, 0, 0); back.updateMatrixWorld(); renderer.setRenderTarget(rear); renderer.clear(); renderer.render(scene, back); renderer.setRenderTarget(null); },
  };
  api.set(at); return api;
}
