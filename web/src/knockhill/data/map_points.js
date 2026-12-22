// node map_points.js MAP.svg OUT.json   samples every long path of the circuit map SVG
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
const r=await p.evaluate(()=>[...document.querySelectorAll('path')].map(e=>{const L=e.getTotalLength(),m=e.getCTM(),o=[];if(!m||L<50)return null;const n=Math.min(1500,Math.ceil(L));for(let i=0;i<=n;i++){const q=e.getPointAtLength(L*i/n);o.push([m.a*q.x+m.c*q.y+m.e,m.b*q.x+m.d*q.y+m.f])}return {st:(e.getAttribute('style')||'').slice(-900),L,o}}));
fs.writeFileSync(process.argv[3],JSON.stringify(r.filter(x=>x)));await b.close()})()
