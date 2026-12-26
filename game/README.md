# IONIQ 5 N at Knockhill: the game

A driving game in the browser: the Hyundai IONIQ 5 N, or any of 17 other track day cars, on the surveyed Knockhill circuit. Hot laps, a track day with traffic, and races. It is a plain static site: no build step, no server program, no account. Settings, lap times and ghosts stay in the player's own browser.

## Play it on your own machine

```bash
cd game
python3 -m http.server 8000
```

Then open http://localhost:8000. Opening `index.html` by double click does not work: browsers block the 3D files.

## Put it online

The folder to publish is `game/`. All paths are relative, so it also works under a subfolder such as `you.github.io/repo/`. `src/` and `test/` are only needed to build and check, not to play.

Before you make it public: it shows real brand names, sponsors and a number plate. Check that you are happy with that.

### GitHub Pages
GitHub Pages can publish only the whole repository or a folder called `docs`, so this one goes through an action.

The action is `.github/workflows/pages.yml`. It publishes only the files the game needs, each time `game/` changes on the branch `driving-game`.

1. A private repository needs a paid GitHub plan for this. The page itself is public either way.
2. In the repository: Settings, Pages, Source: **GitHub Actions**.
3. Settings, Environments, **github-pages**, Deployment branches: add `driving-game`. Without this GitHub only accepts the main branch.
4. Actions, the latest "Publish the game", **Re-run jobs**. The address appears under Settings, Pages.

### Vercel
1. Add New, Project, and choose the repository.
2. **Root Directory**: `game`. Framework preset: **Other**. Leave the build command empty and the output directory at `.`.
3. Deploy.

## Controls

| | Keyboard | Controller (Xbox names) |
|---|---|---|
| Steer, go, brake | arrows or WASD | left stick, right and left trigger |
| Handbrake | Space | A |
| NGB (10 s of extra power) | Shift or N | X |
| Paddles | Q down, E up | LB, RB |
| N e-Shift off, automatic, paddles | X | cross left |
| Other cars: change gear (Q, E), or automatic (X) | Q down, E up, X | LB, RB, cross left |
| Sound theme | Z | cross right |
| ESC off, sport, full | O | cross down |
| Camera, look back | C, B | Y, B |
| Head-up display, map, ghost, mute | H, M, G, U | cross up (display) |
| Back on the track | R | View |
| Pause | Esc or P | Start |

The mouse looks round, or steers if you choose that under Controls (left button goes, right button brakes). Steering wheels are set up by hand on the same page.

## What is in it

| Folder | What |
|---|---|
| `js/` | Game: `physics.js`, `ground.js`, `driver.js` and `world.js` run without a page; `stage.js` draws; `main.js` ties it together |
| `view/` | Drawing of the circuit, car, cabin and light |
| `assets/` | 3D files, pictures, fonts |
| `src/` | Scripts that build the assets |
| `test/` | Checks, below |

