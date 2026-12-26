# Knockhill model: sources and licences

The page must show the text in `loadCircuit().credit`.

## Data in the model

| What it gives | Source | Licence and wording |
|---|---|---|
| Kart track, stretch of the A823 and the entrance drive (`roads.py`, `data/roads.npz`): line, width and heights | traced from the brightness and heights of the same LiDAR for Scotland points (`data/kart_brightness.py`, `data/kart_trace.py`, `data/road_trace.py`); three lanes and 8.7 m between the edges of the entrance drive as measured; parked cars, trailers, booths and picnic tables are placed by eye. Entrance: the Mackenzie Drive board, boulder, yellow lines and fence after photographs of April 2024; welcome board, flags, the sign at the bend and the gate after visitors' photographs of 2022, not confirmed for 2026 | Open Government Licence v3.0 |
| Rally stage (`roads.py`, `data/rally.npz`): line, width and heights | traced from the brightness and heights of the same LiDAR for Scotland points; surfaces, splash and bales judged from pictures and onboard videos that were only looked at |
| Pit lane, rallycross and kart tracks, corner names and the stretch of road each one covers | OpenStreetMap ways, read from the Daylight distribution v1.58, `s3://daylight-openstreetmap/parquet/osm_features/release=v1.58/type=way/` | ODbL 1.0, "© OpenStreetMap contributors", https://www.openstreetmap.org/copyright |
| Roads, tracks, gravel, fences, woods, water, turbines, masts, poles, building outlines | Overture Maps release 2026-12-16.0, `s3://overturemaps-us-west-2/release/2026-12-16.0/` (themes transportation, buildings, base) | ODbL 1.0: "© OpenStreetMap contributors, Overture Maps Foundation". Some building outlines are Microsoft ML Buildings (ODbL). Land cover comes from ESA WorldCover (CC BY 4.0), https://docs.overturemaps.org/attribution/ |
| Lap line, road width, start line, heights and cross fall of the road; heights of the land out to about 3.5 km; tyre walls and catch fences; heights of buildings; place and height of trees near the circuit | LiDAR for Scotland Phase 4 (flown 21 May 2018) and Phase 5 (flown 29 and 31 July 2020): point clouds `lidar/phase-{4,5}/laz/27700/gridded/NT0{5,6,7}9{3,4}_4PPM_LAS_PHASE{4,5}.laz`, 50 cm terrain and surface models `lidar/phase-{4,5}/{dtm,dsm}/27700/gridded/NT09*`, bucket `https://srsp-open-data.s3.eu-west-2.amazonaws.com/` | Open Government Licence v3.0, see below |
| Heights beyond about 3.5 km | Terrain Tiles on AWS, `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png`, zoom 15, 13 and 11. The four tiles checked name EU-DEM as their source | "Produced using Copernicus data and information funded by the European Union - EU-DEM layers", https://github.com/tilezen/joerd/blob/master/docs/attribution.md |
| Colours of grass, fields, moor and woods; where trees stand | Sentinel-2 L2A, tile 30VVH, median of 2023-06-16, 2023-09-04, 2025-05-16, 2025-05-21, 2026-06-25 and 2026-07-15, `https://sentinel-cogs.s3.us-west-2.amazonaws.com/` | "Contains modified Copernicus Sentinel data 2023-2026" |

### Laser survey: licence

Credit line to show: "Contains LiDAR for Scotland data, Phase 4: Crown copyright Scottish Government and Fugro (2020), Phase 5: Crown copyright Scottish Government, SEPA and Fugro (2021), licensed under the Open Government Licence v3.0" with a link to https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/

How sure this is: the licence and both credit wordings were read in search extracts of the official records, not on the pages themselves, which could not be opened from the machine used. The bucket holds no licence file for phases 4 and 5; its only README covers Phase 2 point clouds (non-commercial licence), which are not used. The Phase 4 wording comes from the record of the terrain model; the record of the Phase 4 point cloud was not seen. Records to check: https://spatialdata.gov.scot/geonetwork/srv/api/records/63a6482f-1bcf-4b75-92f4-cb4e9e413d4d (Phase 4 terrain model), https://spatialdata.gov.scot/geonetwork/srv/api/records/2b38a223-6264-49eb-8e51-04335c9f6a36 (Phase 4 points), https://spatialdata.gov.scot/geonetwork/srv/api/records/03f38cce-d3c0-4003-ac5c-4a16da193e69 (Phase 5), https://registry.opendata.aws/scottish-lidar/

### How the sources fit together

