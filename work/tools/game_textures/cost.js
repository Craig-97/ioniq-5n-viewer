// time to draw one driving picture, waiting for the picture to be finished. SITE=folder node cost.js mode
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),root=process.env.SITE,ty={'.html':'text/html','.js':'text/javascript','.css':'text/css'};
const srv=http.createServer((q,r)=>{const f=path.join(root,q.url.split('?')[0].replace(/\/$/,'/index.html'));fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':ty[path.extname(f)]||'application/octet-stream'});r.end(b)})}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:960,height:600},reducedMotion:'reduce'});p.on('console',m=>m.type()==='error'&&console.log(m.text().slice(0,900)));p.on('requestfailed',r=>console.log('failed',r.url()));p.on('pageerror',e=>console.log('PAGEERR',e.message.slice(0,300)));
 await p.goto('http://localhost:'+srv.address().port+'/#'+process.argv[2]);await p.waitForFunction(()=>document.documentElement.dataset.ready,null,{timeout:60000});await p.waitForTimeout(1500);
 console.log(process.env.SITE.includes('w_gfx')?'new':'old',process.argv[2],JSON.stringify(await p.evaluate(J=>{eval(J);const v=viewer,R=v.renderer,g=R.getContext(),px=new Uint8Array(4),done=()=>g.readPixels(0,0,1,1,6408,5121,px),o={};v.set({lap:170});v.render();done();
  const time=(n,f)=>{f();done();let best=1e9;for(let i=0;i<3;i++){const t=performance.now();f();done();best=Math.min(best,performance.now()-t)}o[n]=Math.round(best)};
  v.drive.on=true;v.drive.v=30;time('whole frame',()=>{v.roll(.016);v.render()});v.drive.on=false;const c=v.outside.circuit;
  const T={far:new (v.camera.constructor)(60,1.6,.3,6000)};T.far.position.copy(v.camera.position);T.far.quaternion.copy(v.camera.quaternion);T.far.updateMatrixWorld();
  time('outside',()=>R.render(v.outside.scene,T.far));T.far.layers.enable(4);if(c.grass)time('outside+grass',()=>R.render(v.outside.scene,T.far));
  for(const k of c.group.children){k.userData.v=k.visible}const names=[...new Set(c.group.children.map(k=>k.name.split(/[ _\d]/)[0]))];o.names=names.join();
  T.far.layers.set(0);for(const n of names){for(const k of c.group.children)k.visible=k.name.startsWith(n)&&k.userData.v;time('only '+n,()=>R.render(v.outside.scene,T.far))}
  return o},process.env.JS||'0')));await b.close();process.exit(0)});
