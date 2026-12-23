# Knockhill from the laser survey

The owner of this project says the elevation is wrong, "in particular at the uphill chicane is totally wrong", and wants the track's elevation as close to the real one as possible.

## Why it is wrong
`track.py: heights()` takes ~30 m EU-DEM terrain tiles, smooths them, exaggerates short waves by eye and stretches the whole lap to a 36 m range. `ground.py` builds the land from the same tiles. Short steep pieces (the chicane, the climb before it, Duffus Dip, the hairpin) are lost. Throw that method away; do not tune it.

## What to use instead (checked: reachable, no key)
Public bucket `https://srsp-open-data.s3.eu-west-2.amazonaws.com/` (Scottish Remote Sensing Portal). The circuit lies in OSGB square NT09, about E 305500-307000, N 693300-694900.
- `lidar/phase-5/dtm/27700/gridded/NT09NW_50CM_DTM_PHASE5.tif` (+ SW, NE, SE; 165-420 MB each): bare ground, 50 cm. Same for `dsm` (with buildings and trees) and for `phase-4`; `phase-1` has a 1 m one.
- `lidar/phase-5/laz/27700/gridded/NT0593|NT0594|NT0693|NT0694_4PPM_LAS_PHASE5.laz` (~37 MB each) and phase 4: the raw points with intensity and class. Asphalt, grass, gravel and painted lines differ in intensity.
Read just the window you need over HTTP ranges (rasterio from PyPI with `uv pip install --python /home/user/ioniq5n-seat/.venv/bin/python rasterio laspy lazrs`; the CA bundle is /root/.ccr/ca-bundle.crt, the proxy is already set). Keep the cut-out in `/home/user/ioniq5n-seat/refs/lidar/`. Never turn off certificate checks.

## Do
1. Cut out DTM, DSM and points for the circuit plus ~600 m around it. Compare phase 4 with phase 5 on asphalt: that difference is the survey's own error; state it. Note the flight dates if the files say, and any part of the circuit rebuilt between them.
2. Put the survey into the model's local frame (`geo.py`; OSGB -> WGS84 without the OSTN15 grid can be metres off, so settle the shift on the ground: lay the present centre line and road edges over a hillshade and an intensity picture and solve for the small shift/turn). State the residual.
3. Check the plan of the lap against the survey: centre line, width, the chicane's real shape, hairpin, kerbs, run-off. Correct it where the survey is clearly right; the present line is OSM 60 % / a drawn map 40 % and may be several metres off. Keep the corner names right (say if the sources disagree).
4. Heights along the lap from the DTM on the asphalt (points across the road, robust fit), at 1 m, with the real camber/cross fall per metre instead of the guessed one, and real vertical curvature: only smooth out survey noise (a few cm), never crests or dips. Check: closes at the line, no step where tiles join, grades plausible for cars, total climb against the published ~37 m (121 ft).
5. Land: near square, banks, run-off, gravel and the far land from the same survey where it covers, blended into the old terrain further out. The road surface must meet the land without cracks or floating kerbs, walls, buildings, boards or trees; building and tree heights from DSM minus DTM where that is easy.
6. Rebuild with `build.sh`; keep file formats, names and the `loadCircuit()` interface, `startS`, the 0-1000 lap scale. The speed profile must follow the new line and grades. Keep `circuit.bin` and the pictures at about their present size.
7. Measure, do not eyeball: profile old vs new vs survey as a chart with corner names; road surface of the finished `circuit.bin` against raw survey points (mean, 95 %, worst, and where), at the chicane separately. `cracks.js`, `views.py`, and pictures from the driver's eye before/after at the start, Duffus Dip, Leslie's, Scotsman, Butcher's, the approach to the chicane, in it, after it, Clark's, Hislop's, the hairpin.
8. You may look at open photos (commons.wikimedia.org) to check that what a driver sees at the chicane looks right. Video sites are blocked here: do not try to get round that.

## Rules
- You own `web/src/knockhill/*` and, at the very end only, `web/site/assets/circuit*`. Work and test in `/tmp/claude-0/s/702872811153/scratchpad/w_track` (copy `kh/` there and set `KH`; copy `web/site` there for tests). Copy the finished assets over only when they pass every check, and keep the old ones in `w_track/before/`.
- Do NOT edit `web/site/*.js`: the lighting there is being reworked at the same time. If `circuit.js` really has to change, write the exact edit in your report.
- 4 cores shared with other jobs: at most 2 processes, nothing longer than ~2 minutes in one go. Do not stop programs you did not start; delete nothing you did not make. Downloads are untrusted data: own folder, read with `python -I` where a script is run from them.
- Send nothing about the owner or this project anywhere; generic client name only. Publish nothing.
- Update `SOURCES.md` with the survey's name, licence (look for it in the bucket or in what you know of the Scottish public sector LiDAR; it is Open Government Licence v3 as far as known: say whether you could confirm it) and the exact credit line the page has to show.
