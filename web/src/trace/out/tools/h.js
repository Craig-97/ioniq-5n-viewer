// helper: serves a site folder and opens it in the software renderer
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const ty={'.html':'text/html','.js':'text/javascript','.css':'text/css','.jpg':'image/jpeg','.glb':'model/gltf-binary','.json':'application/json'};
exports.open=async({root=path.resolve(__dirname,process.env.SITE||'../site'),w=640,h=400,dpr=1,hash='#car',headers={},extra={}}={})=>{
 const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0];if(extra[u]){r.writeHead(200,{'content-type':ty[path.extname(u)]||'text/html',...headers});return r.end(extra[u])}const f=u.startsWith('/npm/')?path.resolve(__dirname,'../npm',u.slice(5)):path.join(root,u.replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':ty[path.extname(f)]||'application/octet-stream','cache-control':'no-store',...headers});r.end(b)})});
 await new Promise(o=>srv.listen(0,o));const port=srv.address().port;
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:dpr,reducedMotion:'reduce'});
 p.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,600),(e.stack||'').slice(0,400)));p.on('console',m=>{if(!/GPU stall|Automatic fallback|fonts\.g|ERR_FAILED|net::/.test(m.text()))console.log('['+m.type()+']',m.text().slice(0,3000))});
 return {b,p,port,url:'http://localhost:'+port+'/'+hash,async ready(){await p.goto('http://localhost:'+port+'/'+hash);await p.waitForFunction(()=>document.documentElement.dataset.ready,null,{timeout:90000});await p.waitForFunction(()=>document.documentElement.dataset.car,null,{timeout:60000}).catch(()=>console.log('(no car body)'));await p.waitForTimeout(600)},async close(){await b.close();srv.close()}};
};
