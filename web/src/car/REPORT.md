# Outside of the car: what was made, how well it fits

Hyundai IONIQ 5 N in Ecotronic Gray Pearl (gloss), measured on press photographs. Files:
- `../../site/assets/car.glb` 8.12 MB, 475,541 triangles, 56 draw calls. Body with lamps, glass, wipers and road shade 299,985; wheels 43,902 (left) and 43,876 (right), front and rear share one mesh per side.
- `../../site/parts/exterior.js` all materials (`x_...`).
- `build.sh` rebuilds car.glb from the data in this folder (about 3 minutes). Checked: the result is byte for byte the delivered file.

Nodes: `shell`, `lamps`, `glass_out`, `wipers`, `shade`, `wheel_fl wheel_fr wheel_rl wheel_rr` (origin at the hub; brakes stay in `shell`). There are no `wheel_l` / `wheel_r` nodes any more.

## What the viewer needs
`vpatch.py` holds every edit as exact text (it makes a private copy and stops if a line is not found once). In words:
1. cabin.js: import `./parts/exterior.js` and add it to the list of parts.
2. outside.js: `GROUND = -.265` (road, measured; it was -.291).
3. app.js: load car.glb, dress it with the cabin's materials, add it to the cabin group (not to `body`, which is mirrored). `receiveShadow` on; `castShadow` off where `material.userData.noShadow`.
4. app.js `setCar`: mirror **only node `wipers`** for right-hand drive. **New: this node now also holds both mirror housings** (see "Mirrors"). Nothing changes for code that already mirrors `wipers`.
5. app.js: every mesh with `x_mirror` gets the live door-mirror material, no cast shadow, layer GLASS, and goes on the `mirrors` list. These meshes are now in `wipers`, no longer in `shell`: look for the material, not the node.
6. app.js: sun shadow box 1.8 -> 4.2, near 1, far 12, normalBias .014, bias -.0012; car group on the off-list of `light_.inside(...)`.
7. Orbit distance: `maxDistance: 5` is too close for the whole car from outside; about 9 is enough.
No other three.js classes are needed.

### Pieces of cabin.glb to hide or change
- **Hide node `outer` completely**: body.py `frit`, `glass` (windscreen), `hood`, `hard`, `rubber`; doors.py `glass` (door windows), `mirror`, `mirror_shell`, `mirror_cap`. car.glb has all of these.
- **Hide material `glass` in node `rear`** (rear window, body.py line 506). It lies about 100 mm inside the car's own rear window, so the view back goes through two panes. Its `rubber` can stay.
- **Pull the rest inside the skin**: `python fit_cabin.py car.glb cabin.glb a.glb`, then once more with `a.glb` as input. Moves up to 43 mm (`rear/trim_low`, `cabin/d_dark`), also `door_frame`, `door_seal`; drops 252 faces of floor sides in the wheel arch. Second pass 3 mm, none dropped. Without it, trims poke through roof edge, windscreen base and boot sill. **Run it again after each new export of cabin.glb.** Made for cabin.glb md5 3ac99e2f.

### Number plates
`x_plate_f`, `x_plate_r`: blank faces of 520.0 x 111.0 mm (measured in the exported file), uv 0..1, u from the left as read, v from the bottom, plain white material, black holder round them.

## How well it fits
Photos 1500 px wide; 1 px is 4 to 5 mm on the car. Error = distance between traced and modelled line.

Fitted photos: S34, S55b (side), S02 (front), S01, S40 (front quarter), S43 (rear quarter), G5 (rear), K67 (front, high).

| | median | 90 % | worst |
|---|---|---|---|
| shut lines, creases, lamp and window edges, body | .50 px | .93 px | 2.3 (front apron, S02), 1.7 (bonnet front, S01), 1.5 (rear arch, S43) |
| the same, roof | .38 | .57 | |
| outline G5 left / right, upper | .42 / .70 | 2.4 / 2.5 | about 3 at the roof |
| outline G5, lower | .46 / .38 | .63 / .69 | |
| outline S02 pillars | .52 / .47 | 1.6 / 1.0 | |
| outline S02 wings left / right | .38 / 1.29 | 1.2 / 2.1 | 3 |
| outline S34 bonnet / S01 bonnet | .26 / .86 | .76 / 1.1 | |
| outline S01 quarter | .21 | 2.5 | 4 at the end of the spoiler fin |
| outline S43 cant rail | .33 | .63 | |
| outline roof S34, S55b, S02, S01 | .06 to .97 | 1.3 | |

So the aim of 5 mm is met for most lines, not for all: the worst places are 7 to 15 mm off.

### Photos kept out of the fit
Only their cameras were solved; the shape was not touched.