- **Karting** on Knockhill's own kart track: a race or a time trial. Outline from the laser survey; walls, kerbs, red paint, lamps, grid and finish line read off an aerial photograph. The kart is drawn after Knockhill's Sodi karts (`src/cars/kart.py`, its printed skin `src/cars/kart_print.py`).
- **Rally experience** (`js/rally.js`, `view/rally.js`): Knockhill's own stage on the hillside, both ways round, in the rally school's Fiesta. The whole day (five runs, four in reverse, one marked run on the notes, a ride beside the instructor), a single timed run, or the ride alone. The co-driver's notes are worked out from the road and can be read aloud by the browser; cones fall over. The school's cars also run the stage in practice, track days and free roam, and in free roam you can walk up to one and take it out.
- **Loose ground** (`SURFACE` in `js/ground.js`, tyres in `js/physics.js`): dusty tarmac, gravel, mud and standing water, each with its own grip, slip at which it holds best, drag and roughness. Mud stays in the tread and costs grip on the tarmac after it.
- **Weather** (`js/weather.js`, `view/weather.js`): sunny, overcast, rain, snow, or changing. It alters grip on every kind of ground for every car, puddles lift tyres at speed, and in changing weather the driven line dries first. Wet grip is set so that a lap takes about 11 to 12 % longer, as for BTCC cars at Knockhill (about 57 s against 51 s); grip on snow, paint, kerbs and grass is estimated.
- **Parked cars and vans** (`src/cars/parked.py`, `view/parked.js`): 27 kinds, each one mesh in four levels of detail (about 25 000, 7 000, 1 900 and 300 triangles) switched at 16, 48 and 130 m; only those in the picture are drawn. Their places come from `src/knockhill`, which also throws their shadows. Makers in `assets/standing.json`.
- **Paddock and buildings** (`src/cars/stands.py`): race lorries, awnings, trailers, shelters, booths, windows, doors and shutters, built from sizes; picnic table, generator, tool chest and chair from Poly Haven (CC0). Same levels of detail.
- **The buildings of the paddock** (`src/knockhill/buildings.py`, `bld_atlas.py`): cafe, bistro, circuit office, race control, media centre, scrutineering bay, garage row, karting and medical centres, toilets, timekeepers and commentary tower, each from its laser-surveyed outline and photographs that were looked at, not used. Backs that no picture shows are estimated; there are no rooms inside.
- **Damage** (`Car.harm` in `js/physics.js`): knocks above 4 m/s bend the nearest wheels (pull, less grip, more drag), hits on the nose cost power and add drag; rubbing does nothing. Same for every car but the karts. Standing by the pit garages repairs it, and outside races the pause menu does too. All amounts are estimates. Setting: off, looks only, looks and driving. Test: `node test/damage.mjs`.
- **People** (`src/people`, `view/people.js`, `js/crowd.js`): 16 avatars and 13 movements from the Microsoft Rocketbox library (MIT), three levels of detail, one draw call per level however many there are. They sit on the benches of the bank, stand behind the fences and by the cars at the back of the circuit, talk and walk about in the paddock, work in the garages; marshals in orange stand by their posts. About 600 on a race day, 300 on a track day, 200 in free roam, 100 in practice (half on low quality). They step out of the way of cars. Drivers of closed cars are the same figures with a helmet. Where people stand and how many come is estimated. Test: `node test/crowd.mjs`.
- **Paint in the paddock** (`view/marks.js`): aisles, yellow boxes, bays and the learners' road layout, places read off an aerial view laid over the survey (within about half a metre), widths and wear estimated. Kept as 280 lines that the shader of the ground looks up, not as a picture; lorries and parked cars stay clear of the aisles and boxes (`KEEP` in `src/knockhill/props.py`).
- **Light on the picture** (`view/light.js`, `view/still.js`): sharp sun shadows of buildings, posts and trees round the eye, contact shading (ground truth style, half size), sun shafts, reflections in wet ground found in the picture itself, eye adaptation, AgX with a mild grade.
- **Materials of buildings** (`src/looks/scans.py`, `classes.py`): every part of the atlas has a class (painted sheet, concrete, harling, wood, bare metal, rubber, roof); scans in true size, dirt, rust and moss are laid over it in the shader. Rooms behind the windows are worked out from the view ray (`view/parked.js`).
- **Skies** (`src/looks/sky.py`, `greysky.py`): photographed fair and overcast skies (Poly Haven, CC0), turned so that their light comes from our sun; the shadows of clouds pass over the land beyond 150 m.
- **What moves** (`view/life.js`): dust in the sunlight, leaves, rooks and gulls, all worked out on the graphics card. Grass bends in gusts and lies flat under a car (`view/grass.js`). Smoke, dust and spray are lit by sun and sky and drawn after the cars (`view/others.js`).
- **Rain on the ground** (`view/weather.js` buildSplash, `view/surface.js`): puddles spread in the paddock with rings and what stands behind them mirrored; drops burst where they land.
- **Marshals' shelters by the kart track** (`roam_props.py` hut): place, size and green are from pictures; frame, roof edge, window, door and shelf are an estimate.
- **Garden fence by the A823** (`roam_props.py`, east end): line and height (2.1 m) are from the laser survey; that it is boarded timber is an estimate.
- **House by the A823** (`props.py` house): footprint and ridge height are from the survey; rough-cast walls, slate roof, chimneys, windows and door are an estimate.
- **Detailed parked vehicles** (`parked_hi.glb`) are loaded in every mode except on Low.
- **Tyre walls**: every tyre of the modelled walls (`src/knockhill/data/heaps.json`, written by `roam_props.py`) has a scanned one over it within 15 m. `src/dress/place.mjs` also fills the pit garages.
- **Scanned objects** (`src/dress`, `view/dress.js`): `models.py` thins them to three levels, `pack.py` packs them, `place.mjs` sets them out (seeded; run it again after walls or buildings change).
- **Trees** (`src/cars/trees.py`, `view/trees.js`): pictures of scanned trees from eight sides far off; within about 27 m real branches with 2 600 to 7 000 sprays from the same scans (Poly Haven fir_tree_01, island_tree_02, tree_small_02, bark_brown_02, CC0), dithered from one to the other, at most 44 at a time.
- **Weeds and long grass** (`src/cars/weeds.py`, `view/weeds.js`): nettles, dandelions and docks from scans (Poly Haven nettle_plant, dandelion_01, weed_plant_02, CC0) and drawn tufts, sown along barriers, fences and in the verge; only those within 26 m are drawn (18 m on medium, none on low). Where each one stands is made up.
- **On foot** in free roam (`js/walk.js`): stand still and get out, walk or run about, get back in, or take one of the karts out of the kart pits for a race and come back to where you were. Buildings, fences and cars stop you; a passing car pushes you aside, nobody is hurt.
- **Reverse layout** for practice, track day and race, with its own line, sectors and records.

