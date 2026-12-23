# Pit lane, garages and paddock

What was built, what it rests on, and how to make it again. Pictures were only looked at; no part of one is in a texture. Stills of YouTube videos are named by the id of the video; dates are those of the upload or the event named there. The survey is the open laser survey of Scotland, flown 2018-05-21 and 2020-07-29/31 (tile NT0694); no newer flight covers the site.

`s` is metres along the lap from the start line, `lat` metres left of the middle of the track.

## Known

| Item | What was used | Evidence |
|---|---|---|
| Way in | leaves the lap at about s 1800, paved edge from lat 4.2 to 13.6 at s 1965 | edges in the brightness of the survey points; same shape in the drone still `toOOTZ8dMOs` (about spring 2025) |
| Painted wedge, way in and out | blue with a white edge, s 1838-1947 and 62-192 | survey brightness for the shape; `toOOTZ8dMOs`, `lmIhqbd6HwA` (29 Aug 2022) for the colours |
| Pit wall | s 1947-96, 1.24 m, turquoise to the track, blue boards to the lane, galvanised frame with mesh | survey; owner's dashcam stills of 2026; `2TOTdOGqz5Y` (touring cars, Aug 2026); `BDKX35SxfnA` (Superbikes, June 2024) |
| Rail of the signalling places | lat 7.95, s 1971-2031 and 11-84, white top | second row of points in the survey; `2TOTdOGqz5Y` |
| Lines | white and light blue at lat 12, white at lat 15.4, blue and white strip at the foot of the wall | survey (12.0 and 15.4 can be read off); `2TOTdOGqz5Y`, `BDKX35SxfnA` |
| Surface | dark asphalt, cracked, with repairs, tyre and oil marks. Heights: survey points, smoothed (half within 1.4 cm, 95 % within 5.7 cm) | survey; `BDKX35SxfnA`, `9fryvdquhOI` (2023) |
| Garage building | 57.6 x 8.8 m, roof falls from 4.93 m at the front to 4.02 m behind (over the start line), ground along the front climbs from -0.4 to +0.35 m | survey. Outline: Overture/OpenStreetMap, moved on to the survey |
| Six doors, 9.55 m apart | twelve roof lights 4.76 m apart in the survey; six doors in the circuit's venue brochure | survey, brochure |
| Fascia | charcoal boards about 2.4 m high: circuit's badge between green chevrons, blackcircles.com, "The simple way to buy new tyres" | `2TOTdOGqz5Y`, Aug 2026 |
| Shutters, columns | grey ribbed roller shutters partly down, galvanised steel columns | `2TOTdOGqz5Y`, `BDKX35SxfnA` |
| Inside | OSB on the back wall with grey ribbed sheet above, tubes, green steel back door with exit sign, steps up behind | `2yLjy9EjGlQ` (2025), `_UH9IHAA2l0` (undated, about 2019) |
| Ground behind | about 1.2 m higher, a trench of 0.7 m along the first 38 m | survey |
| Pit exit light | green light on the footbridge's pier, left of the lane | `lmIhqbd6HwA`, Aug 2022 |
| Speed limit | 60 km/h, written as 37 mph in pit.json | event regulations found by web search (2021-2024); one event in Sept 2025 used 50 km/h |
| Boxes on the wall | s 1950-1954 (white) and at the start line, 2.5 m high | survey; `toOOTZ8dMOs` |
| Scrutineering bay | white framed tent on a blue foot, rusty container beside it | `toOOTZ8dMOs`; place from the survey |
| Yard before the garages | blue boards and timber fence, s 1912-1957, lat 23-40 | `toOOTZ8dMOs`; place from the survey |
| Timber fence behind the lane | lat 25, s 28-88 | survey; owner's dashcam still, 2026 |
| Other buildings | places and heights from the survey, green with white windows | survey; `9fryvdquhOI`, `toOOTZ8dMOs` |

## Estimated

- Order of the fascia boards over doors 4 to 6 (only the first four could be seen); the exact artwork of badge and boards is a redrawing.
- Which doors are open; how far the shutters are down; the walls between the garages (one still shows a clad side wall, none shows all six).
- Garage numbers, painted floor and yellow lines of garage 3, all furniture, sockets and small signs. No picture shows a charger in a garage, so there is none; the public charging points listed for the circuit give no exact place and were left out.
- Speed limit signs: that a limit applies is known, the signs' look and places are not. Position of the limit lines (s 1950 and 87).
- Wording and shape of the box round the exit light.
- Repairs, cracks, tyre and oil marks: plausible, not mapped.
- Rail behind the garages, lamp posts, second container.
- Every vehicle, awning and shelter in the paddock; their liveries are invented and carry no team's name. Rows follow the way the paddock is filled in the drone still.

## Files

`pit.py` places, surface, paint, lane - `pit_tex.py` tone and marks of the asphalt - `pit_atlas.py` second page of the atlas - `pit_props.py` everything that stands up - `pit_json.py` pit.json. Changes for the pit in `ground.py`, `mesh.py`, `props.py`, `tex_maps.py`, `atlas2.py`, `gi.py`.

- `circuit_road.jpg` is 3072 px wide: eight columns of 256 px for the lap, two of 512 px for the pit lane. `circuit_atlas.jpg` and `gl_atlasn.jpg` are 2048 x 4096: the old page above, the new one below. The loader needs no change.
- The pit lane is part of the `road` meshes. Its `track` values: second one above 4000, fourth one the paint (0 asphalt, 4 light, 8 yellow, from 10 blue and white). `ground.js` takes anything above 9.5 for a kerb: where the second value is above 4000 it is flat paint.
- `props` meshes have chunks 0 to 3 for the lap as before, 10 for the garages, 11 for the paddock.
- Lamps in the garages are small, so `gi.py` adds their light directly (`lamps()`), and stores it with the rest.

## Making it again

    KH=<work folder>/ SITE=<repository>/game JOBS=2 sh game/src/knockhill/build.sh agtmi

`KH` is a copy of `work/knockhill` and must end in a slash. The smoothed height of the lane is `data/pit_surface.npz`. To make it from the survey again, put `pit_points.npy` (58 MB, not kept here; `data/pit_points.py` cuts it out of tile NT0694) into `KH` and delete `KH/pit_surface.npz`. After `m` always run `i`. About six minutes with the machine to itself.

Checks: `views.py OUT.jpg '<views>'` and `shots.cjs` draw views of `test.html` with the site's own loader; `cracks.cjs` looks for holes. `pit_check.py` counts holes, overlaps and steps in the surface.