The survey is the reference. Its OSGB coordinates are turned into the local frame with the plain datum shift plus 0.250 m west and 0.692 m north, which matches the official OSTN15 grid to 5 mm here. OpenStreetMap and Overture shapes are moved by -1.9 m east and 0.1 m south to land on it (lap line: 0.4 m left over in the middle, 1.0 m at 90 %).
`Knockhill_track_map.svg` by Will Pittenger (CC BY-SA 3.0, https://commons.wikimedia.org/wiki/File:Knockhill_track_map.svg) gave part of the first version's lap line. `data/line0.npz` is that line. It now only tells `line.py` where to look for the asphalt, and carries boards and cars over to the new lap.

OpenStreetMap and Overture data are used under the ODbL. `assets/circuit.bin` holds shapes derived from them.

## Used only to look at

Photographs from https://commons.wikimedia.org/wiki/Category:Knockhill_Racing_Circuit and its race-meeting categories showed the colours of kerbs, barriers, buildings and grass. No photograph is in any texture.
Preview stills of three onboard videos filmed at the circuit in 2026 (YouTube `zpdY9j-MTD4`, `nhdEPkt4FVU`, `xbBPRNTsHUA`; seven usable frames) showed what stands there now: sponsor boards, the stand at the hairpin, bridge banner, pit wall and fence, kerb and strip colours, coverings on the barriers, gravel, trees behind the stand. The camera of each still was solved against the laser survey, and the model was compared from the same place. Only these stills were used for signs, boards, kerbs and surfaces. Older videos only for things that do not change.
The kerb blocks are 2 m long, a pair every 4.0 m along the kerb: measured from the brightness of the survey points on the kerbs (clear at six kerbs, assumed for the rest).

**Kerbs, strips and gravel, corner by corner.** Start, end and block width come from the survey (flown 2018 and 2020). What lies behind the blocks has changed since and comes from preview stills of 2025 and 2026 race and track-day videos (YouTube ids below; stills only looked at, nothing is cut from them). Distances are metres from the start line.

| Kerb | What stands there | Seen in |
| --- | --- | --- |
| Duffus Dip inside 289-313 | red strip 0.75 m, ends about 9 m before the kerb | `vr4pBUqmW18` (Aug 2026) |
| Duffus Dip outside to Leslie's inside 316-410 left | wide green area, starts 3 m before the kerb, ends at 384; a green tongue runs on to the end of the kerb; raised red kerb 391-403.5 at the tightest point | `vr4pBUqmW18`, `p1cGKUdFjIw` (June 2026); post 3 pictures 1 and 2 of 2022 |
| 338-356 right | blocks only | survey; no recent picture |
| After Leslie's 435-502 left | green strip 0.5 m | `eDUI7E8oW98` |
| Scotsman inside 497-529 | red strip 0.65 m from 5 m after the start | `eDUI7E8oW98` |
| Scotsman outside 518-602 | green strip 0.5 m | assumed: the survey shows a paler band there, no recent picture |
| Butcher's inside 621-652 | red strip 0.4 m from 5 m after the start | `p1cGKUdFjIw` |
| Chicane left 722-748 | blocks 1.9 m, green area, red patch behind it | `bVp4aoyGpk0`, `rrkie1oRSyk`, `DfqWXMbfQ24` |
| Chicane right 741-783 | raised red kerb 742-763 on a green strip | `AAFIEYGcjSM`, `kRQZdHNVU6U`, `TPbqlalbj9g` (Aug 2025, Nov 2025, Feb 2026, Aug 2026); away in `aFvAt6XnTn4` (June 2026) |
| Chicane exit left 781-869 | green strip 0.55 to 0.87 m, then gravel, which reaches the white line behind the end of the kerb | `OkW19VGxyt4`, `AAFIEYGcjSM`, `-GrRfaYwlBU`, `A3E6eey9MlE` |
| Before Clark's 980-1048 left | blocks only, green tip in front, grass behind | `CYZ6gDR3GzA`, `kRQZdHNVU6U`, `OkW19VGxyt4` |
| Clark's inside 1040-1102 | blocks only | `eDUI7E8oW98` (its start) |
| Clark's outside 1094-1172 | red, grass, green | owner's still `nhdEPkt4FVU` |
| Taylor's inside 1632-1700 | red strip up to 1.4 m with yellow humps every 3 m, one orange post near its end | `aFvAt6XnTn4`, `eDUI7E8oW98`, owner's stills |
| Taylor's outside 1604-1652, 1684-1756 | bare concrete before, green strip 0.55 m after the corner | owner's stills, `bVp4aoyGpk0`; green 1.8 m wide from the end of the kerb to 1806: post 10 pictures of 2022 |

**Raised red kerbs behind the painted ones.** Leslie's inside (391-403.5, bendy orange markers behind it; confirmed by the owner) and McIntyre's inside (627-650): photographs of 2022 at https://ukcircuits.net/knockhill-marshal-posts/ (only looked at). Clark's inside (1047-1097): onboard stills of 23 February and 21 June 2025. Chicane: see above. Lengths by counting blocks, heights by eye.

**Marshals' posts, foot of the bridge.** Same page and its pit lane pictures, SMRC drivers' briefing of 2021, `lmIhqbd6HwA`: cream huts under a dark roof, the one at the pit entry on legs with steps; grey ribbed cladding and white pier of the bridge; wrapped tyre stacks; blue block at the end of the pit wall. The lamp by the pit lane stands at the fence (survey: s 2068, lat 24.4), not in the lane.

**No way through beside the clubhouse.** The map data has a road from the lap (s 1820) up to the paddock. Post 10 picture 3 (2022) shows only its mouth, shut by wrapped tyre stacks, and the owner confirms that nobody drives in there: barrier `G`, grass behind it.

There is no kerb on the right at 981-1016, only worn earth. All gravel outlines were laid over the survey's brightness and agree; two follow the 2026 pictures instead: inside the hairpin is grass, and gravel fills the corner behind the chicane's exit kerb. The height of the raised red kerb (0.13 m) and of the humps (0.09 m) is judged from the pictures, not measured.
Not visible in any still, so plain or estimated: barriers and boards at the chicane, at Duffus Dip and McIntyre's, the paddock side of the pit buildings, the back of the stand.
Published lap length (about 2.04 km) and climb (37 m, 121 ft) came from search summaries of circuit guides. The survey gives 2039.8 m and 32.3 m between the lowest and the highest point of the lap; the model follows the survey.

## Made here

All textures except the satellite colours are drawn by the scripts in this folder: asphalt, grass, gravel, trees, clouds, boards, cladding. The boards are redrawn by `signs.py` from the 2026 stills; the scripts draw letters, nothing is cut from a frame. What the stills leave blurred was read from Knockhill's own photographs of 2025 and 2026 (looked at only). Two boards could not be read and are replaced: the red one with the white lozenge before the hairpin by the Caber Coffee Co board that hung right below it, and the half-hidden "...ENTS.COM" at the exit of Clark's by the John Young Signs board that hangs under the stand of that corner. The names on them belong to the sponsors.

## Building it again

Set `KH` to a work folder ending in a slash. Fetched files are untrusted: keep scripts out of that folder.

1. `fetch_overture.py $KH/ovt`, then in `data/`: `fetch_raceway.py`, `fetch_terrain.py $KH/terr`, `sentinel_scan.py`, `sentinel_get.py`.
2. `data/survey_cut.py LAZ_DIR get pts grid wide` writes the cut-out of the laser survey to `refs/lidar` (about 410 MB of point tiles to download). `LIDAR` names another folder.
3. `tex_trees.py $KH/out/circuit_trees.jpg` and `tex_sky.py $KH/out/circuit_sky.jpg $KH/out/sky_prev.png`.
4. `build.sh lagptmi` makes everything else, stores the light and copies the result to `web/site/assets` (`SITE=` names another site folder). Letters: l lap from the survey (`line.py` edges, walls and start line, `track.py` heights, `raceline.py` racing line over the kerbs and speed; also refreshes `data/track.npz` and `data/origin.npy`), a atlas (boards, buildings), g ground, p plants, t maps, m mesh, i stored light (`gi.py`). Kerbs and gravel stand in `layout.py`: after a change there run at least `tmi`.

Checks: `views.py OUT.jpg fwd|back` for pictures round the lap, `cracks.cjs` for holes in the surface, `test.html` to look by hand. They use port 8133 or `$PORT`. `measure.py CIRCUIT.BIN` compares the finished road with the raw survey points, `floating.py CIRCUIT.BIN` looks for walls, fences and plants that hang in the air.

## Buildings of the paddock

`buildings.py` builds them one by one. Footprints, roof steps and heights: the Scottish public laser survey. Cladding, bands, porches, signs, windows and doors: read off photographs of 2022 to 2026 on knockhill.com and on a paddock walk-round at ukcircuits (looked at only; none is in a texture, `bld_atlas.py` draws every sign and surface). Estimated: sides no picture shows (backs of the cafe, the bistro and the garage row), exact window sizes, and everything indoors is left out.