## Checks
- `node test/weather.mjs`: laps by different cars in every weather and an hour of changing weather.
- `node test/walk.mjs`: gets out at every starting place, walks about for four minutes at each, finds the karts.
- `node test/kart.mjs`: kart laps, pull and braking. `LAP=kart` or `LAP=reverse` before `node test/contacts.mjs` races that layout.
- `node test/rally.mjs`: the rally stage both ways, a whole run with notes and marks, and the school's cars running for four minutes. `node test/keys.mjs .85 .18 1 rally` (or `rallyback`) drives it on a keyboard.

```bash
node test/tests.mjs                       # speeds, braking and grip against published figures
node test/robot.mjs                       # laps driven by a robot
node test/roam.mjs                            # free roam: drives between the start places and onto the track
node test/pass.mjs                            # a car goes past: loudness in each ear, pitch
node test/contacts.mjs race 5 11 130 1    # a race of robots: contacts, trips off the road
node test/keys.mjs                        # laps with keys that are only on or off, reacting late: can a person drive it?
node test/roster.mjs                      # the other cars against published figures
node test/pit.mjs                         # out of the garage and on to the track
node test/pack.mjs                        # pack the .glb and .bin files again; run after changing any of them (add "check" to only compare)
node test/sound.mjs                       # levels and tones
node test/play.cjs pad                    # the page with a made-up controller (also: mouse, race); needs Playwright
```

These run in Chromium without a graphics card. The frame rate on a real one, and Safari, have to be tried by hand.

## Known and estimated

- Kart: shape drawn by eye from pictures, grip and gearing set so that laps agree with what Knockhill publishes (34 to 36 s average) and with its timing sheets (best of a July Pro session 34.4 s). The published record is 31.85 s. The place of the grid for the reverse layout is an estimate.
- Rally stage: the loop we could trace is 1,050 m; Knockhill advertises a mile, so its runs probably take in link roads we leave out. Line, width and heights are measured; where gravel and mud lie, how many bales and cones there are and where they stand are estimates. Rally Fiesta: power, front-wheel drive, five gears and hydraulic handbrake are published; weight, torque curve, final drive, tyres and suspension are estimated. It takes about 8.4 s to 60 mph here against the 7.5 s advertised. Marks out of 100 are our own scheme.
Published and used as given: size, weight, power, torque, top speed. Estimates: tyre curves (tuned until acceleration, braking and cornering match published tests), gear speeds of N e-Shift, paint shades, the sounds.

Sources and licences of the data are on the game's credits page, `credits.html`. It has to stay with the game: the map and survey licences ask for it.

## Other cars

Under Car in the menu. Weight, power, gears, tyres and driving aids follow published figures where there are any; `js/roster.js` and `assets/cars/cars.json` say which are estimated. The cabins are built by `view/cockpit.js` from the layouts in `view/cabins.js`, which were read off photographs and drive videos of the real cars: dials, vents, console, steering wheel, trim. The pictures were only looked at. Sizes are estimates, and small switches are simplified. Every car keeps its own lap times and ghost.

`node test/anycar.mjs` checks every car on the keyboard, `node test/guest.cjs` goes through the menu, a race and free roam in one of them.
