// node shots.js OUTDIR '{"name":{view},...}'   renders views of test.html; serves web/ on port $PORT or 8133
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../..'),types={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.bin':'application/octet-stream'};
const srv=http.createServer((q,r)=>{const f=path.join(root,path.normalize(q.url.split('?')[0]));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':types[path.extname(f)]||'application/octet-stream','content-length':b.length});r.end(b)})});
srv.listen(+process.env.PORT||8133,async()=>{const [,,out,js,ev]=process.argv;const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:1280,height:720}});p.on('console',m=>{if(!/GPU stall|Automatic fallback/.test(m.text()))console.log(m.type(),m.text().slice(0,1500))});p.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,800)));
 await p.goto('http://localhost:'+(process.env.PORT||8133)+'/src/knockhill/test.html');await p.waitForFunction(()=>document.documentElement.dataset.ready,null,{timeout:50000}).catch(()=>console.log('not ready'));
 const V=JSON.parse(js);for(const k in V){const v=V[k];const t=Date.now();const i=await p.evaluate(v=>view(v),v);const d=await p.evaluate(()=>document.getElementById('c').toDataURL('image/jpeg',.92));fs.writeFileSync(path.join(out,k+'.jpg'),Buffer.from(d.split(',')[1],'base64'));console.log(k,JSON.stringify(i),Date.now()-t,'ms')}
 if(ev)console.log(JSON.stringify(await p.evaluate(ev)));await b.close();process.exit(0)});
