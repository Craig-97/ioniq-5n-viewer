// How the circuit is painted. The surfaces are scans (Poly Haven, ambientCG; both CC0), the light is path traced once for the whole place (web/src/knockhill/gi.py) and stored:
// sun with its shadows, light from the sky, and light sent back by grass, walls and trees. Here both meet: bumps catch the live direction of the sun, wet-looking glare and all.
import {MARKS} from './marks.js';
import * as T from './vendor/three.min.js';
import {WXU, DULL} from './weather.js';
const EL = 29 * Math.PI / 180, AZ = 222 * Math.PI / 180;
export const SUN = new T.Vector3(Math.sin(AZ) * Math.cos(EL), Math.sin(EL), -Math.cos(AZ) * Math.cos(EL));     // towards the sun: a September afternoon
export const SUNC = [2.62, 2.24, 1.72], SKYC = [.47, .58, .77];              // what a white board gets from the sun it faces, and from the open sky
const f4 = a => `vec3(${a.map(x => x.toFixed(5)).join(',')})`, H2 = Math.hypot(SUN.x, SUN.z);
// Far things are pulled in towards the camera's far plane (direction kept, order kept), so hills 40 km off survive any far plane.
export const VERT = `uniform vec3 qlo,qext;varying vec3 vP,vD;
mat3 back_(){return mat3(modelViewMatrix[0].x,modelViewMatrix[1].x,modelViewMatrix[2].x,modelViewMatrix[0].y,modelViewMatrix[1].y,modelViewMatrix[2].y,modelViewMatrix[0].z,modelViewMatrix[1].z,modelViewMatrix[2].z);}
void put(vec3 p){vec4 v=modelViewMatrix*vec4(p,1.);vP=p;vD=back_()*v.xyz;
float d=length(v.xyz),F=clamp(projectionMatrix[3][2]/(projectionMatrix[2][2]+1.),50.,60000.),R=F*.55;if(d>R)v.xyz*=(R+(F*.96-R)*(1.-R/d))/d;gl_Position=projectionMatrix*v;}
`;
export const AIR = WXU + `varying vec3 vP,vD;const vec3 SUND=${f4([SUN.x, SUN.y, SUN.z])},SUNH=${f4([SUN.x / H2, 0, SUN.z / H2])},SUN0=${f4(SUNC)},SKY0=${f4(SKYC)};
#define SUNC (SUN0*wxA.x)
#define SKYC (SKY0*wsky)
` + DULL + `vec3 horizon(vec3 n){float s=max(dot(n,SUNH),0.);return mix(vec3(.440,.520,.640)+vec3(.50,.46,.36)*s*s*s,dull(.03),wxA.y);}
vec3 skyward(vec3 r){float y=max(r.y,0.),s=max(dot(r,SUND),0.);return mix(mix(horizon(normalize(vec3(r.x,0.,r.z)+1e-5)),vec3(.30,.42,.66),1.-exp(-y*3.2))+vec3(.55,.46,.32)*s*s*s*s,dull(y),wxA.y);}
// shadows of the clouds over the land further off; where the player is, the sun shines
float cv_(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1.,0.),vec2(127.1,311.7)),dot(i+vec2(0.,1.),vec2(127.1,311.7)),dot(i+1.,vec2(127.1,311.7))))*43758.5453);return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);}
float cloudy(vec3 p){float d=length(vD);if(d<150.||wxA.y>.95)return 1.;vec2 q=p.xz/460.+wxB.w*vec2(.0105,.0066);return 1.-.74*smoothstep(.47,.62,cv_(q)*.6+cv_(q*2.3+7.)*.28+cv_(q*6.1)*.12)*smoothstep(150.,480.,d)*(1.-wxA.y);}
vec3 air(vec3 c){float d=length(vD);vec3 n=vD/d;return mix(c,horizon(vec3(n.x,0.,n.z)),(1.-exp(-d*wxA.z/9500.))*mix(.93,1.,wxA.y));}
`;
export const OUT = `
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
// ---- stored light: 25 cm along the lap, 1 m elsewhere
// shadows of the cars, drawn from the sun into one picture round the player's car (see stage.js)
const CARS = `uniform highp sampler2DShadow tCars;uniform mat4 mCars;uniform vec3 carsOn;
float carSun(vec3 p){if(carsOn.x<.5)return 1.;vec3 q=(mCars*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);if(max(e.x,e.y)>.49||q.z>1.)return 1.;float z=q.z-carsOn.z,w=carsOn.y,s=0.,a=6.2831853*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));vec2 r=vec2(cos(a),sin(a));for(int i=0;i<8;i++){float f=float(i),t=f*2.39996323,d=sqrt((f+.5)/8.)*w;vec2 o=vec2(cos(t),sin(t));o=vec2(o.x*r.x-o.y*r.y,o.x*r.y+o.y*r.x)*d;s+=texture(tCars,vec3(q.xy+o,z));}s*=.125;return mix(1.,s,smoothstep(.49,.44,max(e.x,e.y)));}
// shadows of what stands about (view/still.js): sharp near the eye, the stored light beyond
uniform highp sampler2DShadow tStill;uniform mat4 mStill;uniform vec3 stillOn;
float stillSun(vec3 p,float far){if(stillOn.x<.5)return far;vec3 q=(mStill*vec4(p,1.)).xyz;float e=length(q.xy-.5);if(e>.495||q.z>1.)return far;float z=q.z-stillOn.z,w=stillOn.y,s=0.,a=6.2831853*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.00583715,.06711056))));vec2 r=vec2(cos(a),sin(a));for(int i=0;i<8;i++){float f=float(i),t=f*2.39996323,d=sqrt((f+.5)/8.)*w;vec2 o=vec2(cos(t),sin(t));o=vec2(o.x*r.x-o.y*r.y,o.x*r.y+o.y*r.x)*d;s+=texture(tStill,vec3(q.xy+o,z));}return mix(s*.125,far,smoothstep(.36,.49,e));}
`;
export const GLINT = `// sun on a rough surface (GGX), as brightness where a white board facing the sun would be SUNC
vec3 glint(vec3 N,vec3 V,float rough,float f0){vec3 H=normalize(V+SUND);float a=rough*rough,a2=a*a,nh=max(dot(N,H),0.),nl=max(dot(N,SUND),0.),nv=max(dot(N,V),.02),d=nh*nh*(a2-1.)+1.,k=a*.5,F=f0+(1.-f0)*pow(1.-max(dot(V,H),0.),5.);
 return SUNC*nl*min(a2/(d*d),900.)*F*.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));}
`, CARSUN = CARS;
const LIGHT = G => `uniform sampler2D tFine,tLight,tGeo,tIdx;uniform vec4 near;const vec3 LUM=vec3(.2126,.7152,.0722);
struct Lit{float sun;vec3 E;float wear;vec3 N;};
Lit lightAt(vec2 p,vec2 dx,vec2 dy){Lit o;vec2 u=(p-near.xy)*near.z;vec3 g=texture2D(tGeo,u).rgb,e=texture2D(tLight,u).rgb;o.E=e*e*wsky*${G.imax.toFixed(3)};{vec3 f_=wsky*vec3(.130,.180,.130);o.E=sqrt(o.E*o.E+f_*f_);}      // deep shade still gets light through the leaves and off the ground around
o.sun=g.b;o.wear=0.;vec2 n=(g.rg-.5)*${(2 / 1.4).toFixed(5)};o.N=vec3(n.x,sqrt(max(.05,1.-dot(n,n))),n.y);
 vec2 c=(p-near.xy)/${G.cell.toFixed(1)};ivec2 ci=ivec2(floor(c));if(ci.x>=0&&ci.y>=0&&ci.x<${G.cells}&&ci.y<${G.cells}){vec4 id=texelFetch(tIdx,ci,0);if(id.b>.5){
  const vec2 S=vec2(${(1 / G.w).toFixed(8)},${(1 / G.h).toFixed(8)});vec2 q=(floor(id.rg*255.+.5)*${(G.px + 2 * G.pad).toFixed(1)}+${G.pad.toFixed(1)}+fract(c)*${G.px.toFixed(1)});
  float lx=length(dx)*${(G.px / G.cell).toFixed(3)},ly=length(dy)*${(G.px / G.cell).toFixed(3)},m=max(lx,ly),far=smoothstep(7.,14.,min(lx,ly));dx*=min(1.,12./max(lx,1e-4));dy*=min(1.,12./max(ly,1e-4));
  vec3 f=textureGrad(tFine,q*S,dx*${(G.px / G.cell).toFixed(3)}*S,dy*${(G.px / G.cell).toFixed(3)}*S).rgb;float l=f.g*f.g*dot(wsky,LUM)*${G.imax.toFixed(3)};
  o.sun=mix(f.r,o.sun,far);o.E*=mix(clamp(l/max(dot(o.E,LUM),1e-3),.12,1.6),1.,far);o.wear=f.b;}}
 o.E=mix(o.E,vec3(dot(o.E,vec3(.3,.6,.1))),.7*wxA.y);return o;}
