// first test: does a traced picture appear? args: hash w h samples out "script to run first"
const H=require('./h.js'),fs=require('fs');(async()=>{const [hash='#car',w=320,h=200,n=4,out='t1',pre='']=process.argv.slice(2);
const s=await H.open({w:+w+(+w>900?400:0),h:+h,hash});await s.ready();const p=s.p;
await p.addStyleTag({content:'main{display:block!important}#stage{position:fixed!important;width:'+w+'px;height:'+h+'px}#panel{display:none!important}'});await p.waitForTimeout(500);
if(pre)await p.evaluate(pre);await p.waitForTimeout(400);
const live=await p.evaluate(()=>{viewer.render();return viewer.renderer.domElement.toDataURL('image/png')});fs.writeFileSync(__dirname+'/../out/'+out+'_live.png',Buffer.from(live.split(',')[1],'base64'));
await p.evaluate(async([n,o])=>{await viewer.trace();Object.assign(viewer.shot.shot.O,{force:true,samples:n,seconds:9999,ms:400,first:200},eval('('+o+')'),window.__o||{});await viewer.trace()},[+n,process.env.OPT||'{}']);
const t0=Date.now();for(;;){await p.waitForTimeout(1500);const i=await p.evaluate(()=>viewer.shot?.shot.info);if(!i){console.log('not running',await p.evaluate(()=>document.querySelector('#plate')?.innerText));break}if(i.state==="Done")console.log(i.n,i.seconds.toFixed(1),JSON.stringify(i.rate),JSON.stringify(i.times));if(i.state==='Done'||Date.now()-t0>(+process.env.MAX||100)*1000)break}
const u=await p.evaluate(()=>{viewer.render();return viewer.renderer.domElement.toDataURL('image/png')});fs.writeFileSync(__dirname+'/../out/'+out+'.png',Buffer.from(u.split(',')[1],'base64'));await p.screenshot({path:__dirname+'/../out/'+out+'_page.png'});await s.close()})().catch(e=>{console.log(e.message);process.exit(1)});
