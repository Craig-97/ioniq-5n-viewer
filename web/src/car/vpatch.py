"""private viewer copy with the outside of the car: takes the present files of web/site, then makes the changes listed in REPORT.md"""
import re,shutil,os,hashlib,sys
R='/home/user/ioniq5n-seat/web/site/'; V='v/site/'
for d,_,fs in os.walk(V):                      # what the viewer no longer has
    for f in fs:
        p=os.path.join(d,f); q=R+os.path.relpath(p,V)
        if not os.path.exists(q) and f!='car.glb': os.remove(p)
for d,_,fs in os.walk(R):
    for f in fs:
        p=os.path.join(d,f); q=V+os.path.relpath(p,R); os.makedirs(os.path.dirname(q),exist_ok=True)
        if f in('cabin.glb','car.glb'): continue
        if not os.path.exists(q) or os.path.getmtime(q)<os.path.getmtime(p) or os.path.getsize(p)!=os.path.getsize(q): shutil.copy(p,q)
h=hashlib.md5(open(R+'assets/cabin.glb','rb').read()).hexdigest(); print('cabin',h[:8],open('v/cabin.md5').read()[:8] if os.path.exists('v/cabin.md5') else 'fit_cabin needed'); shutil.copy('v/cabin_fit.glb',V+'assets/cabin.glb'); shutil.copy('car.glb',V+'assets/car.glb')
for f in ('app.js','cabin.js','outside.js'): shutil.copy(R+f,V+f)
def edit(f,E):
    s=open(V+f).read()
    for a,b in E: assert s.count(a)==1,(f,s.count(a),a); s=s.replace(a,b)
    open(V+f,'w').write(s)
edit('cabin.js',[("import floor from './parts/floor.js';","import floor from './parts/floor.js';\nimport exterior from './parts/exterior.js';"),("wheel, body, floor].map","wheel, body, floor, exterior].map")])
edit('outside.js',[('GROUND = -.291','GROUND = -.265')])
edit('app.js',[("cabin: 'assets/cabin.glb',","cabin: 'assets/cabin.glb', car: 'assets/car.glb',"),
 ("light_, picture = buildPicture(renderer)","light_, ext, picture = buildPicture(renderer)"),
 ("cabin.add(body, part.wheel, spinner);","""cabin.add(body, part.wheel, spinner);
    { const e = await load('car'); dress(e, cabinMat); e.scene.traverse(n => { if (n.isMesh) { n.receiveShadow = true; if (n.material.userData.noShadow) n.castShadow = false; } }); ext = new T.Group(); for (const n of [...e.scene.children]) { ext.add(n); part['x_' + n.name] = n; } cabin.add(ext); part.rear?.traverse(n => { if (n.isMesh && n.material === cabinMat.glass) n.visible = false; }); }"""),
 ("body.scale.x = h; cabinMat.hand(h < 0);","body.scale.x = h; if (part.x_wipers) part.x_wipers.scale.x = Math.abs(part.x_wipers.scale.x) * h, part.x_wipers.position.x = h * (part.x_wipers.userData.px ??= part.x_wipers.position.x); cabinMat.hand(h < 0);"),
 ("['roof', 'mirror', 'outer']) part[k].visible = car;","['roof', 'mirror', 'outer']) part[k].visible = car; ext.visible = car; part.outer.visible = !!window.OLD;"),
 ("mirrors.push(n); } });","mirrors.push(n); } }); ext.traverse(n => { if (n.isMesh && n.material === cabinMat.x_mirror) { n.material = n.userData.live = outside.door; n.castShadow = false; n.layers.enable(GLASS); mirrors.push(n); } });"),
 ("[part.outer, part.driver, blob,","[part.outer, ext, part.driver, blob,"),
 ("left: -box, right: box, top: box, bottom: -box, near: 3, far: 9}","left: -box, right: box, top: box, bottom: -box, near: box > 2 ? 1 : 3, far: box > 2 ? 12 : 9}"),
 ("[3.4, 2.9, 2.0], 1.8)","[3.4, 2.9, 2.0], 4.2)"),
 ("sun.target.position.set(0, .5, .4);","sun.target.position.set(0, .5, .4); sun.shadow.normalBias = .014; sun.shadow.bias = -.0012;"),
 ("window.viewer = {","window.viewer = {get ext() { return ext; }, sun, ")])
