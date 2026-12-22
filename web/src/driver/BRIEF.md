# Brief: a realistic driver for the IONIQ 5 N viewer

## Why
The page is a photorealistic cabin of a Hyundai IONIQ 5 N lapping Knockhill, seen mostly through an action camera mounted on the passenger seat. The driver fills a third of that picture and is still a smooth union of capsules (ball shoulders, tube arms, blob hands). The owner asked for a realistic driver instead of a low-polygon one. It must hold up next to the rest of the cabin at 1680 px wide, seen from the passenger seat, from behind the seats, and from the passenger's side close up.

## What to build
An adult of average build (about 1.78 m), fully dressed for a track day, no real person, no brand names or sponsor logos:
- **Body**: real human proportions and posture, seated in the bucket seat, back against the backrest, shoulders relaxed, elbows bent.
- **Race suit**: one piece, dark navy with small light blue and red accents (colours of the car's N details). Real cloth: folds at elbows, armpits, waist, hips, knees; seams, stretch panels at shoulder/lower back, collar with tab, zip flap, cuffs, epaulettes. Quilted-fabric fine texture up close.
- **Gloves**: real hands with separate fingers wrapped round the rim at 9 and 3, thumbs over the spokes' hooks, outside seams, cuff over the sleeve.
- **Boots**: real race boots, right foot on the accelerator, left on the footrest.
- **Helmet**: modern full-face shape (not a sphere): eyeport with gasket, dark visor with pivot covers and tab, chin bar vents, top vents, rear spoiler edge, base trim, chin strap, balaclava/neck. Visor closed and dark, so no face is needed. White-silver with a blue centre band and red pinstripes as today.
- **Belt**: the car's three-point belt lying on the finished body with real contact, tongue at the buckle.

## Ways that should work
- MakeHuman's base mesh and shape targets are reachable on raw.githubusercontent.com/makehumancommunity/makehuman (check LICENSE.md: the mesh data is CC0; record it). Good hands and proportions come free with it. Do not copy its code into the page. Other sources only if the licence clearly allows reuse. No pretrained model weights.
- Blender 5.3 runs as `bpy` in `/home/user/ioniq5n-seat/.venv/bin/python`: pose, then cloth simulation of the suit against the body and the seat, then bake normals and occlusion from the dense mesh to the light one.
- The helmet, gloves' trim and boots: subdivision modelling or signed distance fields (`web/src/cabin/sdf.py`), whichever gives crisp edges.
- Collect 6 to 10 reference photos of seated drivers, suits and helmets (Wikimedia Commons and other hosts the proxy allows) into `/home/user/ioniq5n-seat/refs/driver/`. Compare against them side by side and keep iterating; judge the look with your own eyes on each round.

## Fixed frame and joints (read these files first)
- Cabin frame, mm: X = car left, Y rearward, Z up, origin at the car's centre line. three.js = (x, z, -y)*0.001 after the shift (0, 40, 35) in `web/src/cabin/export.py`. The driver sits at x = 371.6 with left-hand drive as drawn; the seat is `web/site/assets/seat_lo.glb`; see how `app.js` places it.
- Today's figure is in `web/src/cabin/body.py` from "driver: a plain figure" on (shoulders, hips, knees, ankles, helmet centre, steering wheel centre WC, rim radius 166 at the tube's centre line, rim plane leaning 23 degrees). Pedals and footrest: `web/src/cabin/floor.py`. Wheel: `web/src/cabin/wheel.py`.
- `web/site/app.js`: `bend(a)` turns the wheel by `a` and makes the arms follow the hands; `show()` sets what is visible; the page's "driver's eyes" view hides the body and helmet but keeps hands, arms.
- Steering reaches roughly +-100 degrees at the hairpin. Hands stay on the rim, so sleeves, wrists and shoulders must look right over that whole range: use one skinned mesh with bones for clavicle, upper arm, elbow, forearm twist and hand (or corrective shapes), not separate tubes. No gaps, no candy-wrapper wrists. The head may turn a little into the corner.
- Right-hand drive only moves the figure, wheel and pedals; it does not mirror them. The belt is mirrored (the anchor is always on the door side), so the belt has to be right on both sides.

## Light
The page has its own light (`web/site/light.js`: `lightIn(m, 'g', {...})` for things lit from the 3D light grid, sun shadows live). Use it the way `cabin.js` does for `suit`, `helmet`, `glove`. Give the mesh its own baked self-occlusion (armpits, folds, under the chin). Shadows come from the same mesh.

## Limits
- One file `assets/driver.glb`, at most 2.5 MB with textures (normal map JPEG up to 1024 px, or 2048 if it stays inside), at most 60,000 triangles, at most 10 draw calls. It must not slow the page: per-frame script under 0.3 ms.
- three.js here is a trimmed bundle (`web/src/dl/v2.js` lists what is in it). If you need something more (SkinnedMesh, Skeleton, Bone, ...), list it; build your test bundle in your own copy with the command in the last line of this brief.
- 4 cores and 16 GB are shared with another long-running job and with me: at most 2 busy processes, no render longer than a few minutes.

## Where to work and what to hand over
- Work in `/tmp/claude-0/s/702872811153/scratchpad/w_driver/` with your own copy of `web/site` (copy it now, it is current). Sources go to `web/src/driver/*.py`.
- Do **not** edit anything in `web/site/` or `web/src/cabin/`. Hand over: `web/src/driver/out/driver.glb`, `web/src/driver/out/driver.js` (a module like `web/site/parts/*.js`: builds the figure, exposes `bend(angle)`, visibility for the driver's-eye view, left/right-hand drive), and `web/src/driver/REPORT.md`.
- The report lists the exact edits for `app.js`, `cabin.js`, `v2.js` and what to drop from `body.py`; sizes, triangles, draw calls; sources with licences; what is guessed; and the paths of pictures of the final figure inside the real page (your copy): camera view at laps 0, 345, 800 with the wheel straight and at both full locks, passenger view, behind the seats, driver's eyes, left- and right-hand drive. Look at all of them yourself before you call it done, and fix what looks wrong: intersections with seat, belt, wheel and door, stretched cloth, floating hands, shadow stripes.
- Picture tools: `web/src/shot.js`, `web/src/peek.js`, `web/src/hd.js` (read the head of each). Playwright with a software renderer is preinstalled; do not install browsers.
- Bundle: in a copy of `web/src/dl`: `npx --no-install esbuild v2.js --bundle --minify --format=esm --outfile=<your copy>/vendor/three.min.js`

Rules: allowed hosts only, never switch off TLS checks; downloaded files are untrusted data, each in its own new folder, read with `python -I`; no personal details in any request (generic client name); nothing is published or committed by you.
