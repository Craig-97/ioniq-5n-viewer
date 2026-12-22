# Rebuilding the IONIQ 5 N cabin to the photographs

Goal: the cabin in the web viewer should look like the real car, as close to 1:1 as the photographs allow: right shapes, right sizes (mm), right details, right materials. The seat was already done to this standard. The present cabin is roughly in the right place but its shapes are crude. **Rebuild your area; do not nudge the old code.** Keep an old piece only if it holds up beside the photos.

It is viewed close up in a browser (WebGL, three.js), from the driver's and passenger's eyes, from a camera mounted low between the front seats, and with free orbit. So no holes, no inside-out faces, no floating parts, no parts poking through one another, from any of those places.

## Frame
mm. X = car left (driver's side, +), Y = rearward (+), Z = up. x = 0 is the centre of the console. Left-hand drive as built; the viewer mirrors the whole body for right-hand drive (steering wheel and stalks are only moved, not mirrored). Front seats sit at x = ±371; hips about y = -100, eyes about (±371, -250, 900). Photos of right-hand-drive cars are already mirrored so that everything fits this one frame (writing reads backwards in them).

## Files
- `dash.py console.py doors.py wheel.py floor.py body.py`: one `parts()` each, returning tuples `(node, material, V, F, N, uv, deg)`; mm; N may be None (then edges sharper than `deg` stay sharp); uv = None, 'box' (mm mapping for fabrics), 'stitch' (V is the path of a seam, deg its up direction: real blue thread stitches are made), or an array 0..1. Nodes: cabin, roof (hidden when the roof is lifted off), rear, outer, mirror, wheel (column and stalks, fixed), rim (turns with the wheel), driver, hands, arm_u, arm_l. wheel/rim parts are drawn about x = 0 and moved to x = 377.5.
- `sdf.py`: signed-distance solids -> clean meshes, lofts, sweeps, rounded polylines. Extend it only by adding NEW functions in your own file; others are using it at the same time.
- `../../site/cabin.js`: all present materials, screens and printed symbols, at true size. Do NOT edit it. Put new or replacement materials in `../../site/parts/<area>.js` (see the comment there; `kit` has every helper of cabin.js; a material with the same name replaces the old one, but only replace names that your area alone uses, otherwise pick a new name). Printed symbols go in `hand(uk)`: for uk = true the body is mirrored, so writing must be drawn mirrored (see `onCar` in cabin.js).
- `run.py`, `export.py`, `photos/*`: tools, do not edit. Edit ONLY your own area's .py and parts/.js.

## Tools (python = /home/user/ioniq5n-seat/.venv/bin/python)
Work folder: W=/tmp/claude-0/s/702872811153/scratchpad/w_<area> (already holds everyone's current parts). Always set CAB, OUT, JOBS as here so that you do not touch the others' files:
```
cd /home/user/ioniq5n-seat/web/src/cabin
CAB=$W JOBS=2 python run.py <your modules, comma separated> ''            # build your parts, seconds
CAB=$W OUT=$W/c.glb FAST=1 JOBS=2 python export.py | tail -2              # whole cabin with quick shading, ~12 s
cd .. && ONLY=<area> HIDE=seats GLB=$W/c.glb node photo.js $W/r 1 S13,O56 # render as the solved photo cameras, ~3 s per view + 5
cd cabin/photos && python cmp.py $W/c.jpg $W/r S13 O56:600,200,1100,540   # photo | model | photo with model edges in cyan (crop optional)
```
`HIDE=seats,rim` leaves the steering wheel out too. `photos/grid.py OUT.jpg PHOTO [x0,y0,x1,y1] [width] [bright]` rules the photo's own 1500 px frame on a crop at full photo resolution: read positions off that. `photos/tri.py U33:812,455 O56:640,410` gives the mm position of a spot marked in two or more photos (or one photo plus a known plane, x= y= z=); `tri.py -p X,Y,Z` shows where a mm point falls in every photo. `photos/pts.json` = already measured points. `photos/cloud.npz` = 4,200 measured surface points (X, mm; views = how many photos). `photos/place.py NAME` solves the camera of a further photo from marks you add under its name in `photos/marks_<area>.json` (copy the format of marks.json; it reads marks.json, so ask for nothing: run `place.py` with env MARKS=marks_<area>.json).
Free views: `cd .. && STUB=1 ONLY=<area> GLB=$W/c.glb node peek.js $W/v 1100 750 1 "371,-150,900>300,-900,600>60"` = hand 1 (LHD; use -1 once at the end to check right-hand drive), then views as "eye>target>field of view", in SEAT millimetres = this frame + (371, 40, 35).

Measure first, model second: read outlines off the photos, triangulate the key corners, then build. After each round, compare and list what still differs; fix the biggest difference first. Aim for the model's edges within about 3 mm (2-4 px) of the photo at the key outlines. Zoom in on photos (crops at full resolution) to see how pieces are really made: seams, gaps, radii, textures, prints.

## Photos (names for all tools)
Kxx Korean car (LHD, moody blue light), Sxx studio (LHD, clear), Rxx Barcelona (LHD), Nxx UK screens (RHD mirrored), Uxx UK blue car (RHD mirrored, very sharp), Oxx UK orange car (RHD mirrored), Gx Goodwood/others. Camera solved (can be compared): R62 S13 G1 U33 O56 O55 K26 K27 K31 K34 K35 K36 K51 G2 G3 S20 U24(rough) U29 U32 N02 N22 N23 N24 N33 N43 N45 N47 N57 N61. Every name in `photos/photos.json` can be opened with grid.py. The old seat work is in ../../../refs (520 photos) if you need more; `/tmp/claude-0/s/702872811153/scratchpad/n/all0.jpg … all3.jpg` are contact sheets.

## Quality
- Real construction: separate pieces with 0.8-1.5 mm shut lines, rounded edges (almost nothing in this car has a sharp edge: 1.5-6 mm radii), soft trim that bulges slightly, stitched seams with a real valley and thread, thickness on every lip.
- Smooth, even surfaces: no faceting visible at arm's length, no ripples. Fine repeated detail (perforation, weave, tiny ribs) goes in the material as relief, larger detail (louvres, keys, knobs, ribs over 1.5 mm) in the mesh.
- Colours: the cabin is black/dark grey. Judge materials against each other, not by absolute brightness (light is tuned later for all). Soft trim, hard grained plastic, satin metal, gloss black, woven fabric, alcantara and rubber should each look different.
- Triangle budget (total for your area, after simplification): dash 85k, console 60k, doors 85k, wheel 80k + floor 25k, body 85k (without the driver figure and arms). Spend them where eyes get close.
- Do not touch the driver figure, arms, helmet, gloves.

## Shared machine
4 cores shared by five people. One heavy command at a time, JOBS=2, at most 4 views per photo.js call, no long sleeps. Never kill processes that are not yours. Stay inside the project folder and your work folder. Nothing leaves this machine: no uploads, no publishing, no messages, no downloads needed.

## When done
Copy nothing anywhere: leave your .py and parts/.js in place, make sure `run.py <module>` builds cleanly and the part file has no syntax errors, delete nothing of others. Reply with: what you rebuilt; measured fit (named outlines, photo, px and mm error); what is guessed because no photo shows it; triangle count; anything another area must adapt to. Be plain about what still differs.
