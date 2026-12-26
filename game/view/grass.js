// Grass that stands up from the turf round the car: tufts of blades in squares of 8 m, fewer and wider with distance, so the change-over to the painted ground is not seen.
// Colour, light and shadow are read from the same maps as the ground below, height from a map of the ground drawn once at the start.
import * as T from './vendor/three.min.js';
import {VERT, AIR, OUT, turfAt, lightGLSL} from './surface.js';
export const LAYER = 4;                       // only cameras that ask for it draw it (not the mirrors, not the light probe)
const SIDE = 8, REACH = 84, BLADES = 6, MAX = 4200, POOL = 230;
export function buildGrass(renderer, group, uni, G) {
  if (!renderer || !renderer.extensions.has('EXT_color_buffer_float') || renderer.capabilities.maxVertexTextures < 8) return null;
  // height of the ground, seen from above, half a metre to the point; the road is a hole in it
  const N = 2048, near = uni.near.value, size = 1 / near.z, rt = new T.WebGLRenderTarget(N, N, {format: T.RGBAFormat, type: T.FloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: true, generateMipmaps: false});
  { const s = new T.Scene(), m = new T.ShaderMaterial({uniforms: uni, side: T.DoubleSide, vertexShader: 'uniform vec3 qlo,qext;uniform vec4 near;varying float y;void main(){vec3 p=qlo+position*qext;y=p.y;gl_Position=vec4((p.xz-near.xy)*near.z*2.-1.,-p.y*.004,1.);}', fragmentShader: 'varying float y;void main(){gl_FragColor=vec4(y,1.,0.,1.);}'}), old = renderer.getRenderTarget(), cc = renderer.getClearColor(new T.Color()), ca = renderer.getClearAlpha();
    for (const e of group.children) if (e.name.startsWith('ground')) { const q = new T.Mesh(e.geometry, m); q.frustumCulled = false; s.add(q); } renderer.setRenderTarget(rt); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(s, new T.OrthographicCamera(-1, 1, 1, -1, 0, 1)); renderer.setRenderTarget(old); renderer.setClearColor(cc, ca); m.dispose(); } uni.tH.value = rt.texture;
  // which squares hold any grass at all: the others (road, gravel, yards) are never drawn
  const CX = Math.floor(near.x / SIDE), CZ = Math.floor(near.y / SIDE), CN = Math.ceil(size / SIDE) + 1, some = new Uint8Array(CN * CN * 4);
  { const q = new T.WebGLRenderTarget(CN, CN, {depthBuffer: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter}), s = new T.Scene(), m = new T.ShaderMaterial({depthTest: false, uniforms: {near: uni.near, tH: {value: rt.texture}, tClass: uni.tClass}, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform vec4 near;uniform sampler2D tH,tClass;void main(){vec2 c=(floor(gl_FragCoord.xy)+vec2(${CX}.,${CZ}.))*${SIDE}.;float n=0.;for(int i=0;i<18;i++)for(int j=0;j<18;j++){vec2 u=(c+(vec2(float(i),float(j))-.5)*.5-near.xy)*near.z;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)continue;vec2 k=textureLod(tClass,u,0.).rg;if(texture2D(tH,u).g>.4&&max(k.r,k.g)<.5+.98/8.*.75)n++;}gl_FragColor=vec4(n>0.?1.:0.,0.,0.,1.);}`}), g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const o = new T.Mesh(g, m), old = renderer.getRenderTarget(); o.frustumCulled = false; s.add(o); renderer.setRenderTarget(q); renderer.render(s, new T.OrthographicCamera(-1, 1, 1, -1, 0, 1)); renderer.readRenderTargetPixels(q, 0, 0, CN, CN, some); renderer.setRenderTarget(old); q.dispose(); m.dispose(); g.dispose(); }
  const bare = (x, z) => { const i = x - CX, j = z - CZ; return i < 0 || j < 0 || i >= CN || j >= CN || !some[(j * CN + i) * 4]; };
  // one tuft: blades that lean out from the middle; each corner knows its blade, its height on it and its side
  const P = [], I = []; let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let b = 0; b < BLADES; b++) { const o = P.length / 3; for (const [h, s] of [[0, -.8], [0, .8], [.36, -1], [.36, 1], [.72, -.68], [.72, .68], [1, 0]]) P.push(b, h, s); I.push(o, o + 1, o + 2, o + 2, o + 1, o + 3, o + 2, o + 3, o + 4, o + 4, o + 3, o + 5, o + 4, o + 5, o + 6); }
  const at = new Float32Array(MAX * 4); for (let i = 0; i < MAX; i++) at.set([rnd() * SIDE, rnd() * SIDE, i / MAX, rnd()], i * 4);
  const pos = new T.Float32BufferAttribute(P, 3), inst = new T.InstancedBufferAttribute(at, 4), u = {...uni, tH: {value: rt.texture}, o3: {value: new T.Vector3()}, px: {value: .001}, fat: {value: 1}, amt: {value: 1}, eye: {value: new T.Vector3()}, carBox: {value: [new T.Vector4(-1e4, 0, 0, 1), new T.Vector4(-1e4, 0, 0, 1)]}, carY: {value: [0, 0]}};
  const mat = new T.ShaderMaterial({side: T.DoubleSide, uniforms: u, vertexShader: VERT + `uniform vec4 carBox[2];uniform float carY[2];uniform vec4 wxA,wxB;uniform vec3 wsky,stillOn;uniform highp sampler2DShadow tStill;uniform mat4 mStill;
attribute vec4 at;uniform sampler2D tH,tNear,tClass,tDetail;uniform vec3 o3,eye;uniform float px,fat,amt;varying vec3 vC;const vec3 SUND=vec3(${uniSun()});const vec3 SUN0=vec3(${uniCol('SUNC')});
#define SUNC (SUN0*wxA.x)
  ` + lightGLSL(G) + turfAt + `
  float h1(float n){return fract(sin(n)*43758.5453);}
  void main(){vec2 p=o3.xz+at.xy;float rank=at.z,rn=at.w;vec2 u=(p-near.xy)*near.z;gl_Position=vec4(2.,2.,2.,1.);vC=vec3(0.);vP=vec3(0.);vD=vec3(0.,0.,1.);if(u.x<.002||u.y<.002||u.x>.998||u.y>.998)return;
   // ground here
   vec2 q=u*${N}.-.5;ivec2 i=ivec2(floor(q));vec2 f=q-floor(q);vec2 a=texelFetch(tH,i,0).rg,b=texelFetch(tH,i+ivec2(1,0),0).rg,c=texelFetch(tH,i+ivec2(0,1),0).rg,d=texelFetch(tH,i+ivec2(1,1),0).rg;vec2 s=mix(mix(a,b,f.x),mix(c,d,f.x),f.y);if(s.y<.45)return;float y=s.x/s.y;
   vec3 g0=vec3(p.x,y,p.y);float dist=distance(g0,eye),den=min(1.,pow(9./max(dist,9.),1.45));den*=amt*smoothstep(${REACH}.,${REACH - 22}.,dist);float grow=smoothstep(0.,1.,(den-rank)*2.2/max(den,.02));if(rank>den)return;
   vec3 k=textureLod(tClass,u,0.).rgb;float n1=textureLod(tDetail,p*.47,2.).r-.5,n2=textureLod(tDetail,p*.113,2.).r-.5,gv=(k.g-.5)/.98*8.+n2,hd=(k.r-.5)/.98*8.+n2*.8;if(max(gv,hd)>-.08)return;
   Lit L=lightAt(p,vec2(0.),vec2(0.));if(stillOn.x>.5){vec3 q=(mStill*vec4(g0+vec3(0.,.05,0.),1.)).xyz;float e=length(q.xy-.5);if(e<.49&&q.z<1.){float z=q.z-stillOn.z,o=stillOn.y;float s1=texture(tStill,vec3(q.xy,z)),fr=fat>1.5?1.:smoothstep(5.,9.6,dist);L.sun=mix(fr>.99?s1:mix(.25*(texture(tStill,vec3(q.xy+vec2(o,0.),z))+texture(tStill,vec3(q.xy-vec2(o,0.),z))+texture(tStill,vec3(q.xy+vec2(0.,o),z))+texture(tStill,vec3(q.xy-vec2(0.,o),z))),s1,fr),L.sun,smoothstep(.36,.49,e));}}float bare=L.wear*1.15+n1*.12;if(bare>.30+rn*.35)return;
   float mow=k.b,edge=smoothstep(-.9,-.1,max(gv,hd))+smoothstep(.95,.5,s.y),tall=mix(.23+.20*n2,.062+.030*n1,mow)*(.65+.7*h1(rn*91.7))*(1.+.8*edge*step(.5,h1(rn*17.3)))*mix(.72,1.,grow);tall*=smoothstep(1.4,.35,bare*2.4);
   float fine=smoothstep(1.2,7.,dist*px/.0028);float bl=position.x,hh=position.y,r=h1(rn*311.+bl*7.13),r2=h1(rn*173.+bl*3.7);
   // a few stalks in the long grass carry seed or a flower: buttercups, daisies and clover in drifts
   float zz=position.z,hd_=0.;vec3 fc=vec3(0.);float far_=fat>1.5?1.:smoothstep(5.,9.6,dist);if(mow<.5&&fat<1.5&&dist<9.6){float dr=textureLod(tDetail,p*.043+.3,2.).g-.5,pick=h1(rn*57.3+bl*1.91),sd_=.030+.05*step(.5,h1(rn*9.1)),fw=clamp(.012+dr*.16,0.,.05),keep=smoothstep(9.5,6.5,dist);if(pick<sd_+fw){float seed=step(fw,pick);hd_=keep;float kd=h1(floor(p.x*.21)*7.1+floor(p.y*.21)*3.3);fc=seed>.5?mix(vec3(.235,.165,.105),vec3(.225,.140,.135),r):kd<.45?vec3(.70,.50,.015):kd<.80?vec3(.66,.66,.62):vec3(.42,.16,.30);
    tall=mix(tall,tall*mix(1.05,1.32,seed)+.03,keep);float up=hh;zz=mix(zz,hh<.2?zz*.45:hh<.5?zz*.35:hh<.9?zz*1.47:0.,keep);hh=mix(hh,hh<.2?hh:hh<.5?mix(.90,.80,seed):hh<.9?mix(.975,.90,seed):1.02,keep);if(up<.5)fc=vec3(0.);}}
   float an=6.2831853*(bl/${BLADES}.+r*.6+rn*5.),lean=mix(.35,.95,r2)*(1.-.6*hd_);zz=mix(zz,(position.z>0.?1.:position.z<0.?-1.:0.)*1.36*(1.-position.y),far_);float bend=mix(hh*hh,hh,far_);vec2 dir=vec2(cos(an),sin(an)),sd=vec2(-dir.y,dir.x);
   float w=max(mix(.0021,.0032,1.-mow)*(1.+dist*.035),dist*px*.55)*grow,spread=mix(.10,.055,mow)*(1.+dist*.03);tall*=(.6+.7*r)*(1.-.62*wxA.w);
   vec3 v=g0;v.xz+=dir*(spread*(.25+r2)+tall*lean*bend)+sd*zz*mix(w,hh>.85?(fc.r>.3?.0085:.0036)+dist*px*.4:w,hd_);v.y+=tall*hh*(1.-.28*lean*mix(hh,1.,far_))-.012*(1.-hh);{for(int k=0;k<2;k++){vec4 cr=carBox[k];vec2 r_=v.xz-cr.xy,c_=vec2(dot(r_,vec2(cr.w,-cr.z)),dot(r_,cr.zw));vec2 o_=abs(c_)-vec2(.92,2.25);float in_=smoothstep(.22,-.05,max(o_.x,o_.y));if(in_>0.&&cr.x>-9e3&&abs(v.y-carY[k])<1.6){float low=.10+.05*r;v.y=mix(v.y,min(v.y,y+low*hh),in_);v.xz-=cr.zw*tall*hh*.7*in_;}}}
   {float wt=wxB.w,gu=clamp(((textureLod(tDetail,p*.011-vec2(.050,.032)*wt,3.).r-.5)*1.5+(textureLod(tDetail,p*.029-vec2(.080,.044)*wt,4.).g-.5)*2.)*mix(1.,.6,fine),-.5,.5),fl=sin(wt*5.3+rn*40.+p.x*1.7)*.5+sin(wt*8.7+r*30.)*.3;v.xz+=vec2(.84,.54)*tall*bend*(.10+gu*1.5+fl*.11*(1.-fine));v.y-=tall*bend*max(gu,0.)*.30;}
   vec3 e=v-o3;vec4 mv=modelViewMatrix*vec4(e,1.);vP=v;vD=back_()*mv.xyz;gl_Position=projectionMatrix*mv;
   vec3 V=-normalize(vD),N=normalize(vec3(dir.x*(.75-lean*hh*.3)*(rn>.5?1.:-1.),.85+.4*hh,dir.y*(.75-lean*hh*.3)*(rn>.5?1.:-1.))+L.N*(.8+3.*fine));float nl=abs(dot(N,SUND)),bk=max(dot(-V,SUND),0.);
   vec3 t=turf(p,textureLod(tNear,u,0.).rgb,mow)*mix(vec3(.80,.94,.80),vec3(1.14,1.05,.86),mix(r*r,.33,fine))*(.72+.42*mix(r2,.5,fine));if(r>.965)t=mix(t,vec3(.165,.135,.070),.75*(1.-fine));if(fc.r>0.)t=mix(t,fc,hd_);t*=1.-.18*wxB.x;t=mix(t,vec3(.72,.75,.80),wxA.w*smoothstep(.15,.7,hh+r*.4-.2));
   float ao=mix(.32,1.12,mix(smoothstep(0.,.9,hh),hh,far_)),sh=mix(.35,1.,mix(smoothstep(.05,.75,hh),hh,far_));ao=mix(ao,.80,fine*.8);sh=mix(sh,.74,fine*.8);
   {float cl=clamp(n1*2.6+(textureLod(tDetail,p*.21+.6,1.).r-.5)*2.4,-1.,1.);t*=1.+cl*mix(.34,.10,mow)*(1.-.45*hh);}
   vC=t*(SUNC*L.sun*sh*(.22+.78*nl)*1.12+L.E*ao*(1.+.55*wxA.y))+t*vec3(1.12,1.30,.55)*SUNC*L.sun*sh*(.10+.75*bk*bk*bk)+SUNC*L.sun*hh*.006*(1.-fine)*pow(max(dot(normalize(V+SUND),N),0.),18.);}`,
  fragmentShader: AIR + `varying vec3 vC;void main(){gl_FragColor=vec4(air(vC),2.);` + OUT});
  mat.name = 'circuit grass';
  const pool = [], root = new T.Group(), inv = new T.Matrix4(), e = new T.Vector3(), a = new T.Vector3(); root.name = 'grass'; group.add(root);
  // near blades are bent and drawn in five triangles; further off one, a little wider, is enough
  const J = [], inear = new T.BufferAttribute(new Uint16Array(I), 1); for (let b = 0; b < BLADES; b++) J.push(b * 7, b * 7 + 1, b * 7 + 6); const ifar = new T.BufferAttribute(new Uint16Array(J), 1), make = ix => { const g = new T.InstancedBufferGeometry(); g.setAttribute('position', pos); g.setAttribute('at', inst); g.setIndex(ix); g.instanceCount = 0; g.boundingSphere = new T.Sphere(new T.Vector3(SIDE / 2, 0, SIDE / 2), 7.5); return g; };
  for (let i = 0; i < POOL; i++) { const G2 = [make(inear), make(ifar)], g = G2[0], m = new T.Mesh(g, mat); m.userData.g = G2; m.userData.fat = 1; m.layers.set(LAYER); m.matrixAutoUpdate = false; m.renderOrder = 1.5; m.visible = false; m.onBeforeRender = () => { u.o3.value.copy(m.userData.o); u.fat.value = m.userData.fat; mat.uniformsNeedUpdate = true; }; m.userData.o = new T.Vector3(); root.add(m); pool.push(m); }
  let amt = -1; const h = SIDE / 2, api = {
    root, on: true, amount: 1, tris: 0, bare,
    // called before each picture: puts squares where the camera is and hands out the blades
    // the two cars nearest to the eye press the grass down
    press(k, car) { const v = u.carBox.value[k]; if (!car) { v.x = -1e4; return; } const l = Math.hypot(car.R[2], car.R[8]) || 1; v.set(car.p[0], car.p[2], car.R[2] / l, car.R[8] / l); u.carY.value[k] = car.p[1] - .5; },
    update(cam) {
      let k = 0, t3 = 0; amt = amt < 0 || Math.abs(amt - api.amount) > .9 ? api.amount : amt + Math.max(-.004, Math.min(.004, api.amount - amt)); if (api.on && cam.isPerspectiveCamera && cam.layers.mask >> LAYER & 1) {
        inv.copy(group.matrixWorld).invert(); e.setFromMatrixPosition(cam.matrixWorld).applyMatrix4(inv); a.set(0, 0, -1).transformDirection(cam.matrixWorld).transformDirection(inv); const half = Math.atan(Math.tan(cam.fov * Math.PI / 360) * Math.hypot(1, cam.aspect)) + .06, X = Math.floor(e.x / SIDE), Z = Math.floor(e.z / SIDE), R = Math.ceil(REACH / SIDE), l = [];
        for (let x = X - R; x <= X + R; x++) for (let z = Z - R; z <= Z + R; z++) { const dx = x * SIDE + h - e.x, dz = z * SIDE + h - e.z, d = Math.hypot(dx, dz), c = Math.max(0, d - 5.7); if (c > REACH || bare(x, z)) continue; if (d > 9) { const w = Math.acos(Math.min(1, (dx * a.x + dz * a.z) / (d * Math.hypot(a.x, a.z) + 1e-6))) - Math.asin(Math.min(1, 6 / d)); if (w > half) continue; } l.push([c, x, z]); }
        l.sort((p, q) => p[0] - q[0]); for (const [d, x, z] of l) { if (k >= POOL) break; const den = Math.min(1, (9 / Math.max(d, 9)) ** 1.45) * Math.min(1, Math.max(0, (REACH - d) / 22) * 1.6), c = Math.ceil(MAX * den * amt); if (c < 3) continue; const m = pool[k++], far = d > 10 ? 1 : 0; m.geometry = m.userData.g[far]; m.userData.fat = far ? 1.7 : 1; m.geometry.instanceCount = c; t3 += c * (far ? 1 : 5); m.userData.o.set(x * SIDE, e.y - 1.3, z * SIDE); m.matrix.makeTranslation(m.userData.o.x, m.userData.o.y, m.userData.o.z); m.matrixWorld.multiplyMatrices(group.matrixWorld, m.matrix); m.visible = true; }
        u.eye.value.copy(e); const p_ = 2 * Math.tan(cam.fov * Math.PI / 360) / (renderer.getRenderTarget()?.height || renderer.domElement.height); u.px.value += (p_ - u.px.value) * (Math.abs(p_ / u.px.value - 1) > .5 ? 1 : .03); u.amt.value = amt;      // a blade is never thinner than a point of the picture; it follows slowly when that changes size with the speed of the computer
      }
      for (; k < POOL; k++) pool[k].visible = false; api.tris = t3 * BLADES;
    },
  };
  return api;
}
import {SUN, SUNC as SC} from './surface.js';
function uniSun() { return [SUN.x, SUN.y, SUN.z].map(x => x.toFixed(5)).join(','); }
function uniCol() { return SC.map(x => x.toFixed(4)).join(','); }
