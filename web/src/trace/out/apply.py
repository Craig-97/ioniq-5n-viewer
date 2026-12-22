# apply.py SITE : puts the path-traced picture into a copy of the viewer, whatever state it is in. Each edit is a pattern that must fit exactly once; if one does not, nothing is written and it says which.
# In the replacement, \g<0> stands for the text that was found. Running it on a page that already has the picture is refused.
import sys, os, re, shutil
site = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); EDITS = {
'app.js': [
# 1  while the picture stands in the lens view, the live lens cubes need not be drawn
(r"if \(viaLens\) (?=\{ if \(lensDirty\) shootCabin\(\);)", "if (viaLens && !(shot?.shown && state.mode === 'lens')) "),
# 2  the picture instead of the live view; the small lens picture in the mount view is drawn over it as before
(r"(?m)^  if \(state\.mode === 'lens'\) \{ if \(viaLens\) drawLens\(", "  if (shot?.on && shot.draw()) renderer.setViewport(0, 0, W0, H0);\n  else if (state.mode === 'lens') { if (viaLens) drawLens("),
# 3  the button's work
(r"(?m)^function setDrive\(", """// ---------- the path-traced picture: its code is fetched the first time somebody asks for it
let shot = null;
const sign = () => JSON.stringify([W0, H0, renderer.getPixelRatio(), camera.fov, [...camera.position, ...camera.quaternion].map(v => +v.toFixed(5)), {...state, look: ['mcar', 'driver'].includes(state.look) && state.look, dims: 0}, drive.on]);     // any change here ends the picture
function rest() { setDrive(false); state.spin = false; light(''); if (tween) { const e = tween; tween = null; e.go(1); e.end?.(); } controls.enableDamping = false; controls.update(); controls.enableDamping = true; if (ratio !== sharp) { renderer.setPixelRatio(sharp); needRatio = true; } readouts(); render(); }     // everything stands still, at full sharpness
async function trace() { const b = $('trace'); b.disabled = true; try { shot ||= (await import('./trace.js')).attach({renderer, scene, camera, outCam, outOf, controls, state, stage, picture, drive, key, lenses: LENSES, U: lightState, sign, rest, render, ask, frame: () => ({w: W0, h: H0 - bar(), bar: bar(), aspect: aspect()}), pressed: v => b.setAttribute('aria-pressed', v), get lens() { return lens; }, get outside() { return outside; }, get mat() { return cabinMat; }, get light() { return light_; }}); } catch (e) { console.error(e); hint('The path-traced picture could not load. Reload the page to try again.'); } b.disabled = false; shot?.toggle(); }
function setDrive("""),
# 4  the button
(r"if \(b\.id === 'play'\) setDrive\(!drive\.on\);", "\\g<0> if (b.id === 'trace') trace();"),
# 5  a page opened at #lens has its unused camera inside its own target, so update() reported movement for ever and the page never came to rest
(r"if \(controls\.update\(\)\) more = true;", "if (controls.enabled && controls.update()) more = true;"),
# 6  for tests
(r"\bU: lightState\};", "U: lightState, trace, get shot() { return shot; }};"),
],
'index.html': [(r'[ \t]*<p id="hint"', '    <button id="trace" aria-pressed="false">Path-traced picture</button>\n\\g<0>')],
'style.css': [(r"\Z", """
/* the button of the path-traced picture; the frame counter makes room for it */
#trace{position:absolute;z-index:2;right:20px;top:14px;border-color:transparent;border-radius:22px;padding:8px 18px;box-shadow:0 1px 2px rgb(0 20 40/.16)}#trace[aria-pressed=true]{visibility:hidden}#map:not([hidden])[data-side=right]~#trace{right:auto;left:20px}
#fps{right:22px;top:64px}
@media(max-width:900px){#trace,#map:not([hidden])[data-side=right]~#trace{top:auto;left:auto;bottom:70px;right:12px}[data-mode=car] #trace{bottom:122px!important}}
""")],
}
done = {}
for f, L in EDITS.items():
    s = open(os.path.join(site, f), encoding='utf8').read()
    if 'id="trace"' in s or '#trace{' in s or 'function trace()' in s: sys.exit(f'{f}: already has the picture; start from a fresh copy')
    for a, b in L:
        n = len(re.findall(a, s))
        if n != 1: sys.exit(f'{f}: found {n} times, not once: {a}')
        s = re.sub(a, b, s, count=1)
    done[f] = s
for f, s in done.items(): open(os.path.join(site, f), 'w', encoding='utf8').write(s)
for f in ('trace.js', 'trace-bvh.js', 'glsl.js'):
    if os.path.exists(os.path.join(here, f)): shutil.copy(os.path.join(here, f), site)
print('applied')
