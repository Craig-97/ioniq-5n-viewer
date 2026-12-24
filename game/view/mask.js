// Most of the world outside is hidden by the car round it. The car's solid parts go into the depth buffer first, so that no hidden piece of track is ever painted.
import * as T from './vendor/three.min.js';
export function buildMask(renderer) {
  const gl = renderer.getContext(), mat = new T.MeshBasicMaterial({colorWrite: false, side: T.DoubleSide}), scene = new T.Scene(); let pairs = []; scene.matrixWorldAutoUpdate = false;
  const solid = m => { const a = m.material; return !Array.isArray(a) && !a.transparent && a.opacity === 1 && !a.alphaTest && !a.isShaderMaterial && a.depthWrite && a.visible; };
  return {
    get size() { return pairs.length; },
    // small or finely made parts cost more than they hide
    collect(root) { scene.clear(); pairs = []; root.updateMatrixWorld(); root.traverse(m => { if (!m.isMesh || m.userData.x || m.isInstancedMesh || m.isSkinnedMesh) return; const g = m.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); const R = g.boundingSphere.radius * m.matrixWorld.getMaxScaleOnAxis(), n = (g.index || g.attributes.position).count / 3; if (R < .22 || n > 30000 * R * R) return; const p = new T.Mesh(g, mat); p.matrixAutoUpdate = false; p.matrixWorld = m.matrixWorld; scene.add(p); pairs.push([p, m]); }); },
    draw(camera, layers) { for (const [p, m] of pairs) { let on = solid(m) && m.layers.test(layers); for (let o = m; on && o; o = o.parent) on = o.visible; p.visible = on && !(m.material.userData.dents?.value > 0); }   // a dented panel no longer has the shape known here
 gl.depthRange(0, .01); renderer.render(scene, camera); gl.depthRange(.01, 1); },
    end() { gl.depthRange(0, 1); },
  };
}