`;
const MATTER = `uniform highp sampler2DArray tCol,tNrm;uniform vec2 go;uniform float lite;uniform sampler2D tDetail;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
// one scan: colour as a multiple of its mean, slope in world x and z, height
void scan(float layer,vec2 p,float size,float turn,vec2 dx,vec2 dy,out vec3 c,out vec3 n){if(lite>.5){c=vec3(1.);n=vec3(0.,0.,.5);return;}mat2 R=rot(turn);vec2 q=R*p/size;vec2 gx=R*dx/size,gy=R*dy/size;c=textureGrad(tCol,vec3(q,layer),gx,gy).rgb*4.;n=textureGrad(tNrm,vec3(q,layer),gx,gy).rgb;vec2 s=(n.xy-.5)*vec2(2.,-2.);n.xy=s*R;}
// sun on a rough surface (GGX), as brightness where a white board facing the sun would be SUNC
vec3 glint(vec3 N,vec3 V,float rough,float f0){vec3 H=normalize(V+SUND);float a=rough*rough,a2=a*a,nh=max(dot(N,H),0.),nl=max(dot(N,SUND),0.),nv=max(dot(N,V),.02),d=nh*nh*(a2-1.)+1.,k=a*.5,F=f0+(1.-f0)*pow(1.-max(dot(V,H),0.),5.);
 return SUNC*nl*min(a2/(d*d),900.)*F*.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));}
vec3 gleam(vec3 N,vec3 V,float rough,float f0){vec3 r=reflect(-V,N);r.y=abs(r.y);float nv=max(dot(N,V),0.);vec4 q=rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a4=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y;vec2 ab=vec2(-1.04,1.04)*a4+q.zw;return skyward(normalize(mix(r,N,rough*rough*.6)))*(f0*ab.x+ab.y);}
`;
// rough grazing, where the picture from space is less green, breaks up into straw-coloured grass, bracken and short turf
// far land carries its light in its colour: turned from the sunny day to this one, and whitened by snow
const WILD = `vec3 dress(vec3 c,float n){c*=.66*wxA.x*cloudy(vP)+.38*wsky;c*=1.-.18*wxB.x;return mix(c,vec3(.70,.73,.77)*(SUNC*.48+SKYC),wxA.w*clamp(.80+n*.5,0.,.95));}
vec3 wild(sampler2D t,vec3 c,float k){float n1=texture2D(t,vP.xz*.027,1.3).r-.5,n2=texture2D(t,vP.zx*vec2(.0061,.0049)).r-.5,n3=texture2D(t,vP.xz*.0013).r-.5,near=exp(-length(vD)/2600.),ro=smoothstep(2.0,1.32,c.g/max(c.r,.001))*k;
c*=1.+n1*1.05*near+n2*.6;// woods are not a flat dark patch: crowns with light and shade; pasture is striped by mowing and grazing
float wd=smoothstep(.085,.035,dot(c,vec3(.3,.6,.1))),nr=exp(-length(vD)/1500.),k1=texture2D(t,vP.xz*.041).g-.5,k2=texture2D(t,vP.zx*.013).b-.5;c*=1.+wd*nr*(k1*3.4+k2*1.6)+(1.-wd)*nr*(k2*.9+k1*.35);c=max(c,vec3(.004));
// on the open hill: bracken in brown and dark green patches, the narrow paths sheep tread along the slope, a stone here and there
float op=(1.-wd)*k*exp(-length(vD)/3200.);if(op>.01){vec2 q=vP.xz;float fy=fwidth(vP.y),b1=texture2D(t,q*.0037+.13,-2.).g-.5,b2=texture2D(t,q*.0121+.4,-2.).r-.5,b3=texture2D(t,q*.047+.7,-1.5).r-.5,br=smoothstep(.00,.13,b1+b2*.55+b3*.35);
 c=mix(c,mix(vec3(.040,.055,.016),vec3(.128,.080,.032),smoothstep(-.10,.16,b2+b3*.6-b1*.4))*(1.+b3*1.8),br*.80*op);c*=1.-.45*op*smoothstep(.06,.20,b3+b2*.5);
 float ln=abs(fract(vP.y*.19+b2*.5+b1*1.2)-.5),pa=smoothstep(.07+min(fy*.19,.3),.0,ln)*smoothstep(.10,-.05,b1);c=mix(c,vec3(.165,.140,.085),pa*.42*op*smoothstep(.6,.15,fy*.19));c=mix(c,vec3(.21,.205,.19),smoothstep(.20,.27,texture2D(t,q*.031+.2,-1.5).b-.5+b1*.25)*.6*op);}
return mix(c,vec3(c.g*1.50,c.g*1.16,c.g*.66),ro*clamp(.36+n1*2.0*near+n2*2.6+n3*1.8,0.,.86));}
`;
// the turf's colour at a point: also used by the grass that stands up from it
export const TURF = `vec3 turf(vec2 p,vec3 a,float mow){float d2=texture2D(tDetail,mat2(.8,.6,-.6,.8)*p*.113,.7).r-.5,d3=(texture2D(tDetail,mat2(.6,-.8,.8,.6)*p*.0181,3.2).g-.5)*2.2;a=a*a*.30*vec3(1.10,1.06,.88);
 vec3 g=a*(1.+d2*.55+d3*.42);g=mix(vec3(dot(g,vec3(.3,.6,.1))),g,.84);float ol=clamp(.06+d2*.95+d3*.8-mow*.10,0.,.66);return mix(g,g*vec3(1.55,1.16,.86),ol);}
