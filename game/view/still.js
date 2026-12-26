// Sharp sun shadows of everything that stands about: buildings, fences, posts and trees near the eye are drawn from the sun into one large picture, which is kept until the eye has moved on.
// The light stored for the whole place (1 m to the point away from the lap) takes over further out.
import * as T from './vendor/three.min.js';
import {SUN} from './surface.js';
const HALF = 88, STEP = 16;
export function buildStill(renderer, circuit) {
  const uni = circuit.uni, S = new T.Scene(), box = 'uniform vec3 qlo,qext;', pick = {qlo: uni.qlo, qext: uni.qext}; S.matrixWorldAutoUpdate = false;
  const solid = new T.ShaderMaterial({uniforms: pick, side: T.DoubleSide, colorWrite: false, vertexShader: box + 'void main(){gl_Position=projectionMatrix*viewMatrix*vec4(qlo+position*qext,1.);}', fragmentShader: 'void main(){}'});
  // chain link: one point of the picture covers more than a mesh, so it lets a share of the light through
  const wire = new T.ShaderMaterial({uniforms: pick, side: T.DoubleSide, colorWrite: false, vertexShader: box + 'attribute vec3 fence;varying vec3 f;void main(){f=fence;gl_Position=projectionMatrix*viewMatrix*vec4(qlo+position*qext,1.);}', fragmentShader: 'varying vec3 f;void main(){float px=abs(fract(f.x/3.+.5)-.5)*3.;if(px>.045&&abs(f.y-f.z+.03)>.03&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>.24)discard;}'});
  // a tree is its picture as seen from the sun
  const tree = new T.ShaderMaterial({uniforms: {tTsky: uni.tTsky, sun: {value: SUN}}, side: T.DoubleSide, colorWrite: false, vertexShader: `attribute vec4 a,b;uniform vec3 sun;varying vec4 vF;varying float vM;
void main(){float t=b.y,h=a.w,w=b.x,row,y0=0.;vec2 c=position.xy;float k=fract(b.w*7.31);if(t>5.5){gl_Position=vec4(2.);return;}if(t<2.5){row=t<.5?0.:t<1.5?(k<.55?1.:0.):2.;y0=k<.75?.30:.12;w=h*.5*clamp(w/h,.8,1.7)*1.12/(1.-y0);}else if(t<4.5){row=k<.5?3.:4.;y0=.10;w=h*1.25*clamp(w/h,.75,1.35);}else{row=k<.5?3.:4.;y0=.30;h*=1.15;w*=1.12;}
vec3 r=normalize(vec3(sun.z,0.,-sun.x));vec3 p=a.xyz+r*(c.x*w)+vec3(0.,c.y*h,0.);float an=atan(sun.x,-sun.z)/6.2831853*8.+8.,i=floor(an);vM=smoothstep(.12,.88,an-i);float x=clamp(c.x+.5,.004,.996),y=1.-mix(y0,1.,c.y);vF=vec4((mod(i,8.)+x)*.125,(row+clamp(y,.003,.997))/6.,(mod(i+1.,8.)+x)*.125,0.);vF.w=vF.y;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
    fragmentShader: 'uniform sampler2D tTsky;varying vec4 vF;varying float vM;void main(){float al=mix(texture2D(tTsky,vF.xy).r,texture2D(tTsky,vF.zw).r,vM);if(al<.36+.22*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))))discard;}'});
  const put = (g, m, ball) => { const o = new T.Mesh(g, m); o.matrixAutoUpdate = false; g.boundingSphere ||= ball; o.frustumCulled = !!g.boundingSphere; S.add(o); return o; };
  for (const t of circuit.tiles) put(t.near.geometry, solid);
  for (const o of circuit.group.children) if (/^fence/.test(o.name)) put(o.geometry, wire); else if (/^trees/.test(o.name)) put(o.geometry, tree);
  for (const [g, m] of circuit.dress?.casters || []) put(g, m);
  const cam = new T.OrthographicCamera(-HALF, HALF, HALF, -HALF, 1, 520), m = new T.Matrix4().lookAt(SUN, new T.Vector3(), new T.Vector3(0, 1, 0)), X = new T.Vector3().setFromMatrixColumn(m, 0), Y = new T.Vector3().setFromMatrixColumn(m, 1), bias = new T.Matrix4().makeTranslation(.5, .5, .5).multiply(new T.Matrix4().makeScale(.5, .5, .5)), at = new T.Vector3(1e9, 0, 0), q = new T.Vector3(); let rt = null, size = -1;
  const none = new T.DepthTexture(1, 1); none.compareFunction = T.LessEqualCompare; uni.tStill.value = none; { const q = new T.WebGLRenderTarget(1, 1, {depthBuffer: true}); q.depthTexture = none; renderer.setRenderTarget(q); renderer.clear(); renderer.setRenderTarget(null); }
  cam.quaternion.setFromRotationMatrix(m);
  const api = {
    drawn: 0, scene: S,
    size(n) { if (n === size) return; size = n; rt?.dispose(); rt = null; at.set(1e9, 0, 0); if (!n) { uni.tStill.value = none; uni.stillOn.value.set(0, 0, 0); return; } rt = new T.WebGLRenderTarget(n, n, {depthBuffer: true}); rt.depthTexture = new T.DepthTexture(n, n); rt.depthTexture.compareFunction = T.LessEqualCompare; rt.depthTexture.minFilter = rt.depthTexture.magFilter = T.LinearFilter; renderer.setRenderTarget(rt); renderer.clear(); renderer.setRenderTarget(null); uni.tStill.value = rt.depthTexture; },
    again() { at.x = 1e9; },
    // eye: where the picture is taken from; the shadows reach a little further ahead than behind
    update(eye, ahead) {
      if (size < 1) return; q.copy(eye).addScaledVector(ahead, 26); if (q.distanceTo(at) < STEP) return; at.copy(q); const s = 2 * HALF / size, a = Math.round(q.dot(X) / s) * s - q.dot(X), b = Math.round(q.dot(Y) / s) * s - q.dot(Y);
      cam.position.copy(q).addScaledVector(X, a).addScaledVector(Y, b).addScaledVector(SUN, 260); cam.updateMatrixWorld(true); renderer.setRenderTarget(rt); renderer.clear(); renderer.render(S, cam); renderer.setRenderTarget(null); uni.mStill.value.copy(bias).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse); uni.stillOn.value.set(1, .045 / (2 * HALF), .10 / 519); api.drawn++;
    },
  };
  return api;
}
