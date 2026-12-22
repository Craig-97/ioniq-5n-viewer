// The shaders. One sample of a picture = START, then a few rounds of TRACE (one ray to the next surface, one toward a light) and SHADE (what the surface does), then KEEP.
// Short programs without a long path loop inside: they compile quickly, and no single draw takes long.
const HEAD = `#version 300 es
precision highp float;precision highp int;precision highp usampler2D;precision highp sampler2D;precision highp usampler2DArray;precision highp sampler2DArray;precision highp samplerCube;
const uint NONE=0xffffffffu;const float PI=3.14159265;
uint pk(vec3 n){n/=abs(n.x)+abs(n.y)+abs(n.z);vec2 e=n.z>=0.?n.xy:(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.);uvec2 q=uvec2(clamp(floor((e*.5+.5)*65535.+.5),0.,65535.));uint r=q.x|(q.y<<16);return r==NONE?0xffffu:r;}
vec3 un(vec2 e){vec3 n=vec3(e,1.-abs(e.x)-abs(e.y));if(n.z<0.)n.xy=(1.-abs(n.yx))*vec2(n.x>=0.?1.:-1.,n.y>=0.?1.:-1.);return normalize(n);}
vec3 up(uint p){return un(vec2(float(p&0xffffu),float(p>>16))/32767.5-1.);}
vec3 un15(uint p){return un(vec2(float(p&0x7fffu),float((p>>15)&0x7fffu))/16383.5-1.);}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
`;
export const VERT = `#version 300 es
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.);}`;
// numbers that fill the square evenly, sample after sample (Sobol pairs, scrambled per pixel and per use)
const RND = `
uint hs(uint x){x^=x>>16;x*=0x7feb352du;x^=x>>15;x*=0x846ca68bu;x^=x>>16;return x;}
uint rv(uint x){x=(x>>16)|(x<<16);x=((x&0x00ff00ffu)<<8)|((x>>8)&0x00ff00ffu);x=((x&0x0f0f0f0fu)<<4)|((x>>4)&0x0f0f0f0fu);x=((x&0x33333333u)<<2)|((x>>2)&0x33333333u);return((x&0x55555555u)<<1)|((x>>1)&0x55555555u);}
uint lk(uint x,uint s){x+=s;x^=x*0x6c50b47cu;x^=x*0xb82f1e52u;x^=x*0xc7afe638u;x^=x*0x8d22f6e6u;return x;}
uint seed_;uint no_;
vec2 r2(uint d){uint s=hs(seed_+d*0x9e3779b9u),i=rv(lk(rv(no_),s)),g=i;g^=(g&0xaaaaaaaau)>>1;g^=(g&0xccccccccu)>>2;g^=(g&0xf0f0f0f0u)>>4;g^=(g&0xff00ff00u)>>8;g^=(g&0xffff0000u)>>16;
return vec2(rv(lk(i,hs(s^1u)))>>8,rv(lk(g,hs(s^2u)))>>8)/16777216.;}
`;
// ---------- where each picture point looks
export const START = HEAD + RND + `
uniform mat4 cam;uniform vec4 view,rect;uniform vec3 lens;uniform float no;
layout(location=0)out uvec4 A;layout(location=1)out uvec4 B;layout(location=2)out uvec4 C;layout(location=3)out uvec4 G;
void main(){vec2 px=floor(gl_FragCoord.xy)*rect.z+rect.xy;seed_=hs(uint(px.x)+hs(uint(px.y)));no_=uint(no);vec2 j=r2(0u);
vec2 p=(px+.5+(j-.5)*1.15*max(1.,rect.w))/view.xy*2.-1.;vec3 d;
if(lens.x>0.){vec2 q=vec2(p.x*lens.z,p.y)/sqrt(lens.z*lens.z+1.);float r=length(q),a=lens.y>.5?atan(r*tan(lens.x)):r*lens.x;d=vec3(r>1e-5?q/r*sin(a):vec2(0.),-cos(a));}
else d=normalize(vec3(p*view.zw,-1.));
d=normalize(mat3(cam)*d);A=uvec4(floatBitsToUint(cam[3].xyz),pk(d));
B=uvec4(packHalf2x16(vec2(1.)),packHalf2x16(vec2(1.,-1.)),0u,32u<<16);C=uvec4(NONE,0u,0u,0u);G=uvec4(0u);}`;
// ---------- the nearest surface along the path, and whether a light is hidden
export const TRACE = HEAD + `
uniform usampler2D tA,tB,tC,tTree;uniform usampler2DArray tTri;uniform sampler2D tMat;uniform vec3 lo,sc;uniform float near;
layout(location=0)out uvec4 H;
void main(){ivec2 p=ivec2(gl_FragCoord.xy);uvec4 a=texelFetch(tA,p,0);uint c=texelFetch(tC,p,0).x;H=uvec4(NONE,0u,0u,0u);bool sh=c!=NONE,go=a.w!=NONE;if(!sh&&!go)return;
uint fl=texelFetch(tB,p,0).w>>16;bool eye=(fl&32u)!=0u;float mn=0.,nr=(fl&64u)==0u?near:1e-6;
vec3 o=uintBitsToFloat(a.xyz),og=(o-lo)*sc,d=up(sh?c:a.w),v=d*sc;v=1./mix(v,vec3(1e-7),lessThan(abs(v),vec3(1e-7)));
float tm=1e6,tr=1.;mn=sh?1e-6:nr;uint cur=0u;int st[32];int sp=0;
for(int i=0;i<1000;i++){
 if(cur<0x80000000u){ivec2 q=ivec2(int(cur&1023u)<<1,int(cur>>10));uvec4 m=texelFetch(tTree,q,0),n=texelFetch(tTree,q+ivec2(1,0),0);
  vec3 e=(vec3(m.xyz&0xffffu)-og)*v,f=(vec3(m.xyz>>16)-og)*v,x=min(e,f),y=max(e,f);float ta=max(max(x.x,x.y),max(x.z,0.)),tb=min(min(y.x,y.y),min(y.z,tm));
  e=(vec3(n.xyz&0xffffu)-og)*v;f=(vec3(n.xyz>>16)-og)*v;x=min(e,f);y=max(e,f);float tc=max(max(x.x,x.y),max(x.z,0.)),te=min(min(y.x,y.y),min(y.z,tm));
  bool L=ta<=tb,R=tc<=te;if(L||R){bool s=!L||(R&&tc<ta);cur=s?n.w:m.w;if(L&&R){st[sp]=int(s?m.w:n.w);sp=min(sp+1,31);}continue;}
 }else{int k=int(cur&0x0fffffffu);ivec2 q=ivec2(k&2047,k>>11);uvec4 r0=texelFetch(tTri,ivec3(q,0),0),r1=texelFetch(tTri,ivec3(q,1),0),r2=texelFetch(tTri,ivec3(q,2),0);
  vec3 e1=uintBitsToFloat(r1.xyz),e2=uintBitsToFloat(r2.xyz),s=o-uintBitsToFloat(r0.xyz),h=cross(d,e2),g=cross(s,e1);float de=dot(e1,h),id=1./de,u=dot(s,h)*id,w=dot(d,g)*id,t=dot(e2,g)*id;
  if(u>=0.&&w>=0.&&u+w<=1.&&t>mn&&t<tm){
   if(sh){if((r0.w>>31)!=0u){float cs=1.-abs(de)/length(cross(e1,e2)),f=cs*cs;f=.04+.96*f*f*cs;tr*=texelFetch(tMat,ivec2(0,int(texelFetch(tTri,ivec3(q,3),0).w&0xfffu)),0).g*(1.-f)/(1.+f);}else if((r0.w&0x40000000u)==0u){tr=0.;cur=0x80000000u;sp=0;}}
   else if(!(eye&&de<0.&&(r1.w&0x40000000u)!=0u)&&!(!eye&&(r1.w>>31)!=0u)){tm=t;H.x=uint(k);H.y=uint(u*65535.)|(uint(w*65535.)<<16);H.z=floatBitsToUint(t);}
  }
  if((cur&0x70000000u)!=0u){cur-=0x0fffffffu;continue;}
 }
 if(sp==0){if(!sh)break;sh=false;H.w=packHalf2x16(vec2(tr,0.));if(!go)break;d=up(a.w);v=d*sc;v=1./mix(v,vec3(1e-7),lessThan(abs(v),vec3(1e-7)));mn=nr;tm=1e6;cur=0u;continue;}
 sp--;cur=uint(st[sp]);}
}`;
// ---------- light arriving, and what the surface does with it
const SKY = `
uniform samplerCube sky;uniform sampler2D tSky;uniform vec3 white;uniform vec4 sunD;uniform vec3 sunE;uniform vec2 size;
vec3 skyAt(vec3 d,float l){vec3 c=textureLod(sky,d,l).rgb;return white.x>0.?mix(c,vec3(1.03,1.,.95)*lum(c),white.x):c;}
float skyP(vec3 d){ivec2 q=ivec2(vec2(atan(d.x,-d.z)/6.2831853+.5,asin(clamp(d.y,-1.,1.))/PI+.5)*size);return texelFetch(tSky,min(q,ivec2(size)-1),0).z/max(.02,sqrt(max(0.,1.-d.y*d.y)));}
vec3 pick(vec2 r,out float p){float n=size.x*size.y,x=min(r.x*n,n-1.);int i=int(x),w=int(size.x);vec4 t=texelFetch(tSky,ivec2(i%w,i/w),0);float f=x-float(i);
 if(f>=t.x){i=int(t.y);f=(f-t.x)/max(1e-6,1.-t.x);p=t.w;}else{f/=max(1e-6,t.x);p=t.z;}
 vec2 q=(vec2(float(i%w),float(i/w))+vec2(f,r.y))/size;float a=(q.x-.5)*6.2831853,e=(q.y-.5)*PI,c=cos(e);p/=max(.02,c);return vec3(sin(a)*c,sin(e),-cos(a)*c);}
`;
export const SHADE = HEAD + RND + SKY + `
uniform usampler2D tA,tB,tC,tH,tG;uniform usampler2DArray tTri;uniform sampler2D tMat;uniform sampler2DArray tPic;
uniform vec4 rect,floorY;uniform float part,no,last,round_,clampI,catchE,maxB,cubeN;
layout(location=0)out uvec4 A;layout(location=1)out uvec4 B;layout(location=2)out uvec4 C;layout(location=3)out uvec4 G;
void basis(vec3 n,out vec3 t,out vec3 b){float s=n.z>=0.?1.:-1.,a=-1./(s+n.z),c=n.x*n.y*a;t=vec3(1.+s*n.x*n.x*a,s*c,-s*n.x);b=vec3(c,s+n.y*n.y*a,-n.y);}
vec4 pic(vec4 r,vec2 uv){float l=floor(r.x/4096.);vec2 o=vec2(r.x-l*4096.,r.y);return textureLod(tPic,vec3((o+fract(uv)*r.zw)/2048.,l),0.);}
vec3 dec(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
vec3 sch(vec3 f0,float c){float k=1.-c,q=k*k;return f0+(max(vec3(0.),min(vec3(1.),f0*25.)-f0))*q*q*k;}
float g1(float c,float a2){return 2.*c/(c+sqrt(a2+(1.-a2)*c*c));}
float dg(float c,float a2){float q=c*c*(a2-1.)+1.;return a2/(PI*q*q);}
uint e9(vec3 c){float m=max(max(c.r,c.g),max(c.b,1e-6)),e=clamp(ceil(log2(m)),-15.,16.);uvec3 q=uvec3(clamp(c/exp2(e),0.,1.)*511.+.5);return q.r|(q.g<<9)|(q.b<<18)|(uint(e+15.)<<27);}
float mis(float a,float b){return a*a/(a*a+b*b);}
vec3 n_,v_,g_,d_,f_,p_;vec4 a_,s_;   // the surface being lit
void lobes(vec3 l,out vec3 f,out float q){vec3 h=normalize(v_+l);float nl=max(0.,dot(n_,l)),nh=max(0.,dot(n_,h)),vh=max(0.,dot(v_,h)),nv=a_.x,gv=g1(nv,a_.y),dd=dg(nh,a_.y);
f=d_/PI+sch(f_,vh)*(dd*gv*g1(nl,a_.y)/max(4.*nv*nl,1e-6));q=(1.-p_.x)*nl/PI+p_.x*dd*gv/(4.*nv);
if(s_.w>0.){float k=1./s_.w;f+=s_.rgb*pow(max(0.,1.-nh*nh),.5*k)*(2.+k)/(25.1327*max(.02,nl+nv-nl*nv));}
if(p_.z>0.){float dc=dg(nh,a_.z),gc=g1(nv,a_.z);f=f*(1.-a_.w)+p_.z*(.04+.96*pow(1.-vh,5.))*dc*gc*g1(nl,a_.z)/max(4.*nv*nl,1e-6);q=mix(q,dc*gc/(4.*nv),p_.y);}
f*=dot(l,g_)>0.?nl:0.;}
// how far the surroundings may be evened out for a wide lobe. Never by more than a degree or so: a blurred horizon would put sky where only the road can be seen, and turn the roof lining blue
float blur(float p){return clamp(.5*log2(cubeN*cubeN*6./(12.566*p))-1.,0.,max(0.,log2(cubeN)-6.5));}
void main(){ivec2 p=ivec2(gl_FragCoord.xy);uvec4 a=texelFetch(tA,p,0),b=texelFetch(tB,p,0),c=texelFetch(tC,p,0);G=texelFetch(tG,p,0);A=a;B=b;C=uvec4(NONE,0u,0u,0u);
if(a.w==NONE&&c.x==NONE)return;
uvec4 h=texelFetch(tH,p,0);vec2 b1=unpackHalf2x16(b.y),b3=unpackHalf2x16(b.w);vec3 T=vec3(unpackHalf2x16(b.x),b1.x),L=vec3(unpackHalf2x16(b.z),b3.x);float pd=b1.y;uint fl=b.w>>16;
// flags: 0..3 bounces, 16 = background reached (pd holds how much of it shows), 32 = still the eye's own ray, 64 = has met something, 128 = shadow on the floor pending, 256 = came by a mirror, 512 = the last surface could see the sun
if(c.x!=NONE){float v=unpackHalf2x16(h.w).x;vec3 e=vec3(unpackHalf2x16(c.y),unpackHalf2x16(c.z).x);if((fl&128u)!=0u){pd=max(-8.,pd-e.g*(1.-v));fl=(fl&~128u)|16u;}else L+=e*v;}
vec2 px=floor(gl_FragCoord.xy)*rect.z+rect.xy;seed_=hs(uint(px.x)+hs(uint(px.y)));no_=uint(no);uint dm=uint(round_)*4u+1u;
if(a.w!=NONE){
 vec3 o=uintBitsToFloat(a.xyz),d=up(a.w);uint nb=fl&15u;bool eye=(fl&32u)!=0u,dead=false,shadowed=false;float t=uintBitsToFloat(h.z);vec3 P=o+d*t,Ng=vec3(0.,1.,0.);
 vec4 m2=vec4(0.);uvec4 r3=uvec4(0u);vec3 v0,e1,e2;uvec4 r0,r1,r2_;vec2 uv,w;int row=0;
 if(h.x==NONE){
  if(eye&&nb==0u&&floorY.w>0.&&d.y<-1e-3&&o.y>floorY.x&&(o.y-floorY.x)/-d.y<floorY.y){P=o+d*(floorY.x-o.y)/d.y;m2=vec4(0.,0.,.72*(1.-smoothstep(1.1,2.8,length(P.xz))),4.);}   // the ground of the studio, which only takes shadows
  else{dead=true;
   if(eye&&nb==0u&&(fl&256u)==0u){pd=max(0.,T.g);fl|=16u;}
   else{float ro=pd<0.?0.:blur(pd);vec3 e=skyAt(d,ro);float wt=1.;if(pd>=0.)wt=mis(pd,((fl&512u)!=0u?.5:1.)*skyP(d));e*=wt;
    float cs=dot(d,sunD.xyz);if(cs>sunD.w){float sp=1./(6.2831853*(1.-sunD.w));e+=sunE*sp*(pd<0.?1.:(fl&512u)!=0u?mis(pd,.5*sp):0.);}
    e*=T;if(eye)G.w=e9(min(e,vec3(40.)));else{float q=lum(e);L+=e*min(1.,clampI/max(q,1e-6));}}}
 }else{
  int k=int(h.x);ivec2 q=ivec2(k&2047,k>>11);r0=texelFetch(tTri,ivec3(q,0),0);r1=texelFetch(tTri,ivec3(q,1),0);r2_=texelFetch(tTri,ivec3(q,2),0);r3=texelFetch(tTri,ivec3(q,3),0);
  w=vec2(float(h.y&0xffffu),float(h.y>>16))/65535.;v0=uintBitsToFloat(r0.xyz);e1=uintBitsToFloat(r1.xyz);e2=uintBitsToFloat(r2_.xyz);Ng=normalize(cross(e1,e2));P=v0+e1*w.x+e2*w.y;row=int(r3.w&0xfffu);m2=texelFetch(tMat,ivec2(2,row),0);
 }
 if(!dead){float ty=m2.w;bool front=dot(d,Ng)<0.;if(!front)Ng=-Ng;
  if(ty>3.5){   // only its shadow shows. Seen by the camera it dims the picture behind; for light on its way it is the road itself, as bright as it was measured, less what the car keeps from it
   float pr=0.;vec2 u=r2(dm);vec3 l,e;if(sunD.w<1.&&u.x<.5){vec3 x,y;basis(sunD.xyz,x,y);vec2 z=r2(dm+1u);float cs=1.-z.x*(1.-sunD.w),sn=sqrt(1.-cs*cs);l=x*cos(6.2831853*z.y)*sn+y*sin(6.2831853*z.y)*sn+sunD.xyz*cs;e=sunE*2.;}
   else{l=pick(r2(dm+1u),pr);e=skyAt(l,3.)/pr*(sunD.w<1.?2.:1.);}
   float s=lum(e)*max(0.,l.y)/catchE;P+=Ng*2e-5;if(!eye){vec3 g=T*skyAt(d,pd<0.?0.:blur(pd))*s;float y=lum(g);if(y>clampI)g*=clampI/y;if(y>0.)C=uvec4(pk(l),packHalf2x16(g.rg),packHalf2x16(vec2(g.b,0.)),0u);}else{s*=T.g*m2.z;pd=T.g;if(s>0.){C=uvec4(pk(l),packHalf2x16(vec2(0.,s)),packHalf2x16(vec2(0.)),0u);fl|=128u;}else fl|=16u;}dead=true;
  }else{
   vec4 m0=texelFetch(tMat,ivec2(0,row),0),m1=texelFetch(tMat,ivec2(1,row),0),m3=texelFetch(tMat,ivec2(3,row),0),m4=texelFetch(tMat,ivec2(4,row),0),m5=texelFetch(tMat,ivec2(5,row),0),m6=texelFetch(tMat,ivec2(6,row),0),m7=texelFetch(tMat,ivec2(7,row),0),m8=texelFetch(tMat,ivec2(8,row),0);
   vec2 u0=vec2(float(r3.x&0xffffu),float(r3.x>>16))/65536.,d1=unpackHalf2x16(r3.y),d2=unpackHalf2x16(r3.z);uv=u0+d1*w.x+d2*w.y;
   int fg=int(m8.w+.5);float sh=float((r3.w>>12)&255u)/255.;vec3 col=m0.rgb*((fg&33)==1?sh:1.);float al=m2.z;if(m3.z>0.){vec4 x=pic(m3,uv);col*=(fg&2)!=0?x.rgb:dec(x.rgb);al*=x.a;}
   vec2 u=r2(dm);
   if(ty>1.5&&ty<2.5){   // clear glass, thin: a mirror image or straight on
    vec3 Gn=normalize(un15(r0.w)*(1.-w.x-w.y)+un15(r1.w)*w.x+un15(r2_.w)*w.y);if(dot(Gn,Ng)<0.)Gn=-Gn;if(dot(reflect(d,Gn),Ng)<=.01)Gn=Ng;
    float cs=abs(dot(d,Gn)),f=.04+.96*pow(1.-cs,5.);f=min(.95,2.*f/(1.+f));if(eye&&(fl&256u)==0u){if(part>.5){T*=f;d=reflect(d,Gn);P+=Ng*2e-5;eye=false;pd=-1.;nb++;fl|=1024u;}else{T*=m1.r*(1.-f);P+=d*3e-5;}}      // what a window reflects is gathered on its own, see part
    else if(u.x<f){d=reflect(d,Gn);P+=Ng*2e-5;pd=-1.;nb++;}else{T*=eye?vec3(m1.r):m0.rgb;P+=d*3e-5;}
   }else if(ty>.5&&ty<1.5&&u.x>=al){P+=d*3e-5;u.x=(u.x-al)/max(1e-5,1.-al);   // between the letters of a print
   }else{
    vec3 em=m1.rgb;if(m6.z>0.)em*=dec(pic(m6,uv).rgb);else if(m6.w>0.)em*=dec(pic(m3,uv).rgb);if(lum(em)>0.){if(eye)G.w=e9(em*T);else L+=T*em*min(1.,clampI/max(1e-6,lum(T*em)));}
    if(ty>2.5){dead=true;if(eye)G=uvec4(0u,pk(Ng),floatBitsToUint((fg&512)!=0?t:-t),G.w);}
    else{
     vec3 na=un15(r0.w)*(1.-w.x-w.y),nb_=un15(r1.w)*w.x,nc=un15(r2_.w)*w.y,N=normalize(na+nb_+nc);if(dot(N,Ng)<0.){N=-N;na=-na;nb_=-nb_;nc=-nc;}
     vec3 Ns=N,Po=P-v0;Po=P-na*min(0.,dot(Po,normalize(na+1e-9)))-nb_*min(0.,dot(Po-e1,normalize(nb_+1e-9)))-nc*min(0.,dot(Po-e2,normalize(nc+1e-9)));   // start from the round shape the flat triangles stand for, so that shadow edges do not show them
     float ro=m1.a,sp=m2.y,met=m0.a,coat=m7.x;if(m5.z>0.){vec4 x=pic(m5,uv);ro*=(fg&8)!=0?x.b:x.g;}
     if((fg&64)!=0&&!front){col=vec3(.006);met=0.;ro=.9;sp=.2;coat=0.;}   // the inside of a body panel
     vec2 more=vec2(0.);if((fg&32)!=0){vec2 q=uv*sh*434.783,b=vec2(q.x+q.y,q.x-q.y),s=fract(b)*2.-1.,k=s*s;k=k*k*k*s*.11;q*=8.3636;more=vec2(k.x+k.y,k.x-k.y)+.09*sin(6.2831853*vec2(q.x+.5*floor(q.y),q.y));}   // quilted cloth: seams 9 mm apart and the weave
     if((fg&128)!=0){float vv=(uv.y-.05)/.9,te=.0062;vec2 q=vec2(uv.x*5.,1.-(vv-.3)/.4),uk=vec2(5.,-1./.36);bool wl=vv<.3||vv>.7;vec4 r=m3;   // a tyre: relief, light and lettering from two pictures
      if(uv.y<.02){col=vec3(.0105,.0107,.0113)*sh;ro=.93;}else{if(wl){bool ou=vv<.3;q=vec2(uv.x*2.,(ou?vv:1.-vv)/.3);uk=vec2(2.,(ou?1.:-1.)/.27);r=m5;te=.0016;}
       vec3 x=pic(r,q).rgb;vec2 e=1./r.zw,sl=vec2(pic(r,q+vec2(e.x,0.)).r-pic(r,q-vec2(e.x,0.)).r,pic(r,q+vec2(0.,e.y)).r-pic(r,q-vec2(0.,e.y)).r)/(2.*e)*uk*te;
       col=(wl?mix(vec3(.0082,.0088,.0100),vec3(.0026,.0027,.0030),x.g):mix(vec3(.0105,.0107,.0113),vec3(.0180,.0178,.0180),x.g))*sh*mix(.35,1.,x.b);ro=wl?mix(.58,.93,x.g):.93;
       float de=d1.x*d2.y-d1.y*d2.x;if(abs(de)>1e-12){vec3 tu=(e1*d2.y-e2*d1.y)/de,tv=(e2*d1.x-e1*d2.x)/de;N=normalize(N-tu*(sl.x/max(1e-6,dot(tu,tu)))-tv*(sl.y/max(1e-6,dot(tv,tv))));}}}if((fg&4)!=0&&ro>.4)ro=.4+(ro-.4)*.65;
     if(m4.z>0.){vec2 z=(pic(m4,uv).xy*2.-1.+more)*m2.x;float de=d1.x*d2.y-d1.y*d2.x;if(abs(de)>1e-12){vec3 tu=(e1*d2.y-e2*d1.y)/de,tv=(e2*d1.x-e1*d2.x)/de;float il=1./sqrt(max(max(dot(tu,tu),dot(tv,tv)),1e-12));if(!front)z=-z;N=normalize(N*sqrt(max(.05,1.-dot(z,z)))+(tu*z.x+tv*z.y)*il);}}
     vec3 V=-d;float nv=dot(N,V);if(nv<.02){N=normalize(N+V*(.02-nv));nv=max(.01,dot(N,V));}
     if((fg&16)!=0)sp*=1.-.75*smoothstep(.6,.8,ro);if((fg&32)!=0)col*=1.+.3*pow(1.-nv,3.);if((fg&256)!=0&&front)col*=mix(vec3(1.03,1.,.985),vec3(.74,.84,.90),smoothstep(.15,.95,1.-nv));   // cloth has no skin that shines; pearl paint turns bluer at a flat angle
     float ar=max(ro*ro,.0012),a2=ar*ar;vec3 F0=mix(vec3(.04*sp),col,met),D=col*(1.-met);
     if(eye){G=uvec4(0u,pk(N),floatBitsToUint((fg&512)!=0?t:-t),G.w);vec3 g=clamp(D+mix(F0,vec3(.5),.02),0.,1.);uvec4 z=uvec4(vec4(sqrt(g),ro)*255.+.5);G.x=z.r|(z.g<<8)|(z.b<<16)|(z.a<<24);}
     if(met>.9&&ro<.045&&nb<4u){d=reflect(d,N);T*=sch(F0,nv);P+=Ng*2e-5;pd=-1.;if(dot(d,Ng)<=0.)dead=true;fl|=256u;}   // a mirror: the picture goes on in it
     else if(part>.5&&eye)dead=true;
     else{
      // coat, gloss and body colour
      float cc=coat,ca=max(m7.y*m7.y,.0012),fc=cc*(.04+.96*pow(1.-nv,5.));vec3 F=sch(F0,nv);D*=1.-lum(F);
      float ws=lum(F),wd=lum(D)+m7.z*.3,ps=clamp(ws/(ws+wd+1e-6),.12,1.);if(wd<=1e-5)ps=1.;float pc=fc>0.?clamp(fc/(fc+(1.-fc)*(ws+wd)),.1,.8):0.;
n_=N;v_=V;g_=Ns;d_=D;f_=F0;a_=vec4(nv,a2,ca*ca,fc);p_=vec3(ps,pc,cc);s_=vec4(m8.rgb,m7.z>0.?m7.w:0.);
      vec3 O=Po+Ng*2e-5;vec3 f;float q;
      // toward a light
      {bool k2=dot(Ns,sunD.xyz)>0.&&sunD.w<1.,s=k2&&u.y<.5;fl=k2?fl|512u:fl&~512u;float k=k2?2.:1.,pr;vec2 z=r2(dm+1u);vec3 l,e;
       if(s){vec3 x,y;basis(sunD.xyz,x,y);float cs=1.-z.x*(1.-sunD.w),sn=sqrt(max(0.,1.-cs*cs));l=normalize(x*(cos(6.2831853*z.y)*sn)+y*(sin(6.2831853*z.y)*sn)+sunD.xyz*cs);pr=1./(6.2831853*(1.-sunD.w));e=sunE;}
       else{l=pick(z,pr);e=skyAt(l,blur(pr))/max(pr,1e-6);}
       lobes(l,f,q);vec3 g=T*f*e*k*mis(pr/k,q);float y=lum(g),mx=nb==0u?24.:clampI;if(y>mx)g*=mx/y;if(y>1e-6&&last<.5)C=uvec4(pk(l),packHalf2x16(g.rg),packHalf2x16(vec2(g.b,0.)),0u);}
      // onward
      vec2 z=r2(dm+2u),y=r2(dm+3u);vec3 X,Y,l;basis(N,X,Y);
      bool co=y.x<pc;if(pc>0.)y.x=co?0.:(y.x-pc)/(1.-pc);
      if(co||y.x<ps){float al_=co?ca:ar;vec3 vl=vec3(dot(V,X),dot(V,Y),nv),vs=normalize(vec3(vl.xy*al_,vl.z));float ph=6.2831853*z.x,zz=(1.-z.y)*(1.+vs.z)-vs.z,sn=sqrt(clamp(1.-zz*zz,0.,1.));vec3 hh=vec3(sn*cos(ph),sn*sin(ph),zz)+vs;hh=normalize(vec3(hh.xy*al_,max(1e-6,hh.z)));vec3 ll=reflect(-vl,hh);l=normalize(X*ll.x+Y*ll.y+N*ll.z);}
      else{float r=sqrt(z.x),ph=6.2831853*z.y;l=normalize(X*(r*cos(ph))+Y*(r*sin(ph))+N*sqrt(max(0.,1.-z.x)));}
      lobes(l,f,q);
      if(q<=1e-6||lum(f)<=0.||last>.5||float(nb)>=maxB)dead=true;else{T*=f/q;pd=min(q,6e4);d=l;nb++;eye=false;float s=max(T.r,max(T.g,T.b));if(nb>1u){float g=clamp(s*6.,.05,1.);if(y.y>g)dead=true;else T/=g;}}
      P=O;
     }}}
  }
  a.xyz=floatBitsToUint(P);a.w=pk(d);
 }
 if(dead)a.w=NONE;fl=(fl&~47u)|64u|nb|(eye?32u:0u);
}
L=min(L,vec3(6e4));A=a;B=uvec4(packHalf2x16(T.rg),packHalf2x16(vec2(T.b,pd)),packHalf2x16(L.rg),packHalf2x16(vec2(L.b,0.))|(fl<<16));}`;