`;
// the same two, for use at a corner instead of a pixel
export const turfAt = TURF.replace('*p*.113,.7)', '*p*.113,2.)').replace('*p*.0181,3.2)', '*p*.0181,4.)').replace(/texture2D/g, 'textureLod'), lightGLSL = G => LIGHT(G).replace(/texture2D\((\w+),u\)/g, 'textureLod($1,u,0.)');
export const shaders = G => { const L = LIGHT(G); return {
road: [`attribute vec4 track;attribute vec2 map;varying vec4 vT;varying vec2 vM;void main(){vT=track;vM=map;put(qlo+position*qext);}`,
L + CARS + MATTER + `// rings of drops falling into standing water: slope
vec2 rings(vec2 p){vec2 s=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?5.5:8.3)+float(k)*17.3,i=floor(q),f=fract(q)-.5;float r=fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453),t=fract(wxB.w*1.3+r);vec2 o=(vec2(fract(r*17.),fract(r*91.))-.5)*.5,d=f-o;float l=length(d),w=l-t*.42;s+=d/max(l,1e-3)*sin(w*42.)*exp(-w*w*260.)*(1.-t);}return s;}
uniform sampler2D tRoad,tSky;uniform float lap,rev;varying vec4 vT;varying vec2 vM;
float band(float x,float a,float b,float w){return clamp((min(x+w*.5,b)-max(x-w*.5,a))/w,0.,1.);}
void main(){float spc=1.,lat=vT.x,s=vT.y,e=vT.z-abs(lat),k=vT.w,wl=fwidth(lat)+1e-4,ws=fwidth(s)+1e-4,dist=length(vD);vec2 p=vP.xz,dx=dFdx(p),dy=dFdy(p);vec3 V=-vD/dist,m=texture2D(tRoad,vM).rgb,Ng=normalize(cross(dFdy(vP),dFdx(vP)));if(dot(Ng,V)<0.)Ng=-Ng;if(Ng.y<.5)Ng=vec3(0.,1.,0.);
Lit L=lightAt(p,dx,dy);L.sun=cloudy(vP)*stillSun(vP+vec3(0.,.02,0.),L.sun)*carSun(vP);dy+=go*(dot(dy,go)<0.?-1.:1.);vec3 c0=vec3(1.),n0=vec3(0.,0.,.5),c1,n1;float cl=1.-smoothstep(45.,80.,dist);if(cl>0.){scan(0.,p,1.45,.5,dx,dy,c0,n0);c0=mix(vec3(1.),c0,cl);n0=mix(vec3(0.,0.,.5),n0,cl);}scan(0.,p,5.3,2.1,dx,dy,c1,n1);
float g2=texture2D(tDetail,p*.081+.37).b-.5,g3=texture2D(tDetail,p*.013+.11).r-.5,st=texture2D(tDetail,vec2(lat*.31,s*13./lap)).b-.5,su=texture2D(tDetail,vec2(lat*.083+.4,s*6./lap)).b-.5;
vec3 c;vec2 b=n0.xy*1.25+n1.xy*.55;float rough,f0=.04,h=n0.z,pool_=0.;vec3 grit=c0*mix(vec3(1.),c1,.45);
if(k>1000.){k-=1000.; // the rally stage: 20 pale old tarmac under dust, 22 gravel, 24 mud, 26 standing water, broken into each other by the height of the stones and noise
 float q=(k-20.)*.5+g2*.34+g3*.16,rut=exp(-pow((abs(lat+.10*sin(s*.23)+g3*.5)-.78)/.24,2.)),gvl=smoothstep(.30,.72,q+(.5-h)*.35),mu_=smoothstep(1.28,1.74,q+(.5-h)*.30);pool_=smoothstep(2.42,2.50,(k-20.)*.5+g2*.8+g3*1.0+(.5-h)*.10);vec3 c2,n2,c3,n3;
 scan(1.,p,4.6,1.1,dx,dy,c2,n2);float du=clamp(.42+g2*1.5+g3*1.0-rut*.38+st*.4,0.,1.);c=mix(vec3(.128,.126,.121),vec3(.215,.198,.165),du*.8)*mix(grit,c2,.72)*(1.+su*.25);b=mix(b,n2.xy*1.15,.7);h=mix(h,n2.z,.7);rough=mix(.80,.92,du);
 if(gvl>.004){scan(4.,p,1.35,.3,dx,dy,c2,n2);scan(4.,p,4.9,1.9,dx,dy,c3,n3);vec3 a=vec3(.222,.200,.163)*c2*mix(vec3(1.),c3,.5)*(1.+g2*.5)*(1.-.30*rut);c=mix(c,a,gvl);b=mix(b,(n2.xy*1.8+n3.xy)*(1.-.45*rut),gvl);h=mix(h,n2.z*(1.-.25*rut),gvl);rough=mix(rough,.90,gvl);}
 if(mu_>.004){scan(5.,p,1.7,.7,dx,dy,c2,n2);float we=clamp(.45+rut*.55+g2*1.4,0.,1.);vec3 a=mix(vec3(.098,.073,.047),vec3(.040,.029,.018),we)*c2;c=mix(c,a,mu_);b=mix(b,n2.xy*(1.9-.8*rut)+vec2(rut*(lat>0.?1.:-1.)*(abs(lat)-.78)*.0),mu_);h=mix(h,n2.z,mu_);rough=mix(rough,mix(.62,.30,we),mu_);}
 if(pool_>.0){float tw=wxB.w*1.1;vec2 rp=vec2(sin(p.x*2.1+tw)+.6*sin(p.y*3.7-tw*1.3+p.x),sin(p.y*2.6+tw*.8)+.6*sin(p.x*3.1+tw*1.7-p.y))*.010;c=mix(c,vec3(.050,.037,.022),pool_);b=mix(b,rp,pool_);h=mix(h,.7,pool_);rough=mix(rough,.05,pool_);}
 float dirt=smoothstep(.45,.0,vT.z>0.?3.-abs(lat)+g2*.6:1.);c=mix(c,vec3(.092,.076,.050)*(.4+.6*c1),dirt*.6*(1.-pool_));spc=mix(.45,1.,max(pool_,mu_*.7));
}else if(k<.5){
 float tone=(m.r-.5)*2.,old=m.b;vec3 a=vec3(.0730,.0734,.0740)*(1.+tone*1.35+g2*.28+g3*.34+st*.70+su*.55);
 // stretches that have gone old: a scan of cracked asphalt comes through
 if(old>.01){vec3 c2,n2;scan(1.,p,4.6,atan(dFdx(s),dFdx(lat))*0.+1.1,dx,dy,c2,n2);float w=smoothstep(0.,.55,old+(.5-c2.g*.5)*.35);grit=mix(grit,c2,w);b=mix(b,n2.xy*1.2,w);a*=mix(vec3(1.),vec3(1.20,1.17,1.10),w);h=mix(h,n2.z,w);}
 a*=grit;float rub=clamp(m.g*(.70+st*1.0),0.,.66);
 // rubber fills the hollows first and shines
 rub*=mix(1.,smoothstep(.15,.75,1.1-h*.7+rub*.5),.6);a=mix(a,vec3(.0165,.0160,.0168)*(.55+.45*grit),rub);rough=mix(.84,.62,rub);b*=1.-.45*rub;
 float T=6.2831853/lap,wob=.036*sin(s*T*101.)+.024*sin(s*T*367.+1.)+.012*sin(s*T*1202.),jo=max(band(lat-1.72-wob,-.017,.017,wl)*smoothstep(-.5,.5,sin(s*T*13.)+.6*sin(s*T*37.+2.)),band(lat+1.86-wob*.8,-.014,.014,wl)*smoothstep(-.3,.6,sin(s*T*11.+4.)+.6*sin(s*T*45.)));a*=1.-jo*(.26+.8*g2);rough=mix(rough,.62,jo);
 float dirt=smoothstep(.55,.0,e+g2*.7+(h-.5)*.35);a=mix(a,vec3(.092,.080,.053)*(.4+.6*c1),dirt*.75);
 float marb=smoothstep(.62,.95,texture2D(tDetail,p*1.7).g+g2*.35)*smoothstep(1.6,3.4,abs(lat-0.))*smoothstep(.35,.1,m.g)*smoothstep(40.,10.,dist);a=mix(a,vec3(.018),marb*.55);
 float wear=clamp(1.10-.75*smoothstep(.62,.95,h+g2*.6+st*.3)-.45*m.g,.08,1.),pt=band(e,.11,.22,wl);
 float sl=s>lap*.5?s-lap:s;pt=max(pt,band(sl,-.15,.15,ws)*step(.1,e));
 // grid (numbers from GRID in js/world.js): two by two, a line across the front of each place with short arms back along its sides
 if(rev>.5){sl=-sl;lat=-lat;}float gr=0.;if(sl>4.&&sl<71.){float f=69.4-(lat>.2?2.:0.)-sl,i=floor((f+1.)/8.),q=f-i*8.,m=abs(abs(lat-.2)-2.35),w=min(ws,6.);gr=max(band(q,-.06,.06,w)*band(m,-1.,1.3,wl),band(q,0.,1.1,w)*band(m,1.19,1.3,wl))*step(-.5,i)*step(i,7.5);}
 pt=max(pt*wear,gr*max(wear,.6));a=mix(a,vec3(.56,.555,.53)*(.62+.38*grit),pt);rough=mix(rough,.55,pt);b*=1.-.4*pt;c=a;
}else{
 float dirt=clamp(.36+g2*1.7+g3*1.2+st*.9,0.,1.),chip=smoothstep(.70,.92,h+g2*.55+st*.25);
 if(k>9.5){float q=fract((k-10.)*.25),w=min((fwidth(k)+1e-4)*.25,1.),z=abs(q-.5)-.25,f=clamp(.5+z/w,0.,1.);f=mix(f,.5,smoothstep(.35,1.,w));c=mix(vec3(.52,.515,.49),vec3(.040,.290,.385),f);float jn=abs(z);c*=1.-.6*band(jn,0.,.006,w)*step(w,.15);}
 else if(k<2.5)c=vec3(.21,.205,.19);else if(k<3.5)c=vec3(.355,.030,.014);else if(k<4.5)c=vec3(.27,.262,.240);else if(k>7.5)c=vec3(.62,.37,.018);
 else if(k>5.5){float w=max(wl,.03);c=vec3(.030,.265,.092);if(k>6.5)c=mix(c,vec3(.355,.030,.014),smoothstep(3.15-w,3.15+w,-e+g2*.05));}
 else{float q=-e,w=max(wl,.03);c=mix(vec3(.330,.032,.011),vec3(.070,.082,.030),smoothstep(1.86-w,1.86+w,q+g2*.06));c=mix(c,vec3(.060,.270,.095),smoothstep(2.70-w,2.70+w,q+g2*.06));}
 float gf=step(e,0.)*step(5990.,s)*step(3.5,k)*step(k,4.5);   // the painted floor of the player's garage: rolled on, worn in places, not rough
 c*=mix(vec3(1.),grit,.55-.43*gf)*(1.-gf*(.10+.16*(g2+g3)));c=mix(c,vec3(.115,.110,.100)*mix(grit,vec3(1.),.6*gf),chip*mix(.75,.16,gf));c=mix(c,vec3(.085,.076,.058)*mix(grit,vec3(1.),.7*gf),dirt*mix(.55,.22,gf));float tyre=smoothstep(.36,.0,-e)*clamp(.5+st*2.6+su*1.5,0.,1.);c=mix(c,vec3(.022),.72*tyre);rough=mix(mix(.66,.82,dirt),.40+.22*dirt,gf);b*=mix(.8,.16,gf);spc=mix(.38,.9,gf);
}
float mir=0.,cav=mix(.55,1.,smoothstep(.1,.6,h)),low=1.,flo=mix(.3,.04,pool_);cav=mix(cav,1.,pool_);
if(wxB.x>.01||wxA.w>.01){float ln=k<.5?smoothstep(.06,.42,m.g+st*.12):0.,w=clamp(wxB.x*1.25-ln*(1.-wxB.z)*(1.-wxB.x)*.9+(g2+g3)*.25*(1.-wxB.x),0.,1.),lie=texture2D(tDetail,p*.021+.2).g*.5+texture2D(tDetail,p*.0067+.6).r*.5+.10*smoothstep(1.6,.1,e)*step(k,.5)+(.5-h)*.05,pud=smoothstep(.555,.60,lie)*step(k,.5)*smoothstep(.15,.6,wxB.y);
 // water darkens the stone, fills the hollows, and lies in shallow places as a mirror
 c*=mix(1.,.52,w);rough=mix(rough,.30+.13*h,w);b*=1.-.55*w;cav=mix(cav,1.,.8*w);spc=mix(spc,1.,w);c*=1.-.35*pud;rough=mix(rough,.06,pud);b=mix(b,rings(p)*wxB.z*.16*smoothstep(38.,8.,dist)+(g2)*.012,pud);h=mix(h,.7,pud);cav=mix(cav,1.,pud);flo=.05;low=mix(1.,smoothstep(-.02,.11,abs(reflect(-V,Ng).y)+.02),w*.55);
 float ls=k<.5?smoothstep(.03,.30,m.g+st*.10+g2*.06):0.,sn=clamp(wxA.w*1.5-ls*1.42+(g2*1.1+g3*1.3+st*.5)-.22+(k>.5?.2:0.),0.,1.)*wxA.w;sn=smoothstep(.25,.62,sn+(.5-h)*.25);vec3 gr=mix(vec3(.30,.31,.33),vec3(.74,.77,.82),smoothstep(.3,1.,sn+g2*.5));c=mix(c,gr*(.92+.16*c1),sn);c=mix(c,c*.62+.03,wxA.w*(1.-sn)*.6);rough=mix(rough,.75,sn);rough=mix(rough,.42,wxA.w*(1.-sn));b=mix(b,n1.xy*.5,sn*.7);cav=mix(cav,.5,sn);h=mix(h,.6,sn);mir=(.02+.98*pow(1.-max(dot(V,Ng),0.),5.))*max(pud,w*.62)*(1.-sn)*smoothstep(.12,.5,wxB.x);}
b*=1.-.5*smoothstep(15.,120.,dist);Ng=normalize(mix(Ng,vec3(0.,1.,0.),pool_*.97));vec3 N=normalize(Ng+vec3(b.x,0.,b.y));float nl=max(dot(N,SUND),0.),ao=mix(.62,1.08,smoothstep(.0,.7,h))*(.85+.15*N.y);
float grz=1.-clamp(V.y,0.,1.);rough=clamp(rough-.04*grz*grz*grz*grz,flo,1.);
vec3 o=c*(SUNC*nl*L.sun+L.E*ao)+(glint(N,V,rough,f0)*L.sun+gleam(N,V,rough,f0)*(1.-pool_)*low*min(1.,dot(L.E,LUM)*1.75))*cav*spc;
if(pool_>.0){vec3 r=reflect(-V,N);float y=clamp(r.y,0.,1.),F=.02+.98*pow(1.-max(dot(N,V),0.),5.),v_=(-.55+sqrt(.3025+1.8*asin(y)/1.5707963))/.9;vec3 q=textureLod(tSky,vec2(atan(r.x,-r.z)/6.28318531,clamp(v_,.002,.998)),0.).rgb;q=mix(q*q*4.,skyward(r),max(wxA.y,smoothstep(.10,.02,y)));o+=q*F*pool_*min(1.,dot(L.E,LUM)*1.75);mir=max(mir,F*pool_);}
gl_FragColor=vec4(air(o),1.-mir*.9);`],
ground: [`varying vec2 vN,vL;uniform vec4 near,land;void main(){put(qlo+position*qext);vN=(vP.xz-near.xy)*near.z;vL=(vP.xz-land.xy)*land.z;}`,
L + CARS + MATTER + TURF + WILD + MARKS + `// rings of drops falling into standing water: slope
vec2 rings(vec2 p){vec2 s=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?5.5:8.3)+float(k)*17.3,i=floor(q),f=fract(q)-.5;float r=fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453),t=fract(wxB.w*1.3+r);vec2 o=(vec2(fract(r*17.),fract(r*91.))-.5)*.5,d=f-o;float l=length(d),w=l-t*.42;s+=d/max(l,1e-3)*sin(w*42.)*exp(-w*w*260.)*(1.-t);}return s;}
uniform sampler2D tNear,tClass,tLand,tSky;uniform float blades;varying vec2 vN,vL;
void main(){vec2 p=vP.xz,dx=dFdx(p),dy=dFdy(p);float dist=length(vD);vec3 V=-vD/dist,k=texture2D(tClass,vN).rgb;Lit L=lightAt(p,dx,dy);L.sun=cloudy(vP)*stillSun(vP+vec3(0.,.02,0.),L.sun)*carSun(vP);dy+=go*(dot(dy,go)<0.?-1.:1.);
float hd=(k.r-.5)/.98*8.,gv=(k.g-.5)/.98*8.,mow=k.b,n1=texture2D(tDetail,p*.47).r-.5,n2=texture2D(tDetail,p*.113).r-.5;
// turf at two sizes at once, so it keeps its grain however far off it is
float t=max(0.,log2(dist/12.)),i=floor(t),f=smoothstep(.1,.9,t-i),ly=mow+n2*.9+n1*.3>.45?2.:3.,z=2.3*exp2(i);vec3 ca,na,cb,nb;scan(ly,p,z,i*2.4,dx,dy,ca,na);scan(ly,p,z*2.,i*2.4+2.4,dx,dy,cb,nb);vec3 c=mix(ca,cb,f),n=mix(na,nb,f);
vec3 g=turf(p,texture2D(tNear,vN).rgb,mow)*mix(c,vec3(dot(c,vec3(.3,.6,.1))),.25);float grass=1.,h=n.z,far=smoothstep(200.,520.,dist),pud=0.,damp=0.;vec2 b=n.xy*1.5;
// worn earth where wheels run wide and beside the kerbs
float ws=smoothstep(.34,.66,L.wear*1.15+(.52-h)*.55*step(.02,L.wear)+n1*.12*step(.02,L.wear));if(ws>.004){vec3 c2,n2_;scan(5.,p,1.9,.7,dx,dy,c2,n2_);g=mix(g,vec3(.118,.088,.055)*c2,ws);b=mix(b,n2_.xy*1.6,ws);h=mix(h,n2_.z,ws);grass*=1.-ws;}
float w=max(fwidth(gv),.10),mg=smoothstep(-w,w,gv+n2*1.0+(.5-h)*.35-.05);if(mg>.004){vec3 c2,n2_,c3,n3_;scan(4.,p,1.5,.3,dx,dy,c2,n2_);scan(4.,p,5.7,1.9,dx,dy,c3,n3_);float rs=step(p.x,-150.)*step(95.,p.y)*step(p.y,392.)*step((p.x+262.)*35.,(p.y-95.)*47.)*step((p.x+215.)*60.,(p.y-130.)*65.);vec3 v=mix(vec3(.262,.240,.196),vec3(.118,.100,.076)*(1.+n2*.9),rs)*c2*mix(vec3(1.),c3,.55)*(1.+n2*.5);
 float ra=dot(p,vec2(.86,.51))*11.+n2*5.+n1*1.2,rake=sin(ra),rf=(1.-rs)*smoothstep(70.,12.,dist)*smoothstep(1.2,.3,fwidth(ra));v*=1.+.16*cos(ra)*rf;vec2 plow=vec2(0.);if(rs<.5){
 // seen from afar: the harrow goes up and down in strips, damp lies in the hollows, dust has washed to the edge, a few cars have ploughed through
 float u_=dot(p,vec2(.86,.51)),l_=dot(p,vec2(-.51,.86)),sw=(u_+sin(l_*.031)*2.2+n2*.8)/2.9,sf=fract(sw),aa=clamp(fwidth(sw)*1.5,.04,1.),lane=(mod(floor(sw),2.)*2.-1.)*(1.-smoothstep(.5,1.,aa)),ridge=(1.-smoothstep(.03,.05+aa,abs(sf-.5)*-1.+.5))*(1.-smoothstep(.3,.9,aa));
 float g5=textureLod(tDetail,p*.0113+.37,3.).r-.5,g6=textureLod(tDetail,p*.031+.11,1.5).r-.5,g7=textureLod(tDetail,p*.0043+.7,3.5).r-.5,wet_=smoothstep(.0,.22,g5*1.5+g6*.6+g7*1.3);
 v*=.90*(1.+.11*lane-.26*ridge+g6*.55+g7*.6);v=mix(v,v*vec3(.60,.56,.50),wet_*.75);v=mix(v,v*vec3(1.16,1.13,1.06),smoothstep(1.3,.1,gv)*.7);
 float tr=0.,ed=0.;for(int k=0;k<2;k++){float an=k==0?.41:2.3;vec2 d_=vec2(cos(an),sin(an)),q_=vec2(dot(p,d_),dot(p,vec2(-d_.y,d_.x)));float y_=q_.y+sin(q_.x*.028+float(k))*6.,c_=floor(y_/17.),e_=abs((fract(y_/17.)-.5)*17.-(fract(c_*.618)-.5)*8.),x_=abs(e_-.78)+n1*.10,o_=smoothstep(.35,.7,sin(q_.x*.045+c_*2.4)),aw=clamp(fwidth(q_.y),.01,.3);tr=max(tr,o_*(1.-smoothstep(.12,.20+aw,x_)));ed=max(ed,o_*smoothstep(.12,.24,x_)*(1.-smoothstep(.28,.44+aw,x_)));plow+=vec2(-d_.y,d_.x)*sign((fract(y_/17.)-.5)*17.-(fract(c_*.618)-.5)*8.)*sign(e_-.78)*o_*(1.-smoothstep(.10,.34,abs(x_-.20)))*.5;}
 v*=1.-.42*tr+.18*ed;rf*=1.-tr;plow*=1.-smoothstep(35.,90.,dist);}
b=mix(b,n2_.xy*1.9+n3_.xy+vec2(.86,.51)*rake*.42*rf+plow,mg);g=mix(g,v,mg);h=mix(h,n2_.z,mg);grass*=1.-mg;}
w=max(fwidth(hd),.10);float mh=smoothstep(-w,w,hd+n2*.8+(.5-h)*.4);if(mh>.004){vec3 c2,n2_,c3,n3_,c4,n4_;scan(0.,p,1.7,1.4,dx,dy,c3,n3_);scan(11.,p,5.3,.2,dx,dy,c4,n4_);float n5=texture2D(tDetail,p*.0173+.61).b-.5,n6=texture2D(tDetail,p*.0061+.17).r-.5;
 // laid in strips over the years: older and newer tarmac, squares dug up and filled again with a seam of tar
 vec2 sp=vec2(dot(p,vec2(.974,.225)),dot(p,vec2(-.225,.974)));float strip=fract(sin(floor(sp.y/6.2+.35*sin(sp.x*.021))*127.1)*43758.5453),n6s=textureLod(tDetail,p*.0061+.17,4.5).r-.5,old=smoothstep(.22,.72,strip+n6s*1.3+n6*.18);vec3 v=mix(vec3(.064,.065,.067),vec3(.088,.087,.084),old)*c3*mix(vec3(1.),c4,.17)*(1.+n2*.12+n5*.16+n6*.14+n6s*.5);vec2 bb=n3_.xy*1.15+n4_.xy*.7;float hh=n3_.z,ro_=0.;
 vec2 ce=floor(sp/vec2(19.,13.)),cf=fract(sp/vec2(19.,13.))*vec2(19.,13.);float r1=fract(sin(dot(ce,vec2(12.99,78.23)))*43758.5453),r2=fract(r1*57.31),r3=fract(r1*913.7);vec2 pc=vec2(4.+r2*10.,3.+r3*6.),ps=vec2(1.+r3*2.8,.6+r2*1.5),pq=abs(cf-pc)-ps;float pd=max(pq.x,pq.y)+n1*.05,on=step(r1,.42),wd=max(fwidth(pd),.012);
 v=mix(v,vec3(.044,.045,.047)*c3*(1.+n2*.4),on*smoothstep(wd,-wd,pd));float seam=on*smoothstep(.035+wd,.018,abs(pd));v=mix(v,vec3(.014),seam*.85);bb*=1.-seam*.8;
 // cracks only where it is oldest, oil under places where cars stand, dust and small plants from the edge inwards
 float crk=smoothstep(.06,.26,n5+n6*.8+old*.10-.06)*(1.-on*step(pd,0.));if(crk>.01){scan(1.,p,4.4,.2,dx,dy,c2,n2_);v*=mix(vec3(1.),mix(vec3(1.),c2,.85),crk);bb+=n2_.xy*.9*crk;}
 float oil=smoothstep(.66,.80,texture2D(tDetail,p*.171+.2).g+n5*.5)*smoothstep(.0,.25,texture2D(tDetail,p*.029).r-.42);v*=1.-.13*oil;
 float ed_=smoothstep(1.15,.05,hd+n2*1.1+n1*.4+(.5-hh)*.4);if(ed_>.004){vec3 c5,n5_;scan(12.,p,2.3,.9,dx,dy,c5,n5_);v=mix(v,vec3(.120,.105,.078)*c5,ed_*.85);bb=mix(bb,n5_.xy*1.5,ed_*.85);float pl=smoothstep(.55,.95,ed_+n2*.7);scan(13.,p,1.9,.4,dx,dy,c5,n5_);v=mix(v,vec3(.070,.072,.036)*c5,pl*.8);bb=mix(bb,n5_.xy*1.4,pl*.8);}
 // shallow places where the last shower still stands, damp round them
 float l1=textureLod(tDetail,p*.0071+.2,4.6).r-.5,l2=textureLod(tDetail,p*.021+.6,4.).r-.5,lie=l1*1.3+l2*.55+n2*.035+(.5-hh)*.02,dry_=(1.-wxA.w),lv=.098*wxB.y+.03*wxB.x;pud=smoothstep(.118-lv,.130-lv,lie)*mh*dry_*(1.-seam);damp=max(wxB.x*.9,smoothstep(.070-lv,.122-lv,lie+n1*.012+n2*.02))*mh*dry_;v*=1.-.46*damp*(1.-wxB.x*.75);v*=1.-.35*pud;bb*=1.-.4*damp;
 g=mix(g,v,mh);b=mix(b,bb,mh);h=mix(h,hh,mh);grass*=1.-mh;
 vec2 pm=marksAt(p,dx,dy);float pa=max(pm.x,pm.y);if(pa>.002){pa*=mh*clamp(1.02-.62*smoothstep(.50,.85,h+n1*.7+n2*.8)-.3*smoothstep(.05,.3,n2),.12,1.);g=mix(g,(pm.x>=pm.y?vec3(.50,.495,.47):vec3(.52,.36,.075))*(.72+.4*h),pa);b*=1.-.35*pa;}}
float wt=wxB.x,st=grass*blades*(1.-smoothstep(22.,80.,dist));g*=1.-wt*mix(.45,.20,grass);g*=1.-mix(.50,.05,wxA.y)*st;     // between the blades it is dark
float ws_=wxA.w*smoothstep(-.10,.42,h*.6+.18+n2*.9+n1*.5-.12*grass);if(ws_>.003&&mh>.3){float tr=0.;for(int k=0;k<3;k++){float a_=k==0?.62:k==1?-.35:2.05;vec2 d_=vec2(cos(a_),sin(a_)),q_=vec2(dot(p,d_),dot(p,vec2(-d_.y,d_.x)));float w_=sin(q_.x*.043+float(k)*2.1)*5.+sin(q_.x*.101+float(k)*4.)*1.1,y_=q_.y+w_,c_=floor(y_/7.3),e_=abs(fract(y_/7.3)*7.3-3.65-(fract(c_*.618)-.5)*2.5),on_=smoothstep(.1,.5,sin(q_.x*.037+c_*2.4)+.25*sin(q_.x*.09+c_)-.1),x_=abs(e_-.76),aw=max(fwidth(q_.y),.012);tr=max(tr,on_*(1.-smoothstep(.07,.115+aw,x_+(n1+n2)*.05))*min(1.,.25/aw)*(.62+.38*fract(c_*.37)));}
 ws_*=1.-tr*(.62+.5*n1);ws_=clamp(ws_,0.,1.);}   // cars have been through the snow of the paddock
if(ws_>.003){g=mix(g,vec3(.76,.79,.84)*mix(.90,1.06,h)*(1.+.22*(textureLod(tDetail,p*.013,2.).r-.5)+.14*(textureLod(tDetail,p*vec2(.09,.05),1.).g-.5)),ws_);b*=1.-.55*ws_;grass*=1.-ws_;h=mix(h,.75,.7*ws_);}
b*=1.-.35*smoothstep(60.,400.,dist);b*=1.-pud;vec3 N=normalize(mix(L.N,vec3(0.,1.,0.),pud)+vec3(b.x,0.,b.y)+pud*vec3(sin(p.x*3.+wxB.w*1.3+p.y),0.,sin(p.y*3.7-wxB.w))*.0025);if(pud>.01&&wxB.z>.02){vec2 rg=rings(p)*wxB.z*.14*smoothstep(38.,8.,dist)*pud;N=normalize(N+vec3(rg.x,0.,rg.y));}h=mix(h,.8,pud);float nl=dot(N,SUND),wrap=mix(max(nl,0.),max((nl+.22)/1.22,0.),grass),cav=mix(mix(.72,1.08,h),mix(.40,1.22,smoothstep(.1,.85,h)),grass);
float bk=max(dot(vD/dist,SUND),0.);vec3 o=g*(SUNC*wrap*L.sun*mix(1.,cav,.8*grass)+L.E*cav*(.78+.22*N.y));
o+=grass*g*vec3(1.15,1.30,.50)*SUNC*L.sun*(.10+.75*bk*bk*bk)*smoothstep(.25,.95,h)*.75*(1.-.7*st);     // light through the blades
float ro=mix(.78,.58,grass);ro=mix(ro,mix(.40,.50,grass),wt);ro=mix(ro,.34,damp);float op=min(1.,dot(L.E,LUM)*1.75);o+=(glint(N,V,max(ro,.05),.04)*L.sun*(1.-pud*.6)+gleam(N,V,ro,.04)*op*(1.-pud))*mix(mix(.6,1.,damp),.10,grass)*mix(cav,1.,damp);float mir=mh*wxB.x*(1.-wxA.w)*.55*(.02+.98*pow(1.-max(V.y,0.),5.))*(1.-pud)*smoothstep(.1,.5,wxB.x);
if(pud>.0){vec3 r=reflect(-V,N);float y=clamp(r.y,0.,1.),F=.02+.98*pow(1.-max(dot(N,V),0.),5.),v_=(-.55+sqrt(.3025+1.8*asin(y)/1.5707963))/.9;vec3 s=textureLod(tSky,vec2(atan(r.x,-r.z)/6.28318531,clamp(v_,.002,.998)),0.).rgb;s=mix(s*s*4.,skyward(r),max(wxA.y,smoothstep(.10,.02,y)));o+=s*F*pud*op;mir=max(mir,F*pud*op);}
vec2 e=abs(vN-.5);float em=max(e.x,e.y)+n2*.03,ed=mix(smoothstep(.42,.490,em),smoothstep(.45,.49,em),max(mg,mh));if(ed>0.){vec3 l=texture2D(tLand,vL).rgb;float sh_=mix(clamp(dot(SUNC*.8*L.sun+L.E,LUM)/dot(SUNC*.8*wxA.x+SKYC*wsky,LUM),.12,1.),1.,smoothstep(.478,.496,em));o=mix(o,dress(wild(tDetail,l*l,1.),n2*1.4)*sh_*mix(.72+.56*h,1.,smoothstep(20.,90.,dist)),ed);}      // the trees shade the far colours too
gl_FragColor=vec4(air(o),mix(1.-mir,2.,smoothstep(.25,.7,grass)*step(.01,blades)*(1.-ed)));`],
land: [`attribute vec4 tint;varying vec4 vC;varying vec2 vL;uniform vec4 land;uniform float lg;void main(){vC=vec4(tint.rgb*tint.rgb*lg,tint.a);put(position);vL=(vP.xz-land.xy)*land.z;}`,
WILD + `uniform sampler2D tLand,tDetail;varying vec4 vC;varying vec2 vL;void main(){vec3 c=vC.rgb;if(vC.a>0.){vec3 l=texture2D(tLand,vL).rgb;c=mix(c,l*l,vC.a);}
if(vC.a>0.)c=wild(tDetail,c,vC.a);c=dress(c,texture2D(tDetail,vP.xz*.0021).r-.5);
gl_FragColor=vec4(air(c),1.);`],
props: [`attribute vec4 light,nrm;varying vec4 vC;varying vec3 vN_;varying vec2 vU;varying float vH;uniform sampler2D tH;uniform vec4 near;void main(){vC=light;vN_=nrm.xyz;vU=uv;put(qlo+position*qext);vec2 h=texelFetch(tH,ivec2((vP.xz-near.xy)*near.z*vec2(textureSize(tH,0))),0).rg;vH=h.g>.5?vP.y-h.r:1.5;}`,
CARS + MATTER + `uniform sampler2D tAtlas,tAtlasN,tWhat;varying vec4 vC;varying vec3 vN_;varying vec2 vU;varying float vH;void main(){float cs=stillSun(vP+normalize(vN_)*.06,vC.a)*carSun(vP)*cloudy(vP);vec3 a=texture2D(tAtlas,vU).rgb*.86,m=texture2D(tAtlasN,vU).rgb,V=normalize(-vD),N0=normalize(vN_),E=vC.rgb*vC.rgb*${G.imax.toFixed(3)};float open_=smoothstep(.18,.55,dot(E,vec3(.2126,.7152,.0722)));E*=wsky;
{float rg=a.g/max(a.r,.001),k=smoothstep(.45,.75,1.-a.b/max(a.r,.001))*smoothstep(.48,.56,rg)*smoothstep(.86,.78,rg);a=mix(a,dot(a,vec3(.3,.6,.1))*vec3(1.17,.99,.74),k*.7);}      // raw boards are straw coloured, not orange
vec3 px=dFdx(vP),py=dFdy(vP);vec2 ux=dFdx(vU),uy=dFdy(vU);vec3 r1=cross(py,N0),r2=cross(N0,px),Tn=r1*ux.x+r2*uy.x,Bn=r1*ux.y+r2*uy.y;float iv=inversesqrt(max(dot(Tn,Tn),dot(Bn,Bn))+1e-20);vec2 n=(m.rg-.5)*2.;vec3 N=normalize(N0*sqrt(max(.04,1.-dot(n,n)))+(Tn*n.x-Bn*n.y)*iv*sign(dot(cross(px,py),N0)));
float ro=1.-m.b*.85,me=0.;float q_=float(int(texture2D(tWhat,vU).r*255./16.+.5)),ds=length(vD);
// what it is made of: scans laid on in true size over the painted picture, then what the weather did to it
if(lite<.5&&ds<140.){float nr=1.-smoothstep(60.,140.,ds);vec3 tx=abs(N0.y)>.7?vec3(1.,0.,0.):normalize(vec3(N0.z,0.,-N0.x)),ty=abs(N0.y)>.7?vec3(0.,0.,-1.):vec3(0.,1.,0.);vec2 p=vec2(dot(vP,tx),dot(vP,ty)),dx=vec2(dot(px,tx),dot(px,ty)),dy=vec2(dot(py,tx),dot(py,ty));float wall=1.-smoothstep(.3,.7,abs(N0.y)),h01=clamp(vH,0.,3.);
 float n1=texture2D(tDetail,p*.31).r-.5,n2=texture2D(tDetail,p*.071+.3).g-.5,run=texture2D(tDetail,vec2(p.x*.9,p.y*.045+.2)).r-.5+.6*(texture2D(tDetail,vec2(p.x*3.7+.4,p.y*.09)).b-.5);
 float L_=7.,Z=2.6,am=.5,nm=.5,gr=.5;if(q_<.5)am=.25;else if(q_<1.5){L_=6.;Z=2.2;am=.75;nm=.8;ro=mix(ro,.46+n1*.5,.8);gr=.8;}else if(q_<2.5){am=.9;nm=1.2;ro=.88;gr=1.;}else if(q_<3.5){L_=8.;Z=1.7;am=.7;nm=1.;ro=.9;gr=.9;}else if(q_<4.5){L_=9.;Z=1.1;am=.7;nm=.9;ro=.78;gr=.6;}else if(q_<5.5){L_=10.;Z=1.9;am=.12;nm=.35;ro=.38+n1*.5;me=.65;gr=.35;}else if(q_<6.5){am=.35;nm=.5;ro=.74;gr=.32;}else if(q_<7.5){L_=6.;Z=2.6;am=.8;nm=.7;ro=.62;gr=.4;}else if(q_<8.5){am=.12;nm=.12;ro=min(ro,.34);gr=.35;}else if(q_<9.5){L_=8.;am=.12;nm=.25;ro=.8;gr=.4;}else{am=0.;nm=0.;ro=.05;gr=0.;}
 if(am>0.){vec3 c2,n2_;scan(L_,p,Z,0.,dx,dy,c2,n2_);if(q_>3.5&&q_<4.5&&abs(n.x)>abs(n.y)*3.)c2=mix(c2,vec3(1.),.4);a*=mix(vec3(1.),c2,am*nr);n+=n2_.xy*nm*nr;
  // rain draws dirt down the face; earth splashes up from the ground; green grows where it stays damp
  float str=smoothstep(.02,.5,run+n2*.5)*wall*gr*nr,foot=smoothstep(.75+n1*.9,.02,h01)*wall*gr*nr;a*=1.-.42*str;a=mix(a,vec3(.085,.074,.050)*(.6+.8*c2.g*.5),foot*.62);ro=mix(ro,.92,max(foot,str*.5)*.8);me*=1.-foot*.6;
  float al=smoothstep(.05,.5,n2+n1*.4+(q_>6.5&&q_<7.5?.16:0.)+foot*.25-.12)*(q_>1.5&&q_<4.5||q_>6.5&&q_<7.5?1.:.35)*gr*nr;a=mix(a,vec3(.060,.078,.030)*(.5+.7*c2.g),al*.55);
  if(q_>.5&&q_<1.5||q_>4.5&&q_<5.5){float ru;{vec3 r2,rn;scan(10.,p+3.7,2.7,1.1,dx,dy,r2,rn);ru=smoothstep(1.25,.62,r2.b)*smoothstep(-.02,.34,n2+n1*.35+foot*.4+str*.25-.17)*nr;if(q_<1.5)ru*=.10+.55*smoothstep(1.1,.05,h01+n1*.8);}a=mix(a,vec3(.150,.062,.022)*(.55+.9*c2.r*.5),ru*.8);ro=mix(ro,.95,ru);me*=1.-ru;}}
 N=normalize(N0*sqrt(max(.04,1.-dot(n,n)))+(Tn*n.x-Bn*n.y)*iv*sign(dot(cross(px,py),N0)));}
{float up=smoothstep(.35,.8,N0.y)*open_,w=wxB.x*open_;a*=1.-w*.30*(.4+.6*up);ro=mix(ro,min(ro,.38),w*up);a=mix(a,vec3(.76,.79,.84),wxA.w*up*.96);ro=mix(ro,.8,wxA.w*up);N=normalize(mix(N,N0,wxA.w*up*.8));}float nl=max(dot(N,SUND),0.);vec3 r=reflect(-V,N);float occ=min(1.,dot(E,vec3(.2126,.7152,.0722))*1.75);vec3 g=gleam(N,V,ro,.04),mt=a*me;if(r.y<0.)g*=.35;ro=max(ro,.08);
vec3 o=a*(1.-me)*(SUNC*nl*cs+E*(.72+.28*dot(N,N0)))+(glint(N,V,ro,.04)*(1.-me)+glint(N,V,ro,1.)*mt)*cs+(g*(1.-me)+skyward(normalize(mix(r,N,ro*ro*.6)))*mt*(r.y<0.?.35:1.))*occ;gl_FragColor=vec4(air(o),1.);`],
// Trees are pictures of scanned trees from eight sides, path traced under this very sun, so light and shade in the crown are right from wherever you look
trees: [`attribute vec4 a,b,lit;varying vec4 vF,vL;varying vec3 vK;varying float vM,vY,vNr;uniform vec3 nearT,weedT;const vec2 CE=vec2(.125,${(1 / 6).toFixed(8)});
void main(){vec3 up=mat3(modelViewMatrix)*vec3(0.,1.,0.),o=(modelViewMatrix*vec4(a.xyz,1.)).xyz,r=normalize(cross(up,-o));float t=b.y,h=a.w,w=b.x,row,y0=0.,y1=1.;vec2 c=position.xy;
float k=fract(b.w*7.31);if(t<2.5){row=t<.5?0.:t<1.5?(k<.55?1.:0.):2.;y0=k<.75?.30:.12;w=h*.5*clamp(w/h,.8,1.7)*1.12/(1.-y0);}else if(t<4.5){row=k<.5?3.:4.;y0=.13;w=h*1.25*clamp(w/h,.75,1.35);}else if(t<5.5){row=k<.5?3.:4.;y0=.30;h*=1.15;w*=1.12;}else row=5.;
vec3 q=r*(c.x*w)+up*(c.y*h);vec3 p=a.xyz+transpose(mat3(modelViewMatrix))*q;put(p);
vec3 d=back_()*(-o);float an=atan(d.x,-d.z)/6.2831853*8.;an+=8.;float i=floor(an);vM=smoothstep(.12,.88,an-i);float x=clamp(c.x+.5,.004,.996),y=1.-mix(y0,y1,c.y);
if(t>5.5){float j=t>6.5?7.:floor(k*7.);i=j;vM=0.;}y=clamp(y,.003,.997);vF=vec4((mod(i,8.)+x)*CE.x,(row+y)*CE.y,(mod(i+1.,8.)+x)*CE.x,(row+y)*CE.y);
vNr=t<5.5?smoothstep(nearT.z*.52,nearT.z*.98,distance(a.xz,nearT.xy)):t<6.5?smoothstep(weedT.z*.45,weedT.z*.85,distance(a.xz,weedT.xy)):1.;vec4 L=t>5.5?lit.xyxy:lit;vL=vec4(mix(L.x,L.z,smoothstep(.1,.9,c.y)),mix(L.y,L.w,smoothstep(.05,.85,c.y)),t,b.w);vY=c.y;vK=b.z*(t>5.5&&t<6.5?mix(vec3(1.5,1.6,1.2),vec3(2.1,1.8,1.2),b.w):mix(vec3(.90,1.,.95),vec3(1.16,1.04,.86),fract(b.w*3.7)));}`,
`uniform sampler2D tTsun,tTsky;uniform float cut;varying vec4 vF,vL;varying vec3 vK;varying float vM,vY,vNr;
void main(){float fd=1.,ha=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));if(vNr<.999){if(cut>.3||vL.z>5.5){if(ha>vNr)discard;}else{fd=clamp(vNr*2.+(ha-.5)*.26,0.,1.);if(vNr<=0.||fd<=0.)discard;}}vec3 s=mix(texture2D(tTsky,vF.xy).rgb,texture2D(tTsky,vF.zw).rgb,vM);float al=s.r;vec2 px=fwidth(vF.xy)*vec2(2048.,3072.);float lod=clamp(log2(max(px.x,px.y)),0.,5.),c0=.46-.055*lod;float w=max(fwidth(al),.12);al=clamp((al-c0)/w+.5,0.,1.);if(vL.z>5.5&&vL.z<6.5){float x_=abs(fract(vF.x*8.)-.5);al*=mix(1.,clamp((1.02-vY*.75-x_*1.25+(s.g-.35)*.9)*2.2,0.,1.),smoothstep(.3,1.8,lod));}
if(vL.z>6.5){float x=(fract(vF.x*8.)-.5),y=vY,W=mix(.034,.010,min(y*1.15,1.)),pw=max(fwidth(x),1e-5),py=max(fwidth(y),1e-5),q=x/W,z=log(1.05-y)*-7.,e=fract(z)*2.-1.;float leg=min(1.,.0036/pw)*clamp((.0018-abs(abs(x)-W))/pw+.5+.5*step(.0018,pw)*step(abs(abs(x)-W),pw),0.,1.),br=step(abs(x),W)*mix(max(smoothstep(.16,.05,abs(q-e)),smoothstep(.16,.05,abs(q+e))),.72,smoothstep(.002,.010,py*3.));
 float rod=y>.93?step(abs(x),.0022+pw*.5)*min(1.,.0044/pw):0.;al=y>.95?rod:max(max(leg,br*.9),rod);for(int i=0;i<4;i++){float f=float(i),dy=.55+.105*f,sx=(mod(f,2.)*2.-1.)*(W+.010);vec2 d=vec2(x-sx,y-dy)/vec2(.011,.014+.004*mod(f,3.));al=max(al,smoothstep(1.15,.85,length(d)));}for(int i=0;i<3;i++){float sx=(float(i)-1.)*(W+.004);al=max(al,step(abs(x-sx),.003+pw*.3)*step(abs(y-.88),.028)*.9);}if(cut>.3)al=max(al,step(abs(x),max(W*.55,pw*.5)));}
if(al<cut||al<.02)discard;
vec3 u=mix(texture2D(tTsun,vF.xy).rgb,texture2D(tTsun,vF.zw).rgb,vM);float wood=vL.z<4.5?(1.-smoothstep(.04,.22,(u.g-u.r)/(u.g+.05)))*smoothstep(.62,.40,1.-fract(vF.y*6.)):0.;u=u*u*2.;float g=s.g*s.g*1.2;if(vL.z>5.5&&vL.z<6.5){u=dot(u,vec3(.3,.6,.1))*vec3(.92,1.12,.42)*1.7;g*=1.7;}if(vL.z>6.5){u=vec3(.17,.18,.19);g=.16;}vec3 tint=vL.z>6.5?vec3(1.):vL.z>5.5?mix(vec3(.88,1.12,.50),vec3(.40,.74,.36),wxA.y):vL.z>2.5&&vL.z<5.5?vec3(.86,1.10,.62):vec3(.86,1.06,.86);
tint=mix(tint,vec3(.90,.80,.68),wood);      // trunks are bark, not leaf green, in the shade too
vec3 c=(u*vL.x*wxA.x*cloudy(vP)+tint*g*vL.y*1.15*wsky*(1.+(vL.z>5.5?0.:vL.z>4.5?.15:.5)*wxA.y))*vK*(1.-.15*wxB.x);c=mix(c,vec3(.72,.75,.80)*(SUNC*.3+SKYC*.9)*(.45+.55*vL.y),wxA.w*(vL.z>5.5&&vL.z<6.5?.60+.34*vY:.72*smoothstep(.04,.30,g*vL.y+(u.g*vL.x*.25))));gl_FragColor=vec4(air(c),al*fd);`],
fence: [`attribute vec3 fence;varying vec3 vF;void main(){vF=fence;put(qlo+position*qext);}`,
`varying vec3 vF;void main(){float x=vF.x,y=vF.y,h=vF.z,wx=fwidth(x)+1e-5,wy=fwidth(y)+1e-5;float px=abs(fract(x/3.+.5)-.5)*3.,post=clamp((.035-px)/wx+.5,0.,1.)*min(1.,.07/wx*1.4);
float rail=clamp((.02-abs(y-h+.03))/wy+.5,0.,1.)*min(1.,.05/wy*1.4);vec2 q=vec2(x+y,x-y)/.075;float wm=max(wx,wy)/.075*1.4;vec2 g=abs(fract(q)-.5);float wire=max(clamp((.045-g.x)/wm+.5,0.,1.),clamp((.045-g.y)/wm+.5,0.,1.))*(1.-smoothstep(.12,.55,wm)),far=.11*smoothstep(.10,.55,wm);
float a=max(max(post,rail*.8),max(wire*.8,far));if(a<.02)discard;vec3 c=mix(mix(vec3(.30,.31,.31),vec3(.19,.20,.20),smoothstep(.10,.55,wm)),vec3(.17,.18,.17),post)*(SUNC*.42+SKYC*.8);gl_FragColor=vec4(air(c),a);`],
}; };
