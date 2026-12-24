# Cars for the game
One script per car writes `../../assets/cars/<id>.glb`; `python -m lib.manifest` collects `data/*.json` into `../../assets/cars/cars.json`. `ready/` holds a separate set, converted from finished models, with its own scripts; it shares `lib/`.

## Files
- `ioniq5n.py` reads the player's car (`assets/car.glb`; run it again after changing that) and writes it in this format. `fiestast8.py`, `golfgti75.py`, `gryaris.py`, `gt3.py`, `cliors182.py` build theirs from nothing.
- `data/<id>.json` sizes, masses, engine, gears, colours, sources; `notes` says which numbers are estimated.
- `measured/<id>/` what was measured in photographs: `marks.txt` (points, pixels), `cams.json` (solved cameras and the points in metres), `sil.txt` (outlines), `form.json` (fitted body curves), `lines.txt` (seams, lamps, windows as traced).
- `lib/form.py` body from smooth design curves, `lib/photo.py` cameras, `lib/cut.py` and `lib/build.py` cutting, sinking, glazing, thinning, `lib/wheels.py`, `lib/cabin.py`, `lib/rt.py` test renderer, `lib/view.py` sheets of a finished file, `lib/kit.py` what the measured cars share.

## Rebuilding
From this folder, with the repository's `.venv` (numpy, scipy, trimesh, opencv, meshoptimizer, embreex):

    python cliors182.py            # writes the glb, about two minutes
    python cliors182.py quick      # picture beside the photographs (needs them, see below)
    python -m lib.manifest         # cars.json
    PAINT=.8,.8,.8 LOD=1 python -m lib.view out.png ../../assets/cars/cliors182.glb side rear follow

`quick` and `zoom` look for photographs in `$CARS_WORK/ref/<id>/` (or the folder a script names), under the names in `marks.txt`. They are not in the repository; the file names on Wikimedia Commons are in `sources` of each `data/<id>.json`. Photographs were only looked at and measured; nothing of them is in the models. `ioniq5n.py` needs the viewer's `car.glb`.

## Format
Metres, x left, y up, z forward, origin on the ground midway between the axles. Nodes `body0`, `glass0`, `wheel0_l` (near) and `body1`, `glass1`, `wheel1_l` (far); each one mesh, one primitive, with a uniform scale on the node. `gt3` also has `wheelr0_l`, `wheelr1_l`; everywhere else the rear wheels are the same. Wheels: left side, origin at the hub, axle along x, brake disc included; the calipers are in the body.
- `COLOR_0`: rgb = square root of linear base colour, a = ambient occlusion. In the glass nodes a = opacity.
- `_MAT`: x paint mask, y metalness, z roughness, w lamp code (0 none, 0.2 headlamp, 0.4 tail, 0.6 brake, 0.8 indicator, 1.0 reversing).

## What is estimated
Shapes come from photographs scaled by the published wheelbase, usually to within one or two centimetres; parts no photograph shows (floor, inner wheel wells, cabin, driver) are simple and invented. Number plates are made up. Colours are matched by eye.
- `fiestast8` track widths, weight split, redline, drag area.
- `golfgti75` gear ratios and final drive from memory; weight split and redline estimated.
- `gryaris` power, torque, 0 to 60 mph, redline and weight split from memory; frontal area estimated.
- `gt3` weight, weight split, 0 to 60 mph, idle from memory or estimated; frontal area estimated.
- `cliors182` gear ratios, final drive, top speed, redline, idle, weight split and drag area from memory or estimated.