// ---------- a finished sample goes into the running mean
export const KEEP = HEAD + `
uniform usampler2D tB,tG;uniform vec2 off;
layout(location=0)out vec4 a;layout(location=1)out vec4 b;layout(location=2)out vec4 c;layout(location=3)out vec4 d;
void main(){ivec2 p=ivec2(gl_FragCoord.xy-off);uvec4 s=texelFetch(tB,p,0),g=texelFetch(tG,p,0);uint fl=s.w>>16;vec3 L=vec3(unpackHalf2x16(s.z),unpackHalf2x16(s.w).x);
float A=(fl&16u)!=0u?unpackHalf2x16(s.y).y:0.,on=g.z!=0u?1.:0.;vec3 al=vec3(float(g.x&255u),float((g.x>>8)&255u),float((g.x>>16)&255u))/255.;al*=al;
float ex=float(g.w>>27)-15.;vec3 E=g.w==0u?vec3(0.):vec3(float(g.w&511u),float((g.w>>9)&511u),float((g.w>>18)&511u))/511.*exp2(ex);
if(any(isnan(L))||any(isinf(L)))L=vec3(0.);float l=lum(L/(al+.012));
a=vec4(L,min(l*l,3e4));b=vec4(E,A);float t=uintBitsToFloat(g.z);c=vec4(al,on>0.?abs(t):0.);d=vec4(on>0.?up(g.y)*(t<0.?4.:1.):vec3(0.),on);}   // a direction four times as long marks what the live view does not lift`;
export const KEEP2 = HEAD + `uniform usampler2D tB;uniform vec2 off;out vec4 a;void main(){uvec4 s=texelFetch(tB,ivec2(gl_FragCoord.xy-off),0);uint fl=s.w>>16;vec3 L=vec3(unpackHalf2x16(s.z),unpackHalf2x16(s.w).x);if(any(isnan(L))||any(isinf(L)))L=vec3(0.);a=(fl&1024u)!=0u?vec4(L,1.):vec4(0.);}`;
// ---------- the noise filter: light without the colour of the surface, smoothed only along the surface and only as far as it is still uncertain
export const PREP = HEAD + `
uniform sampler2D t0,t1,t2,t3;uniform float n,ground;layout(location=0)out vec4 a;layout(location=1)out vec4 b;
vec3 at(ivec2 p,out float on){on=texelFetch(t3,p,0).w;return texelFetch(t0,p,0).rgb/(texelFetch(t2,p,0).rgb+.012*on+1e-5);}
void main(){ivec2 p=ivec2(gl_FragCoord.xy),m=textureSize(t0,0)-1;float o,q;
if(ground>.5){bool w_=ground>1.5;vec4 c0=texelFetch(t1,p,0);float s=0.,s2=0.,w=0.;a=vec4(w_?c0.rgb:c0.aaa,-1.);b=vec4(0.,1.,0.,1.);if(w_?c0.a<=0.:texelFetch(t3,p,0).w>.004)return;   // 1 the shadow on the floor, 2 what the windows reflect
 for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){ivec2 r=clamp(p+ivec2(i,j),ivec2(0),m);vec4 e=texelFetch(t1,r,0);if(w_?e.a<=0.:texelFetch(t3,r,0).w>.004)continue;float y=w_?lum(e.rgb):e.a;s+=y;s2+=y*y;w+=1.;}s/=w;a.a=max(1e-9,s2/w-s*s);return;}
vec3 c=at(p,o);float l=lum(c),s=0.,s2=0.,w=0.,mx=0.,z=texelFetch(t2,p,0).a/max(o,1e-4);vec4 g=texelFetch(t3,p,0);vec2 dz=vec2(1e3);
for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){if(i==0&&j==0)continue;ivec2 r=clamp(p+ivec2(i,j),ivec2(0),m);vec3 e=at(r,q);if(q<=0.)continue;float y=lum(e),k=max(0.,dot(normalize(g.xyz+1e-5),normalize(texelFetch(t3,r,0).xyz+1e-5)));k*=k;s+=y*k;s2+=y*y*k;w+=k;mx=max(mx,y);
 if(i*j==0){float d=abs(texelFetch(t2,r,0).a/q-z);if(j==0)dz.x=min(dz.x,d);else dz.y=min(dz.y,d);}}
float cap=mx*(1.+2./sqrt(n))+1e-3;if(w>.5&&l>cap){c*=cap/l;l=cap;}
float v=max(0.,texelFetch(t0,p,0).a/max(o,1e-3)-l*l)/n;if(w>0.){float e=s/w;v=max(v,max(0.,s2/w-e*e)*(n<6.?1.:.25/n));}
vec3 k=normalize(g.xyz+vec3(0.,0.,1e-6));a=vec4(min(c,vec3(2e3)),o>0.?min(v,2e3):-1.);b=vec4(k,o>0.?min(z,2e3):-1.);
if(o>0.)b.xyz*=1.+min(max(dz.x,dz.y),.5);}`;
export const FILTER = HEAD + `
uniform sampler2D t0,t1;uniform float step_,sig;out vec4 o;
void main(){ivec2 p=ivec2(gl_FragCoord.xy),m=textureSize(t0,0)-1;vec4 c=texelFetch(t0,p,0);o=c;if(c.a<0.)return;vec4 g=texelFetch(t1,p,0);float gl=length(g.xyz),dz=max(0.,gl-1.001);vec3 N=g.xyz/gl;float l=lum(c.rgb),v=0.,vw=0.;int S=int(step_);
for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){float q=texelFetch(t0,clamp(p+ivec2(i,j),ivec2(0),m),0).a;if(q>=0.){float k=(i==0?2.:1.)*(j==0?2.:1.);v+=q*k;vw+=k;}}
float sl=1./(sig*sqrt(v/vw)+1e-4+.01*l),sz=1./(dz*step_*1.6+.0025*g.w+1e-4);vec4 s=vec4(c.rgb,c.a);float w=1.;
for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){if(i==0&&j==0)continue;ivec2 r=p+ivec2(i,j)*S;if(r.x<0||r.y<0||r.x>m.x||r.y>m.y)continue;vec4 e=texelFetch(t0,r,0);if(e.a<0.)continue;vec4 h=texelFetch(t1,r,0);
 float k=(abs(i)==2?.0625:abs(i)==1?.25:.375)*(abs(j)==2?.0625:abs(j)==1?.25:.375)/.140625,nn=max(0.,dot(N,normalize(h.xyz)));nn*=nn;nn*=nn;nn*=nn;nn*=nn;nn*=nn;
 k*=nn*exp(-abs(lum(e.rgb)-l)*sl-abs(h.w-g.w)*sz/float(max(1,max(abs(i),abs(j)))));s+=vec4(e.rgb*k,e.a*k*k);w+=k;}
o=vec4(s.rgb/w,s.a/(w*w));}`;
// ---------- together again: light times colour, the lift the live view gives the cabin, screens and lamps, and how much of the outside shows
export const MERGE = HEAD + `
uniform sampler2D t0,t1,t2,t3,tF,tS;uniform vec2 lift;uniform sampler2D tW,tO;uniform float raw,gain,ground,panes,behind;out vec4 o;
vec3 up_(vec3 L,float k){return lift.x>0.?L*lift.x*pow(max(lum(L)*k,1e-4)/.03,lift.y):L;}
void main(){ivec2 p=ivec2(gl_FragCoord.xy);vec4 a=texelFetch(t0,p,0),b=texelFetch(t1,p,0),g=texelFetch(t3,p,0),f=texelFetch(tF,p,0);vec3 L=a.rgb;
if(raw<1.&&f.a>=0.)L=mix(f.rgb*(texelFetch(t2,p,0).rgb+.012*g.w+1e-5),L,raw);
if(g.w>0.)L=mix(up_(L,1./g.w),L,smoothstep(1.,2.,length(g.xyz)/g.w));if(panes>.5){vec4 r=texelFetch(tW,p,0);if(r.a>=0.)L+=up_(r.rgb,9.);}
vec4 s=texelFetch(tS,p,0);o=vec4(L*gain+b.rgb,ground>.5&&s.a>=0.?mix(s.r,b.a,raw):b.a);
if(behind>.5&&g.w>0.){float k=mix(1.,min(1.,textureLod(tO,gl_FragCoord.xy/vec2(textureSize(t0,0)),0.).a/g.w),g.w);o=vec4(o.rgb*k,1.-(1.-o.a)*k);}}`   // a kerb or grass in front of the car;
export const SHOW = HEAD + `
uniform sampler2D tM,tO;uniform vec4 box;uniform vec4 mode;out vec4 o;   // mode: 1 studio (page behind), lens shape, exposure
vec3 aces(vec3 c){c*=mode.z/.6;c=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*c;c=(c*(c+.0245786)-.000090537)/(c*(.983729*c+.4329510)+.238081);return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*c,0.,1.);}
void main(){vec2 v=(gl_FragCoord.xy-box.xy)/box.zw;vec4 m=textureLod(tM,v,0.);
if(mode.x>.5){float al=clamp(1.-m.a,0.,1.);vec3 c=al>1e-4?aces(m.rgb/al):vec3(0.);c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));o=vec4(c*al,al);return;}
vec3 c=m.rgb+m.a*textureLod(tO,v,0.).rgb;if(mode.y>0.){vec2 p=v*2.-1.,q=vec2(p.x*mode.y,p.y)/sqrt(mode.y*mode.y+1.);c*=mix(1.,.80,smoothstep(.55,1.05,length(q)));}o=vec4(c,1.);}`;
// ---------- small helpers
export const COPY = HEAD + `
uniform sampler2D t;uniform vec4 to;uniform float srgb;out vec4 o;   // one picture into the big sheet, two points past its own edge so that repeats join up
void main(){vec2 u=(gl_FragCoord.xy-to.xy)/to.zw;vec4 c=textureLod(t,u,0.);if(srgb>.5)c.rgb=mix(c.rgb*12.92,1.055*pow(max(c.rgb,vec3(1e-6)),vec3(1./2.4))-.055,step(.0031308,c.rgb));o=c;}`;
export const FACE = HEAD + `uniform sampler2D t;uniform vec4 k;out vec4 o;void main(){vec4 c=textureLod(t,gl_FragCoord.xy/k.xy,0.);o=vec4(min(c.rgb,vec3(k.z)),k.w<0.?1.-clamp(c.a,0.,1.):k.w);}`;
export const BEND = HEAD + `
uniform samplerCube t;uniform mat4 cam;uniform vec3 lens;uniform vec2 view;out vec4 o;   // the outside through the action camera's lens, 16 looks a point
void main(){vec3 s=vec3(0.);for(int i=0;i<16;i++){float k=float(i);vec2 p=(gl_FragCoord.xy-.5+fract(vec2(k*.7548777,k*.5698403)+.5))/view*2.-1.,q=vec2(p.x*lens.z,p.y)/sqrt(lens.z*lens.z+1.);float r=length(q),a=lens.y>.5?atan(r*tan(lens.x)):r*lens.x;s+=textureLod(t,mat3(cam)*vec3(r>1e-5?q/r*sin(a):vec2(0.),-cos(a)),0.).rgb;}o=vec4(s/16.,1.);}`;
// how much each direction of the surroundings matters to what the camera sees
export const LOOK = HEAD + RND + `
uniform usampler2D tA,tH;uniform usampler2DArray tTri;uniform vec2 size,from;uniform float no;
layout(location=0)out uvec4 A;layout(location=1)out uvec4 B;layout(location=2)out uvec4 C;layout(location=3)out uvec4 G;
void main(){vec2 px=floor(gl_FragCoord.xy);seed_=hs(uint(px.x)+hs(uint(px.y)));no_=uint(no);vec2 r=r2(0u),j=r2(1u);A=uvec4(0u,0u,0u,NONE);B=uvec4(0u);C=uvec4(NONE,0u,0u,0u);G=uvec4(0u);
ivec2 q=ivec2(r*from);uvec4 h=texelFetch(tH,q,0),a=texelFetch(tA,q,0);if(h.x==NONE)return;int k=int(h.x);ivec2 z=ivec2(k&2047,k>>11);uvec4 r0=texelFetch(tTri,ivec3(z,0),0);if((r0.w>>31)!=0u)return;
vec3 d=up(a.w),n=normalize(cross(uintBitsToFloat(texelFetch(tTri,ivec3(z,1),0).xyz),uintBitsToFloat(texelFetch(tTri,ivec3(z,2),0).xyz))),P=uintBitsToFloat(a.xyz)+d*uintBitsToFloat(h.z);if(dot(n,d)>0.)n=-n;
vec2 u=(px+j)/size;float f=(u.x-.5)*6.2831853,e=(u.y-.5)*PI;vec3 l=vec3(sin(f)*cos(e),sin(e),-cos(f)*cos(e));float c=dot(l,n);B.x=floatBitsToUint(max(0.,c));if(c>0.){A.xyz=floatBitsToUint(P+n*1e-4);C.x=pk(l);}}`;
export const SUM = HEAD + `uniform usampler2D tB,tH;out vec4 o;void main(){ivec2 p=ivec2(gl_FragCoord.xy);o=vec4(uintBitsToFloat(texelFetch(tB,p,0).x)*unpackHalf2x16(texelFetch(tH,p,0).w).x,0.,0.,1.);}`;
export const LUMA = HEAD + `
uniform samplerCube sky;uniform sampler2D t;uniform vec2 size;uniform vec3 white;out vec4 o;void main(){vec2 u=gl_FragCoord.xy/size;float a=(u.x-.5)*6.2831853,e=(u.y-.5)*PI;vec3 d=vec3(sin(a)*cos(e),sin(e),-cos(a)*cos(e)),c=textureLod(sky,d,white.y).rgb;o=vec4(lum(c),texelFetch(t,ivec2(gl_FragCoord.xy),0).r,d.y,cos(e));}`;
