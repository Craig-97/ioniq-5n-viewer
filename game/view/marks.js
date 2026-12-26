// Paint on the tarmac of the paddock and the car parks: aisles, yellow boxes that are kept clear, bays, and the small road layout west of the paddock.
// Places were read off an aerial view laid over the surveyed buildings (they agree to about half a metre); widths and wear are estimates.
// Kept as lines, not as a picture: the shader of the ground looks up which lines pass through its metre and works out how much of the pixel they cover, so they stay sharp however close.
import * as T from './vendor/three.min.js';
const W = 0, Y = 1, X0 = -376, Z0 = -178, NX = 584, NZ = 176, REACH = .65;
const S = [];                                                    // ax, az, bx, bz, half width, colour, dash, gap, metres already run
const line = (P, w = .06, c = W, on = 0, off = 0) => { let run = 0; for (let i = 0; i + 3 < P.length; i += 2) { const [a, b, x, z] = P.slice(i, i + 4); S.push([a, b, x, z, w, c, on, off, run]); run += Math.hypot(x - a, z - b); } };
const dash = (P, on, off, w = .06, c = W) => line(P, w, c, on, off);
const ring = (x, z, r, a = 0, b = 360, n = 20) => { const P = []; for (let i = 0; i <= n; i++) { const t = (a + (b - a) * i / n) * Math.PI / 180; P.push(x + Math.cos(t) * r, z + Math.sin(t) * r); } line(P); };
// a box with a net of slanting lines: corners in order, metres between the lines
const box = (P, step, w = .07) => { const n = P.length / 2, Q = i => [P[(i % n) * 2], P[(i % n) * 2 + 1]]; line([...P, P[0], P[1]], w, Y); const [a, b] = [Q(0), Q(n - 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
  for (const s of [1, -1]) { const k = Math.SQRT1_2, d = [(u[0] - s * u[1]) * k, (u[1] + s * u[0]) * k], m = [-d[1], d[0]]; let lo = 1e9, hi = -1e9; for (let i = 0; i < n; i++) { const q = Q(i), v = q[0] * m[0] + q[1] * m[1]; lo = Math.min(lo, v); hi = Math.max(hi, v); } const c = Math.round((hi - lo) / step);
    for (let j = 1; j < c; j++) { const v = lo + (hi - lo) * j / c, H = []; for (let i = 0; i < n; i++) { const p = Q(i), q = Q(i + 1), e = p[0] * m[0] + p[1] * m[1] - v, f = q[0] * m[0] + q[1] * m[1] - v; if (e * f < 0) { const t = e / (e - f); H.push(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); } } if (H.length === 4) line(H, w, Y); } } };
// bays: short lines from a base line, all slanting the same way
const bays = (ax, az, bx, bz, n, vx, vz, from = 1) => { for (let i = 0; i <= n; i++) { const t = i / n, k = from + (1 - from) * t, x = ax + (bx - ax) * t, z = az + (bz - az) * t; line([x, z, x + vx * k, z + vz * k], .05); } };

// paddock: the aisle along the garages, the block in the middle, its yellow boxes
line([-184.2, -117.5, -185.8, -114.2, -186.3, -110.4, -185.7, -106.7, -184.2, -103.8, -181.7, -101.5, -150, -98.7, -85, -89.2, -61.7, -86]); line([-52.1, -89.2, -53.3, -84.8, -34.2, -82.3, -1.7, -78.5]); line([-1.7, -76.9, 3.3, -76.7, 6.7, -79.2, 10, -83.3]);
for (let i = 0; i < 5; i++) line([-186.1, -109.6 + i, -184.2 + i * .12, -109.4 + i], .05);
line([-187.1, -98.1, -150, -93.6, -119.6, -89, -85, -83.75, -50.8, -79.2, -1.7, -76.9, -5.8, -72.1, -7.9, -53.9, -40, -57.9, -70, -62.5, -85, -64.6, -119.6, -70.6, -150, -74.8, -191.7, -80.7, -187.1, -98.1]); dash([-187.1, -98.1, -185.7, -106.7], .6, .5);
box([-119, -89, -112.2, -88, -114.2, -69.8, -121.2, -70.8], 4.4); box([-77.3, -82.7, -70.4, -81.8, -72.5, -62.9, -78.9, -63.8], 4.4); box([4.6, -71.7, 10.4, -87.1, 14.2, -92.5, 19.6, -86.7, 17.1, -70], 4.6); box([37.3, -56.9, 41.5, -65.8, 45.8, -63.1, 41.9, -55.4], 2.4, .06);
line([-121, -63.5, -118.2, -63.2, -118.6, -58.2, -121.6, -58.4, -121, -63.5]); line([-158.6, -61.7, -157.8, -69.6, -136.4, -67.1]);
// lanes for driver training behind the clubhouse
for (const P of [[-116.2, -48.2, -90.8, -45.8, -91, -42.3], [-116.7, -44.8, -91, -42.3, -85.2, -42.1, -85.2, -38.5], [-116.7, -41.2, -85.2, -38.5, -81.9, -38.3, -82.1, -34.8], [-116.7, -37.7, -82.1, -34.8]]) dash(P, 1, .7, .13);
// the way in and the lanes of the upper car park
dash([-185.5, -174, -188, -150], 2, 2.5); line([-189.2, -149.1, -183, -149.1], .1); dash([-162.5, -145, -139, -150.3, -102.7, -146.6, 45, -137.5], 3.5, 2.3); dash([-182.5, -134.4, -139, -127.7, -75, -119.6, -60, -117.5, -50.8, -115.8, -40, -112.5, -29.2, -107.9, -12.5, -101, .8, -96.3], 3.5, 2.3);
dash([-182.8, -167, -182.8, -151], 4, 2); dash([-178.9, -166.5, -176.6, -151.5], 4, 2); dash([-174.8, -166, -170, -151.5], 4, 2);
// along the kart track to the east gate
line([45.8, -63.6, 71.2, -51.8], .06, Y); dash([46.2, -59.2, 73.5, -47.3, 85.8, -38.8, 95, -33.8, 111.9, -27.2, 125, -23.5, 167.5, -14.8, 201, -9.7], 4, 2.2); line([72.3, -51.4, 86.2, -41.2, 93.5, -37.7, 99.6, -35, 117.3, -27.7, 124.4, -25.2]); line([76.2, -41.9, 84.6, -35.8, 96.5, -30, 114.2, -23.1, 125, -19.6]);
bays(76.5, -48.4, 93.5, -37.7, 9, -1.1, -3.9, .35); bays(99.6, -35, 124.4, -25.2, 9, 1.8, -3.6); line([100, -39.6, 95, -20.4], .06, Y); line([101.1, -39.3, 96.1, -20.1], .06, Y);
line([30, -44.2, 33.5, -41.9, 35.4, -38.5, 33.8, -31.9, 31.5, -21.9]); line([40, -40.8, 39.5, -21.9]);
// the road layout for learners
line([-367.8, -134.8, -362.8, -137.4, -350, -139.2, -265.6, -134.8, -217.2, -131.7, -215.2, -130.3, -225.6, -88.9, -227.8, -87.8, -293.3, -95]);
line([-369.7, -130.6, -372.2, -96.1, -369.4, -90.6, -363.9, -88.1, -345, -86.7, -339.4, -88.1, -331.7, -95.6, -313.9, -94.2, -304.4, -96.9]); line([-363.3, -123, -365.9, -99.4, -364.4, -96.1, -360.6, -94.7, -343.3, -93.3, -338.3, -100, -331.7, -102.8, -315, -101.4, -307.4, -103.2]);
line([-300.8, -119.7, -347.8, -121.9, -352.2, -125.6, -353.9, -131.4, -299.8, -128.7, -301.4, -111.1]); line([-357.8, -123.3, -352.2, -117.4, -301.1, -114.8]); line([-295, -111.7, -293, -128.3, -225.6, -124.4, -223.7, -122.8, -230, -96.7, -232.2, -94.7, -290, -100.8]);
ring(-361.3, -130.2, 3); ring(-298.4, -103, 3); ring(-361.3, -130.2, 7.5, -9, 183); ring(-298.4, -103, 8.7, 182, 249, 8); ring(-298.4, -103, 8.7, 293, 375, 8); ring(-298.4, -103, 8.7, 54, 135, 8);
dash([-355, -135.2, -266.1, -130.9, -248.3, -129.7, -220.6, -127.8], 2, 3.5); dash([-220, -124.4, -226.1, -98.3, -231.7, -91.1, -291.1, -97.8], 2, 3.5); dash([-296.4, -128.3, -298, -111.7], 2, 3.5); dash([-366.7, -123.9, -368.6, -97.2, -365.6, -93, -345.6, -90.2, -341.7, -91.1, -336.1, -97.2, -330.6, -99.3, -313.9, -98.1, -307.8, -99.7], 2, 3.5);

export const count = S.length, segments = S;
export function marks() {
  const seg = new Float32Array(S.length * 12); S.forEach((s, i) => seg.set([...s, 0, 0, 0], i * 12));
  // the four nearest lines of every metre
  const cell = new Float32Array(NX * NZ * 4), best = new Float32Array(NX * NZ * 4).fill(9);
  S.forEach(([a, b, x, z], n) => { const R = REACH + .71, vx = x - a, vz = z - b, q = vx * vx + vz * vz || 1; for (let j = Math.max(0, Math.floor(Math.min(b, z) - R - Z0)); j <= Math.min(NZ - 1, Math.max(b, z) + R - Z0); j++) for (let i = Math.max(0, Math.floor(Math.min(a, x) - R - X0)); i <= Math.min(NX - 1, Math.max(a, x) + R - X0); i++) { const px = X0 + i + .5, pz = Z0 + j + .5, t = Math.max(0, Math.min(1, ((px - a) * vx + (pz - b) * vz) / q)), d = Math.hypot(px - a - vx * t, pz - b - vz * t); if (d > R) continue; const o = (j * NX + i) * 4; let k = 3; if (d >= best[o + 3]) continue; while (k > 0 && best[o + k - 1] > d) { best[o + k] = best[o + k - 1]; cell[o + k] = cell[o + k - 1]; k--; } best[o + k] = d; cell[o + k] = n + 1; } });
  const tex = (d, w, h) => { const t = new T.DataTexture(d, w, h, T.RGBAFormat, T.FloatType); t.magFilter = t.minFilter = T.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; };
  return {tMarkCell: tex(cell, NX, NZ), tMarkSeg: tex(seg, 3, S.length)};
}
export const MARKS = `uniform sampler2D tMarkCell,tMarkSeg;
// cover of white and yellow paint at a place on the ground
vec2 marksAt(vec2 p,vec2 dx,vec2 dy){vec2 o=vec2(0.),q=p-vec2(${X0}.,${Z0}.);if(q.x<0.||q.y<0.||q.x>=${NX}.||q.y>=${NZ}.)return o;vec4 id=texelFetch(tMarkCell,ivec2(q),0);
for(int i=0;i<4;i++){int n=int(id[i]+.5)-1;if(n<0)break;vec4 s=texelFetch(tMarkSeg,ivec2(0,n),0),r=texelFetch(tMarkSeg,ivec2(1,n),0);float run=texelFetch(tMarkSeg,ivec2(2,n),0).x;vec2 v=s.zw-s.xy;float l=length(v);v/=l;vec2 m=vec2(-v.y,v.x),e=p-s.xy;
 float w0=abs(dot(dx,m))+abs(dot(dy,m)),u0=abs(dot(dx,v))+abs(dot(dy,v)),w=clamp(w0,.004,1.1),u=clamp(u0,.004,1.1),a=dot(e,m),t=dot(e,v);
 float c=clamp((min(a+w*.5,r.x)-max(a-w*.5,-r.x))/w,0.,1.)*clamp((min(t+u*.5,l+r.x)-max(t-u*.5,-r.x))/u,0.,1.)*smoothstep(7.,1.1,w0);
 if(r.z>0.){float T_=r.z+r.w,f=mod(t+run,T_);f=min(f,T_-f+r.z);float g=clamp((r.z*.5-abs(f-r.z*.5))/u+.5,0.,1.);c*=mix(g,r.z/T_,smoothstep(.4,2.5,u0));}
 if(r.y<.5)o.x=max(o.x,c);else o.y=max(o.y,c);}
return o;}
`;