| | marks | median | 90 % | worst |
|---|---|---|---|---|
| U11 (UK car, rear quarter) | 19 | .70 px (3.4 mm) | 1.6 | 2.5 aerial tip |
| O10 (UK car, front quarter) | 23 | .77 px (3.1 mm) | 1.8 | 4.7 front hub |
| B315 (front quarter, high) | 23 | .65 px (3.1 mm) | 2.1 | 3.2 rear hub |

Two things to know about this check:
- The table is the second solution. In the first, nearly all marks lay on one flank, one lamp mark of O10 sat on the wrong edge, and the hub marks used a sideways position 29 mm further in than the wheel cap. Medians were .70 / 1.07 / .47 px, yet the nose of O10 was 5 to 9 px off and the front of U11 4 to 5 px. I corrected those marks and, in O10 and B315, added marks across the nose. Emblem, plate, lamps and far outline, looked at afterwards, then fell into place. So a low mark error alone proves less than it seems.
- They showed that the mirrors were wrong. That was then corrected from fitted photos (next heading), but for the mirrors these three no longer count as fully independent.

### Mirrors
The two housings of the real car do not stand alike: the one on the **passenger's** side is swung further back. Seen in S02, K67, S01 and G5 (left-hand drive) and, the other way round, on the UK cars. A swing of 6.9 degrees with 14 mm inwards and 14 mm rearwards, fitted on those four, brings its outline from 4-7 px to .5-2 px (worst 4, in G5); its outer end in U11, O10 and B315 is now within about 1-2 px (was 8, 6 and 3). The driver's side fits S43, S34 and S02 to 1-2 px. Seen from the driver's seat its glass appears about 2 degrees further out than in the interior photos.

### Size against the data sheet
| | model | sheet |
|---|---|---|
| height (without aerial) | 1587 mm | 1585 |
| length without / with front plate | 4680 / 4709 | 4715 |
| width at the wheel arches | 1951 | 1940 |
| width over mirrors | 2130 | 2152 |
| wheelbase | 3000 (used as the scale) | 3000 |

The length is 35 mm short without the plate; I do not know what the sheet includes. Widths were scaled by .988 to agree with the sheet; the photos alone gave more.

## Guessed or weak
- **Colour**: one colour photo of Ecotronic Gray (X12, indoor show light) and three small web pictures, matched by eye. No measured paint values. Commons lists 20 photos of exactly this colour, but refused automated download.
- **G5** does not agree with itself: marks, roof line and mirrors ask for camera distances from 12.4 to 15.5 m; 13.5 m was used. The flank's sideways position is therefore uncertain by about 10 mm.
- **Wheels**: spokes and rim are 2 to 5 mm off in places, so the aim of 2 mm is only partly met; sideways position of the front wheel uncertain by about 15 mm; hubs are the weakest marks in the kept-out photos.
- Not seen in any photo: underbody, inside of the wheel arches, back of the wheels. Plain dark shapes.
- Depth of the parts behind the lamp glass and grille; the tyres are now made in `../tyre` (Continental SportContact 7, 275/35 R21), no longer in `car.glb`.

## Still different from the real car
- Passenger's mirror: housing about 1-3 px different in shape, glass opening not checked.
- Driver's-side mirror about 1.5 px low in S43; S43 also seems to show a clear pane ahead of the mirror where the model has a black panel (not verified).
- Small light gap between fin strip and glass at its lower end; faint streaks on the floor of the spoiler slot; a tiny spike at the top of the outlet behind the rear door; corners visible where the tyre is flattened on the road.

## Rebuilding and checking
`fit.py`, `curves.py`, `ba.py` (cameras and 3D lines) -> `patches.py` (skin) -> `side front rear glass mirror sill under wheel wipers` -> `export_car.py`. Data: `fit.json` (cameras, points), `marks.json`, `traces.json`, `sil.json`; the small .pkl/.npy files are measured outlines of single parts. `p_apron.pkl` is stored; `dashedge.py` and `apron.py` make it again if the dashboard changes.
Checks: `linchk.py` lines, `silchk.py` outlines, `hold2.py` kept-out photos, `holdov.py` finished car drawn over a photo, `final_chk.py car.glb` size, plates and triangles, `mirpose2.py` mirror swing. `../../../refs/ext/SOURCES.txt` lists what was downloaded.

## Later changes (rear corner, after the user's picture)
- Side fins under the spoiler: a dark lining 7 mm behind the skin (`rear.py glass()`), and in the viewer all one-sided `x_` materials are drawn from behind as a dark panel (`exterior.js`, `solid`), so nothing on the body is see-through from inside.
- Printed border of the rear window: traced in G5 instead of an even band (`rear.py ring()`); the glass runs 9 mm on under the fin, which closes the light gap.
- Rear door windows are their own material `x_glass_r` (dark privacy glass like the rear window: U11, U20); front ones stay `x_glass_s`. Heating wires of the rear window are drawn in the material.
