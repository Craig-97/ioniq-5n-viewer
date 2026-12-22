// Size sheet (A3) and a full-size paper check of the opening (A4), from the finished model.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),D=path.resolve(__dirname,'../out/sheets');
const O=JSON.parse(fs.readFileSync(D+'/opening.json')),img=n=>'data:image/png;base64,'+fs.readFileSync(`${D}/${n}.png`).toString('base64');
const INK='#0b1520',DIM='#0f5fb4',f=v=>+v.toFixed(3),css=`@page{margin:0}*{margin:0}body{background:#fff;font-family:Saira,"DejaVu Sans",sans-serif}svg{display:block}text{font-family:Saira,"DejaVu Sans",sans-serif;fill:${INK}}.d{fill:${DIM};font-weight:600}.s{fill:#44525f}`;
const arrow=(x1,y1,x2,y2,t,o={})=>{const a=Math.atan2(y2-y1,x2-x1),h=(x,y,s)=>`<path d="M${f(x)} ${f(y)}l${f(Math.cos(a+s)*2.2)} ${f(Math.sin(a+s)*2.2)}M${f(x)} ${f(y)}l${f(Math.cos(a-s)*2.2)} ${f(Math.sin(a-s)*2.2)}"/>`,mx=(x1+x2)/2+(o.dx||0),my=(y1+y2)/2+(o.dy||0),v=Math.abs(y2-y1)>Math.abs(x2-x1)&&!o.flat;
  return `<g stroke="${DIM}" stroke-width=".28" fill="none"><path d="M${f(x1)} ${f(y1)}L${f(x2)} ${f(y2)}"/>${h(x1,y1,.32)}${h(x2,y2,Math.PI-.32)}</g><text class="d" font-size="${o.fs||4.2}" text-anchor="${o.anchor||'middle'}" transform="translate(${f(mx+(v?-1.4:0))} ${f(my+(v?0:-1.4))})${v?' rotate(-90)':''}">${t}</text>`};
