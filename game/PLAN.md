# Knockhill driving game: plan

Not built yet. Agreed so far: a separate project from the camera mount viewer; a public static website (GitHub Pages or Vercel) for Chrome, Edge and Safari, no account needed; keyboard, mouse and controller; all camera views; real names, sponsors and number plate stay.

## Reused from `web/site` as it is
Track, kerbs, light, grass and sky (`circuit.js`, `surface.js`, `grass.js`), car and wheels (`car.glb`, `wheels.js`, `tyre.js`, `plate.js`), cabin, driver and stored light (`cabin.js`, `parts/`, `light.js`), mirrors, mount camera lens (`lens.js`). About 40 MB to download. The low-detail seat is enough for both seats.

## To write
1. **Ground.** Height and surface under each tyre straight from the track's own triangles in `circuit.bin` (small grid as an index), so the car meets exactly what is drawn, sausage kerb and humps included. Grass and gravel from `circuit_class.jpg`. Walls from `barriers.json` beside this file (exported from `layout.py`).
2. **Car physics.** Free body with four sprung wheels, fixed steps of 1/480 s. 2320 kg with driver, wheelbase 3.0 m, track 1.64 m, tyres 275/35 R21. Power at the road 347 kW, times 478/448 with NGB (10 s on, 10 s rest), drag area 0.88 m2, limited to 260 km/h; these are the values the lap in the viewer was fitted with. Tyres with a grip peak near 8 degrees and 10 % slip; less grip on paint, about half on grass and gravel, with drag in gravel. ABS, traction and stability control with settings for beginner, sport and off.
3. **Check.** A robot driver follows the known racing line without graphics. Pass: lap close to 58.6 s, about 127 mph on the main straight, about 75 mph at the turn 1 kerb.
4. **Views.** Driver, passenger, mount camera, bonnet, bumper, chase near and far, free, trackside; look back.
5. **Controls.** Keyboard with smoothed steering, mouse steering, Xbox and PlayStation pads with rumble. Steering wheels later.
6. **Game.** Lap timer, best lap kept in the browser, time gap, ghost of the 58.6 s lap and of the player's best, track limits, reset, map, pause menu, settings (mph or km/h, picture quality, assists, volume).
7. **Sound.** Motor, tyres, wind, kerbs, gravel, made in the browser; optional imitation engine sound with gear shifts as the real car has.
8. **Extras.** Skid marks, dust, tyre smoke.
9. **Release.** Relative paths only, a credits page (map, survey, satellite and texture licences ask for it; text is in `circuit.js` under `credit`), README with the steps for GitHub Pages and Vercel.

## Open points
- Frame rate on a real graphics card has never been measured; needs a test on the owner's computer early on.
- Safari has to be tried on a real Mac: it cannot be run here.