const ext=(x1,y1,x2,y2)=>`<path d="M${f(x1)} ${f(y1)}L${f(x2)} ${f(y2)}" stroke="${DIM}" stroke-width=".16"/>`;
const poly=(P,cx,cy,k,m=1)=>'M'+P.map(p=>`${f(cx+m*p[0]*k)} ${f(cy-p[1]*k)}`).join('L')+'Z';
function sheet(){
  const K=1/6,w=800*K,h=1160*K,y0=22,zy=z=>y0+(1130-z)*K,X=[92,226,352],view=(n,cx)=>`<image href="${img(n)}" x="${f(cx-w/2)}" y="${y0}" width="${f(w)}" height="${f(h)}"/>`;
  const F=x=>X[0]-x*K*1,sd=y=>X[1]+(y+120)*K; let s=view('front',X[0])+view('side',X[1])+view('back',X[2]);
  // front
  s+=ext(F(259),zy(745),F(259),zy(1096))+ext(F(-259),zy(745),F(-259),zy(1096))+arrow(F(259),zy(1092),F(-259),zy(1092),'519 across the shoulders',{dy:0});
  s+=ext(F(282),zy(300),F(282),zy(-42))+ext(F(-282),zy(300),F(-282),zy(-42))+arrow(F(282),zy(-38),F(-282),zy(-38),'564 cushion');
  s+=ext(F(124),zy(1072),30,zy(1072))+ext(F(230),zy(-4),30,zy(-4))+arrow(33,zy(-4),33,zy(1072),'1,076 overall');
  s+=ext(F(-190),zy(782),X[0]+58,zy(782))+ext(F(-282),zy(-4),X[0]+58,zy(-4))+arrow(X[0]+56,zy(-4),X[0]+56,zy(782),'786 to the opening');
  // side
  s+=ext(sd(-489),zy(120),sd(-489),zy(-42))+ext(sd(249.5),zy(850),sd(249.5),zy(-42))+arrow(sd(-489),zy(-38),sd(249.5),zy(-38),'738 front to back');
  s+=ext(sd(-489),zy(337),sd(-489)-9,zy(337))+ext(sd(-440),zy(-4),sd(-489)-9,zy(-4))+arrow(sd(-489)-7,zy(-4),sd(-489)-7,zy(337),'341');
  s+=arrow(sd(133),zy(1000),sd(217),zy(1000),'84 thick',{dx:-15,dy:1.6,fs:3.8,flat:1});
  // back
  s+=ext(X[2]-192*K/2,zy(1000),X[2]-192*K/2,zy(1096))+ext(X[2]+192*K/2,zy(1000),X[2]+192*K/2,zy(1096))+arrow(X[2]-192*K/2,zy(1092),X[2]+192*K/2,zy(1092),'192, 72 below the top',{});
  s+=ext(X[2]-231*K,zy(0),X[2]-231*K,zy(-42))+ext(X[2]+231*K,zy(0),X[2]+231*K,zy(-42))+arrow(X[2]-231*K,zy(-38),X[2]+231*K,zy(-38),'462 over the rails');
  for(const [i,n] of ['Front','Side','Back'].entries()) s+=`<text x="${X[i]}" y="${f(zy(-38)+7)}" font-size="4.6" text-anchor="middle" font-weight="600">${n}</text>`;
  // openings, 1:2
  const op=(cx,cy,line,name)=>{const k=.5,at=(o,x)=>{const h=o.holes.find(q=>q[0][0]>0),y=[];h.forEach((p,i)=>{const q=h[(i+1)%h.length];if((p[0]-x)*(q[0]-x)<=0&&p[0]!==q[0])y.push(p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0]))});return[Math.min(...y),Math.max(...y)]},HB=(o,x)=>cy-at(o,x)[0]*k,HT=(o,x)=>cy-at(o,x)[1]*k,HH=(o,x)=>Math.round(at(o,x)[1]-at(o,x)[0]),xs=line.map(p=>p[0]),ys=line.map(p=>p[1]),W=Math.max(...xs),T=Math.max(...ys),B=Math.min(...ys);let q=`<path d="${poly(line,cx,cy,k)}" fill="#e3e8ed" stroke="${INK}" stroke-width=".45"/>`;for(const o of O.holes) q+=`<path d="${poly(o,cx,cy,k)}" fill="#fff" stroke="${INK}" stroke-width=".35"/>`;
    q+=ext(cx-W*k,cy,cx-W*k,cy-T*k-7)+ext(cx+W*k,cy,cx+W*k,cy-T*k-7)+arrow(cx-W*k,cy-T*k-5.6,cx+W*k,cy-T*k-5.6,`${Math.round(2*W)} trim ring`);
    q+=ext(cx,cy-T*k,cx+W*k+9,cy-T*k)+ext(cx,cy-B*k,cx+W*k+9,cy-B*k)+arrow(cx+W*k+7.5,cy-B*k,cx+W*k+7.5,cy-T*k,`${Math.round(T-B)}`);
    q+=arrow(cx-164.6*k,cy+1,cx-63.1*k,cy+1,'101.5',{dy:-.2})+arrow(cx+63.2*k,cy+1,cx+164.6*k,cy+1,'101.5',{dy:-.2})+arrow(cx-63.1*k,cy-1,cx+63.2*k,cy-1,'126',{})+arrow(cx+88*k,HB(O,88),cx+88*k,HT(O,88),'',{}).replace(/<text.*?<\/text>/,`<text class="d" font-size="4.2" x="${f(cx+91*k)}" y="${f(cy-8)}">${HH(O,88)}</text>`);
    return q+`<text x="${cx}" y="${f(cy-B*k+7)}" font-size="4.6" text-anchor="middle" font-weight="600">${name}</text>`};
  s+=op(108,260,O.front,'Opening from the front, half size')+op(312,260,O.rear,'Opening from the back, half size');
  s+=`<text x="16" y="15" font-size="8" font-weight="700">IONIQ 5 N front seat, sizes of the model</text><text class="s" x="404" y="15" font-size="4.4" text-anchor="end">Millimetres. Views at 1:6 on A3. Read from photographs: overall sizes within about 2%.</text>`;
  s+=`<text class="s" x="16" y="289" font-size="4.2">The light you can see through each side of the opening is 101.5 wide and 41 high, looking square on to the backrest.</text>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">${s}</svg>`;
}
function template(){
  const half=(line,cx,cy,m,name,note)=>{const P=(()=>{const q=[];line.forEach((p,i)=>{const n=line[(i+1)%line.length];if(p[0]>=0)q.push(p);if((p[0]<0)!==(n[0]<0)){const t=-p[0]/(n[0]-p[0]);q.push([0,p[1]+t*(n[1]-p[1]),1])}});const c=q.map((p,i)=>p[2]?i:-1).filter(i=>i>=0);const s=c.find((i,j)=>!q[(i+1)%q.length][2])??0;return[...q.slice(s),...q.slice(0,s)]})(),H=O.holes.find(o=>o[0][0]>0); let q=`<path d="${'M'+P.map(p=>`${f(cx+m*p[0])} ${f(cy-p[1])}`).join('L')}" fill="none" stroke="${INK}" stroke-width=".3"/><path d="${poly(H,cx,cy,1,m)}" fill="#e3e8ed" stroke="${INK}" stroke-width=".3"/><path d="M${cx} ${cy-47}V${cy+28}" stroke="${DIM}" stroke-width=".25" stroke-dasharray="4 1.5 .8 1.5"/>`;
    return q+`<text x="${cx+m*200}" y="${cy-2}" font-size="5.2" font-weight="600" text-anchor="${m>0?'start':'end'}">${name}</text>`+note.map((t,i)=>`<text class="s" x="${cx+m*200}" y="${cy+5+i*5.2}" font-size="3.9" text-anchor="${m>0?'start':'end'}">${t}</text>`).join('')};
  let s=`<text x="14" y="17" font-size="7.4" font-weight="700">Check the opening before you print the mount</text><text class="s" x="14" y="25" font-size="4.3">Print at 100% (actual size) on A4. The bar below must measure exactly 100 mm, or the outline is the wrong size.</text>`;
  s+=`<g stroke="${INK}" stroke-width=".3"><path d="M14 33h100M14 30v6M114 30v6${Array.from({length:9},(_,i)=>`M${24+i*10} 31.5v3`).join('')}" fill="none"/></g><text x="118" y="34.6" font-size="4.3">100 mm</text>`;
  s+=half(O.front,20,89,1,'Front',['Outer line: visible edge','of the shiny ring.','Grey: where you can','see straight through.'])+half(O.rear,20,163,1,'Back',['Outer line: edge of','the black surround.','Turn the sheet over','for the other side.']);
  s+=['Cut round the outer line and the grey area. Put the dashed line on the middle of the N badge and hold the paper flat against the opening,','square to the backrest. Up to 1 mm off at the front and 1.5 mm at the back is expected.'].map((t,i)=>`<text class="s" x="14" y="${199.5+i*5.4}" font-size="4.1">${t}</text>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">${s}</svg>`;
}
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1588,height:1123},deviceScaleFactor:2});
 for(const [n,h,w,H] of [['seat_sizes_A3',sheet(),420,297],['opening_check_full_size_A4',template(),297,210]]){await p.setViewportSize({width:Math.round(w*3.7795),height:Math.round(H*3.7795)});await p.setContent(`<!doctype html><link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Saira:wght@400;600;700&display=block"><style>${css}</style>${h}`,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`${D}/${n}.png`});await p.pdf({path:`${D}/${n}.pdf`,width:w+'mm',height:H+'mm',printBackground:true,pageRanges:'1'});}
 await b.close()})();
